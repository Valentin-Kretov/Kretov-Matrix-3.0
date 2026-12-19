"""One-site defect trajectories in Valentin Alexandrovich Kretov's shell.

From the project root run python -m validation.verify_free_defects
with assertions enabled. Requires NumPy and the existing model modules.
The full-state check of the collision does not depend on the census.
"""
from collections import Counter
from functools import lru_cache, reduce
from itertools import permutations

import numpy as np

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, add, negate, sign, subtract
from validation.verify_full_shell_dynamics import transition_table
from validation.verify_tetrahedral_routes import shortest

CELL = Cell()
SHELL = tuple(n for n in CELL.nodes if n != CENTER)
NEIGHBORS = {p: sorted(CELL.adjacency[p] - {CENTER}) for p in SHELL}


def decode_address(address, nodes):
    word = {}
    for node in reversed(nodes):
        address, digit = divmod(address, len(DIGITS))
        word[node] = DIGITS[digit]
    assert address == 0
    return word


def fixed_fields():
    edges = sorted(CELL.layers["edges"])
    other = sorted(set(SHELL) - set(edges))
    g = transition_table(CELL, edges, other)
    f = transition_table(CELL, other, edges)
    for i in np.flatnonzero(f[g] == np.arange(len(g))):
        yield {CENTER: "0", **decode_address(int(i), edges),
               **decode_address(int(g[i]), other)}


@lru_cache(None)
def adjusted_value(neighbor_sum, original, replacement):
    change = subtract(replacement, original)
    return negate(sign(add(neighbor_sum, change)))


def transitions(base):
    totals = {q: reduce(add, (base[n] for n in NEIGHBORS[q]), "0") for q in SHELL}
    assert all(negate(sign(totals[q])) == base[q] for q in SHELL)
    following = {}
    for p in SHELL:
        for replacement in DIGITS:
            if base[p] == replacement:
                continue
            changed = []
            for q in NEIGHBORS[p]:
                val = adjusted_value(totals[q], base[p], replacement)
                if val != base[q]:
                    changed.append((q, val))
            following[p, replacement] = tuple(changed)
    return following


def track(following, start):
    path = []
    event = start
    while event not in path:
        path.append(event)
        outgoing = following[event]
        if len(outgoing) != 1:
            return path, "spread" if outgoing else "gone"
        event, = outgoing
    return path, "cycle"


def census(fields):
    full, balanced = Counter(), Counter()
    backgrounds = balanced_backgrounds = 0
    for base in fields:
        backgrounds += 1
        symmetric = all(base[CELL.opposite[p]] == negate(base[p]) for p in SHELL)
        balanced_backgrounds += symmetric
        following = transitions(base)
        for start in following:
            path, end = track(following, start)
            key = len(path), len({p for p, _ in path}), end
            if end == "cycle":
                loop_start = path.index(following[path[-1]][0])
                assert len(path) - loop_start == 2
            full[key] += 1
            if symmetric:
                balanced[key] += 1
    assert (backgrounds, balanced_backgrounds) == (2391, 61)
    assert sum(full.values()) == 52 * backgrounds
    assert sum(balanced.values()) == 52 * balanced_backgrounds
    assert sum(n for (_, _, end), n in full.items() if end == "cycle") == 7776
    assert all(end != "cycle" for _, _, end in balanced)
    assert max(distinct for _, distinct, _ in full) == 4
    assert max(distinct for _, distinct, _ in balanced) == 3
    assert max(ticks for ticks, _, _ in balanced) == 4
    print("Fixed table:", backgrounds, "fields,", sum(full.values()), "single-site edits.")
    print("Persistent point launches on fixed fields: 7776, including zero on balanced fields.")


def impose_pair(state, node, value):
    state[node] = value
    state[CELL.opposite[node]] = negate(value)


def support(state, background):
    return {n for n in SHELL if state[n] != background[n]}


def witness():
    vacuum = dict.fromkeys(CELL.nodes, "0")
    distances = {n: shortest(CELL, n, set(SHELL))[0] for n in SHELL}
    placements = set()
    for perm in permutations("abcd"):
        labels = dict(zip("abcd", perm))

        def rename(node):
            prefix, word = node.rsplit(":", 1)
            return prefix + ":" + "".join(sorted(labels[c] for c in word))

        clock, source = rename("X:ac"), rename("X:ab")
        placements.add((clock, source))
        p, q = rename("E:-:ab"), rename("E:-:cd")
        vertex_p, vertex_q, contact = map(rename, ("V:-:b", "V:-:c", "E:-:bc"))
        for orientation in "+-":
            base = vacuum.copy()
            for tick in range(7):
                ref = "+0-0"[tick % 4]
                impose_pair(base, clock, ref if orientation == "+" else negate(ref))
                if tick >= 5:
                    impose_pair(base, source, orientation)
                base = step(CELL, base)
            assert base[p] == negate(base[q]) and base[p] != "0"
            assert step(CELL, base) != base and step(CELL, step(CELL, base)) == base
            single_p, single_q = base | {p:"0"}, base | {q:"0"}
            paired = base | {p:"0", q:"0"}
            weak_vacuum = vacuum | {p:negate(base[p]), q:negate(base[q])}
            strong_p = base | {p:negate(base[p])}
            strong_q = base | {q:negate(base[q])}
            assert len(support(step(CELL, strong_p), step(CELL, base))) == 3
            assert len(support(step(CELL, strong_q), step(CELL, base))) == 3
            for t, (x, y) in enumerate(((p,q), (vertex_p,vertex_q), (contact,contact))):
                assert support(single_p, base) == {x} and support(single_q, base) == {y}
                assert distances[x][y] == (4,2,0)[t]
                if x != y:
                    assert paired == base | {x:single_p[x], y:single_q[y]}
                else:
                    assert paired == base and base[x] == "0"
                    assert single_p[x] != "0" and single_p[x] == negate(single_q[x])
                assert len(support(weak_vacuum, vacuum)) == (2,6,4)[t]
                base, single_p, single_q, paired, weak_vacuum = (
                    step(CELL, st) for st in (base, single_p, single_q, paired, weak_vacuum))
            assert len(support(single_p, base)) == len(support(single_q, base)) == 3
    assert len(placements) == 24
    print("Collision verified on 24 placements and both global sign orientations.")


def minimum_peak(base, fields):
    edges = CELL.layers["edges"]
    rest = set(SHELL) - set(edges)
    widths = Counter()
    witnesses = {}
    for field in fields:
        if field == base:
            continue
        width = (sum(base[n] != field[n] for n in edges),
                 sum(base[n] != field[n] for n in rest))
        widths[width] += 1
        witnesses[width] = field
    peak = min(max(width) for width in widths)
    minima = {}
    for width, n_fields in widths.items():
        if max(width) != peak:
            continue
        field = witnesses[width]
        initial = base | {n:field[n] for n in edges}
        later = step(CELL, initial)
        assert later == base | {n:field[n] for n in rest}
        assert step(CELL, later) == initial
        assert (len(support(initial, base)), len(support(later, base))) == width
        minima[width] = n_fields
    return peak, minima


def verify_widths(fields):
    vacuum = dict.fromkeys(CELL.nodes, "0")
    prepared = vacuum.copy()
    for _ in range(2):
        impose_pair(prepared, "X:ab", "+")
        prepared = step(CELL, prepared)
    for _ in range(4):
        prepared = step(CELL, prepared)
    assert step(CELL, prepared) == prepared
    balanced = [f for f in fields if all(f[p] == negate(f[CELL.opposite[p]]) for p in SHELL)]
    assert minimum_peak(vacuum, fields) == (6, {(6,6):120})
    assert minimum_peak(prepared, fields) == (3, {(3,3):16})
    assert minimum_peak(vacuum, balanced) == (8, {(8,8):12})
    assert minimum_peak(prepared, balanced) == (6, {(4,6):4})
    print("Smallest recurrent defects, vacuum / two-write stationary field: 6 / 3.")
    print("When the perturbed shell also preserves antipodal balance: 8 / 6.")


if __name__ == "__main__":
    fields = list(fixed_fields())
    witness()
    census(fields)
    verify_widths(fields)
