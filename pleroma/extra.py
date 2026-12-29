from analysis import analyze
from corpus import tokenizer,load
import numpy as np,json,subprocess
from pathlib import Path
tele=[]
response=analyze('[E] 0 1\n[E] 1 4\n[E] 2 7\n[B] 3 -8\n[V] 1 1 0 0 0 0 0 0\na = 2\na = 3',lambda *t:tele.append(t))
assert len(tele)==3 and 'вклад 5' in response and 'недостаёт' in response and 'Изменилось' in response and 'Матрица' in response
assert 0<=tele[-1][3]<=1 and abs(tele[-1][2])<=1
encode=tokenizer(load())
n=10485760
x=np.fromfile('data/long.ids','<u2',count=n)
topics=json.loads(Path('unseen.json').read_text())['topics']
queries=[]
for j,(statement,q) in enumerate(topics):
    for i,city in enumerate(['Oslo','Seoul','Lima','Cairo','Perth']):
        p=n*(1+j*5+i)//26
        text='\n'+statement.format(652810+i+5*j).rstrip('.')+' near '+city+'.\n'
        ids=encode(text.encode())
        x[p:p+len(ids)]=ids
        queries.append((city+': '+q,str(652810+i+5*j)))
x.tofile('data/extra.ids')
Path('data/extra.queries').write_text(''.join(q+'\n' for q,_ in queries))
with open('results/extra.rank','w') as f:
    answers=subprocess.check_output(['./retrieve','extra'],stderr=f,text=True).splitlines()
a=[(q,y,t) for (q,y),t in zip(queries,answers,strict=True)]
print(json.dumps(dict(correct=sum(y==t for q,y,t in a),cases=a,analysis=response),ensure_ascii=False))
