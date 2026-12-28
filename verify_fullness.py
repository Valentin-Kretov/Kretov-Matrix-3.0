"""Matrix 3.0: independent signed-trit check using the native arithmetic."""
from collections import Counter
from itertools import product
from ternary.engine import add, negate, DIGITS


def low(a,b):
    return add(a,b)[-1]


def verify():
    corners = tuple(product('+-',repeat=3))
    addresses = set(product(DIGITS,repeat=3))
    # For equal signs the mean is that sign, for opposite signs it is zero.
    mid = Counter(tuple(a if a==b else '0' for a,b in zip(u,v))
                  for u,v in product(corners,repeat=2))
    assert set(mid)==addresses
    assert all(n==2**x.count('0') for x,n in mid.items())
    opposites = {x:tuple(map(negate,x)) for x in addresses}
    center = tuple('000')
    assert [x for x in addresses if opposites[x]==x]==[center]
    assert sum(x<opposites[x] for x in addresses)==13
    tetra = [x for x in corners if x.count('-')%2==0]
    assert len(tetra)==4
    def read(q):
        result=center
        for sign,v in zip(q,tetra,strict=True):
            if sign=='0':
                continue
            u=v if sign=='+' else opposites[v]
            result=tuple(map(low,result,u))
        return result
    # Characterization of the closure, independent of the quaternion generator.
    allowed=[q for q in product(DIGITS,repeat=4)
             if q!=tuple('0000') and ('0' in q or q.count('-')%2==0)]
    hist=Counter(map(read,allowed))
    assert len(allowed)==72 and set(hist)==addresses
    assert all(n==(2 if x.count('0') in (0,3) else 3) for x,n in hist.items())
    assert {q for q in allowed if read(q)==center}=={tuple('++++'),tuple('----')}
    print('Matrix PASS | 64 ordered midpoints, 72 signed lifts, 27 sites, 13 pairs, 1 center')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    verify()
