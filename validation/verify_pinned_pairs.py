"""Run from the root with python -m validation.verify_pinned_pairs."""
from collections import Counter
from functools import cmp_to_key, lru_cache
from itertools import combinations, product

from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, add, compare, multiply, negate, subtract
from verify_pairwise_balance import require


def minimum(values):
    def order(a, b):
        return {"-": -1, "0": 0, "+": 1}[compare(a, b)]
    return min(values, key=cmp_to_key(order))


@lru_cache(None)
def contribution(h, x):
    return add(multiply(x, x), multiply(x, add(h, h)))


def verify():
    cell = Cell()
    nodes = sorted(set(cell.nodes) - {CENTER})
    edges = [v for v in cell.layers["edges"] if v < cell.opposite[v]]
    rest = [v for v in cell.adjacency[CENTER] if v < cell.opposite[v]]
    rows = []
    for w in product(DIGITS, repeat=len(edges)):
        s = dict(zip(edges, w))
        s.update((cell.opposite[v], negate(s[v])) for v in edges)
        base = "0"
        for x in w:
            base = add(base, multiply(x, x))
        penalties = {}
        for v in rest:
            h = "0"
            for u in cell.adjacency[v] - {CENTER}:
                h = add(h, s[u])
            best = minimum(contribution(h, x) for x in DIGITS)
            base = add(base, best)
            for u, x in ((v, "+"), (cell.opposite[v], "-")):
                penalties[u] = subtract(contribution(h, x), best)
        rows.append((s, base, penalties))

    def pinned(pins):
        candidates = []
        for s, base, penalties in rows:
            if any(s.get(n, "+") != "+" for n in pins):
                continue
            value = base
            for n in pins:
                value = add(value, penalties.get(n, "0"))
            candidates.append(value)
        return minimum(candidates)

    h0 = pinned(())
    single = {v: pinned((v,)) for v in nodes}
    delta = Counter(subtract(add(pinned((u, v)), h0), add(single[u], single[v]))
                    for u, v in combinations(nodes, 2) if v != cell.opposite[u])
    require(h0 == "-+++" and Counter(single.values()) == {"-+++": 20, "---": 6} and
            delta == {"0": 222, "+0": 90}, "Pinned compatibility")
    print("Pinned interaction costs in balanced ternary:", dict(delta))


if __name__ == "__main__":
    verify()
