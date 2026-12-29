"""One corpus pass. Sufficient statistics for ridge on three causal lags."""
from pathlib import Path
import math,sys,time,json
import numpy as np
import torch
D,V=640,8192

def gptq(weight,gram):
    # Upper Cholesky factor of the inverse regularized Hessian
    U=torch.linalg.cholesky(torch.cholesky_inverse(torch.linalg.cholesky(gram)),upper=True)
    w=weight.float().clone()
    scale=(w.square().mean(1).sqrt()*1.23).clamp_min(1e-10)
    q=torch.empty_like(w)
    U=U.float()
    for a in range(0,D,64):
        e=torch.zeros(len(w),64)
        for j in range(a,a+64):
            q[:,j]=(w[:,j]/scale).round().clamp(-1,1)
            err=(w[:,j]-scale*q[:,j])/U[j,j]
            e[:,j-a]=err
            w[:,j:a+64].addr_(err,U[j,j:a+64],alpha=-1.)
        if a+64<D:w[:,a+64:]-=e@U[a:a+64,a+64:]
    return q,scale

def pack(q):
    u=(q.numpy().reshape(-1,4)+1).astype('uint8')
    return (u[:,0]|u[:,1]<<2|u[:,2]<<4|u[:,3]<<6).tobytes()

def train(seed):
    start=time.process_time()
    torch.manual_seed(seed)
    ids=torch.from_numpy(np.fromfile('data/train.bin','<u2').astype('int64'))
    emb=torch.randint(-1,2,(V,D)).float()
    # Joint gram for e_t and h_t = e_t + .45e_{t-1} + .2e_{t-2}
    # Accumulate pair counts, then contract by token ID instead of multiplying
    # a million dense feature rows. Each example contributes once to all lags.
    spans=[ids[2-i:len(ids)-1-i].numpy() for i in [0,1,2,-1]]
    def moment(i,j):
        if i==j:
            return torch.from_numpy(np.bincount(spans[i],minlength=V)).float()[:,None]*emb
        key,num=np.unique(spans[i]*V+spans[j],return_counts=True)
        idx=torch.from_numpy(np.stack([key//V,key%V]))
        co=torch.sparse_coo_tensor(idx,torch.from_numpy(num).float(),(V,V),check_invariants=True)
        return torch.sparse.mm(co,emb)
    hist=torch.from_numpy(np.bincount(spans[3],minlength=V)).float()
    weights=[1.,.45,.2]
    cross=torch.cat([moment(3,0),sum(weights[j]*moment(3,j) for j in range(3))],1)
    g={}
    for i in range(3):
        for j in range(i,3):
            g[i,j]=emb.double().T@moment(i,j).double()
            g[j,i]=g[i,j].T
    gh=sum(weights[j]*g[0,j] for j in range(3))
    hh=sum(weights[i]*weights[j]*g[i,j] for i in range(3) for j in range(3))
    gram=torch.cat([torch.cat([g[0,0],gh],1),torch.cat([gh.T,hh],1)],0)
    prior=(hist+.125)/(hist.sum()+.125*V)
    G=gram[:D,:D]+torch.eye(D)*10000
    p=torch.cholesky_solve(cross[:,:D].double().T@emb.double(),torch.linalg.cholesky(G)).T
    q,s=gptq(p,G)
    M=torch.cat((q*s[:,None],torch.eye(D)),1).double()
    H=M@gram@M.T+torch.eye(D)*25000
    b=(cross.double()-prior.double()[:,None]*cross.double().sum(0))@M.T
    w=torch.cholesky_solve(b.T,torch.linalg.cholesky(H)).T
    r,t=gptq(w,H)
    with open(f'model-{seed}.p8','wb') as f:
        f.write(b'PLEROMA8')
        for a in [emb,q,r]:f.write(pack(a))
        for a in [s,t,prior]:f.write(a.numpy().astype('<f4').tobytes())
    z=torch.from_numpy(np.fromfile('data/test.bin','<u2').astype('int64'))[:3]
    x=emb[z[-1]]+.45*emb[z[-2]]+.2*emb[z[-3]]+s*(q@emb[z[-1]])
    (t*(r@x)).numpy().tofile(f'results/ref-{seed}.bin')
    print(json.dumps(dict(seed=seed,cpu=time.process_time()-start,tokens=len(ids),bytes=Path(f'model-{seed}.p8').stat().st_size)),flush=True)

if __name__=='__main__':
    torch.set_num_threads(1)
    for seed in [27,71,103]:train(seed)
