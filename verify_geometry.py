"""Exact finite tests. Run python -B verify_geometry.py."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import lcm
from geometry.gamma27 import SITES, CENTER, ADJACENCY as G, distance
from geometry.cell import Cell


def rank3(columns):
    pivots = {}
    for col in columns:
        v = [x % 3 for x in col]
        while any(v):
            i = next(i for i, x in enumerate(v) if x)
            if i not in pivots:
                pivots[i] = [x * v[i] % 3 for x in v]
                break
            v = [(x - v[i]*y) % 3 for x, y in zip(v, pivots[i])]
    return len(pivots)


def homology(n):
    cells = [[] for _ in range(4)]
    for p in product(range(n), repeat=3):
        cells[sum(x % 2 for x in p)].append(p)
    ranks = [0]
    prev = []
    for low, high in zip(cells, cells[1:]):
        cols = []
        for p in high:
            col = [0]*len(low)
            sign = 1
            for i, x in enumerate(p):
                if x % 2:
                    for side in (-1, 1):
                        q = p[:i] + ((x+side) % n,) + p[i+1:]
                        col[low.index(q)] += sign*side
                    sign *= -1
            if prev:
                assert all(sum(x*y for x,y in zip(row,col)) == 0 for row in zip(*prev))
            cols.append(col)
        ranks.append(rank3(cols))
        prev = cols
    ranks.append(0)
    return [len(c)-ranks[i]-ranks[i+1] for i,c in enumerate(cells)]


def incidence():
    for graph, edges, cycles in [(Cell().adjacency,50,24), (G,54,28)]:
        cols = [[int(v==x)-int(v==y) for v in graph]
                for x in graph for y in graph[x] if x < y]
        assert len(cols)==edges and edges-rank3(cols)==cycles
        if graph is G:
            L = [[sum(c[i]*c[j] for c in cols) for j in range(27)] for i in range(27)]
            for i,x in enumerate(graph):
                for j,y in enumerate(graph):
                    assert L[i][j] == (len(G[x]) if i==j else -int(y in G[x]))
            assert sum(v*v for row in L for v in row) == 558
    assert homology(5)==[1,0,0,0] and homology(6)==[1,3,3,1]


def curvature(x,y,mode):
    def support(v):
        a = list(G[v])
        if mode=='reflect':
            a += [v]*(6-len(a))
        if mode=='weighted' and v in (CENTER,(1,0,0)):
            a.append(CENTER if v!=CENTER else (1,0,0))
        return a
    a,b = support(x),support(y)
    if mode=='reflect':
        return 1-F(min(sum(distance(u,v) for u,v in zip(a,p)) for p in permutations(b)),6)
    # Unit mass copies. Bipartiteness and triangle inequality give costs 1 or 3.
    n = lcm(len(a),len(b))
    left,right = a*(n//len(a)), b*(n//len(b))
    match = {}
    def augment(u, seen):
        for j,v in enumerate(right):
            if j not in seen and v in G[u]:
                seen.add(j)
                if j not in match or augment(match[j], seen):
                    match[j] = u
                    return True
        return False
    m = sum(augment(u,set()) for u in left)
    return 1-F(3*n-2*m,n)


def rays():
    r = [x for x in SITES if x < tuple(-v for v in x)]
    I = range(len(r))
    E = {(i,j) for i,j in combinations(I,2) if sum(a*b for a,b in zip(r[i],r[j]))==0}
    bases = [t for t in combinations(I,3) if set(combinations(t,2)) <= E]
    assert (len(r),len(E),len(bases)) == (13,24,4)
    best = -100
    count = 0
    for s in product((-1,1), repeat=13):
        best = max(best, 2*sum(s)-sum(s[i]*s[j] for i,j in E))
        if all(s[i]+s[j]>=0 for i,j in E) and all(sum(s[i] for i in t)==1 for t in bases):
            count += 1
    assert best==16 and count==24
    # A_i=I-2P_i. On orthogonal pairs A_i A_j=I-2P_i-2P_j.
    for a,b in product(range(3),repeat=2):
        P = [F(x[a]*x[b],sum(u*u for u in x)) for x in r]
        d = int(a==b)
        q = sum(d-2*p for p in P)-sum(d-2*P[i]-2*P[j] for i,j in E)/2
        assert q==F(25,3)*d
    print("Yu-Oh: classical 8, operator 25/3 I, basis colourings", count)


def weyl():
    for p,q in product(range(3),repeat=2):
        def value(a,b,c):
            return (c+p*a+q*b)%3
        for a,b,c,u,v,w in product(range(3),repeat=6):
            twist = b*u-a*v
            if twist%3==0:
                assert value(a+u,b+v,c+w+twist)==(value(a,b,c)+value(u,v,w))%3


if __name__ == '__main__':
    incidence()
    rays()
    weyl()
    for mode in ('walk','reflect','weighted'):
        hist = Counter(curvature(x,y,mode) for x in G for y in G[x] if x<y)
        print(mode, hist)
        if mode=='reflect':
            assert hist=={F(1,6):54}
        elif mode=='walk':
            assert hist=={F(0):54}
        else:
            assert hist=={F(0):49,F(-2,35):4,F(-6,35):1}
