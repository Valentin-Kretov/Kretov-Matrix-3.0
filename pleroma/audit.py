"""Secondary tests. Keep the primary protocol unchanged."""
import json,re,subprocess
from pathlib import Path
import numpy as np
from corpus import tokenizer,load
vocab=load()+[f'param{i}'.encode() for i in range(8)]
encode=tokenizer(vocab[:8192])
bodies={b''.join(vocab[t] for t in row).decode().strip() for _,row in json.loads(Path('data/functions.json').read_text())}
for mode in ('beam','sample','no_stack'):
    unique=set()
    copied=0
    for line in Path('results/code.jsonl').read_text().splitlines():
        obj=json.loads(line)
        if obj['mode']!=mode or not obj['valid']:continue
        header,body=obj['code'].split('\n',1)
        for i,k in enumerate(header.split('(')[1].split(')')[0].split(', ')):
            body=re.sub(r'\b'+re.escape(k)+r'\b','param'+str(i),body)
        unique.add(body.strip())
        copied+=body.strip() in bodies
    print(json.dumps(dict(mode=mode,distinct_valid=len(unique),training_matches=copied)))
n=10485760
x=np.fromfile('data/long.ids','<u2',count=n)
topics=json.loads(Path('unseen.json').read_text())['topics']
queries=[]
for j,(statement,q) in enumerate(topics):
    for i,city in enumerate(['Paris','London','Berlin','Rome','Madrid']):
        p=n*(1+j*5+i)//26
        text='\nIn '+city+', '+statement.format(789020+i+5*j)+'\n'
        ids=encode(text.encode())
        x[p:p+len(ids)]=ids
        queries.append((q[:-1]+' in '+city+'?',str(789020+i+5*j)))
x.tofile('data/stress.ids')
Path('data/stress.queries').write_text(''.join(q+'\n' for q,_ in queries))
with open('results/stress.rank','w') as f:
    answers=subprocess.check_output(['./retrieve','stress'],stderr=f,text=True).splitlines()
a=[(q,y,t) for (q,y),t in zip(queries,answers,strict=True)]
ranks=[row.split()[3:] for row in Path('results/stress.rank').read_text().splitlines()]
print(json.dumps(dict(correct=sum(y==t for q,y,t in a),coarse=sum(y==r[0] for (_,y,_),r in zip(a,ranks)),cases=a)))
