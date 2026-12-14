"""Run from the root with python -m validation.verify_full_shell_dynamics."""
from functools import reduce
from itertools import product

import numpy as np

from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, add, negate, sign


def transition_table(cell, inputs, outputs):
    """Index all input words. Actual local trit updates use the native engine."""
    maps = []
    for node in outputs:
        neighbors = sorted(cell.adjacency[node] - {CENTER})
        places = [3 ** (len(inputs) - 1 - inputs.index(v)) for v in neighbors]
        values = [DIGITS.index(sign(negate(reduce(add, word, "0"))))
                  for word in product(DIGITS, repeat=len(places))]
        maps.append((places, np.array(values, dtype=np.int32).reshape((3,) * len(places))))
    table = np.empty(3 ** len(inputs), dtype=np.int32)
    for start in range(0, len(table), 65536):
        block = table[start:start + 65536]
        ids = np.arange(start, start + len(block), dtype=np.int32)
        block.fill(0)
        for places, lookup in maps:
            block *= 3
            block += lookup[tuple((ids // p) % 3 for p in places)]
    return table


def main():
    cell = Cell()
    edges = sorted(cell.layers["edges"])
    rest = sorted(set(cell.nodes) - set(edges) - {CENTER})
    g = transition_table(cell, edges, rest)
    f = transition_table(cell, rest, edges)
    edge_ids = np.arange(len(g), dtype=np.int32)
    twice = f[g]
    ready_e = twice == edge_ids
    ready_r = g[f] == np.arange(len(f))
    fixed = int(ready_e.sum())
    assert fixed == int(ready_r.sum()) == 2391
    cycles = fixed * (fixed - 1) // 2

    total = len(g) * len(f)
    counts = [fixed * fixed]
    while counts[-1] < total:
        ready_e, ready_r = ready_r[g], ready_e[f]
        covered = int(ready_e.sum()) * int(ready_r.sum())
        assert covered > counts[-1], "coverage stalled"
        counts.append(covered)
    bound = len(counts) - 1
    last_entries = counts[-1] - counts[-2]
    assert (bound, last_entries) == (18, 255091680)

    # Label each half by the edge component of its eventual fixed background.
    labels = edge_ids
    for _ in range((bound + 1) // 2):
        labels = twice[labels]
    assert np.array_equal(twice[labels], labels)
    e_sizes = np.bincount(labels, minlength=len(g))
    r_sizes = np.bincount(labels[f], minlength=len(g))
    stationary_basin = int(e_sizes @ r_sizes)
    zero_id = (len(g) - 1) // 2
    zero_sizes = int(e_sizes[zero_id]), int(r_sizes[zero_id])
    assert zero_sizes == (7, 13)
    assert (cycles, stationary_basin, total - stationary_basin) == (
        2857245, 468038123339, 2073827704990)
    print("Fixed states and two-cycles:", fixed, cycles)
    print("Fixed and two-cycle basins:", stationary_basin, total - stationary_basin)
    print("Maximum entry time and number attaining it:", bound, last_entries)
    print("Zero-state basin:", zero_sizes[0] * zero_sizes[1])


if __name__ == "__main__":
    main()
