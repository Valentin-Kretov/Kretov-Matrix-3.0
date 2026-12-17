"""Run from the root with python -m validation.verify_background_readout."""
from collections import Counter
from functools import lru_cache
from itertools import combinations

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from ternary.engine import negate
from validation.verify_event_distances import fixed_backgrounds
from verify_pairwise_balance import require


def first_differences(base, site, advance):
    def edit(trit):
        return base[:site] + trit + base[site + 1:]

    left, right = edit("+"), edit("-")
    seen = set()
    first = [None] * len(base)
    while (left, right) not in seen:
        tick = len(seen)
        seen.add((left, right))
        for i, (a, b) in enumerate(zip(left, right)):
            if first[i] is None and a != b:
                first[i] = tick
        left, right = advance(left), advance(right)
    return tuple(first)


def verify():
    cell = Cell()
    nodes = tuple(n for n in cell.nodes if n != CENTER)
    bases = [tuple(b[n] for n in nodes) for b in fixed_backgrounds(cell)]

    @lru_cache(None)
    def advance(word):
        state = dict(zip(nodes, word))
        state[CENTER] = "0"
        new = step(cell, state)
        return "".join(new[n] for n in nodes)

    columns = [[first_differences("".join(b), i, advance) for b in bases]
               for i in range(len(nodes))]
    labels = [min(b, tuple(negate(v) for v in b)) for b in bases]
    require(len(bases) == 61 and len(set(labels)) == 31, "Background classes")
    witness = [nodes.index(n) for n in ("E:+:ab", "X:ac")]
    for limit, expected in ((1, (8, 22, 0)), (2, (27, 31, 48)), (None, (28, 31, 60))):
        capped = [[tuple(t if limit is None or t is None or t <= limit else None for t in row)
                   for row in col] for col in columns]
        pair_scores = [len(set(zip(a, b))) for a, b in combinations(capped, 2)]
        result = max(len(set(col)) for col in capped), max(pair_scores), pair_scores.count(31)
        require(result == expected, "Timing readout")
        if limit == 2:
            mapping = set(zip(capped[witness[0]], capped[witness[1]], labels))
            require(len(mapping) == len(set(zip(capped[witness[0]], capped[witness[1]]))) == 31,
                    "Explicit two-site decoder")
        print("Time limit, best single, best pair, complete pairs:", limit, *result)
    opposites = [nodes.index(cell.opposite[n]) for n in nodes]
    restricted = Counter(tuple(col[k][j] for col, j in zip(columns, opposites))
                         for k in range(len(bases)))
    require(len(restricted) == 5 and restricted[(None,) * len(nodes)] == 54, "Antipodal readout")
    print("Antipodal timing classes: 5; all-silent backgrounds: 54.")


if __name__ == "__main__":
    verify()
