"""Run from the root with python -m validation.verify_uniform_cycle_faults."""
from collections import Counter
from itertools import combinations, product

import numpy as np

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from validation.verify_full_shell_dynamics import transition_table


def smallest_panels(records):
    # A panel must intersect the differing addresses of every pair of records.
    differences = {sum(1 << i for i, (a, b) in enumerate(zip(left, right)) if a != b)
                   for left, right in combinations(records, 2)}
    assert 0 not in differences
    required = []
    for mask in sorted(differences, key=lambda x: (x.bit_count(), x)):
        if not any(mask & prior == prior for prior in required):
            required.append(mask)

    best = len(records[0])
    panels = set()

    def search(panel):
        nonlocal best
        size = panel.bit_count()
        pending = next((mask for mask in required if not panel & mask), 0)
        if not pending:
            if size < best:
                best = size
                panels.clear()
            if size == best:
                panels.add(panel)
        elif size < best:
            while pending:
                address = pending & -pending
                search(panel | address)
                pending ^= address

    search(0)
    return best, panels


def verify_face_readout(cell, nodes, triangles):
    records = []
    for flipped in [frozenset(), *triangles]:
        initial = {v: "-" if v in flipped else "+" for v in nodes}
        initial[CENTER] = "0"
        first = step(cell, initial)
        second = step(cell, first)
        assert first != second and step(cell, second) == first
        for a, b in ((first, second), (second, first)):
            records.append(tuple((a[v], b[v]) for v in nodes))
    snapshots = [tuple(a for a, _ in word) for word in records]
    assert len(set(snapshots)) == len(records) == 34
    example = {"V:-:a", "V:+:a", "X:ab", "X:bc"}
    example_mask = sum(1 << i for i, v in enumerate(nodes) if v in example)
    for ticks, words, expected in ((1, snapshots, (10, 27648)), (2, records, (4, 204))):
        size, panels = smallest_panels(words)
        assert (size, len(panels)) == expected
        if ticks == 2:
            assert example_mask in panels
        print(f"{ticks} tick(s): minimum {size} addresses; {len(panels)} optimal panels")


def main():
    cell = Cell()
    edges = sorted(cell.layers["edges"])
    rest = sorted(set(cell.nodes) - {CENTER} - set(edges))
    nodes = edges + rest
    g = transition_table(cell, edges, rest)
    f = transition_table(cell, rest, edges)
    triangles = set()
    for pole, face in product("+-", combinations("abcd", 3)):
        triangles.add(frozenset(f"V:{pole}:{v}" for v in face))
        triangles.add(frozenset(f"E:{pole}:{a}{b}" for a, b in combinations(face, 2)))

    for k in (1, 2, 3):
        cases = [(sites, edits) for sites in combinations(range(len(nodes)), k)
                 for edits in product((1, 2), repeat=k)]
        # Word indices order the trits as minus, zero, plus.
        e = np.array([len(g)-1-sum(d*3**(len(edges)-1-i)
                      for i,d in zip(sites, edits) if i < len(edges))
                      for sites, edits in cases])
        r = np.array([len(f)-1-sum(d*3**(len(nodes)-1-i)
                      for i,d in zip(sites, edits) if i >= len(edges))
                      for sites, edits in cases])
        first = np.full(len(cases), -1)
        for t in range(19):  # Exact global bound on first entry to a periodic orbit.
            uniform = ((e == 0) & (r == 0)) | ((e == len(g)-1) & (r == len(f)-1))
            first[(first < 0) & uniform] = t
            e, r = f[r], g[e]
        lost = set()
        for i in np.flatnonzero(first < 0):
            sites, edits = cases[i]
            assert all(d == 2 for d in edits)
            lost.add(frozenset(nodes[j] for j in sites))
        assert lost == (triangles if k == 3 else set())
        assert first.max() == (2, 3, 5)[k-1]
        print(k, "edits; first return tick (-1 means never):", sorted(Counter(first).items()))

    verify_face_readout(cell, nodes, triangles)


if __name__ == "__main__":
    main()
