"""Causal stacked reservoirs, fitted stage by stage. Row-major little-endian."""
import json,time,math,torch,numpy as np
from pathlib import Path
from train import pack
from corpus import load
from torch.nn.functional import gelu
V=8192
EOS=V+8
BOS=EOS+1
N=BOS+8
def ridge(x,y,lam):
    gram=(x.T@x).double()+torch.eye(x.shape[1])*lam
    L=torch.linalg.cholesky(gram)
    cross=(x.T@y) if y.ndim==2 else torch.zeros(V,x.shape[1]).index_add_(0,y,x).T
    w=torch.cholesky_solve(cross.double(),L).T.float().contiguous()
    upper=torch.linalg.cholesky(torch.cholesky_inverse(L),upper=True).float()
    s=(w.square().mean(1).sqrt()*1.23).clamp_min(1e-10)
    q=torch.empty_like(w)
    for j in range(w.shape[1]):
        q[:,j]=(w[:,j]/s).round().clamp(-1,1)
        err=(w[:,j]-s*q[:,j])/upper[j,j]
        w[:,j:].addr_(err,upper[j,j:],alpha=-1)
    return q,s
def smooth(x,beta):
    # Parallel prefix for s[t]=(1-beta)*s[t-1]+beta*x[t].
    z=x*beta
    i=1
    while (1-beta)**i>1e-11 and i<len(z):
        z[i:]=z[i:]+((1-beta)**i)*z[:-i]
        i*=2
    return z
def structure(tokens,words):
    depth=indent=0
    start=True
    v=np.zeros((len(tokens),2),dtype='float32')
    for j,i in enumerate(tokens):
        w=words[i] if i<V else b'?'
        if w==b'\n':start=True;indent=0
        elif start and w[0]==32:indent=min(64,indent+len(w))
        else:start=False
        if w in (b'(',b'[',b'{'):depth=min(32,depth+1)
        if w in (b')',b']',b'}'):depth=max(0,depth-1)
        v[j,0]=depth/8;v[j,1]=indent/32
    return torch.from_numpy(v)
def drive(seed):
    torch.manual_seed(seed)
    H=torch.tensor([[(-1.)**((a&b).bit_count()) for a in range(8)] for b in range(8)])/math.sqrt(8)
    torch.testing.assert_close(H@H.T,torch.eye(8))
    # Each row before normalization is a half-integral E8 root.
    ret=[]
    for _ in range(3):
        e=torch.randint(-1,2,(N,8)).float()
        ret.append(gelu(e@H[torch.randperm(8)]))
    return torch.stack(ret,1)
def cascade(ids,table,struct,file=None,weights=None):
    prev=0
    states=[];params=[]
    for k,beta in enumerate((.5,.25,.125)):
        u=table[ids,k]+prev
        if k==2:u[:,:2]+=struct
        y=u.clone()
        y[1:]+=.25*u[:-1]
        z=smooth(y,beta)
        if weights is None:
            q,s=ridge(z[:-1],table[ids[1:],(k+1)%3],1000.)
            file.write(pack(q));s.numpy().tofile(file)
            A=q*s[:,None]
        else:A=weights[k]
        prev=z@A.T
        params.append(A)
        states.append(z+prev)
    return torch.cat(states,dim=1),params
def fit():
    start=time.process_time()
    table=drive(27)
    words=load()
    ids=torch.from_numpy(np.concatenate([np.fromfile('data/'+p,'<u2') for p in ('train.bin','domain.ids')]).astype('int64'))
    with open('stack.bin','wb') as f:
        table.numpy().tofile(f)
        z,params=cascade(ids,table,structure(ids.numpy(),words),file=f)
        q,s=ridge(z[:-1],ids[1:],2500.)
        f.write(pack(q));s.numpy().tofile(f)
    print('stack CPU seconds',time.process_time()-start,flush=True)
    test=torch.from_numpy(np.fromfile('data/test.bin','<u2',count=2048).astype('int64'))
    h,_=cascade(test,table,structure(test.numpy(),words),weights=params)
    h.numpy().tofile('results/states.bin')
    (h[-1]@(q*s[:,None]).T).numpy().tofile('results/head.bin')
    # Fit the scope-aware output to every next lexical event including EOS.
    X=[];Y=[]
    for n,r in json.loads(Path('data/functions.json').read_text()):
        seq=torch.tensor([BOS+n-1]+r)
        h,_=cascade(seq,table,structure(seq.numpy(),words),weights=params)
        X.append(h);Y.extend(r+[EOS])
    x=torch.cat(X)
    y=torch.tensor(Y)
    L=torch.linalg.cholesky(x.T@x+15*torch.eye(24))
    cross=torch.zeros(EOS+1,24).index_add_(0,y,x)
    w=torch.cholesky_solve(cross.T,L).T.contiguous()
    w.numpy().tofile('lexical.bin')
    print('total CPU seconds',time.process_time()-start,'events',len(Y))
if __name__=='__main__':
    torch.set_num_threads(1)
    fit()
