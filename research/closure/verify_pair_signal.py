"""Exact odd-shell readout in the coupled field and a control in the Cell automaton."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from dynamics.ternary_automaton import Cell, step


def code(x):
    return sum(a*b for a,b in zip(x,(1,3,9)))


def check_shell():
    X = list(product((-1,0,1), repeat=3))
    pairs = sorted((x for x in X if code(x)>0), key=code)
    assert list(map(code,pairs)) == list(range(1,14))
    counts = Counter({(0,0,0):1})
    for x in pairs:
        nxt = Counter()
        for v,n in counts.items():
            for t in (-1,0,1):
                nxt[tuple(a+t*b for a,b in zip(v,x))] += n
        counts = nxt
    projected = Counter()
    for v,n in counts.items():
        projected[code(v)] += n
    assert sum(projected.values()) == 3**13
    assert sorted(projected) == list(range(-91,92))
    assert projected[0] == 26513
    print("zero scalar, zero vector", projected[0], counts[0,0,0])
    # Compute the fourth derivative independently. With ternary initial
    # field, local force vanishes. All odd terms cancel at the center.
    for x in pairs:
        for sign in (-1,1):
            z = {p: sign*(int(p==x)-int(p==tuple(-a for a in x))) for p in X}
            acc = {p: sum(z[q]-z[p] for q in X if
                          sum(abs(a-b) for a,b in zip(p,q))==1) for p in X}
            assert acc[0,0,0] == sum(acc[p] for p in X if sum(map(abs,p))==1) == 0
            moment = tuple(sum(z[p]*p[k] for p in X) for k in range(3))
            assert code(moment) == 2*sign*code(x)


def control():
    cell = Cell()
    empty = dict.fromkeys(cell.nodes,'0')
    state = empty.copy()
    for pole,other in (('+','-'),('-','+')):
        for edge in ('ab','cd','ac','bd'):
            state[f'E:{pole}:{edge}'] = pole if edge in ('ab','cd') else other
    assert state != empty and step(cell,state) == empty


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check_shell()
    control()
