"""Signed probe/source separation in Valentin Alexandrovich Kretov's shell.

From the project root: python -m validation.verify_signed_shell_response
Requires existing project modules and Python 3.9+. Run with assertions enabled.
"""
from collections import Counter, defaultdict
from functools import lru_cache, reduce
from itertools import product

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, add, negate, sign, subtract
from validation.verify_event_distances import fixed_backgrounds

CELL = Cell()
NODES = tuple(CELL.nodes)
INDEX = {n: i for i, n in enumerate(NODES)}
SHELL = tuple(n for n in NODES if n != CENTER)
EDGES = set(CELL.layers["edges"])
NEIGHBORS = {n: tuple(sorted(CELL.adjacency[n] - {CENTER})) for n in SHELL}
ZERO = "0" * len(NODES)


def encode(field):
    return "".join(field[n] for n in NODES)


@lru_cache(None)
def update(state):
    return encode(step(CELL, dict(zip(NODES, state))))


def invert(state):
    return "".join(negate(d) for d in state)


def write(state, p, q):
    for _ in range(2):
        digits = list(state)
        digits[INDEX[p]], digits[INDEX[q]] = "+", "-"
        state = update("".join(digits))
    return state


@lru_cache(None)
def neighbor_sum(word):
    return reduce(add, word, "0")


def predict(other_phase, background, p, q):
    """Signed prediction from the unforced companion phase and the known record."""
    result = {CENTER: "0"}
    for n in SHELL:
        nearby = tuple(other_phase[INDEX[j]] for j in NEIGHBORS[n])
        b = background[INDEX[n]]
        if n in (p, q):
            assert add(*nearby) == "0"
            result[n] = b if nearby == ("0", "0") else "0"
        else:
            result[n] = sign(subtract(b, neighbor_sum(nearby)))
    return encode(result)


def recurrent_fields():
    fixed = [encode(f) for f in fixed_backgrounds(CELL)]
    assert len(fixed) == 61
    return {"".join(a if n in EDGES else b for n,a,b in zip(NODES,x,y))
            for x,y in product(fixed, repeat=2)}


def verify_silent_probes():
    """Balanced polarity patterns insensitive after every intersection-only clamp."""
    states = set()
    intersections = CELL.layers["intersections"]
    for e, v in product("+-", repeat=2):
        field = dict.fromkeys(NODES, "0")
        for group, value in (("edges", e), ("vertices", v)):
            for site in CELL.layers[group]:
                field[site] = value if site.split(":")[1] == "+" else negate(value)
        w = encode(field)
        states.add(w)
        next_state = update(w)
        for word in product(DIGITS, repeat=len(intersections)):
            assert update(encode(field | dict(zip(intersections, word)))) == next_state
    assert {update(w) for w in states} == states and len(states) == 4
    return states


def verify_blind_readout(states):
    single, paired = defaultdict(set), defaultdict(set)
    sources = CELL.layers["intersections"]
    backgrounds = {p: write(ZERO,p,CELL.opposite[p]) for p in sources}
    hidden_by_axis = []
    transitions = Counter()
    for p, background in backgrounds.items():
        q = CELL.opposite[p]
        assert update(background) == background
        near_edges = set(NEIGHBORS[p]) | set(NEIGHBORS[q])
        eligible_count = recoverable = 0
        hidden = set()
        for w in states:
            if w == ZERO:
                continue
            other = update(w)
            eligible = all(v[INDEX[n]] == "0" for v in (w,other) for n in (p,q))
            a, b = write(w,p,q), write(invert(w),p,q)
            common = "".join(sign(add(x,y)) for x,y in zip(a,b))
            diff = "".join(sign(subtract(x,y)) for x,y in zip(a,b))
            assert all(x in ("0", y) for x,y in zip(common, background))
            recoverable += (diff == w)
            if not eligible:
                continue
            eligible_count += 1
            assert a == predict(other,background,p,q)
            assert b == predict(invert(other),background,p,q)
            assert update(a) == predict(w,background,p,q)
            assert update(b) == predict(invert(w),background,p,q)
            assert update(update(a)) == a and update(update(b)) == b
            assert diff == w
            assert all(sign(add(r,d)) == x and sign(subtract(r,d)) == y
                       for r,d,x,y in zip(common,diff,a,b))
            # The finite local bounds used in the proof of the signed forward formula.
            for e in near_edges:
                h = neighbor_sum(tuple(w[INDEX[n]] for n in NEIGHBORS[e]))
                assert h in ("0", "+-", "-+")
            for n in CELL.layers["vertices"]:
                e, = near_edges.intersection(NEIGHBORS[n])
                if other[INDEX[e]] != "0":
                    h = neighbor_sum(tuple(other[INDEX[j]] for j in NEIGHBORS[n]))
                    assert h in ("+0", "-0")
            if p == "X:ab":
                transitions.update((background[INDEX[n]], a[INDEX[n]]) for n in SHELL)
            single[a].add((p,w))
            paired[a,b].add((p,w))
            compatible = {axis for axis, ref in backgrounds.items()
                          if all(x in ("0", y) for x,y in zip(common, ref))}
            if common == ZERO:
                assert a == w and b == invert(w)
                assert compatible == set(sources)
                hidden.add(w)
            else:
                assert compatible == {p}
        assert (eligible_count, len(hidden), recoverable) == (120, 4, 440)
        hidden_by_axis.append(hidden)
    silent = verify_silent_probes()
    assert all(s == silent for s in hidden_by_axis)
    assert Counter(map(len,single.values())) == {1:312, 2:132, 3:40, 6:4}
    assert Counter(map(len,paired.values())) == {1:696, 6:4}
    assert [[transitions[a,b] for b in DIGITS] for a in DIGITS] == [
        [620,110,110], [484,472,484], [110,110,620]]
    print("Forward signs, inverse probes and both phases passed for 120 launches per orientation.")
    print("Unknown source and probe: 696 unique cases and four six-way collisions across 720 cases.")
    print("Single-run ambiguity multiplicities:", sorted(Counter(map(len,single.values())).items()))
    print("Canonical 3 by 3 (control, trial) table in (-,0,+) order:",
          [[transitions[a,b] for b in DIGITS] for a in DIGITS])


@lru_cache(None)
def local_step(word):
    return negate(sign(neighbor_sum(word)))


def local_outputs(n, p, q):
    """Cover every assignment at the free leaves of the two-update neighborhood."""
    middle = NEIGHBORS[n]
    leaves = sorted({k for j in middle for k in NEIGHBORS[j]})
    inputs = [tuple(leaves.index(k) for k in NEIGHBORS[j]) for j in middle]
    def trial(values, polarity):
        opposite = negate(polarity)
        clamps = {p:polarity, q:opposite}
        first = tuple(clamps.get(k, v) for k,v in zip(leaves, values))
        second = tuple(clamps[j] if j in clamps else local_step(tuple(first[i] for i in row))
                       for j,row in zip(middle, inputs))
        return local_step(second)
    for values in product(DIGITS, repeat=len(leaves)):
        yield trial(values, "+"), trial(values, "-")


def verify_all_initial_states():
    for p in CELL.layers["intersections"]:
        q = CELL.opposite[p]
        background = write(ZERO,p,q)
        tested = 0
        for n in SHELL:
            for plus_source, minus_source in local_outputs(n,p,q):
                r = sign(subtract(plus_source,minus_source))
                assert r in ("0", background[INDEX[n]])
                tested += 1
        assert tested == 27702
    print("All 27,702 local input words per orientation passed the source-sign law.")


if __name__ == "__main__":
    states = recurrent_fields()
    assert len(states) == 3721
    verify_blind_readout(states)
    verify_all_initial_states()
