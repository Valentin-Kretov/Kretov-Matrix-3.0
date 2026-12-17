"""Run from the root with python -m validation.verify_event_distances."""
from collections import Counter
from itertools import product

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, negate


def fixed_backgrounds(cell):
    edges = cell.layers["edges"]
    reps = [v for v in edges if v < cell.opposite[v]]
    for word in product(DIGITS, repeat=len(reps)):
        seed = dict.fromkeys(cell.nodes, "0")
        for v, value in zip(reps, word):
            seed[v], seed[cell.opposite[v]] = value, negate(value)
        base = step(cell, seed)
        base.update((v, seed[v]) for v in edges)
        if step(cell, base) == base:
            yield base


def first_times(cell, base, events):
    rank = {v: i for i, v in enumerate(DIGITS)}
    rows = []
    for src, value in events:
        state = base.copy()
        state[src] = value
        seen = set()
        row = [None] * len(events)
        while (key := tuple(state[v] for v in cell.nodes)) not in seen:
            tick = len(seen)
            seen.add(key)
            for j, (v, target) in enumerate(events):
                if row[j] is not None:
                    continue
                actual, goal = rank[state[v]], rank[target]
                rising = goal > rank[base[v]]
                if (rising and actual >= goal) or (not rising and actual <= goal):
                    row[j] = tick
            state = step(cell, state)
        rows.append(row)
    return rows


def site_properties(times):
    # The two consecutive events at each site are the two allowed target trits.
    sites = range(len(times) // 2)
    distances = []
    for u in sites:
        row = []
        for v in sites:
            candidates = [times[i][j] for i in (2*u, 2*u+1) for j in (2*v, 2*v+1)]
            row.append(min((t for t in candidates if t is not None), default=None))
        distances.append(row)
    symmetric = all(distances[u][v] == distances[v][u] for u in sites for v in sites)
    finite = all(t is not None for row in distances for t in row)
    triangular = all(row[w] is not None and row[w] <= first + second
                     for row in distances for v, first in enumerate(row) if first is not None
                     for w, second in enumerate(distances[v]) if second is not None)
    return finite, symmetric, triangular


def example(base, events, times):
    representatives = ["E:+:" + p for p in ("ab","ac","ad","bc","bd","cd")]
    representatives += ["V:+:" + v for v in "abcd"] + ["X:ab","X:ac","X:ad"]
    if "".join(base[v] for v in representatives) != "-0000+++---00":
        return False
    for sign, expected in (("+",(2,6,8)), ("-",(6,2,8))):
        indices = [events.index(("E:+:" + p, sign)) for p in ("ac","ad","bd")]
        a,b,c = indices
        assert (times[a][b], times[b][c], times[a][c]) == expected
    return True


def main():
    cell = Cell()
    nodes = [v for v in cell.nodes if v != CENTER]
    total = finite = strict = equal = examples = backgrounds = 0
    metric_classes = Counter()
    site_counts = Counter()
    for base in fixed_backgrounds(cell):
        backgrounds += 1
        events = [(v,s) for v in nodes for s in DIGITS if s != base[v]]
        times = first_times(cell, base, events)
        site_counts[site_properties(times)] += 1
        examples += example(base, events, times)
        total += len(events)**3
        for i, row in enumerate(times):
            for j, first in enumerate(row):
                if first is None:
                    continue
                for k, second in enumerate(times[j]):
                    if second is None:
                        continue
                    finite += 1
                    assert row[k] is not None and row[k] <= first + second
                    if len({events[x][0] for x in (i,j,k)}) == 3:
                        if row[k] == first + second:
                            equal += 1
                        else:
                            strict += 1
        classes = {tuple(j for j,t in enumerate(row) if t is not None and times[j][i] is not None)
                   for i,row in enumerate(times)}
        mass = sum(base[v] != "0" for v in nodes) // 2
        metric_classes[mass, max(map(len,classes))] += 1
        if mass == 0:
            assert sorted(map(len, classes)) == [26,26]
    assert (backgrounds, examples, total, finite) == (61,1,8577088,495680)
    assert (equal, strict, metric_classes[7,24]) == (61704,309528,6)
    assert site_counts == {(True,True,True):1, (False,False,True):10, (False,False,False):50}
    print("Fixed backgrounds, total event triples, finite two-leg routes:", backgrounds, total, finite)
    print("Distinct sites, equality and strict inequality:", equal, strict)
    print("Signed relay example verified; no triangle violations.")


if __name__ == "__main__":
    main()
