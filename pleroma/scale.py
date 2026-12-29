import torch,numpy as np,sys,json,time,resource
import torch.nn.functional as F
from controls import models
from corpus import load
from pathlib import Path
clock=time.perf_counter

class CachedLlama:
    def __init__(self,m,n):
        self.m=m
        self.k,self.v=torch.empty(2,1,8,n+1024,64).unbind()
        self.t=0
        self.qkv=m.qkv(F.rms_norm(m.emb.weight,(512,))).view(8192,3,8,64)
    def feed(self,x):
        m=self.m
        for a in x.split(4096):
            n=len(a)
            q,k,v=self.qkv[a].permute(1,2,0,3)
            r=torch.arange(self.t,self.t+n)[:,None]*10000.**(-torch.arange(32)/32)
            c,s=r.cos(),r.sin()
            def rotate(y,c,s):
                l,h=y.chunk(2,-1)
                return torch.cat((l*c-h*s,l*s+h*c),-1)
            self.k[0,:,self.t:self.t+n]=rotate(k,c,s)
            self.v[0,:,self.t:self.t+n]=v
            self.t+=n
        q=rotate(q[:,-1:],c[-1:],s[-1:])[None]
        z=F.scaled_dot_product_attention(q,self.k[:,:,:self.t],self.v[:,:,:self.t])
        h=m.emb(x[-1:])+m.out(z.reshape(1,512))
        l,r=m.up(F.rms_norm(h,(512,))).chunk(2,-1)
        return m.head(F.rms_norm(h+m.down(F.silu(l)*r),(512,)))[0]

class CachedRWKV:
    def __init__(self,m,n):
        self.m=m
        self.state=None
        h=F.layer_norm(m.emb.weight,(512,))
        alpha=m.mix[0].sigmoid()
        w=m.rkv.weight[512:]
        self.a=F.linear(h*(1-alpha),w)
        self.b=F.linear(h*alpha,w)
    def feed(self,x):
        m=self.m
        if self.state is None and len(x)>128:
            # Closed-form WKV accumulation. Two final steps also rebuild the channel-mix tail.
            d=(-m.decay.exp()).exp()
            powers=d**torch.arange(127,-1,-1)[:,None]
            p=q=torch.zeros(512)
            end=(len(x)-2)//128*128
            for start in range(0,end,8192):
                stop=min(end,start+8192)
                u=self.a[x[start:stop]]
                if start:u+=self.b[x[start-1:stop-1]]
                else:u[1:]+=self.b[x[:stop-1]]
                k,v=u.view(-1,128,1024).chunk(2,-1)
                weights=k.clamp(-20,20).exp()*powers
                dp,dq=(weights*v).sum(1),weights.sum(1)
                decay=d**128
                for l,r in zip(dp,dq):p,q=p*decay+l,q*decay+r
            self.state=(p[None],q[None],F.layer_norm(m.emb(x[end-1:end]),(512,)),torch.zeros(1,512))
            x=x[end:]
        z,self.state=m(x[None],self.state,True)
        return z[0,0]

@torch.no_grad()
def main(kind,n):
    torch.set_num_threads(1)
    m=models[kind]()
    m.load_state_dict(torch.load(kind+'.pt',weights_only=True))
    m.eval()
    runner=CachedLlama if kind=='llama' else CachedRWKV
    x=torch.from_numpy(np.fromfile('data/long.ids',dtype='<u2',count=n).astype('int64'))
    assert len(x)==n
    test=runner(m,300)
    z=test.feed(x[:280])
    torch.testing.assert_close(z,m(x[:280][None])[0,-1],atol=5e-5,rtol=5e-5)
    torch.testing.assert_close(test.feed(x[280:281]),m(x[:281][None])[0,-1],atol=5e-5,rtol=5e-5)
    del test
    s=runner(m,n)
    start=clock()
    z=s.feed(x)
    mid=clock()
    for _ in range(32):
        z=s.feed(z.argmax().view(1))
    end=clock()
    print(json.dumps(dict(model=kind,n=n,pre=n/(mid-start),dec=32/(end-mid),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]))
