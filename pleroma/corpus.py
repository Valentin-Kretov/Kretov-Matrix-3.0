from collections import Counter,defaultdict
from pathlib import Path
import base64,heapq,re,hashlib
import torch
import numpy as np
from functools import lru_cache

pattern = rb'[a-zA-Z0-9_]{1,48}| {1,48}|[^a-zA-Z0-9_ ]'
def train_bpe(text):
    freq=Counter(re.findall(pattern,text))
    seq=[list(w) for w in freq if len(w)>1]
    weight=[freq[bytes(w)] for w in seq]
    refs=defaultdict(set)
    counts=Counter()
    heap=[]
    def change(i,d):
        for p,c in Counter(zip(seq[i],seq[i][1:])).items():
            if d==1: refs[p].add(i)
            else: refs[p].remove(i)
            counts[p]+=d*c*weight[i]
            if d>0: heapq.heappush(heap,(-counts[p],p))
    for i in range(len(seq)):change(i,1)
    vocab=[bytes([i]) for i in range(256)]
    seen=set(vocab)
    while len(vocab)<8192:
        n,p=heapq.heappop(heap)
        if -n!=counts[p]: continue
        token=vocab[p[0]]+vocab[p[1]]
        if token in seen:continue
        seen.add(token)
        for i in sorted(refs[p]):
            change(i,-1)
            w=seq[i]; out=[]; j=0
            while j<len(w):
                if j+1<len(w) and (w[j],w[j+1])==p:
                    out.append(len(vocab));j+=2
                else:
                    out.append(w[j]);j+=1
            seq[i]=out
            change(i,1)
        vocab.append(token)
    return vocab

def load():
    return [bytes.fromhex(line) for line in Path('vocab.hex').read_text().splitlines()]

def encoding():
    import tiktoken
    return tiktoken.Encoding(name='pleroma7',pat_str=pattern.decode(),mergeable_ranks={w:i for i,w in enumerate(load())},special_tokens={})

def tokenizer(vocab):
    rank={w:i for i,w in enumerate(vocab)}
    @lru_cache(100000)
    def word(s):
        a=[bytes([b]) for b in s]
        while len(a)>1:
            val,i=min((rank.get(x+y,8192),i) for i,(x,y) in enumerate(zip(a,a[1:])))
            if val==8192:break
            a[i:i+2]=[a[i]+a[i+1]]
        return [rank[z] for z in a]
    def encode(b):
        return [t for w in re.findall(pattern,b) for t in word(w)]
    return encode

if __name__=='__main__':
    root=Path(torch.__file__).parent
    files=sorted(root.rglob('*.py'))
    out=[open('data/'+s+'.txt','wb') for s in ('train','test','long')]
    totals=[0]*3
    manifest=[]
    for f in files:
        b=f.read_bytes()
        idx=0 if totals[0]<3500000 else 1 if totals[1]<180000 else 2
        out[idx].write(b+b'\n')
        totals[idx]+=len(b)+1
        manifest.append(f'{idx} {hashlib.sha256(b).hexdigest()} {f.relative_to(root)}')
    for f in out:f.close()
    Path('results/manifest.txt').write_text('\n'.join(manifest))
    print(torch.__version__,totals,flush=True)
    b=Path('data/train.txt').read_bytes()
    vocab=train_bpe(b)
    Path('vocab.hex').write_text(''.join(w.hex()+'\n' for w in vocab))
    Path('model.tiktoken').write_text(''.join(f'{base64.b64encode(w).decode()} {i}\n' for i,w in enumerate(vocab)))
    encode=tokenizer(vocab)
    for name in ('train','test'):
        ids=encode(Path('data/'+name+'.txt').read_bytes())
        np.array(ids,dtype='<u2').tofile('data/'+name+'.bin')
        print(name,len(ids),flush=True)
