"""Static and harmonic tetrahedral readouts of two balanced-trit inputs."""
from collections import Counter
from itertools import permutations, product

MATCH = (((0,1),(2,3)), ((0,2),(1,3)), ((0,3),(1,2)))


def channels(x):
    return tuple(sum((x[i]-x[j])**2 for i,j in pair) for pair in MATCH)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    states = list(product((-1,0,1), repeat=4))
    q = {x: channels(x) for x in states}
    for x, row in q.items():
        require(sum(row) == 4*sum(t*t for t in x)-sum(x)**2, "energy")
        for p in permutations(x):
            require(sorted(channels(p)) == sorted(row), "permutation")
    one = Counter(len(set(row)) for row in q.values())
    require(one == {1:27, 2:54}, "static degeneracy")
    counts, triples, balanced = Counter(), Counter(), Counter()
    for x,y in product(states, repeat=2):
        t = tuple(sorted(a+b for a,b in zip(q[x],q[y])))
        counts[len(set(t))] += 1
        if len(set(t)) == 3:
            triples[t] += 1
            if sum(x) == sum(y) == 0:
                balanced[t] += 1
    require(counts == {1:825, 2:4392, 3:1344}, "two quadratures")
    require(triples == {(2,4,6):192, (2,8,10):96, (2,10,12):96,
                        (3,5,7):384, (3,7,9):384, (5,9,13):192}, "histogram")
    require(balanced == {(2,10,12):96}, "zero sums")
    n = sum(sum(x)==0 for x in states)
    require(n == 19, "neutral input count")
    print("S4 PASS | static", dict(sorted(one.items())), "paired", dict(sorted(counts.items())))
    print("Neutral tetrahedron: 96/361 split | twice period means", dict(balanced))


if __name__ == "__main__":
    main()
