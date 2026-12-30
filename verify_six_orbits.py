"""Exact six-coordinate quotient of the open cell for one selected axis."""
from collections import Counter
from itertools import permutations
from geometry.gamma27 import ADJACENCY as GRAPH, laplacian


def verify(axis):
    def group(x):
        return 3*abs(x[axis]) + sum(abs(t) for i,t in enumerate(x) if i != axis)

    sizes = Counter(map(group, GRAPH))
    mass = [sizes[i] for i in range(6)]
    if mass != [1,4,4,2,8,8]:
        raise ValueError(mass)
    rows = {}
    for u, neighbours in GRAPH.items():
        i = group(u)
        counts = Counter(map(group, neighbours))
        row = tuple(counts[j] for j in range(6))
        if row != rows.setdefault(i, row):
            raise ValueError("Partition is not equitable")
    if sum(mass[i]*sum(rows[i]) for i in rows) != 2*54:
        raise ValueError("Bond count")
    for i,j in permutations(range(6),2):
        if mass[i]*rows[i][j] != mass[j]*rows[j][i]:
            raise ValueError("Mass symmetry")

    # Exact equality L S = S L6 on every basis vector, S lifts orbit values.
    for k in rows:
        v = [int(i == k) for i in range(6)]
        lifted = {u: v[group(u)] for u in GRAPH}
        reduced = [sum(n*(v[i]-v[j]) for j,n in enumerate(rows[i])) for i in range(6)]
        if laplacian(lifted) != {u: reduced[group(u)] for u in GRAPH}:
            raise ValueError("Laplacian does not commute with lifting")
    return [rows[i] for i in range(6)]


if __name__ == "__main__":
    if not verify(0) == verify(1) == verify(2):
        raise ValueError("Axis dependence")
    print("Gamma27 PASS | 27 to 6 | 3 axes | all 54 bonds | exact intertwining")
