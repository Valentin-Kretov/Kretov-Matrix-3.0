"""Fresh facts and formulations run after freezing the retrieval rules."""
from pathlib import Path
import numpy as np,json,random,subprocess
from corpus import tokenizer,load
encode=tokenizer(load())
pairs=json.loads(Path("unseen.json").read_text())["topics"]
for n in [65536,1048576,10485760]:
    rnd=random.Random(953109+n)
    x=np.fromfile('data/long.ids','<u2',count=n)
    used=set()
    def number():
        while True:
            y=rnd.randint(1000,999999)
            if y not in used:used.add(y);return y
    def tag():return ''.join(rnd.choices('abcdefghijklmnopqrstuvwxyz',k=14))
    def put(slot,s):
        ids=encode('\n'.encode()+s.encode()+b'\n')
        p=int((slot+.5)*n/40)
        assert len(ids)<n//40
        x[p:p+len(ids)]=ids
    truth=[]
    for i,(statement,q) in enumerate(pairs):
        a,b,c,d,e,f=[tag() for _ in range(6)]
        u,v,w,y,z=[number() for _ in range(5)]
        put(i,f'{d} = {y}')
        put(i+5,f'{a} is {u}.')
        put(i+10,f'{b} is {v}.')
        put(i+15,f'{e} = {d}')
        put(i+20,f'{d} = {number()}')
        put(i+25,statement.format(z))
        put(i+30,f'{c} is {w}.')
        put(i+35,f'{f} = {e}')
        truth.extend([('single',f'Find {a}?',str(u)),('multi',f'Report {b} and {c}?',f'{v}, {w}'),('tracking',f'Value of {f}?',str(y)),('semantic',q,str(z))])
    x.tofile('data/hold.ids')
    Path('data/hold.queries').write_text(''.join(q+'\n' for _,q,_ in truth))
    with open(f'results/{n}.rank','w') as log:
        pred=subprocess.check_output(['./retrieve','hold'],text=True,stderr=log).splitlines()
    scores={};cases=[]
    for (name,q,y),a in zip(truth,pred,strict=True):
        scores[name]=scores.get(name,0)+int(y==a)
        cases.append([name,q,y,a])
    print(json.dumps(dict(n=n,scores=scores,cases=cases)),flush=True)
