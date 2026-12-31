"""Exact controls for the equilibrium readings. Run with Python 3 and SymPy."""
from collections import Counter
from itertools import combinations, product
from math import comb

import sympy as sp
from sympy.polys.matrices import DomainMatrix


def shell(d):
    points = [p for p in product((-1, 0, 1), repeat=d) if any(p)]
    index = {x: i for i, x in enumerate(points)}
    triples = []
    for i, j in combinations(range(len(points)), 2):
        k = index.get(tuple(-a-b for a, b in zip(points[i], points[j])), -1)
        if k > j:
            triples.append((i, j, k))
    assert 6*len(triples) == 7**d - 3**(d+1) + 2
    B = sp.zeros(len(triples), len(points))
    for row, t in enumerate(triples):
        for i in t:
            B[row, i] = 1
    assert (B*sp.Matrix(points)).is_zero_matrix
    assert len(points)-B.rank() == {1: 2, 2: 4}.get(d, d)
    if d < 3:
        readings = [v for v in product((-1, 0, 1), repeat=len(points))
                    if all(v[i]+v[j]+v[k] == 0 for i, j, k in triples)]
        extend = [v for v in readings if all(a == -b for a, b in zip(v, v[::-1]))]
        assert (len(readings), len(extend)) == {1: (9, 3), 2: (35, 5)}[d]
    if d == 3:
        # Project the space of dependencies onto each pair of erased rows.
        W = sp.Matrix.hstack(*B.T.nullspace())
        assert W.shape == (44, 21)
        pairs = list(combinations(range(44), 2))
        assert len(pairs) == 946
        assert all(W.extract(p, range(W.cols)).rank() == 2 for p in pairs)
        keep = [i for i, t in enumerate(triples) if 0 not in t]
        assert len(keep) == 41 and B[keep, :].rank() == 22
        assert Counter(sum(i in t for t in triples) for i in range(26)) == {3:8, 5:12, 8:6}
    print('shell d, triples, rank:', d, *B.shape[:1], B.rank())


def laplacian():
    path = sp.Matrix([[1,-1,0],[-1,2,-1],[0,-1,1]])
    L = sp.zeros(1)
    for d, wanted in enumerate((1, 2, 4, 10, 31), 1):
        L = sp.kronecker_product(L, sp.eye(3)) + sp.kronecker_product(sp.eye(L.rows), path)
        rank = DomainMatrix.from_Matrix(L).convert_to(sp.GF(3)).rank()
        assert L.rows-rank == wanted
        if d == 3:
            X = list(product((-1,0,1), repeat=3))
            F = sp.Matrix([[1,x*x-y*y,y*y-z*z,x*y*z] for x,y,z in X])
            assert all(i % 3 == 0 for i in L*F)
            assert DomainMatrix.from_Matrix(F).convert_to(sp.GF(3)).rank() == 4
            odd = sp.eye(27)[:, :13] - sp.eye(27)[:, 26:13:-1]
            H = odd.T*L*odd/2
            assert L*odd == odd*H and H.eigenvals() == {1:3, 3:1, 4:6, 7:3}
            D = sp.Matrix([[int(p==a)-int(p==tuple(-i for i in a))
                            for a in X if sp.prod(a)==1] for p in X])
            U = D
            for k in (3, 4, 7):
                U = (L-k*sp.eye(27))*U
            U = -U/36
            assert U == sp.Matrix(X)*sp.Matrix([a for a in X if sp.prod(a)==1]).T/9
            assert U.rank() == 3 and (U*sp.ones(4,1)).is_zero_matrix
        print('GF(3) d, nullity:', d, wanted)


def framework(points, edges, expected):
    R = sp.zeros(len(edges), 3*len(points))
    for k, (p, q) in enumerate(edges):
        for i in range(3):
            R[k, 3*points.index(p)+i] = p[i]-q[i]
            R[k, 3*points.index(q)+i] = q[i]-p[i]
    assert R.rank() == len(edges) and 3*len(points)-6-len(edges) == expected
    print('vertices, bars, internal infinitesimal motions:', len(points), len(edges), expected)


def geometry():
    for n in range(3, 14):
        vertices = [tuple(n*int(i==j)-1 for i in range(n)) for j in range(n)]
        mid = {tuple(x+y for x,y in zip(a,b)) for a,b in combinations(vertices,2)}
        assert len(mid) == comb(n,2)
        assert len(mid & {tuple(-x for x in m) for m in mid}) == (6 if n==4 else 0)
    X = list(product((-1,0,1), repeat=3))
    V = [x for x in X if all(x)]
    T = [x for x in V if sp.prod(x)==1]
    Q = [x for x in X if sum(map(abs,x))==1]
    assert {tuple((x+y)//2 for x,y in zip(a,b)) for a,b in product(V, repeat=2)} == set(X)
    def dist(a,b):
        return sum((x-y)**2 for x,y in zip(a,b))
    bars = [(v,q) for v in V for q in Q if dist(v,q)==2]
    framework(T, list(combinations(T,2)), 0)
    framework(V+Q, bars, 12)
    framework(V+Q, bars+[(a,b) for a,b in combinations(Q,2) if dist(a,b)==2], 0)
    framework(X, [(a,b) for a,b in combinations(X,2) if dist(a,b)==1], 21)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    geometry()
    for dimension in range(1,5):
        shell(dimension)
    laplacian()
