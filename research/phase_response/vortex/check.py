"""A/B periodic lift. Coordinates count cells. No angular input."""

from collections import Counter
from itertools import product
from functools import reduce, lru_cache
import numpy as np
from validation.active_center.ensemble_probe import ptr, axis
from geometry.cell import Cell, CENTER
from ternary.engine import add, negate, sign

if not __debug__:
    raise RuntimeError("Assertions required")
cell = Cell()


@lru_cache(None)
def total(x, y):
    return add(x, y)


def sg(values):
    return sign(reduce(total, values, "0"))


def setup(L):
    def site(z, u):
        y, p = ptr(z, u)
        return tuple(a % L for a in y), p

    graph = {}
    state = {}
    loc = {}
    for z in product(range(L), repeat=3):
        for u in cell.nodes:
            key = site(z, u)
            loc[z, u] = key
            graph.setdefault(key, set()).update(site(z, v) for v in cell.adjacency[u])
            state[key] = cell.polarity[u]
    assert len(graph) == 24 * L**3 and sum(map(len, graph.values())) == 100 * L**3
    return graph, state, loc


def tick(G, s, mixed=True):
    return {
        u: (
            sg(s[v] for v in ns)
            if mixed and u[1] in axis
            else negate(sg(s[v] for v in ns))
        )
        for u, ns in G.items()
    }


def start(s, loc, reverse=False):
    s = s.copy()
    for i, v in enumerate("+-"):
        s[(i, 0, 0), CENTER] = v
        s[loc[(0, i, 0), ("X:bc" if i else "X:ad")]] = v if reverse else negate(v)
    return s


def section(L, reverse=False):
    x, y, z = np.indices((L,) * 3)
    a = np.where((x > 0) & (x <= L // 2), -1, 1)
    b = np.where((y > 0) & (y <= L // 2), -1, 1)
    return a, -b if reverse else b


def center(s, L):
    return np.array(
        [
            int(s[z, CENTER] == "+") - int(s[z, CENTER] == "-")
            for z in product(range(L), repeat=3)
        ]
    ).reshape((L,) * 3)


def phase(a, b):
    assert np.all(abs(a) == 1) and np.all(abs(b) == 1)
    return np.where(a == 1, np.where(b == 1, 0, 3), np.where(b == 1, 1, 2))


def winds(p, i=0, j=1):
    def inc(v, d):
        x = (np.roll(v, -1, d) - v) % 4
        assert not np.any(x == 2)
        return np.where(x == 3, -1, x)

    u, v = inc(p, i), inc(p, j)
    return (u + np.roll(v, -1, i) - np.roll(u, -1, j) - v) // 4


def full(L, reverse=False, control=False):
    G, s, loc = setup(L)
    s = start(s, loc, reverse)
    T = 3 * L - 2
    a, b = section(L, reverse)
    states = []
    seen = {}
    for t in range(T + 9):
        key = "".join(s.values())
        if key in seen:
            break
        seen[key] = t
        states.append(s)
        s = tick(G, s, not control)
    onset = seen[key]
    period = t - onset
    print("L", L, "reverse", reverse, "control", control, "pre/T", onset, period)
    if control:
        assert period == 2
        return
    assert period == 4
    assert len(states) == onset + period
    assert onset == 3 * L - 3

    def get(t):
        return states[t if t < len(states) else onset + (t - onset) % period]

    m = L // 2
    x, y, z = np.indices((L,) * 3)
    dx = np.minimum(x, L - x)
    dy = np.minimum(y, L - y)
    dz = np.minimum(z, L - z)
    for t in range(T + 6):
        r = get(t)
        u = t // 2
        if t % 2:
            d = dx + np.minimum(dy, np.abs(y - 1)) + np.minimum(dz, np.abs(z - 1))
        else:
            d = np.minimum(dx, np.abs(x - 1)) + dy + dz
        pred = (b if t % 2 else a) * (-1) ** u * (d <= u)
        assert np.array_equal(center(r, L), pred)
    for t in range(T, T + 4):
        p = phase(center(get(t), L), center(get(t + 1), L))
        w = winds(p)
        assert Counter(w.flat) == {1: 2 * L, -1: 2 * L, 0: L**3 - 4 * L}
        assert w[0, 0, 0] == (-1 if reverse else 1)
        assert not winds(p, 1, 2).any() and not winds(p, 2, 0).any()
    return G, get(T), get(T + 1), loc


if __name__ == "__main__":
    for L in (4, 6, 8):
        full(L)
        full(L, True)
        full(L, control=True)
