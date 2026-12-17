"""Run from the repository root with python -m validation.verify_two_address_preparation."""
from collections import Counter, deque
from functools import lru_cache
from itertools import combinations, product

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from validation.verify_event_distances import fixed_backgrounds


def verify():
    cell = Cell()
    nodes = tuple(v for v in cell.nodes if v != CENTER)
    vacuum = "0" * len(nodes)

    def word(state):
        return "".join(state[v] for v in nodes)

    @lru_cache(None)
    def advance(s):
        state = dict(zip(nodes, s))
        state[CENTER] = "0"
        return word(step(cell, state))

    def put(s, i, value):
        return s[:i] + value + s[i + 1:]

    def prepare(i, j, a, b):
        driven = put(put(vacuum, i, a), j, b)
        return put(put(advance(driven), i, a), j, b)

    def orbit(s):
        seen = set()
        while s not in seen:
            seen.add(s)
            yield s
            s = advance(s)

    targets = {word(b) for b in fixed_backgrounds(cell) if word(b).count("0") == 12}
    assert len(targets) == 6 and all(advance(s) == s for s in targets)

    for i in range(len(nodes)):
        queue = deque([vacuum])
        seen = {vacuum}
        while queue:
            s = advance(queue.popleft())
            for value in "-0+":
                w = put(s, i, value)
                if w not in seen:
                    seen.add(w)
                    queue.append(w)
        # Free evolution chooses the naturally computed trit at the driven address.
        assert seen.isdisjoint(targets)

    hits = Counter()
    protocols = Counter()
    trials = 0
    for i, j in combinations(range(len(nodes)), 2):
        for a, b in product("-+", repeat=2):
            trials += 1
            for tick, s in enumerate(orbit(prepare(i, j, a, b)), start=1):
                if s in targets:
                    hits[s] += 1
                    protocols[nodes[i][0] + nodes[j][0], tick] += 1
                    break
    assert trials == 1300 and hits == {s: 3 for s in targets}
    assert protocols == {("EE", 3): 12, ("XX", 2): 6}

    def arrivals(base, i, sign):
        first = {}
        for t, s in enumerate(orbit(put(base, i, sign))):
            for j, v in enumerate(s):
                if v != base[j]:
                    first.setdefault(j, t)
        return first

    def readings(table, i, j):
        return tuple(table[src, g].get(dst) for src, dst in ((i, j), (j, i)) for g in "+-")

    def probes(base):
        return {(i, g): arrivals(base, i, g)
                for i, v in enumerate(base) if v == "0" for g in "+-"}

    empty = probes(vacuum)
    delays = Counter()
    witness = prepare(nodes.index("E:+:ab"), nodes.index("E:+:cd"), "-", "+")
    witness = advance(advance(witness))
    assert witness in targets
    ac, bd = (nodes.index(v) for v in ("E:+:ac", "E:+:bd"))
    for base in targets:
        measured = probes(base)
        per_background = Counter()
        for i, j in combinations((i for i, v in enumerate(base) if v == "0"), 2):
            baseline = readings(empty, i, j)
            assert len(set(baseline)) == 1 and baseline[0] is not None
            times = readings(measured, i, j)
            if times[0] is not None and len(set(times)) == 1 and times[0] > baseline[0]:
                per_background[times[0] - baseline[0]] += 1
        assert per_background == {2: 10, 4: 4}
        delays.update(per_background)
        if base == witness:
            assert readings(empty, ac, bd) == (4,) * 4
            assert readings(measured, ac, bd) == (8,) * 4
    print("Single-address closures exclude all six targets.")
    print("Two-address trials:", trials, "| Successful:", sum(hits.values()))
    print("Successful protocols by address type and tick:", dict(sorted(protocols.items())))
    print("Background/port pairs by extra ticks:", dict(sorted(delays.items())))
    print("Witness verified in both directions and for both signs: 4 ticks to 8 ticks.")


if __name__ == "__main__":
    verify()
