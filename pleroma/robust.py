"""Probe key collisions when the differentiating attribute is in the middle."""
import subprocess,json
from analysis import analyze
from pathlib import Path
tele=[]
for text in ['', '[M] -1 1','[H] 1 1','[M] -1 1\n[H] 1 1','[E] 0 1\n[E] 1 2\n[E] 2 3']:
    analyze(text,lambda *x:tele.append(x))
    assert abs(tele[-1][2])<=1 and 0<=tele[-1][3]<=1
assert tele[2][2]==0 and tele[5][2]==-1 and tele[8][2]==1 and tele[11][2]==0
for obj in [dict(name='f()',args=['n'],examples=[[1,1],[2,2]]),dict(name='work',args=['n'],examples=[['3',1],[2,2]])]:
    r=subprocess.run(['python','-IS','analysis.py','solve'],input=json.dumps(obj),text=True,capture_output=True,check=True)
    assert 'Проверьте' in r.stdout
for tag in ['[P]','[H]']:
    q=subprocess.check_output(['./pleroma','ask',tag+' luminara'],input='[P] luminara is 192.\n[H] luminara is 345.\n',text=True)
    assert q.strip()==('192' if tag=='[P]' else '345')
text=''.join(f'The bridge crossing near {city} measures {300+i} feet.\n' for i,city in enumerate(['Vienna','Tokyo','Riga','Delhi','Boston']))
cases=[]
for i,city in enumerate(['Vienna','Tokyo','Riga','Delhi','Boston']):
    q=f'What is the bridge crossing near {city} in feet?'
    a=subprocess.check_output(['./pleroma','ask',q],input=text,text=True).strip()
    cases.append((q,a,str(300+i)))
middle=dict(middle=sum(a==b for q,a,b in cases),cases=cases)
lower=[]
for q,_,expected in cases:
    out=subprocess.check_output(['./pleroma','ask',q.lower()],input=text.lower(),text=True).strip()
    lower.append((q.lower(),out,expected))
print(json.dumps(dict(**middle,lower=sum(a==b for q,a,b in lower),lower_cases=lower)))
