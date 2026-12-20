"""Directed junction audit in the 47-site two-cell graph of Kretov Matrix 3.0.
Run from the project root using Python 3.9+ with assertions enabled.
Cell geometry and all field arithmetic use the repository's ternary modules.
Python lengths, indices and census counts are used to enumerate finite sets.
"""
from collections import Counter
from functools import lru_cache, reduce
from itertools import product
from math import lcm

from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, add, negate, sign, subtract

cell = Cell()
ports = tuple(x for x in cell.layers['intersections'] if x < cell.opposite[x])
vertices = tuple(x for x in cell.layers['vertices'] if x.startswith('V:+:'))
edges = tuple(x for x in cell.layers['edges'] if x.startswith('E:+:'))
modes = ('symmetric','one_way','reverse_B','reverse_both')

def words(reps):
    return tuple(''.join(w) for w in product(DIGITS, repeat=len(reps)))

def expand(reps, word):
    field = {CENTER:'0'}
    for site, value in zip(reps, word):
        field[site], field[cell.opposite[site]] = value, negate(value)
    return field

def h(field,site):
    return reduce(add,(field[n] for n in cell.adjacency[site]),'0')

def resp(total):
    return negate(sign(total))

def read_other(field, reps):
    return ''.join(resp(h(field,n)) for n in reps)

vwords, xwords, ewords = map(words, (vertices,ports,edges))
edge_from = {(v,x):read_other(expand(vertices,v)|expand(ports,x),edges)
             for v in vwords for x in xwords}
next_v = {e:read_other(expand(edges,e),vertices) for e in ewords}
inputs = {e:tuple(h(expand(edges,e),p) for p in ports) for e in ewords}

@lru_cache(maxsize=None)
def next_x(mode, ha, hb):
    if mode=='one_way':
        return ''.join(map(resp,ha))
    if mode=='reverse_B':
        return ''.join(resp(subtract(a,b)) for a,b in zip(ha,hb))
    total=tuple(add(a,b) for a,b in zip(ha,hb))
    if mode=='reverse_both':
        return ''.join(map(sign,total))
    assert mode=='symmetric'
    return ''.join(map(resp,total))

def f(r):
    a,b,x=r
    return edge_from[a,x],edge_from[b,x]

def g(e,mode):
    a,b=e
    return next_v[a],next_v[b],next_x(mode,inputs[a],inputs[b])

def tick(state,mode):
    e,r=state
    return f(r),g(e,mode)

def trace(state,mode):
    seen={}
    history=[]
    while state not in seen:
        seen[state]=len(history)
        history.append(state)
        state=tick(state,mode)
    start=seen[state]
    return start,tuple(history[start:])

def half_cycles(mode):
    # Detect every cycle of g(f(r)) on the smaller half; a path previously
    # marked done has already contributed all its periodic states.
    done=set()
    cycles=Counter()
    for initial in product(vwords,vwords,xwords):
        pos={}
        r=initial
        while r not in done and r not in pos:
            pos[r]=len(pos)
            r=g(f(r),mode)
        if r in pos:
            cycles[len(pos)-pos[r]]+=1
        done.update(pos)
    assert len(done)==len(vwords)**2*len(xwords)
    return cycles

def full_periods(half):
    # Identify cyclic E labels with f(R) labels. In these coordinates one
    # full tick sends (a,b) to (b,H(a)), with H=g after f.
    # Count full states fixed by the kth power, then remove proper divisors.
    candidates={2*lcm(a,b) for a in half for b in half}
    bounds={d for m in candidates for d in range(1,m+1) if m%d==0}
    exact={}
    def fixes(k):
        return sum(length*number for length,number in half.items() if k%length==0)
    for k in sorted(bounds):
        n=fixes(k) if k%2 else fixes(k//2)**2
        n-=sum(v for d,v in exact.items() if k%d==0)
        assert n>=0 and n%k==0
        if n: exact[k]=n
    assert sum(exact.values())==sum(p*n for p,n in half.items())**2
    return {p:n//p for p,n in exact.items()}

def edits(state):
    """Change one independent trit together with its antipode."""
    parts = (*state[0], *state[1])
    for block, word in enumerate(parts):
        for i, old in enumerate(word):
            for new in DIGITS:
                if new == old:
                    continue
                modified = list(parts)
                modified[block] = word[:i] + new + word[i+1:]
                yield block, (tuple(modified[:2]), tuple(modified[2:]))

def delayed_tick(state):
    e,r,memory = state
    ha,hb = inputs[e[0]],inputs[e[1]]
    shared = next_x('symmetric',ha,memory[0])
    return f(r),(next_v[e[0]],next_v[e[1]],shared),memory[1:]+(hb,)

def delayed_orbit(seed, history):
    # Seven prior B-input vectors are part of the state. The first is used
    # on this update, before appending the input from the current snapshot.
    state = (*seed,history)
    seen = {}
    while state not in seen:
        seen[state] = len(seen)
        state = delayed_tick(state)
    return len(seen)-seen[state]

def uncompressed_tick(state,mode):
    """Independent update using all free sites and their labelled neighbors."""
    e,r = state
    local = [expand(edges,word)|expand(vertices,v)|expand(ports,r[2])
             for word,v in zip(e,r[:2])]
    merged = {}
    for p in cell.layers['intersections']:
        a,b = (h(field,p) for field in local)
        signed = {'symmetric': add(a,b), 'one_way': a,
                  'reverse_B': subtract(a,b), 'reverse_both': negate(add(a,b))}
        merged[p] = resp(signed[mode])
    fields = [{u:resp(h(field,u)) for u in cell.nodes if u!=CENTER and u not in merged}
              | merged | {CENTER:'0'} for field in local]
    assert all(field[u]==negate(field[cell.opposite[u]]) for field in fields for u in cell.nodes)
    return (tuple(''.join(field[u] for u in edges) for field in fields),
            (*(''.join(field[u] for u in vertices) for field in fields),
             ''.join(merged[u] for u in ports)))

def audit_edits(seeds):
    edited = Counter()
    parents = set()
    delay = Counter()
    delay_parents = set()
    four_cache = {}
    overlap = 0
    delayed_blocks = Counter()
    for state, separable, cancellation in seeds:
        history=(inputs[state[0][1]],)*7
        assert delayed_tick((*state,history)) == (*state,history)
        for block, start in edits(state):
            if start not in four_cache:
                four_cache[start]=len(trace(start,'reverse_both')[1])
            if four_cache[start] == 4:
                assert block==4 and not any(separable) and cancellation
                parents.add(state)
            edited[four_cache[start]]+=1
            length=delayed_orbit(start,history)
            delay[length]+=1
            if length>2:
                delay_parents.add(state)
                delayed_blocks[block]+=1
                overlap+=int(four_cache[start]==4)
    print('Single-pair edits of original fixed states, reversed inputs:', sorted(edited.items()),
          'distinct parents leading to 4:',len(parents))
    print('Seven-tick B-input delay, constant prehistory: periods:',sorted(delay.items()),
          'parents leading to period above two:',len(delay_parents),'edited blocks:',delayed_blocks,
          'same preparations with periods 4 and 18 in the two rules:',overlap)
    assert sum(edited.values())==sum(delay.values())==837*46
    assert edited=={1:25712,2:12694,4:96} and len(parents)==36
    assert delay=={1:14026,2:24380,18:96} and len(delay_parents)==48

def check_delay_witness():
    original=(('++++++','+00++-'),('----','--00','+--'))
    assert tick(original,'symmetric')==original
    test=(('++++++','+00-+-'),original[1])
    past=inputs[original[0][1]]
    controls={n:delayed_orbit(test,(past,)*n) for n in (5,6,7,8,9)}
    assert controls=={5:14,6:2,7:18,8:2,9:22}
    print('Same launch, alternative B-input delays:',controls)
    state=(*test,(past,)*7)
    seen={}
    fields=[]
    while state not in seen:
        seen[state]=len(fields)
        fields.append(state[0][1][3])
        state=delayed_tick(state)
    word=''.join(fields[seen[state]:])
    assert len(word)==18 and all(word!=word[j:]+word[:j] for j in range(1,len(word)))
    print('B edge bc, least period 18:',word)

def check_witness():
    original=(('++00--','+-00+-'),('-00+','0-+0','+00'))
    assert tick(original,'symmetric')==original
    write=(original[0],(*original[1][:2],'+-0'))
    t,cycle=trace(write,'reverse_both')
    assert (t,len(cycle))==(3,4)
    state=write
    for _ in range(t+len(cycle)):
        future=tick(state,'reverse_both')
        assert uncompressed_tick(state,'reverse_both')==future
        state=future
    print('On the orbit (A edge ab, shared X:ab, B edge ab):',
          [(s[0][0][0],s[1][2][0],s[0][1][0]) for s in cycle])
    baseline=cycle[0]
    a,b=baseline[0]
    test=(('-'+a[1:],b),baseline[1])
    for elapsed in (1,2):
        baseline=uncompressed_tick(baseline,'reverse_both')
        test=uncompressed_tick(test,'reverse_both')
        b_equal=(baseline[0][1],baseline[1][1])==(test[0][1],test[1][1])
        assert b_equal == (elapsed==1)
    assert baseline[0][1][0]=='-' and test[0][1][0]=='0'

def main():
    if not __debug__: raise RuntimeError('Enable Python assertions')
    seeds=[]
    for r in product(vwords,vwords,xwords):
        e=f(r)
        if g(e,'symmetric')!=r: continue
        x=r[-1]
        a,b=map(inputs.__getitem__,e)
        separable=tuple(''.join(map(resp,p))==x for p in (a,b))
        cancellation=any(t=='0' and u!='0' and u==negate(v) for t,u,v in zip(x,a,b))
        seeds.append(((e,r),separable,cancellation))
    print('Original fixed states by number of changed cells and cancellation:',Counter((s.count(False),q) for _,s,q in seeds))
    assert len(seeds)==837
    assert Counter((s.count(False),q) for _,s,q in seeds)=={
        (0,False):227,(1,False):472,(2,True):90,(2,False):48}
    for mode in modes:
        half=half_cycles(mode)
        exact=full_periods(half)
        from_seeds=Counter()
        from_138=Counter()
        for state,separate,_ in seeds:
            _,cycle=trace(state,mode)
            p=len(cycle)
            assert p in exact
            assert uncompressed_tick(state,mode)==tick(state,mode)
            from_seeds[p]+=1
            if not any(separate):
                from_138[p]+=1
        print(mode,'half cycles',dict(sorted(half.items())),'all full cycles',exact)
        print('  837 ->',sorted(from_seeds.items()),'138 ->',sorted(from_138.items()))
        assert from_seeds=={1:837} and from_138=={1:138}
        assert exact=={'symmetric':{1:837,2:349866},'one_way':{1:595,2:176715},
                       'reverse_B':{1:169,2:14196},'reverse_both':{1:57,2:1596,4:7020}}[mode]
    audit_edits(seeds)
    check_witness()
    check_delay_witness()
if __name__=='__main__': main()
