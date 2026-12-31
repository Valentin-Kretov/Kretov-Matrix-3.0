"""Periodic medium and compact cycles, using the existing active-center lift."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root), str(root/'validation'/'active_center')]
import ensemble_probe as ep

d = ep.d
origin = (0,0,0)
C = (origin, 'C')
empty = (0,0)


def evolve(field, whole, back=lambda u: empty, future=lambda u: empty):
    updated = {}
    for u in {v for w in field for v in ep.neighbors(w)}:
        inputs = (field[v] if v in field else back(v) for v in ep.neighbors(u))
        value = ep.response(inputs, whole, u[1] in ep.axis)
        if value != future(u):
            updated[u] = value
    return updated


def periodic():
    states = ep.ensemble()
    index = {x:i for i,x in enumerate(states)}
    assert len(index) == len(states) == 28080
    for e,_ in states:
        for port in d.ports:
            terms = [v for word in e for n,v in zip(d.edges, word)
                     if n in d.cell.adjacency[port] or d.cell.opposite[n] in d.cell.adjacency[port]]
            assert sum(v!='0' for v in terms)%2==0
    nxt = [index[d.tick(x,'reverse_both')] for x in states]
    phases = []
    order = list(range(len(states)))
    for _ in range(4):
        whole, fields = ep.seed_fields([states[i] for i in order])
        phases.append(fields)
        order = [nxt[i] for i in order]
    assert order == list(range(len(states)))

    def background(t):
        return lambda u: phases[t%4][sum(u[0])%2, u[1]]

    delta = {C:(0, whole)}
    fast = {}
    first = Counter()
    seen = 0
    for t in range(1,11):
        delta = evolve(delta, whole, background(t-1), background(t))
        lo, hi = delta.get(((1,0,0),'C'), empty)
        first[t] = ((lo|hi) & ~seen).bit_count()
        seen |= lo|hi
        if t%2:
            continue
        for port, axis in ep.axis.items():
            z = tuple((t//2)*j for j in axis)
            lo,hi = delta.get((z,'C'), empty)
            if t==2:
                minus,plus = phases[1][0,port]
                fast[axis] = whole ^ (minus|plus)
                assert fast[axis].bit_count() == 15552
            assert lo|hi == fast[axis]
    assert +first == {2:15552,4:6024,6:4248,8:1656}
    assert (whole ^ seen).bit_count() == 600
    hist = Counter()
    by_activity = defaultdict(set)
    for i in range(len(states)):
        cycle = [i]
        for _ in range(3):
            cycle.append(nxt[cycle[-1]])
        assert len(set(cycle))==4
        if i != min(cycle):
            continue
        activity = sum(c!='0' for j in cycle for row in states[j][0]+states[j][1] for c in row)
        hits = sum((bits >> j)&1 for bits in fast.values() for j in cycle)
        by_activity[activity].add(hits)
        hist[hits] += 1
    assert hist == {8:1296,12:2808,16:2268,20:648}
    assert by_activity[56] == {8,16} and by_activity[50] == {12,20}
    print('Fast slots per cycle:', hist, 'First arrivals:', +first)


def compact():
    vertices = d.cell.layers['vertices']
    other = d.cell.layers['edges']+('C',)
    def total(a,n):
        return sum(a.get(i,0) for i in d.cell.adjacency[n])
    def update(a,sites):
        return {n:(v<0)-(v>0) for n in sites for v in [total(a,n)]}
    halves = []
    for v in product((-1,0,1), repeat=8):
        a = dict(zip(vertices,v))
        b = update(a,other)
        if all(total(b,x)==0 for x in ep.axis) and update(b,vertices)==a:
            halves.append((a,b))
    assert len(halves)==21 and all(b['C']==0 for a,b in halves)
    cycles = [(a|y,x|b) for i,(a,b) in enumerate(halves) for x,y in halves[i+1:]]
    hist = Counter(sum(abs(v) for f in p for v in f.values()) for p in cycles)
    assert hist == {12:18,20:2,24:153,32:36,40:1}
    cases = [({}, {})]+cycles+[(b,a) for a,b in cycles]
    whole = (1<<len(cases))-1
    def pack(t,n):
        return tuple(sum(1<<j for j,p in enumerate(cases) if p[t].get(n,0)==k)
                     for k in (-1,1))
    base = [{(origin,n):pack(t,n) for n in vertices+other if any(pack(t,n))}
            for t in (0,1)]
    for t in (0,1):
        assert evolve(base[t],whole)==base[1-t]
    field = base[0].copy()
    field[(-1,0,0),'C'] = (0,whole)
    counts = {}
    for t in range(13):
        ports = center = 0
        for (z,n), pair in field.items():
            lo,hi = [m ^ (whole if m&1 else 0) for m in pair]
            if n in ep.axis:
                ports |= lo|hi
            if n=='C':
                if z==origin:
                    center |= lo|hi
                else:
                    assert not (lo|hi)
        counts[t] = ports.bit_count(),center.bit_count()
        if t<12:
            field = evolve(field,whole)
    assert [counts[t] for t in (3,4,5)] == [(240,0),(0,160),(400,0)]
    print('Compact activities:',hist,'Port and central differences:',counts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    periodic()
    compact()
