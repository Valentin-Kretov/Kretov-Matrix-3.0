"""Audit the topology actually built by geometry.cell.Cell."""
from collections import Counter
from itertools import product
from geometry.gamma27 import ADJACENCY, laplacian
from geometry.cell import Cell, CENTER, LABELS, PAIRS, vertex, intersection


def verify():
    if Counter(map(len, ADJACENCY.values())) != {3:8, 4:12, 5:6, 6:1}:
        raise ValueError("Gamma degree counts")
    if sum(map(len, ADJACENCY.values())) != 108:
        raise ValueError("Gamma degree sum")
    for axis in range(3):
        mode = {v: v[axis] for v in ADJACENCY}
        if laplacian(mode) != mode:
            raise ValueError("Gamma coordinate mode")
    cell = Cell()
    a = cell.adjacency
    groups = {node: layer for layer, nodes in cell.layers.items() for node in nodes}
    if len(groups) != 27 or any(u in a[u] or any(u not in a[v] for v in a[u]) for u in a):
        raise ValueError("Expected a simple undirected 27-node cell")
    counts = Counter(tuple(sorted((groups[u], groups[v]))) for u in a for v in a[u] if u < v)
    if counts != {("center","vertices"):8, ("center","intersections"):6,
                  ("edges","vertices"):24, ("edges","intersections"):12}:
        raise ValueError(counts)
    if len(a[CENTER]) != 14 or sum(map(len,a.values())) != 100:
        raise ValueError("Degree sum or center mismatch")

    # X:ab meets the minus ab diagonal and the complementary plus cd diagonal.
    sites = dict(zip(LABELS, ((1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1))))
    edges = set(cell.layers["edges"])
    for pair, sign, label in product(PAIRS, "-+", LABELS):
        u, v = pair
        face = tuple((x+y)//2 for x,y in zip(sites[u],sites[v]))
        corner = tuple((1 if sign == "-" else -1)*x for x in sites[label])
        incident = sum(abs(x-y) for x,y in zip(corner,face)) == 2
        paths = a[vertex(sign,label)] & a[intersection(pair)] & edges
        boundary = ADJACENCY[corner] & ADJACENCY[face]
        if len(paths) != int(incident) or len(boundary) != 2 * len(paths):
            raise ValueError((pair,sign,label))
    print("Matrix PASS | Gamma 54 | incidence 8+6+24+12=50 | 48 corner-face tests")


if __name__ == "__main__":
    verify()
