"""Recover the Yu-Oh rays from local odd impulses on the open Gamma27."""
from collections import Counter
from itertools import combinations, product
from geometry.gamma27 import SITES, CENTER, laplacian

RAYS = [p for p in SITES if p < tuple(-v for v in p)]


def check(ok):
    if not ok:
        raise AssertionError("odd spectral filter")


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def response(p):
    # Opposite pair. Integer numerator of 36 times the odd-sector projector.
    q = tuple(-v for v in p)
    f = {x:int(x==p)-int(x==q) for x in SITES}
    for root in (3,4,7):
        lf = laplacian(f)
        f = {x:root*f[x]-lf[x] for x in SITES}
    return f


def main():
    # A complete tensor eigenbasis, with parity under simultaneous inversion.
    spectrum = Counter()
    for labels in product(range(3),repeat=3):
        def sample(x):
            a,b,c = [(1,t,2-3*t*t)[k] for k,t in zip(labels,x)]
            return a*b*c
        f = {x:sample(x) for x in SITES}
        eig = sum((0,1,3)[k] for k in labels)
        check(laplacian(f)=={x:eig*v for x,v in f.items()})
        if labels.count(1)%2:
            spectrum[eig]+=1
    check(spectrum=={1:3,3:1,4:6,7:3})
    fields = []
    for p in RAYS:
        f = response(p)
        check(f[CENTER]==0 and laplacian(f)==f)
        check(all(f[x]==4*dot(x,p) for x in SITES))
        fields.append(tuple(f.values()))
    check(len(fields)==13)
    for i,j in product(range(13),repeat=2):
        check(dot(fields[i],fields[j])==288*dot(RAYS[i],RAYS[j]))
    check(sum(dot(a,b)==0 for a,b in combinations(fields,2))==24)
    print("Odd spectrum 1:3 3:1 4:6 7:3 | three local passes | 13 rays, 24 pairs")


if __name__=="__main__":
    main()
