"""One lattice, two stationary backgrounds, one identical perturbation.

Kretov Matrix 3.0 by Valentin Alexandrovich Kretov. Place this file in the
project root and run python verify_continuum_front.py with assertions enabled.
Uses geometry/cell.py and ternary/engine.py. The added periodic identifications
are defined below. The center is pinned, so its zero summand can be omitted.
Host integers index sites/steps and report distances; state updates use the
native balanced ternary functions. No parameters are estimated from data.
"""
from functools import lru_cache, reduce
from itertools import product

from geometry.cell import CENTER, Cell
from ternary.engine import add, negate, sign

SIDE = 19
RADII = (1, 2, 4, 8)
TICKS = 60
CELL = Cell()
PORTS = tuple(CELL.layers["intersections"])
FORWARD = tuple(p for p in PORTS if p < CELL.opposite[p])
PRIVATE = tuple(CELL.layers["vertices"] + CELL.layers["edges"])
SITES = PRIVATE + FORWARD
OFFSETS = {site: i for i, site in enumerate(SITES)}


def site_index(pos, site):
    """Own positive-side ports; a negative-side port is owned by a neighbor."""
    if site not in OFFSETS:
        site = CELL.opposite[site]
        axis = FORWARD.index(site)
        neighbor = list(pos)
        neighbor[axis] = (neighbor[axis] - 1) % SIDE
        pos = neighbor
    x, y, z = pos
    return ((x * SIDE + y) * SIDE + z) * len(SITES) + OFFSETS[site]


def assemble():
    positions = list(product(range(SIDE), repeat=3))
    graph = [[] for _ in range(len(positions) * len(SITES))]
    faces = []
    for pos in positions:
        local = {u: site_index(pos, u) for u in PRIVATE + PORTS}
        for u, i in local.items():
            graph[i].extend(local[v] for v in CELL.adjacency[u] if v != CENTER)
        faces.append(tuple(local[p] for p in PORTS))
    assert all(len(v) == len(set(v)) for v in graph)
    assert all(i in graph[j] for i, ns in enumerate(graph) for j in ns)
    return positions, graph, faces


@lru_cache(maxsize=None)
def updated(neighbors):
    return negate(sign(reduce(add, neighbors, "0")))


def step(graph, field):
    return [updated(tuple(field[j] for j in neighbors)) for neighbors in graph]


def polarized_value(site):
    if site in PORTS:
        return "0"
    kind, pole, _ = site.split(":")
    return pole if kind == "V" else negate(pole)


def zero_port_contributions(local):
    return all(reduce(add, (local[v] for v in CELL.adjacency[p] if v != CENTER), "0") == "0"
               for p in PORTS)


def travel(delta):
    """Predicted first tick in the six ports of the target cell."""
    steps = sum(abs(x) for x in delta)
    if not steps:
        return 0
    dominant = max(abs(x) for x in delta)
    straight = max(0, 2 * dominant - steps - 1)
    return 4 * (steps - 1) + 2 * straight


def check():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    positions, graph, faces = assemble()
    quiet = ["0"] * len(graph)
    polarized = [polarized_value(site) for pos in positions for site in SITES]
    for local in ({u: "0" for u in CELL.nodes},
                  {u: polarized_value(u) for u in PRIVATE + PORTS}):
        assert zero_port_contributions(local)
    assert step(graph, quiet) == quiet
    assert step(graph, polarized) == polarized

    trial = quiet.copy()
    shielded = polarized.copy()
    for port in faces[0]:
        trial[port] = shielded[port] = "+"
    assert step(graph, shielded) == polarized

    first = [None] * len(positions)
    for tick in range(TICKS + 1):
        for i, ports in enumerate(faces):
            if first[i] is None and any(trial[j] != "0" for j in ports):
                first[i] = tick
        if tick < TICKS:
            trial = step(graph, trial)

    measured = dict(zip(positions, first))
    for pos, seen in measured.items():
        shortest = [min(x, SIDE-x) for x in pos]
        prediction = travel(shortest)
        assert seen == (prediction if prediction <= TICKS else None), (pos, seen, prediction)
    print("Origin: six ports receive + simultaneously. All 19^3 target cells checked through tick 60.")
    print("n   axis (n,0,0)   face diagonal (n,n,0)")
    for n in RADII:
        print(n, measured[(n,0,0)], measured[(n,n,0)], sep="   ")
    print("Polarized background: the entire signed field returns to its control at tick 1.")
    print("Both unperturbed backgrounds have zero density of opposed nonzero cell inputs.")


if __name__ == "__main__":
    check()
