"""Run from the root with python -m validation.verify_uniform_cycle_faults."""
from collections import Counter
from itertools import combinations, product

import numpy as np

from geometry.cell import CENTER, Cell
from validation.verify_full_shell_dynamics import transition_table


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


if __name__ == "__main__":
    main()
