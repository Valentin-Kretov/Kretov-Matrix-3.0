"""Wave and collision audit for Valentin Alexandrovich Kretov's Kretov Matrix 3.0.

Six-cell ring and open chains of four and six cells. Input bits choose whether
to prepare a single trit edit and its antipode. All free evolution is ternary.
Put this script in the project root and run python verify_wave_chain.py.
Requires Python 3.9+ and the project's geometry/cell.py and ternary/engine.py.
Reference repository revision: 6b8f54cf2fce32363cdae76f454181e1ee6d48e3.

The common center stays at zero. Successive seams alternate complementary
nonempty subsets of the three antipodal X pairs. This is a choice of how to
extend the two-cell junction. Balanced ternary signs and carries govern field
updates. Python indices count addresses, ticks and observations.

Arrival in C means that a private E or V address differs from the freely
evolving control. Contact means the two single-launch trials both differ
from control at the same address and tick. A signed interaction is tested
by comparing the double-launch change to the sum of single-launch changes.
A localized traveling pattern must repeat after a two-cell spatial shift,
with an entire two-cell block clear in at least one phase. Each trajectory
is followed to its first repeated joint state.
"""
from collections import Counter
from functools import lru_cache, reduce
from itertools import product
from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, add, negate, sign, subtract

CELL = Cell()
V = tuple(n for n in CELL.layers["vertices"] if n.startswith("V:+:"))
E = tuple(n for n in CELL.layers["edges"] if n.startswith("E:+:"))
X = tuple(n for n in CELL.layers["intersections"] if n < CELL.opposite[n])
N = 6

def words(sites):
    return tuple("".join(w) for w in product(DIGITS, repeat=len(sites)))

def expand(sites, word):
    field = {CENTER: "0"}
    for n, value in zip(sites, word):
        field[n] = value
        field[CELL.opposite[n]] = negate(value)
    return field

def sums(field, sites):
    return tuple(reduce(add, (field[q] for q in CELL.adjacency[n]), "0") for n in sites)

def response(h):
    return negate(sign(h))

edge = {(v,x): "".join(map(response,sums(expand(V,v) | expand(X,x), E)))
        for v in words(V) for x in words(X)}
vertex = {e:"".join(map(response,sums(expand(E,e),V))) for e in words(E)}
inputs = {e:sums(expand(E,e),X) for e in words(E)}

@lru_cache(maxsize=None)
def ports(a,b,reverse):
    total = tuple(add(u,v) for u,v in zip(inputs[a],inputs[b]))
    return "".join(map(sign if reverse else response,total))

def pair_step(state,reverse=True):
    a,b,va,vb,x = state
    return edge[va,x],edge[vb,x],vertex[a],vertex[b],ports(a,b,reverse)

def orbit(state, update):
    seen = {}
    history = []
    while state not in seen:
        seen[state] = len(history)
        history.append(state)
        state = update(state)
    return history,seen[state]

def swap_digit(word, i, value):
    return word[:i]+value+word[i+1:]

def launches():
    # Search all single-antipodal-pair edits of every original fixed state.
    # No pulse is periodically reinjected.
    cases=[]
    fixed=0
    for va,vb,x in product(words(V),words(V),words(X)):
        state=(edge[va,x],edge[vb,x],va,vb,x)
        if pair_step(state,False)!=state:
            continue
        fixed+=1
        for block,word in enumerate(state):
            for i,old in enumerate(word):
                for value in DIGITS:
                    if value==old:
                        continue
                    changed=list(state)
                    changed[block]=swap_digit(word,i,value)
                    path,k=orbit(tuple(changed),pair_step)
                    if len(path)-k==4:
                        assert block==4
                        cases.append((state,i,value))
    assert fixed==837 and len(cases)==96
    return cases

class Network:
    def __init__(self, mask, ring, size=N):
        assert size % 2 == 0 and size >= 4
        self.size=size
        self.ring=ring
        self.mask=mask
        self.seams=[]
        # The three antipodal pairs of X sites partition into two nonempty
        # sets. Alternate the sets at even and odd seams. No triple gluing.
        for j in range(size if ring else size-1):
            js=tuple(i for i in range(len(X)) if (i in mask)==(j%2==0))
            self.seams.append((j,(j+1)%size,js))

    def advance(self,state):
        e,v,x=zip(*state)
        out=[list(map(response,inputs[a])) for a in e]  # terminal free X rule
        for j,k,js in self.seams:
            shared=ports(e[j],e[k],True)
            for i in js:
                out[j][i]=out[k][i]=shared[i]
        return tuple((edge[v[k],x[k]],vertex[e[k]],"".join(out[k])) for k in range(self.size))

    def start(self,case,where):
        state,i,value=case
        a,b,va,vb,x=state
        A,B=(a,va,x),(b,vb,x)
        # Ring repeats the old two-cell preparation. Open chain reflects
        # its left half in the right half to test equal launches from both ends.
        periodic=(A,B)*(self.size//2)
        half=periodic[:self.size//2]
        cells=list(periodic if self.ring else half+half[::-1])
        for seam in where:
            j,k,js=self.seams[seam]
            assert i in js
            for c in (j,k):
                ec,vc,xc=cells[c]
                cells[c]=ec,vc,swap_digit(xc,i,value)
        return tuple(cells)

def comparison(net,case,pairs_of_seams):
    initial=tuple(net.start(case,where) for where in pairs_of_seams)
    return orbit(initial,lambda group:tuple(net.advance(s) for s in group))

def private_changed(a,b,k):
    return a[k][:2] != b[k][:2]

def field_difference(trial,control):
    return tuple(tuple(tuple(subtract(a,b) for a,b in zip(w,v))
                       for w,v in zip(test,base)) for test,base in zip(trial,control))

def rotate(pattern,n):
    return pattern[n:]+pattern[:n]

def translated_train(frames):
    # All observations are on the joint recurrent control/trial orbit.
    # Require two successive equal nontrivial two-cell shifts, an entirely
    # clean two-cell block at one phase and a nonzero signed pattern.
    for i,pattern in enumerate(frames):
        clean=[all(t=='0' for cell in pair for w in cell for t in w)
               for pair in (pattern[0:2],pattern[2:4],pattern[4:6])]
        if not any(clean) or all(clean): continue
        for shift in (2,4):
            shifted=rotate(pattern,shift)
            if shifted==pattern: continue
            for dt in range(1,len(frames)):
                if (frames[(i+dt)%len(frames)]==shifted and
                    frames[(i+2*dt)%len(frames)]==rotate(shifted,shift) and
                    all(frames[(j+dt)%len(frames)]==rotate(s,shift) for j,s in enumerate(frames))):
                    return True
    return False

@lru_cache(maxsize=None)
def nonlinear(b,l,r,d):
    return subtract(d,l)!=subtract(r,b)

def at(path, start, tick):
    if tick < len(path):
        return path[tick]
    return path[start+(tick-start) % (len(path)-start)]


def least_period(items):
    for p in range(1,len(items)+1):
        if len(items)%p==0 and all(x==items[(j+p)%len(items)] for j,x in enumerate(items)):
            return p
    raise AssertionError("Missing recurrent period")


def full_site_step(net,state):
    """Independent check using the complete labelled physical graph."""
    lookup = [{n:(k,n) for n in CELL.nodes} for k in range(net.size)]
    for local in lookup:
        local[CENTER]=CENTER
    junctions=set()
    for j,k,indices in net.seams:
        for i in indices:
            for n in (X[i],CELL.opposite[X[i]]):
                address=('junction',j,n)
                lookup[j][n]=lookup[k][n]=address
                junctions.add(address)
    neighbors={}
    field={}
    for k,(e,v,x) in enumerate(state):
        local = expand(E,e) | expand(V,v) | expand(X,x)
        for n in CELL.nodes:
            u=lookup[k][n]
            assert u not in field or field[u]==local[n]
            field[u]=local[n]
            neighbors.setdefault(u,set()).update(lookup[k][q] for q in CELL.adjacency[n])
    result = {CENTER:"0"}
    for u,adjacent in neighbors.items():
        if u!=CENTER:
            total=reduce(add,(field[q] for q in adjacent),"0")
            result[u]=sign(total) if u in junctions else response(total)
    projected=[]
    for local in lookup:
        assert all(result[id_]==negate(result[local[CELL.opposite[n]]]) for n,id_ in local.items())
        projected.append(tuple(''.join(result[local[n]] for n in sites) for sites in (E,V,X)))
    return tuple(projected)


def ring_test(net,case):
    path,k=comparison(net,case,((),(0,)))
    arrival=next((i for i,(b,s) in enumerate(path) if private_changed(b,s,2)),None)
    detaches=any(s[:2]==b[:2] and s!=b for b,s in path)
    # D and E guard the cut D--E. Each sends the unperturbed private edge
    # inputs to that seam for the entire transient and one full joint period.
    # This permits extension by identical unperturbed A/B blocks at the cut.
    assert all(not private_changed(b,s,j) for b,s in path for j in (3,4))
    far_side=any(private_changed(b,s,5) for b,s in path)
    fields=[field_difference(s,b) for b,s in path[k:]]
    return arrival,far_side,detaches,translated_train(fields)


def collision_test(net,case):
    last=net.size-2
    path,k=comparison(net,case,((),(0,),(last,),(0,last)))
    # Exact deviations at ALL labelled addresses, including shared X.
    # Duplicate reads of shared nodes cannot affect an existence test.
    first_overlap=None
    first_nonlinear=None
    for t,(base,left,right,both) in enumerate(path):
        for cells in zip(base,left,right,both):
            for words_ in zip(*cells):
                for b,l,r,d in zip(*words_):
                    if first_overlap is None and l!=b and r!=b:
                        first_overlap=t
                    if first_nonlinear is None and nonlinear(b,l,r,d):
                        first_nonlinear=t
    first_c=next((t for t,(b,l,r,d) in enumerate(path) if private_changed(b,l,2)),None)
    first_last=next((t for t,(b,l,r,d) in enumerate(path)
                     if private_changed(b,l,net.size-1)),None)
    reunion=next((t for t,(b,l,r,d) in enumerate(path)
                  if first_overlap is not None and t>=first_overlap and d==b),None)
    periods=tuple(least_period(s) for s in zip(*path[k:]))
    return path,k,(first_c,first_last,first_overlap,first_nonlinear,reunion,periods)


def gate_addresses(net,path,k):
    central=(net.size-2)//2
    j,_,ids=net.seams[central]
    witnesses=[]
    for p in ids:
        early=tuple(s[j][2][p] for s in at(path,k,4))
        late=tuple(s[j][2][p] for s in at(path,k,6))
        # One physical port and one preparation for both tables.
        if (early[0]!=early[1]==early[2]==early[3]
            and late[0]==late[3]!=late[1]==late[2]):
            witnesses.append((X[p],early,late))
    return witnesses


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    cases=launches()
    ring=Counter()
    chains={4:Counter(),6:Counter()}
    gates=Counter()
    speeds=Counter()
    witness=None
    checked=set()
    for case in cases:
        for singleton in range(3):
            mask=frozenset((singleton,)) if singleton==case[1] else frozenset(set(range(3))-{singleton})
            ring_net=Network(mask,True)
            ring[ring_test(ring_net,case)]+=1
            for size in (4,6):
                net=Network(mask,False,size)
                path,k,counts=collision_test(net,case)
                chains[size][counts]+=1
                if size==6:
                    speeds[counts[0]]+=1
                if size==4:
                    sites=gate_addresses(net,path,k)
                    gates[len(sites)]+=1
                    assert bool(sites) == (counts[2] is not None)
                    for _, early, late in sites:
                        assert early[0] == late[0] == '0'
                    if sites and witness is None:
                        witness=case,sorted(mask),sites,counts
                # Cross-check complete trajectories on the physical graph
                # for each split/chain type and observed type of meeting.
                key=(size, mask, counts[2])
                if key not in checked:
                    checked.add(key)
                    for t,group in enumerate(path):
                        following=at(path,k,t+1)
                        assert tuple(full_site_step(net,s) for s in group)==following
            key=('ring',mask)
            if key not in checked:
                checked.add(key)
                path,k=comparison(ring_net,case,((),(0,)))
                for t,group in enumerate(path):
                    assert tuple(full_site_step(ring_net,s) for s in group)==at(path,k,t+1)
    assert ring=={(None,False,False,False):192,(None,True,True,False):48,(5,False,True,False):48}
    assert speeds=={5:48,None:240}
    assert all(row[1:5]==(None,None,None,None) for row in chains[6])
    assert gates=={1:96,0:192}
    meetings={row:n for row,n in chains[4].items() if row[2] is not None}
    assert sum(meetings.values())==96
    assert all(row[2:]==(4,4,9,(1,4,4,1)) for row in meetings)
    assert sum(chains[4].values())==sum(chains[6].values())==288
    print("Ring (first private C change, F reached, source block clears, persistent translation):",ring)
    for size,counts in chains.items():
        print(f"Open chain of {size}: (first C, first last cell, overlap, nonlinear response, reunion, periods 00/10/01/11)")
        for signature, n in counts.items():
            print(f"  {n:3}  {signature}")
    print("Central ports with OR at tick 4 and XOR at tick 6:",gates)
    print("Witness (preparation, zero-based seam indices, port and signed readouts, summary):",witness)


if __name__=="__main__":
    main()
