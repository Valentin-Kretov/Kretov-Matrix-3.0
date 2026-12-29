import sys,json,subprocess,math
from pathlib import Path
texts=['Ab  a','  Hello!  ','ZXz','abbaa','', '  ','ёж Ёж', 'Ωß', '12345','x']
nums=[3,6,12,17,0,1,2,9,10,20,48,100]
seq=[[1,-2,0,3,3],[2,-1,4,0],[1,1,8,2],[],[0],[-10,7,5],[-2,-2],list(range(-10,10))]
graphs=[
    ([{'a':['c','b'],'c':['d'],'b':['e'],'e':['a']},'a'],['a','c','b','d','e'],2),
    ([{'x':['z'],'z':['x'],'i':['x']},'x'],['x','z'],1),
    ([{'x':['b','c'],'c':['b'],'b':['d']},'x'],['x','b','c','d'],2),
    ([{'s':['a','a','s'],'a':['b']},'s'],['s','a','b'],2),
    ([{},'a'],['a'],0),
    ([{'a':['a']},'a'],['a'],0),
    ([{'s':['v','q'],'v':['x'],'q':['x'],'x':['z'],'z':['p']},'s'],['s','v','q','x','z','p'],4),
    ([{'v':['q'],'q':[]},'q'],['q'],0)]
tasks=[]
for name,kind,values,func in [
    ('reverse','text',texts,lambda x:x[::-1]),
    ('normalize','text',texts,lambda x:' '.join(x.split())),
    ('unique','text',texts,lambda x:''.join(dict.fromkeys(x))),
    ('factorial','int',nums,math.factorial),
    ('digit sum','int',nums,lambda n:sum(map(int,str(n)))),
    ('binary weight','int',nums,int.bit_count),
    ('even squares','sequence',seq,lambda a:sum(x*x for x in a if x%2==0)),
    ('positive','sequence',seq,lambda a:sorted(x for x in a if x>0))]:
    tasks.append((name,kind,[([x],func(x)) for x in values]))
for i,name in enumerate(['BFS','eccentricity']):tasks.append((name,'graph',[(r[0],r[i+1]) for r in graphs]))
ok=0
for name,kind,rows in tasks:
    spec=dict(kind=kind,examples=rows[:3],hidden=rows[3:])
    p=subprocess.run([sys.executable,'-IS','algorithms.py'],input=json.dumps(spec),capture_output=True,timeout=6,text=True)
    ok+=p.returncode==0
    print(json.dumps(dict(task=name,passed=p.returncode==0,program=p.stdout,inputs=spec,error=p.stderr),ensure_ascii=False))
print(ok,'/10',file=sys.stderr)
