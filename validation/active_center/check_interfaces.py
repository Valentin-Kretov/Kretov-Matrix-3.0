"""Feed a verified delayed AND into either input of a second receiver.

Cover every original launch representative for each of the three donors.
No decoder, reset, truth-table evaluation or rewriting of a sender's output
occurs between the two receiver stages.
"""
from itertools import product
from collections import Counter
import cascade_probe as core

def audit():
    advance,states = core.donors()
    dist=Counter()
    for side,delay,signs in product(('L','R'),range(4),('++','+-','-+','--')):
        truth={}
        def arrange(upstream,third):
            return (upstream,third) if side=='L' else (third,upstream)
        def tick(state):
            ds,lower,upper=state
            new=tuple(advance(x) for x in ds)
            a,b,c=map(core.donor_port,new)
            lower_new=core.step(lower,a,core.donor_port(ds[1]),b)
            left,right=arrange(core.output(lower_new),c)
            _,right_old=arrange(core.output(lower),core.donor_port(ds[2]))
            return new,lower_new,core.step(upper,left,right_old,right,signs)
        for indices in product(range(4),repeat=3):
            ds=tuple(states[i] for i in indices)
            a,b,c=map(core.donor_port,ds)
            lower=core.setup(a,b)
            left,right=arrange(core.output(lower),c)
            upper=core.setup(left,right,signs,delay)
            path,k=core.wave.orbit((ds,lower,upper),tick)
            value=core.carrier.amplitude([core.output(s[2]) for s in path[k:]])
            bits=tuple(core.original_bit(i) for i in indices)
            assert truth.setdefault(bits,value)==value
        table=''.join(truth[key] for key in product((0,1),repeat=3))
        if delay==2 and signs=='-+':
            assert table=='00000101'
        dist[table]+=1
    print("All 32 second receiver wirings:", sorted(dist.items()))
    assert dist=={'00000000':20,'00000101':2,'00001111':3,'01010101':3,
                  '11110011':1,'11111111':3}
    assert '01010110' not in dist  # c XOR (a AND b) at 000,...,111
    assert not any(all(any(t[i]!=t[i^(1<<j)] for i in range(8)) for j in range(3)) for t in dist)
    core.check_labelled()
if __name__=='__main__':
    audit()
