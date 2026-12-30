"""Exact Delta(27) phases for the balanced-ternary law and 44 shell triples."""
from collections import Counter
from itertools import combinations, permutations, product
from validation.verify_delta27_equilibrium import NODES, ZERO, balanced, compose, check

VAL = {"-":-1, "0":0, "+":1}


def coords(x):
    return tuple(map(VAL.get,x))


def representation(x):
    # Column j of rho(x)=omega^(c+ab) X^a Z^(-b) is (row, exponent).
    a,b,c = coords(x)
    return tuple(((j+a)%3,(c+a*b-b*j)%3) for j in range(3))


def times(r,s):
    return tuple((r[i][0],(p+r[i][1])%3) for i,p in s)


def shell(x):
    return sum(t!="0" for t in x)


def phase(p,x,y):
    # Signed area on the quotient normal to p. For p=001 this is b*u-a*v.
    a,b = coords(x),coords(y)
    return sum(t*(a[i-1]*b[i-2]-a[i-2]*b[i-1]) for i,t in enumerate(p))%3


def main():
    matrices = {x:representation(x) for x in NODES}
    check(len(set(matrices.values()))==27,"faithful representation")
    for x,y in product(NODES,repeat=2):
        check(times(matrices[x],matrices[y])==matrices[compose(x,y)],"product")
    points = [x for x in NODES if x!=ZERO]
    triples = [t for t in combinations(points,3) if balanced(t)]
    types = Counter(tuple(sorted(map(shell,t))) for t in triples)
    check(types=={(1,1,2):12,(1,2,3):24,(2,2,2):8},"shell types")
    for t in triples:
        for x,y,z in permutations(t):
            r = times(times(matrices[x],matrices[y]),matrices[z])
            k = phase((0,0,1),x,y)
            check(r==tuple((j,k) for j in range(3)),"central phase")
    lines = [coords(x) for x in points if coords(x)>tuple(-a for a in coords(x))]
    counts = Counter()
    for p in lines:
        # Count both orientations. Complex conjugates cancel exactly.
        hist = Counter(phase(p,x,y) for t in triples for x,y,z in (t,t[::-1]))
        check(hist[1]==hist[2],"conjugate balance")
        counts[sum(map(abs,p)),hist[0]//2,hist[0]-hist[1]] += 1
    check(counts=={(1,16,4):3,(2,12,-8):6,(3,14,-2):4},"direction census")
    print("Delta27 PASS | 729 products, 264 oriented triples, 13 directions")
    print("Distinct layers: 24/44 | corner axes: 4/13 | axial mean character: 1/22")


if __name__=="__main__":
    main()
