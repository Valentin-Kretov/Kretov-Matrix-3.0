"""Signal timing on the dual-tetrahedral shell of Valentin Alexandrovich Kretov.

Run from the project root:
    python -m validation.verify_relational_arrivals

Requires verify_autonomous_trace.py from the previous shutdown experiment.
All field evolution uses the project's original balanced-ternary step. Python
integers only index nodes, count ticks and compare the resulting exact times.
Assertions must be enabled.

For each reference/write placement, use every site neutral in every
admissible background. Define d(p,q) as the earliest first deviation over
the phases of ONE free orbit, with the input sign held fixed. Also launch
two consecutive trits in a single copy to test what an unsynchronized
observer can actually see. Timing starts at the first launch (tick zero).
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product

from validation.verify_autonomous_trace import CELL, CENTER, EMPTY, INDEX, NODES, clock_histories, update


@lru_cache(None)
def readings(w, p, a, b=None):
    """First deviation from the unedited copy. No fixed timeout."""
    base, altered = w, list(w)
    assert base[INDEX[p]] == "0"
    altered[INDEX[p]] = a
    altered = "".join(altered)
    arrivals, seen = {}, set()
    tick = 0
    while True:
        if tick == 1 and b is not None:
            # At the input the first launch has no effect after exactly one tick.
            assert altered[INDEX[p]] == base[INDEX[p]] == "0"
            event = list(altered)
            event[INDEX[p]] = b
            altered = "".join(event)
        # Include the status of the outstanding second edit in the recurrence key.
        key = base, altered, (b is not None and tick == 0)
        if key in seen:
            return arrivals
        seen.add(key)
        for i, node in enumerate(NODES):
            if altered[i] != base[i]:
                arrivals.setdefault(node, tick)
        base, altered = update(base), update(altered)
        tick += 1


def best_over_cycle(cycle, p, q, sign):
    options = (readings(w, p, sign).get(q) for w in cycle)
    return min((v for v in options if v is not None), default=None)


def test_placement(clock, source):
    cycles = clock_histories(clock, source)[2]  # 2 denotes all write lengths >= 2.
    states = {w for histories in cycles.values() for orbit in histories for w in orbit}
    ports = [p for p in NODES if p != CENTER and all(w[INDEX[p]] == "0" for w in states)]
    assert len(ports) == 6
    matrices = {}
    for g, histories in cycles.items():
        distances = {}
        for p, q in permutations(ports, 2):
            values = {best_over_cycle(orbit, p, q, h) for orbit in histories for h in "+-"}
            assert len(values) == 1 and None not in values
            distances[p, q] = values.pop()
        assert all(d == distances[q, p] for (p, q), d in distances.items())
        assert all(distances[p,r] <= distances[p,q] + distances[q,r]
                   for p,q,r in permutations(ports, 3))
        matrices[g] = distances
    assert matrices["-"] == matrices["+"]
    assert all(d == readings(EMPTY, p, "+").get(q) for (p,q), d in matrices["0"].items())
    changes = Counter((matrices["0"][p,q], matrices["+"][p,q]) for p,q in combinations(ports, 2))
    assert changes == {(1,1):4, (2,2):2, (4,8):2, (5,7):4, (6,6):2, (6,8):1}
    # Choose the routes from their tetrahedron labels alone.
    unused = [x for x in CELL.layers["intersections"]
              if x not in {clock, source, CELL.opposite[clock], CELL.opposite[source]}]
    assert len(unused) == 2 and CELL.opposite[unused[0]] == unused[1]
    triples = []
    for x in unused:
        label = x.split(":")[1]
        other_label = CELL.opposite[x].split(":")[1]
        for pole, other_pole in (("+","-"), ("-","+")):
            p = f"E:{pole}:{label}"
            q = f"E:{pole}:{other_label}"
            r = f"E:{other_pole}:{label}"
            assert {p, q, r}.issubset(ports)
            triples.append((p, q, r))
            test_double_launch(cycles, p, q, r)
    if (clock, source) == ("X:ac", "X:ab"):
        assert ("E:-:ad", "E:-:bc", "E:+:ad") in triples
    return changes


def test_double_launch(cycles, p, q, r):
    # A pulse launched one tick later on the same site is on the other
    # space-time parity. Deviations of the two edits occupy disjoint sites
    # at every tick, even though the trit update is nonlinear.
    for g, orbits in cycles.items():
        observed = set()
        for orbit in orbits:
            for w in orbit:
                for a, b in product("+-", repeat=2):
                    first = readings(w, p, a)
                    second = readings(update(w), p, b)
                    actual = readings(w, p, a, b)
                    # Compare all 26 outputs, including absence of a response.
                    for node in NODES:
                        candidates = []
                        if node in first:
                            candidates.append(first[node])
                        if node in second:
                            candidates.append(1 + second[node])
                        assert actual.get(node) == min(candidates, default=None)
                    observed.add((actual.get(q), actual.get(r)))
        expected = {(4, 6), (5, 6)} if g == "0" else {(8, 6), (9, 7)}
        assert observed == expected



if __name__ == "__main__":
    count = 0
    for clock, source in permutations(CELL.layers["intersections"], 2):
        if source == CELL.opposite[clock]:
            continue
        changes = test_placement(clock, source)
        count += 1
    assert count == 24
    print("Order reversed for every phase and probe sign word on 96 labelled arrangements.")
    print("All 24 placements passed. Counts per unordered port pair:", sorted(changes.items()))
