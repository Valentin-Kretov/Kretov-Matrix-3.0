import math,sys,time,json
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F

V=8192
class Llama(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb=nn.Embedding(V,512)
        self.qkv=nn.Linear(512,1536,bias=False)
        self.out=nn.Linear(512,512,bias=False)
        self.up=nn.Linear(512,2048,bias=False)
        self.down=nn.Linear(1024,512,bias=False)
        self.head=nn.Linear(512,V,bias=False)
    def forward(self,x,state=None,stream=False):
        a=self.emb(x)
        b,n,_=a.shape
        norm=lambda x:F.rms_norm(x,(512,))
        q,k,v=self.qkv(norm(a)).reshape(b,n,3,8,64).permute(2,0,3,1,4)
        t=0 if state is None else state[0].size(2)
        r=torch.arange(t,t+n)[:,None]*10000.**(-torch.arange(32)/32)
        def rotate(y):
            u,v=y.chunk(2,-1)
            return torch.cat((u*r.cos()-v*r.sin(),u*r.sin()+v*r.cos()),-1)
        q,k=rotate(q),rotate(k)
        if state is not None:
            k,v=[torch.cat((u,w),2) for u,w in zip(state,(k,v))]
        if stream:q,a=q[:,:,-1:],a[:,-1:]
        z=F.scaled_dot_product_attention(q,k,v,is_causal=not stream)
        h=a+self.out(z.transpose(1,2).reshape(b,-1,512))
        l,r=self.up(norm(h)).chunk(2,-1)
        y=self.head(norm(h+self.down(F.silu(l)*r)))
        return (y,(k,v)) if stream else y

class RWKV(nn.Module):
    """Single-layer channelwise WKV with time and channel mixing."""
    def __init__(self):
        super().__init__()
        self.emb=nn.Embedding(V,512)
        self.rkv=nn.Linear(512,1536,bias=False)
        self.out=nn.Linear(512,512,bias=False)
        self.decay=nn.Parameter(torch.linspace(-4,-1,512))
        self.first=nn.Parameter(torch.zeros(512))
        self.mix=nn.Parameter(torch.zeros(2,512))
        self.channel=nn.Sequential(nn.Linear(512,1024,bias=False),nn.ReLU(),nn.Linear(1024,512,bias=False))
        self.gate=nn.Linear(512,512,bias=False)
        self.head=nn.Linear(512,V,bias=False)
    def forward(self,x,state=None,stream=False):
        a=self.emb(x)
        norm=lambda x:F.layer_norm(x,(512,))
        z=torch.zeros_like(a[:,0])
        p,q,prev,last=(z,z,z,z) if state is None else state
        def blend(h,old,i):
            return torch.lerp(h,torch.cat((old[:,None],h[:,:-1]),1),self.mix[i].sigmoid())
        h=norm(a)
        r,k,v=self.rkv(blend(h,prev,0)).chunk(3,-1)
        d=(-self.decay.exp()).exp()
        u=self.first.exp()
        out=[]
        for key,val in zip(k.clamp(-20,20).exp().unbind(1),v.unbind(1)):
            out.append((p+u*key*val)/(q+u*key+1e-8))
            p,q=d*p+key*val,d*q+key
        b=a+self.out(r.sigmoid()*torch.stack(out,1))
        c=norm(b)
        g=blend(c,last,1)
        y=b+self.gate(g).sigmoid()*self.channel(g)
        if stream:return self.head(norm(y[:,-1:])),(p,q,h[:,-1],c[:,-1])
        return self.head(norm(y))

models={'llama':Llama,'rwkv':RWKV}
def data(name):
    return torch.from_numpy(np.fromfile('data/'+name+'.bin','<u2').astype('int64'))
def run(name,seed,budget):
    torch.manual_seed(seed)
    train=data('train')
    test=data('test')[:4097]
    m=models[name]()
    opt=torch.optim.AdamW(m.parameters(),lr=.001)
    gen=torch.Generator().manual_seed(seed)
    t=time.process_time()
    steps=0
    while time.process_time()-t<budget:
        ids=torch.randint(len(train)-129,(2,1),generator=gen)+torch.arange(129)
        x=train[ids];opt.zero_grad(set_to_none=True)
        loss=F.cross_entropy(m(x[:,:-1]).flatten(0,1),x[:,1:].flatten())
        loss.backward()
        nn.utils.clip_grad_norm_(m.parameters(),1,error_if_nonfinite=True)
        opt.step()
        steps+=1
    elapsed=time.process_time()-t
    m.eval()
    if seed==27:torch.save(m.state_dict(),name+'.pt')
    with torch.no_grad():
        ppl=F.cross_entropy(m(test[:-1][None])[0],test[1:]).exp().item()
    print(json.dumps(dict(name=name,seed=seed,steps=steps,cpu=elapsed,ppl=ppl)),flush=True)
if __name__=='__main__':
    torch.set_num_threads(1)
    for a,b in zip(map(json.loads,open('results/fit.jsonl')),map(json.loads,open('results/contrast.jsonl')),strict=True):
        assert a['seed']==b['seed']
        for k in models:run(k,a['seed'],a['cpu']+b['cpu'])
