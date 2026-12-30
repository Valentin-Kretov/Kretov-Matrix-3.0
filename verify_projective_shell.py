"""From the odd readout to PG(2,3) and the phase census. Integer arithmetic."""
from collections import Counter
from itertools import combinations, product
from verify_ray_filter import RAYS, SITES, CENTER, response, dot
from verify_delta_phases import phase, coords, balanced, NODES, ZERO


def require(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    ports = [tuple(int(i==j) for j in range(3)) for i in range(3)]
    def read(p):
        f = response(p)
        return tuple((f[e]+1)%3-1 for e in ports)
    require(all(read(p)==p for p in SITES if p!=CENTER), "balanced readout")
    rays = list(map(read,RAYS))
    C = [[int(dot(p,q)%3==0) for q in rays] for p in rays]
    require(len(set(rays))==13 and all(sum(r)==4 for r in C), "line sizes")
    for i,r in enumerate(C):
        for j,s in enumerate(C):
            require(dot(r,s)==1+3*(i==j), "incidence identity")
            require(r[j]==int(dot(rays[i],rays[j])==0 or
                              (i==j and dot(rays[i],rays[i])==3)), "polarity")

    triples = [t for t in combinations([x for x in NODES if x!=ZERO],3) if balanced(t)]
    counts = [0]*13
    for t in triples:
        points = list(map(coords,t))
        require(all(sum(col)==0 for col in zip(*points)), "integer lift")
        poles = [i for i,p in enumerate(rays) if all(dot(p,x)%3==0 for x in points)]
        require(len(poles)==1, "unique line")
        i = poles[0]
        counts[i] += 1
        for j,q in enumerate(rays):
            require((phase(q,*t[:2])==0)==bool(C[j][i]), "phase incidence")
    zeros = [dot(row,counts) for row in C]
    require(Counter((dot(p,p),n,z) for p,n,z in zip(rays,counts,zeros))==
            {(1,4,16):3,(2,4,12):6,(3,2,14):4}, "phase counts")
    require([dot(row,zeros)-sum(counts) for row in C]==[3*n for n in counts],
            "inverse over integers")
    print("PG(2,3) PASS | 24 edges + 4 diagonal flags | 44 triples | 572 phases")


if __name__=="__main__":
    main()
