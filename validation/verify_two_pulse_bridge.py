"""Finite two-pulse and routed two-cell audit. Run as a module from the root."""
from collections import Counter
from itertools import combinations_with_replacement, permutations, product

from ternary.engine import add, sign
from validation.verify_active_center import residue

BACKGROUNDS = ("000",) + tuple("".join(p) for p in permutations("-0+"))


def read(word, offset):
    return "".join(residue(a, offset) for a in word)


def collisions(combine):
    signals = Counter()
    # A phase is the tick (modulo four) at which the pulse visits layer two.
    for pair in combinations_with_replacement(product(range(4), "-+"), 2):
        offsets = ["0"] * 4
        for phase, s in pair:
            offsets[phase] = combine(offsets[phase], s)
        signals[tuple(offsets)] += 1
    traces = Counter()
    for word in BACKGROUNDS:
        for offsets, ways in signals.items():
            traces[tuple(read(word, s) for s in offsets)] += ways
    print("known, unknown background fibers:", Counter(signals.values()), Counter(traces.values()))
    return signals, traces


def bridge(gate):
    # Cross-connect the two outgoing links of the selected phase.
    pos = ("A", 0)
    route = []
    while pos not in route:
        route.append(pos)
        cell, phase = pos
        if phase == gate:
            cell = "B" if cell == "A" else "A"
        pos = (cell, (phase + 1) % 4)
    assert pos == route[0] and len(route) == 8
    for word, s in product(BACKGROUNDS, "-+"):
        transcript = [read(word, s if p == ("B", 2) else "0") for p in route]
        changed, = [i for i,w in enumerate(transcript) if w != word]
        assert changed == route.index(("B", 2))
        assert all((add(add(a,b),c) == "0") == (word != "000" or i != changed)
                   for i,(a,b,c) in enumerate(transcript))
    # Decode initial phase, input sign and B background from an entire orbit.
    records = {tuple(read(w, s if route[(t+k)%8] == ("B",2) else "0")
                     for t in range(8))
               for w,s,k in product(BACKGROUNDS,"-+",range(8))}
    assert len(records) == 112
    return route


if __name__ == "__main__":
    for combine in (residue, lambda a,b: sign(add(a,b))):
        signals,traces = collisions(combine)
        assert Counter(signals.values()) == {1:32, 4:1}
        assert sum(traces.values()) == 252
    for gate in (1,3):
        print(gate, bridge(gate))
