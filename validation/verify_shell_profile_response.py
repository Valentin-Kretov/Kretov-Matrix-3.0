"""Reproduce the two-write probe experiment in Valentin Alexandrovich Kretov's shell.

From the project root: python -m validation.verify_shell_profile_response
Requires Python 3 and the project modules. Run with assertions enabled.
"""
from collections import Counter
from functools import lru_cache, reduce
from itertools import product

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell, count
from ternary.engine import Rational, add, compare, multiply, negate
from validation.verify_event_distances import fixed_backgrounds
from validation.verify_tetrahedral_routes import shortest

CELL = Cell()
NODES = tuple(CELL.nodes)
INDEX = {p: i for i, p in enumerate(NODES)}
SHELL = set(NODES) - {CENTER}
EDGES = set(CELL.layers["edges"])
VACUUM = "0" * len(NODES)
TWO = "+-"
NUM = [count(range(i)) for i in range(len(NODES) + 1)]


def encode(field):
    return "".join(field[p] for p in NODES)


@lru_cache(None)
def update(w):
    return encode(step(CELL, dict(zip(NODES, w))))


def reversed_sign(w):
    return "".join(negate(x) for x in w)


def mix(f, g):
    return "".join(a if p in EDGES else b for p, a, b in zip(NODES, f, g))


def changed(w, background):
    return frozenset(p for p, a, b in zip(NODES, w, background) if a != b)


def two_writes(w, p, q):
    for _ in range(2):
        digits = list(w)
        digits[INDEX[p]], digits[INDEX[q]] = "+", "-"
        w = update("".join(digits))
    return w


def law(h, h_next, j):
    return (add(j[0], j[0]) == h_next[1]
            and add(j[1], j[1]) == h[1]
            and add(j[2], j[2]) == h[2]
            and j[3:] == h[3:])


@lru_cache(None)
def mean_radius(h):
    total = reduce(add, h, "0")
    weighted = reduce(add, (multiply(NUM[i], n) for i, n in enumerate(h)), "0")
    return Rational(weighted, total)


def trial(axis, recurrent, fixed):
    opposite = CELL.opposite[axis]
    source_ports = {axis, opposite}
    left = shortest(CELL, axis, SHELL)[0]
    right = shortest(CELL, opposite, SHELL)[0]
    radii = {n: min(left[n], right[n]) for n in SHELL}
    layers = [{n for n in SHELL if radii[n] == r} for r in range(5)]
    assert list(map(len, layers)) == [2, 4, 8, 8, 4]

    def profile(w, background):
        sites = changed(w, background)
        return tuple(NUM[len(layer & sites)] for layer in layers)

    background = two_writes(VACUUM, axis, opposite)
    assert update(background) == background
    eligible = set()
    seen_outputs = set()
    outcomes = Counter()
    clean_prepared = set()
    same_profiles = {}
    failures_outside = 0

    for w in recurrent:
        other = update(w)
        clean = not source_ports & (changed(w, VACUUM) | changed(other, VACUUM))
        after = two_writes(w, axis, opposite)
        after_next = update(after)
        h, k = profile(w, VACUUM), profile(other, VACUUM)
        a, b = profile(after, background), profile(after_next, background)
        holds = law(h, k, a) and law(k, h, b)
        assert holds == clean
        if not clean:
            failures_outside += 1
            continue
        eligible.add(w)
        seen_outputs.add(after)
        assert update(after_next) == after
        assert two_writes(other, axis, opposite) == after_next
        assert (after_next == after) == (other == w)
        assert (a, b) == same_profiles.setdefault((h, k), (a, b))
        inverse_after = two_writes(reversed_sign(w), axis, opposite)
        assert profile(inverse_after, background) == a
        assert profile(update(inverse_after), background) == b
        assert any(changed(x, background) != changed(y, background)
                   for x,y in ((after, inverse_after), (after_next, update(inverse_after))))
        shift = (mean_radius(a) + mean_radius(b) - mean_radius(h) - mean_radius(k)) / Rational(TWO)
        outcomes[compare(shift.n, "0")] += 1
        if changed(w, VACUUM).isdisjoint(changed(background, VACUUM)):
            clean_prepared.add(w)
            assert all(add(x,y) == z for x,y,z in zip(w, background, after))

    # Independent half-field check of the four rows used in the proof.
    neutral_labels = [f for f in fixed if not source_ports & changed(f, VACUUM)]
    half_counts = Counter()
    for f in neutral_labels:
        half = mix(f, VACUUM)
        driven = two_writes(half, axis, opposite)
        row = (profile(half, VACUUM), profile(update(half), VACUUM),
               profile(driven, background), profile(update(driven), background))
        half_counts[row] += 1
    zero = (0, 0, 0, 0, 0)
    rows = [
        (1, (zero, zero, zero, zero)),
        (2, ((0,4,0,8,0), (0,0,8,0,0), (0,2,0,8,0), (2,0,4,0,0))),
        (4, ((0,0,0,8,0), (0,0,4,0,4), (0,0,0,8,0), (0,0,2,0,4))),
        (4, ((0,0,0,4,0), (0,0,8,0,2), (0,0,0,4,0), (0,0,4,0,2))),
    ]
    expected = {tuple(tuple(NUM[n] for n in h) for h in row): size for size, row in rows}
    assert half_counts == expected
    assert len(neutral_labels) == 11
    assert len(eligible) == len(seen_outputs) == 120
    assert sum(update(w) == w for w in eligible) == 10
    assert failures_outside == 3600 and len(same_profiles) == 15
    assert len(clean_prepared) == 8 and outcomes == {"-":24, "+":96}
    return background


def witness(background):
    p, q = "X:ab", "X:cd"
    initial = dict.fromkeys(NODES, "0")
    initial.update({"E:-:ac":"+", "E:-:bd":"-", "E:+:ac":"-", "E:+:bd":"+"})
    w = encode(initial)
    inverse = reversed_sign(w)
    common = {"X:ac", "X:bd"}
    def vertices(letters):
        return {f"V:{s}:{l}" for s in "+-" for l in letters}

    for v in (w, inverse):
        assert changed(v,VACUUM) == changed(w,VACUUM)
        assert changed(update(v),VACUUM) == common | vertices("abcd")
        assert update(update(v)) == v
        after = two_writes(v, p, q)
        assert all(add(x,y) == z for x,y,z in zip(v,background,after))
        assert changed(after,background) == changed(w,VACUUM)
        assert changed(update(after),background) == common | vertices("ad" if v == w else "bc")
        assert update(update(after)) == after


def main():
    fixed = [encode(f) for f in fixed_backgrounds(CELL)]
    assert len(fixed) == 61
    recurrent = {mix(f,g) for f,g in product(fixed,repeat=2)} - {VACUUM}
    assert len(recurrent) == 3720
    assert all(update(update(w)) == w for w in recurrent)
    for axis in CELL.layers["intersections"]:
        base = trial(axis, recurrent, fixed)
        if axis == "X:ab":
            witness(base)
    print("All 3,720 nonzero recurrent balanced snapshots checked for each of six oriented writes.")
    print("Per orientation: 120 obey the profile law; 3,600 fail it within the first two free readings.")
    print("All 60 sign pairs match radially and differ at named sites. Mean radius: 24 closer, 96 farther.")
    print("The 8 disjoint launches on the pre-existing stationary record agree with the two-write protocol.")


if __name__ == "__main__":
    main()
