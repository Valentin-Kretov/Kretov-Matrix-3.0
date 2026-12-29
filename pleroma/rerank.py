"""InfoNCE with paired hard negatives and in-batch distractors."""
import json,re,time,random
import numpy as np
from collections import Counter
from corpus import load
import torch
from torch.nn.functional import normalize,cross_entropy
from torch import nn
from topics import groups,rawhash

def train():
    start=time.process_time()
    random.seed(27)
    torch.manual_seed(27)
    # Known words use a compact learned table. Unseen names use a fixed
    # subspace generated from their spelling in C++.
    vocab=sorted({w for row in groups for phrase in row for w in phrase.split()})
    ids={w:j for j,w in enumerate(vocab)}
    assert len({rawhash(w) for w in vocab})==len(ids)
    m=nn.Embedding(len(vocab)+3,128)
    anchors=normalize(torch.randn(len(groups),128))
    labels=[(ids[w],k) for k,g in enumerate(groups) for phrase in g for w in phrase.split()]
    words,cats=map(torch.tensor,zip(*labels))
    nn.init.normal_(m.weight,std=.10)
    def encode(rows):
        return normalize(torch.nn.functional.embedding_bag(
            torch.tensor(sum(rows,[])),m.weight,
            torch.tensor([0]+[len(r) for r in rows[:-1]]).cumsum(0),mode='sum'))
    def sample(group):
        words=random.choice(group).split()
        if len(words)>1 and random.random()<.35:words=[random.choice(words)]
        return [ids[w] for w in words]
    opt=torch.optim.Adam(m.parameters(),lr=.025)
    for it in range(500):
        queries=[];pos=[];near=[];code=[]
        for i,row in enumerate(groups):
            q=sample(row)
            queries.append(q+[len(ids)+2])
            pos.append(sample(row)+sample(row)+[len(ids)])
            other=random.choice(groups[:i]+groups[i+1:])
            near.append(q[:1]+sample(other)*2+[len(ids)])
            code.append(q+[len(ids)+1])
        q=encode(queries)
        d=encode(pos+near+code)
        logits=q@d.T/.065
        y=torch.arange(len(q))
        loss=cross_entropy(logits,y)+.5*cross_entropy(logits[:,:len(q)].T,y)
        # Pull words of a domain together while distinguishing same-term distractors.
        loss=loss+3*(1-(normalize(m(words))*anchors[cats]).sum(1)).mean()
        opt.zero_grad();loss.backward();opt.step()
    entries=m.weight.detach().numpy().astype('<f4')
    lex=load()
    text=b''.join(lex[t] for t in np.fromfile('data/train.bin','<u2'))
    counts=Counter(re.findall(rb'[a-z]+',text.lower()))
    with open('dual.bin','wb') as f:
        np.array([len(ids)],'<u4').tofile(f)
        np.array([rawhash(w) for w in vocab],'<u4').tofile(f)
        entries.tofile(f)
        np.array([(1+counts[w.encode()])**-.5 for w in vocab],'<f4').tofile(f)
    print(json.dumps(dict(steps=it+1,loss=loss.item(),cpu=time.process_time()-start,words=len(ids))))
if __name__=='__main__':train()
