"""Enumerative program synthesis over trusted, type-specific combinators.
Inputs supply only bounded JSON data. Candidate programs are never user text.
"""
import json,sys,ast,math,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from solver import isolate

def search_space(kind):
    if kind=='text':
        vals=['x','x.strip()','x.lower()','x.upper()','"".join(x.split())','" ".join(x.split())']
        for left in vals:
            for core in [left,left+'[::-1]','"".join(sorted('+left+'))','"".join(dict.fromkeys('+left+'))']:
                for expr in [core,'len('+core+')',core+' == '+left]:
                    yield 'def f(x):\n    return '+expr
    elif kind=='int':
        for base in [0,1]:
            for stop in ['n == 0','n <= 1','n < 10']:
                for part in ['n','n % 10','1','n % 2']:
                    for op in ['+','*','-']:
                        for step in ['n-1','n//10','n//2']:
                            yield f'def f(n):\n    if {stop}: return {base}\n    return {part} {op} f({step})'
    elif kind=='sequence':
        for base in ['x','sorted(x)','list(dict.fromkeys(x))']:
            for pred in ['True','v % 2 == 0','v > 0','v % 2 != 0']:
                for transform in ['v','abs(v)','v*v']:
                    a=f'[{transform} for v in {base} if {pred}]'
                    for op in ['', 'sum','len','sorted']:
                        yield f'def f(x):\n    return {op}({a})'
    elif kind=='graph':
        for undirected in [False,True]:
            for fifo in [True,False]:
                for ret in ['order','sorted(order)','len(order)','dist','sum(dist.values())','max(dist.values())']:
                    code=['def f(g, start):','    adj = {v: list(ns) for v, ns in g.items()}']
                    if undirected:code+=['    for v, ns in g.items():','        for u in ns: adj.setdefault(u, []).append(v)']
                    code+=['    dist = {start: 0}','    todo = [start]','    order = []',
                           '    while todo:', '        v = todo.pop('+('0' if fifo else '')+')',
                           '        order.append(v)','        for u in adj.get(v, []):',
                           '            if u not in dist:','                dist[u] = dist[v]+1',
                           '                todo.append(u)','    return '+ret]
                    yield '\n'.join(code)
    else:raise ValueError('kind')
def validate(kind,x):
    if kind=='graph':
        if len(x)!=2 or not isinstance(x[0],dict) or not isinstance(x[1],str):raise ValueError('graph')
        if len(x[0])>64 or any(type(a)!=list or len(a)>64 or any(type(z)!=str for z in a) for a in x[0].values()):raise ValueError('edges')
    elif len(x)!=1:raise ValueError('arity')
    elif kind=='int' and (type(x[0])!=int or not 0<=x[0]<=100):raise ValueError('integer 0..100')
    elif kind=='text' and (type(x[0])!=str or len(x[0])>1024):raise ValueError('string')
    elif kind=='sequence' and (type(x[0])!=list or len(x[0])>128 or any(type(v)!=int or abs(v)>10000 for v in x[0])):raise ValueError('sequence')
def fit(spec,emit):
    kind=spec['kind'];rows=spec['examples']
    if not 2<=len(rows)<=24:raise ValueError('examples')
    for args,expected in rows:validate(kind,args)
    scope={'__builtins__':dict(len=len,sum=sum,max=max,sorted=sorted,dict=dict,abs=abs,list=list)}
    tests=['assert f('+', '.join(map(repr,a))+') == '+repr(y) for a,y in rows]
    checks=[compile(t,'assert','exec') for t in tests]
    for i,program in enumerate(search_space(kind),1):
        if i%32==1:emit('Поиск',str(i))
        exec(compile(ast.parse(program),'candidate','exec'),scope)
        try:
            for j,test in enumerate(checks):exec(test,scope)
        except (AssertionError,TypeError,ArithmeticError,ValueError):
            checks.insert(0,checks.pop(j));continue
        emit('Принято',str(i))
        return program+'\n\n'+'\n'.join(tests),scope['f']
    raise ValueError('no solution')
if __name__=='__main__':
    data=json.load(sys.stdin)
    isolate()
    if not __debug__:raise RuntimeError('assert disabled')
    code,fn=fit(data,lambda *a:None)
    for x,y in data['hidden']:
        validate(data['kind'],x)
        assert fn(*x)==y
    print(code)
