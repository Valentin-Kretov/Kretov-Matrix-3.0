"""Classify all ternary L=3 modes by four independent samples."""
from collections import Counter
from itertools import product
from geometry.gamma27 import ADJACENCY as G, laplacian


def require(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    # Path P3 has eigenvalues 0,1,3 with basis 1,t,2-3t^2.
    # Eigenvalue 3 on the product has basis h1,h2,h3,xyz.
    modes = set()
    for a,b,c,m in product((-1,0,1), repeat=4):
        # For f=sum(alpha_i*h_i)+k*xyz,
        # sum of port values is 3*sum(alpha_i) and f(0)=2*sum(alpha_i).
        if 2*(a+b+c) % 3:
            continue
        center = 2*(a+b+c)//3
        if abs(center)>1:
            continue
        f = {p: center+sum((v-center)*x*x for x,v in zip(p,(a,b,c)))
             +(m+center//2)*p[0]*p[1]*p[2] for p in G}
        if max(map(abs,f.values())) > 1:
            continue
        require(f[1,1,1] == m, "corner recovery")
        require(laplacian(f) == {p:3*t for p,t in f.items()}, "eigenvector")
        modes.add(tuple(f.values()))
    expected = set()
    u = [x*y*z for x,y,z in G]
    for i,j in ((0,1),(1,2),(2,0)):
        d = [p[i]**2-p[j]**2 for p in G]
        require(not any(a*b for a,b in zip(u,d)), "overlap")
        for a,b in product((-1,0,1), repeat=2):
            expected.add(tuple(a*x+b*y for x,y in zip(u,d)))
    require(modes==expected, "catalogue")
    counts = Counter(sum(x*x for x in v) for v in modes)
    require(counts == {0:1,8:2,12:6,20:12}, "support histogram")
    print("Gamma27 PASS | ternary L=3 modes by support", dict(sorted(counts.items())))


if __name__ == "__main__":
    main()
