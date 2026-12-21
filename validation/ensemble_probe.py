"""Balanced period-four census and an annealed central impulse in a periodic lift.

All field sums/signs use ternary.engine. Integer masks batch independent samples,
with one disjoint set for each possible trit; no arithmetic on packed trits.
"""
from functools import lru_cache, reduce
from itertools import product
from collections import Counter, defaultdict
import verify_directed_junction as d
from ternary.engine import add, negate, sign

def ensemble():
    labels, nxt = [], {}
    for r in product(d.vwords, d.vwords, d.xwords):
        h = d.g(d.f(r),'reverse_both')
        if d.g(d.f(h),'reverse_both') == r:
            labels.append(r)
            nxt[r] = h
    es = {r:d.f(r) for r in labels}
    assert len(set(es.values())) == len(labels)
    return [(es[u],r) for u in labels for r in labels if nxt[u]!=u or nxt[r]!=r]

def seed_fields(states):
    """Bit sets index exact ensemble members. Two masks encode minus and plus."""
    length = (len(states)+7)//8
    whole = (1<<len(states))-1
    fields = {}
    for side in range(2):
        fields[side,'C'] = (0,0)
        for group, sites in enumerate((d.edges,d.vertices,d.ports)):
            for idx, site in enumerate(sites):
                masks = [bytearray(length), bytearray(length)]
                for j,(e,r) in enumerate(states):
                    value = (e[side],r[side],r[2])[group][idx]
                    if value != '0':
                        masks[int(value=='+')][j//8] |= 1<<(j%8)
                fields[side,site] = tuple(int.from_bytes(m,'little') for m in masks)
                fields[side,d.cell.opposite[site]] = fields[side,site][::-1]
    return whole,fields

ternary_plus = lru_cache(None)(add)
def response(inputs, whole, positive):
    totals = {'0':whole}
    for lo,hi in inputs:
        if not (lo|hi):
            continue
        masks = (('-',lo), ('0',whole^(lo|hi)), ('+',hi))
        accum = defaultdict(int)
        for value,samples in totals.items():
            for delta,group in masks:
                part = samples & group
                if part:
                    accum[ternary_plus(value,delta)] |= part
        totals = accum
    neg = pos = 0
    for total,mask in totals.items():
        digit = sign(total)
        if digit == '-':
            neg |= mask
        elif digit == '+':
            pos |= mask
    return (neg,pos) if positive else (pos,neg)

# A and B have opposite port orientations. An X port is owned by its A cell.
axis = {}
for i,p in enumerate(d.ports):
    for direction,n in [(1,p),(-1,d.cell.opposite[p])]:
        axis[n] = tuple(direction*int(j==i) for j in range(3))
def shift(z,v,sgn):
    return tuple(a+sgn*b for a,b in zip(z,v))
def ptr(z,n):
    if n in axis and sum(z)%2:
        return shift(z,axis[n],-1),n
    return z,n
@lru_cache(None)
def neighbors(site):
    z,n=site
    copies = (z,shift(z,axis[n],1)) if n in axis else (z,)
    return tuple(sorted({ptr(x,m) for x in copies for m in d.cell.adjacency[n]}))

def scalar_check(first,phases,frames):
    """Independent 6^3 torus, scalar balanced ternary on one exact launch.
    At t<=4 the support is away from periodic copies of the central kick."""
    size=6
    e,r=first
    fields=[d.expand(d.edges,e[s])|d.expand(d.vertices,r[s])|d.expand(d.ports,r[2])
            for s in range(2)]
    adj=defaultdict(set)
    config={}
    coords=tuple(product(range(size),repeat=3))
    def site(z,n):
        if n in axis and sum(z)%2:
            z=tuple((a-b)%size for a,b in zip(z,axis[n]))
        return z,n
    for z in coords:
        for n in d.cell.nodes:
            u=site(z,n)
            adj[u].update(site(z,m) for m in d.cell.adjacency[n])
            trit=fields[sum(z)%2][n]
            assert config.setdefault(u,trit)==trit
    config[((0,0,0),'C')]='+'
    for t,frame in enumerate(frames):
        for (z,n),received in config.items():
            signed_z=tuple((a+size//2)%size-size//2 for a in z)
            lo,hi=phases[t%4][sum(z)%2,n]
            expected=frame.get((signed_z,n),'-' if lo&1 else '+' if hi&1 else '0')
            assert expected==received
        if t+1<len(frames):
            nxt={}
            for u,ns in adj.items():
                digit=sign(reduce(add,(config[v] for v in ns),'0'))
                nxt[u]=digit if u[1] in axis else negate(digit)
            config=nxt

def run(ticks=8):
    states = ensemble()
    assert len(set(states))==28080
    assert {d.tick(s,'reverse_both') for s in states}==set(states)
    whole, base = seed_fields(states)
    initial_states = states
    spot_frames = []
    # Exact control evolves on two checkerboard sublattices. Compare with
    # compressed published ticks across ALL samples, including both live centers.
    def at_base(site):
        z,n = site
        return base[sum(z)%2,n]
    phases=[]
    for phase in range(4):
        phases.append(base)
        expected = {}
        for side in range(2):
            z=(side,0,0)
            for n in d.cell.nodes:
                addr=ptr(z,n)
                expected[side,n]=response((at_base(v) for v in neighbors(addr)),whole,n in axis)
        states=[d.tick(s,'reverse_both') for s in states]
        _,published=seed_fields(states)
        assert expected==published
        base=expected
    assert base==phases[0]
    # One positive central kick vs matched background, on the infinite lift.
    # Storing only deviations is exactly equivalent to a full graph update.
    origin=(0,0,0)
    differences={(origin,'C'):(0,whole)}
    measurements=[]
    for t in range(ticks+1):
        if t<=4:
            spot_frames.append({s:('-' if m&1 else '+' if p&1 else '0')
                                for s,(m,p) in differences.items()})
        center={z:v for (z,n),v in differences.items() if n=='C'}
        kernel={z:(p.bit_count()-m.bit_count(),p.bit_count()+m.bit_count())
                for z,(m,p) in center.items()}
        measurements.append(kernel)
        if t==ticks:
            break
        base=phases[t%4]
        future=phases[(t+1)%4]
        candidates={u for s in differences for u in neighbors(s)}
        updated={}
        # Background field reads are shared across cells of the same parity.
        for u in candidates:
            z,n=u
            inputs=(differences[v] if v in differences else at_base(v) for v in neighbors(u))
            val=response(inputs,whole,n in axis)
            if val!=future[sum(z)%2,n]:
                updated[u]=val
        differences=updated
    assert all(v[0]==0 for v in measurements[1].values())
    nn=[measurements[2][v] for v in axis.values()]
    assert nn==[(-15552,15552)]*6
    assert measurements[2][origin]==(8784,17424)
    assert len(measurements[2])==7
    scalar_check(initial_states[0],phases,spot_frames)
    # Equal Euclidean wave numbers on a period-12 sampling grid. Inversion
    # symmetry makes Fourier readings real. cos(pi*m/6) in Q(sqrt(3)),
    # expressed as twice its rational and irrational coefficients.
    cosine=[(2,0),(0,1),(1,0),(0,0),(-1,0),(0,-1),(-2,0),(0,-1),(-1,0),(0,0),(1,0),(0,1)]
    def fourier(kernel,h,obs):
        assert all(kernel.get(tuple(-x for x in z))==v for z,v in kernel.items())
        return tuple(sum(v[obs]*cosine[sum(x*y for x,y in zip(z,h))%12][j]
                         for z,v in kernel.items()) for j in range(2))
    print("28,080 phase snapshots, both free centers zero on all four control phases.")
    print("Central signed and occupied counts at tick 2:", dict(sorted(measurements[2].items())))
    for t,k in enumerate(measurements):
        h=(3,0,0); g=(2,2,1)
        print("tick",t,"signed Fourier",fourier(k,h,0),fourier(k,g,0),
              "density Fourier",fourier(k,h,1),fourier(k,g,1))
    return measurements
if __name__=='__main__':
    run()
