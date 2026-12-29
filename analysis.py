"""Small numerical model comparison and evidence audit. No arbitrary evaluation."""
import sys,json,re,math,itertools,statistics
from concurrent.futures import ThreadPoolExecutor
roots=[]
for i,j in itertools.combinations(range(8),2):
    for a,b in itertools.product((-1,1),repeat=2):
        v=[0]*8
        v[i],v[j]=a,b
        roots.append(v)
roots.extend(v for v in itertools.product((-.5,.5),repeat=8) if sum(t>0 for t in v)%2==0)
assert len(roots)==240
dot=lambda x,y:sum(a*b for a,b in zip(x,y))
def project(v):return max(roots,key=lambda r:dot(v,r))
def update(state,x,y,beta=.55):
    f=(y-dot(state,x))*beta/(dot(x,x)+1e-8)
    return [a+f*b for a,b in zip(state,x)]
def branches(rows):
    # All branches start from exactly the same assimilated linear prior.
    state=[0.,0.,0.]
    for x,y in rows[:2]:state=update(state,[1,x,0],y)
    def fit(mode):
        w=state.copy()
        pred=[]
        for x,y in rows:
            k=[1,x,(0,math.sin(x),x*x)[mode]]
            pred.append(dot(w,k))
            w=update(w,k,y)
        return pred,w
    with ThreadPoolExecutor(3) as pool:
        items=list(pool.map(fit,range(3)))
    scale=max(.001,statistics.fmean(abs(y) for x,y in rows))
    def distance(a,b):
        return math.sqrt(statistics.fmean((x-y)**2 for x,y in zip(a,b)))/scale
    predictions=[p for p,w in items]
    matrix=[[math.exp(-distance(p,q)) for q in predictions] for p in predictions]
    score=[math.exp(-distance(p,[y for x,y in rows])) for p in predictions]
    return matrix,score,items

def analyze(text,emit):
    rows=[];vectors=[];notes=[];observed=[];positions=[];banks=set();definitions={}
    labels={'E':'Эмпирика','P':'Физика','M':'Модели','H':'Гипотезы','C':'Код','V':'Физика','B':'Физика'}
    for j,line in enumerate(text.splitlines()[:2048],1):
        m=re.match(r'^\[([EPMHCVB])\]\s*(.*)',line)
        tag,body=m.groups() if m else ('',line)
        if tag:banks.add(labels[tag])
        try:
            nums=list(map(float,body.split()))
            if any(not abs(x)<=1e6 for x in nums):nums=[]
        except ValueError:nums=[]
        if tag=='E' and len(nums)==2:rows.append(nums)
        if tag=='V' and len(nums)==8 and any(nums):vectors.append(project(nums))
        if tag=='B' and nums and abs(sum(nums))>1e-7:notes.append(f'Строка {j}. Для нулевого баланса требуется вклад {-sum(nums):g}.')
        if tag in ('M','H') and len(nums)==2 and abs(nums[0])<=1 and 0<nums[1]<=1:positions.append(nums)
        if tag=='C' or re.search(r'\b(def |class |return )',line):banks.add('Код')
        if re.search(r'\b(поэтому|следовательно|значит|therefore|thus)\b',body,re.I):
            notes.append(f'Строка {j}. Проверьте переход от посылок к выводу.')
        if re.search(r'\b(всегда|никогда|очевидно|безусловно|always|never)\b',body,re.I):
            notes.append(f'Строка {j}. Категорическое обобщение требует границ применимости.')
        match=re.fullmatch(r'([\w ]{1,40})\s*(?:=|означает)\s*(.+)',body)
        if match:
            name,value=match.groups();name=name.strip().casefold()
            if name in definitions and definitions[name]!=value:notes.append(f'Строка {j}. Изменилось определение или значение «{name}».')
            definitions[name]=value
        if tag in ('E','P') or (not tag and re.search(r'\d',body)):
            observed.append(body[:160])
    axis=vectors[0] if vectors else project([r[1] for r in rows[:8]]+[0]*(8-min(len(rows),8))) if rows else [0]*8
    initial=sum(t*w for t,w in positions)/max(1,sum(w for t,w in positions))
    emit('Разбор',axis,initial,0,banks)
    if vectors:
        from collections import Counter
        count=Counter(map(tuple,vectors))
        for v,n in count.items():
            opp=tuple(-a for a in v)
            if n>count[opp]:notes.append(f'При допущении парности недостаёт {n-count[opp]} × {opp}.')
    report=''
    if len(rows)>=3:
        matrix,score,states=branches(rows)
        report='\nМатрица согласованности (линейная, синус, квадрат)\n'+'\n'.join('  '.join(f'{v:.3f}' for v in row) for row in matrix)
        report+='\nБлизость к наблюдениям '+', '.join(f'{s:.3f}' for s in score)
        positions.extend([[-1,score[0]],[1,max(score[1:])]])
        banks.update(['Модели','Гипотезы'])
    signed=sum(t*w for t,w in positions)
    total=sum(w for t,w in positions if t!=0)
    tau=signed/total if total else 0
    support=sum(t*w for t,w in positions if t>0)
    opposition=sum(-t*w for t,w in positions if t<0)
    coherence=2*min(support,opposition)/max(total,1.5)
    if report:coherence*=statistics.fmean([matrix[0][1],matrix[0][2],matrix[1][2]])
    emit('Сопоставление',axis,tau,coherence,banks)
    decision='Недостаточно оснований для среза.'
    if coherence>.75 and 1e-10<abs(tau)<1:decision='Близкое согласие при ненулевом смещении. Требуется независимая проверка.'
    elif total and abs(tau)<1e-10:decision='Взаимная компенсация. Направление не определено.'
    if not notes:notes=['Явных нарушений проверяемых правил не найдено.']
    out='[НАБЛЮДАЕМЫЕ ИНВАРИАНТЫ]\n'+('Входные утверждения без внешней проверки\n'+'\n'.join(observed[:12]) if observed else 'Измерения не выделены.')
    out+='\n\n[ТОЧКИ РАЗРЫВА МОДЕЛЕЙ]\n'+'\n'.join(notes[:12])+report
    out+=f'\n\n[РЕЗОНАНСНЫЙ СРЕЗ]\nτ = {tau:+.4f}   C = {coherence:.4f}\n'+decision
    emit('Сводка',axis,tau,coherence,banks)
    return out

if __name__=='__main__':
    def send(phase,axis,tau,c,banks):
        print(json.dumps(dict(phase=phase,e8=axis,tau=tau,C=c,domains=sorted(banks)),ensure_ascii=False),flush=True)
    try:
        mode=sys.argv[1]
        text=sys.stdin.read(65536)
        if mode=='solve':
            # Import only the shipped module in isolated Python.
            import os
            sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
            import solver,algorithms
            spec=json.loads(text)
            solver.isolate()
            if not __debug__:raise RuntimeError('Assertions disabled')
            callback=lambda phase,t:send(phase+" · "+t,[0]*8,0,0,["Код"])
            if "kind" in spec:out=algorithms.fit(spec,callback)[0]
            else:out=solver.solve(spec,callback)
        else:out=analyze(text,send)
    except Exception as e:out='Проверьте входные данные. '+str(e)[:160]
    print(json.dumps(dict(content=out),ensure_ascii=False))
