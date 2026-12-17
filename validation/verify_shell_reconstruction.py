"""Run from the root with python -m validation.verify_shell_reconstruction."""
from collections import Counter
from functools import lru_cache
from itertools import combinations, product

from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, negate
from verify_pairwise_balance import make_table, pair_readout, require


def vertex_masks():
    groups = Counter()
    seen = set()
    for word in product(DIGITS, repeat=4):
        pattern = tuple(pair_readout(a, b)[1] for a, b in combinations(word, 2))
        ordered = sorted(word, key=DIGITS.index)
        extra = pair_readout(ordered[0], ordered[-1])[0]
        groups[pattern] += 1
        seen.add((pattern, extra))
    require(Counter(groups.values()) == {1: 36, 3: 15} and len(seen) == 81,
            "Four-vertex masks")


@lru_cache(None)
def signatures(neighbors):
    return {v: tuple(pair_readout(v, n)[1] for n in neighbors) for v in DIGITS}


def shell_histograms(cell, edges, rest, ew, rw, to_rest):
    static = Counter()
    historical = Counter()
    for r in rw:
        values = dict(zip(rest, r))
        values.update((cell.opposite[n], negate(v)) for n, v in zip(rest, r))
        maps = [signatures(tuple(values[n] for n in sorted(cell.adjacency[e]))) for e in edges]
        # With r fixed, the opposite-end readings follow by sign reversal.
        patterns = [tuple(m[v] for m, v in zip(maps, w)) for w in ew]
        static.update(Counter(patterns).values())
        historical.update(Counter(zip(patterns, to_rest)).values())
    require(static == {1: 1202499, 2: 159084, 4: 16686, 8: 864}, "Static fibers")
    require(historical == {1: 1563943, 2: 14328, 3: 300, 4: 192, 7: 8},
            "Historical fibers")
    print("Static and historical fiber counts:", dict(sorted(static.items())),
          dict(sorted(historical.items())))


def side_uncertainty(tick, starts_on_edges, g, f, masks):
    groups = {}
    for state in range(len(g) if starts_on_edges else len(f)):
        on_edges = starts_on_edges
        history = []
        for t in range(tick + 1):
            if not on_edges:
                history.append(masks[state])
            if t < tick:
                state = g[state] if on_edges else f[state]
                on_edges = not on_edges
        groups.setdefault(tuple(history), set()).add(state)
    return max(map(len, groups.values()))


def verify():
    vertex_masks()
    cell = Cell()
    edges = sorted(v for v in cell.layers["edges"] if v < cell.opposite[v])
    rest = sorted(v for v in cell.adjacency[CENTER] if v < cell.opposite[v])
    ew = list(product(DIGITS, repeat=len(edges)))
    rw = list(product(DIGITS, repeat=len(rest)))
    g = make_table(cell, edges, rest, ew, {w: i for i, w in enumerate(rw)})
    f = make_table(cell, rest, edges, rw, {w: i for i, w in enumerate(ew)})
    shell_histograms(cell, edges, rest, ew, rw, g)
    fixed = [w for i, w in enumerate(rw) if g[f[i]] == i]
    require(len(fixed) == 61, "Fixed states")
    for size, best in enumerate((3, 9, 27, 49, 57, 61), start=1):
        results = {}
        for ports in combinations(range(len(rest)), size):
            results[ports] = len({tuple(w[i] for i in ports) for w in fixed})
        require(max(results.values()) == best, "Fixed-state observability")
    good = [ports for ports, score in results.items() if score == 61]
    require(len(good) == 3, "Six-port designs")
    for ports in good:
        omitted, = set(range(len(rest))) - set(ports)
        require(rest[omitted].startswith("X:"), "Required vertex channel")
        masks = [tuple(w[i] for i in ports) for w in rw]
        maxima = [side_uncertainty(t, True, g, f, masks) *
                  side_uncertainty(t, False, g, f, masks) for t in range(5)]
        require(maxima == [2187, 9, 9, 2, 1], "Current-state horizon")
    print("Six ports, worst-case current-state ambiguity: 2187, 9, 9, 2, 1.")


if __name__ == "__main__":
    verify()
