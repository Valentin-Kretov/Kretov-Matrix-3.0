"""Finite audit of central congruences and one four-stage pulse protocol.
Run from the root with python -m validation.verify_active_center.
"""
from collections import Counter
from itertools import combinations, product

from ternary.engine import DIGITS, add, negate, subtract
from validation.verify_delta27_equilibrium import NODES, ZERO, balanced, opposite

SHELL = tuple(v for v in NODES if v != ZERO)
LAYERS = tuple(tuple(v for v in SHELL if v.count("0") == zeros) for zeros in (2,1,0))
PAIRS = tuple(tuple(v for v in layer if v < opposite(v)) for layer in LAYERS)
ANCHORS = tuple(t for t in combinations(LAYERS[1], 3) if balanced(t))


def residue(a, b):
    return add(a, b)[-1]


def offsets(state):
    result = []
    for layer in PAIRS:
        estimates = Counter(negate(residue(state[v], state[opposite(v)])) for v in layer)
        winners = [a for a in DIGITS if estimates[a] == max(estimates.values())]
        result.append(winners[0] if len(winners) == 1 else "0")
    return result


def step(state):
    old = offsets(state)
    incoming = [state[ZERO], *old[:-1]]
    after = {ZERO: old[-1]}
    for layer, src, dst in zip(LAYERS, old, incoming):
        for v in layer:
            after[v] = residue(state[v], subtract(dst, src))
    return after


def main():
    for c in DIGITS:
        charges = Counter()
        for word in product(DIGITS, repeat=3):
            partners = [negate(residue(c, a)) for a in word]
            assert all(residue(residue(a, c), b) == "0" for a,b in zip(word, partners))
            charges[add(add(word[0],word[1]),word[2])] += 1
        assert [charges[q] for q in ("-0","-+","-","0","+","+-","+0")] == [1,3,6,7,6,3,1]
    bases = [dict.fromkeys(NODES, "0")]
    for i in range(3):
        for transform in (str, negate):
            bases.append({v:transform(v[i]) for v in NODES})
    states = {}
    for base in bases:
        for c in DIGITS:
            start = base | {ZERO:c}
            orbit = [start]
            for _ in range(3):
                orbit.append(step(orbit[-1]))
            assert step(orbit[-1]) == start
            assert len({tuple(s[v] for v in NODES) for s in orbit}) == (1 if c == "0" else 4)
            for s in orbit:
                states[tuple(s[v] for v in NODES)] = s
    assert len(states) == 63 and len(ANCHORS) == 8
    for anchor in ANCHORS:
        traces = set()
        for start in states.values():
            s, trace = start, []
            for _ in range(4):
                trace.append(tuple(s[v] for v in anchor))
                s = step(s)
            traces.add(tuple(trace))
        assert len(traces) == len(states)
    print("Central congruences: identical charge histograms for all three centers.")
    print("Pulse sector: 7 equilibria, 14 four-cycles, 63 states, 8 decoding anchors.")


if __name__ == "__main__":
    main()
