"""Exact three-channel covariance from the neutral tetrahedral catalogue."""
from itertools import product
from collections import Counter
from verify_tetrahedral_pairs import channels, require, MATCH


def coordinates(x):
    # Rows (1,1,-1,-1)/2 and its two permutations, on the zero-sum subspace.
    return tuple(x[i]+x[j] for (i,j),_ in MATCH)


def covariance(u,v):
    a,b = coordinates(u),coordinates(v)
    return [[x*y+z*w for y,w in zip(a,b)] for x,z in zip(a,b)]


def main():
    states = [x for x in product((-1,0,1), repeat=4) if not sum(x)]
    hist = Counter()
    for u,v in product(states, repeat=2):
        doubled = [x+y for x,y in zip(channels(u),channels(v))]
        g = covariance(u,v)
        tr = sum(g[i][i] for i in range(3))
        require(tr == sum(t*t for t in u+v), "orthogonal coordinates")
        require(doubled == [2*(tr-g[i][i]) for i in range(3)], "port identity")
        if len(set(doubled)) < 3:
            continue
        # Order by decreasing port mean, independently of any mass data.
        p = sorted(range(3),key=doubled.__getitem__,reverse=True)
        a = tuple(tuple(g[i][j] for j in p) for i in p)
        hist[a] += 1
        require(a[0]==(0,0,0) and a[1][1]==1 and a[2][2]==5 and
                abs(a[1][2])==1 and a[1][2]==a[2][1], "block structure")
        require(a[1][1]*a[2][2]-a[1][2]**2 == 4, "minor")
    require(sorted(hist.values())==[48,48], "sign multiplicities")
    print("Neutral covariance PASS | 361 pairs | 48+48 split | det(tI-G)=t(t^2-6t+4)")


if __name__ == "__main__":
    main()
