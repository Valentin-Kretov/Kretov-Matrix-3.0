"""Open cubic nearest-neighbor lattice. Coordinates are balanced trits."""
from itertools import product

CENTER = (0, 0, 0)
SITES = tuple(product((-1, 0, 1), repeat=3))


def distance(u, v):
    return sum(abs(x - y) for x, y in zip(u, v))


ADJACENCY = {u: frozenset(v for v in SITES if distance(u, v) == 1) for u in SITES}


def laplacian(field):
    return {u: sum(field[u] - field[v] for v in neighbors)
            for u, neighbors in ADJACENCY.items()}
