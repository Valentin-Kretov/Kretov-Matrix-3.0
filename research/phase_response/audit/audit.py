from itertools import product
from functools import reduce, lru_cache
from collections import Counter
from fractions import Fraction as F
from random import Random
from geometry.cell import Cell, CENTER
from ternary.engine import add, sign, negate
from dynamics.ternary_automaton import step
from fractal.recursive_cell import build
from validation.active_center.verify_class_operator import check
import csv

if not __debug__:
    raise RuntimeError("Enable assertions")
c = Cell()
g = c.adjacency


def edges(G):
    return [(u, v) for u in G for v in G[u] if u < v]


def grid(n, wrap=True):
    G = {u: set() for u in product(range(n), repeat=3)}
    for u in G:
        for i in range(3):
            v = list(u)
            v[i] = (v[i] + 1) % n
            v = tuple(v)
            if wrap or v[i]:
                G[u].add(v)
                G[v].add(u)
    return G


def square(G):
    return {
        (u, v): {(w, v) for w in G[u]} | {(u, w) for w in G[v]}
        for u, v in product(G, repeat=2)
    }


@lru_cache(None)
def total(a, b):
    return add(a, b)


def update(G, s, mode, center=None):
    if mode == "core" and G is g:
        return step(c, s)
    r = {}
    for u, ns in G.items():
        a = sign(reduce(total, (s[v] for v in ns), "0"))
        if mode == "core" or (mode == "lift" and not u[1].startswith("X:")):
            a = negate(a)
        if mode in ("wall", "hold") and s[u] != "0" and a == negate(s[u]):
            a = "0"
        elif mode == "hold" and a == "0":
            a = s[u]
        r[u] = "0" if u == center else a
    return r


def stats(E, s):
    h = Counter(s.values())
    return (
        h["+"],
        h["0"],
        h["-"],
        sum(s[u] != s[v] for u, v in E),
        sum({s[u], s[v]} == {"+", "-"} for u, v in E),
    )


out = open("walls.csv", "w", newline="")
wr = csv.writer(out)
wr.writerow("graph seed mode N M t plus zero minus unequal opposite".split())


def run(name, G, start, s, mode, center=None, limit=64):
    E = edges(G)
    seen = {}
    hist = []
    for t in range(limit + 1):
        key = tuple(s[u] for u in G)
        z = stats(E, s)
        hist.append(z)
        wr.writerow([name, start, mode, len(G), len(E), t, *z])
        if key in seen:
            print(name, start, mode, "pre/T", seen[key], t - seen[key], "counts/U/O", z)
            return hist, seen[key], t - seen[key]
        seen[key] = t
        s = update(G, s, mode, center)
    raise AssertionError((name, start, mode))


def slab(G, n, w):
    m = n // 2
    return {u: "0" if abs(u[0] - m) <= w else "+" if u[0] > m else "-" for u in G}


def patch(G, n, d):
    m = n // 2
    return {
        (x, y, z): (
            ("+" if x > m else "-")
            if abs(x - m) == d and max(abs(y - m), abs(z - m)) <= 1
            else "0"
        )
        for x, y, z in G
    }


for n in (3, 9, 27):
    G = grid(n)
    for w in ([0] if n == 3 else [0, 1]):
        s = slab(G, n, w)
        h, a, p = run("torus" + str(n), G, "slab" + str(w), s, "wall")
        assert (
            (a, p) == (w, 1)
            and h[-1][1] == n * n
            and h[0][1] == (2 * w + 1) * n * n
            and h[0][-1] == n * n
        )
    if n > 3:
        s = slab(G, n, 0)
        for u in G:
            if u[0] == 0:
                s[u] = "0"
        h, a, p = run("torus" + str(n), G, "two", s, "wall")
        assert (a, p) == (0, 1) and h[0][1] == 2 * n * n and h[0][-1] == 0
    for d in sorted({1, n // 2, max(1, n // 4)}):
        for mode in ("wall", "hold"):
            run("torus" + str(n), G, "patch" + str(d), patch(G, n, d), mode)
G = grid(3, False)
assert len(edges(G)) == 54
for mode in ("wall", "core"):
    run("open54", G, "slab", slab(G, 3, 0), mode, (1, 1, 1))
R = build("+-")
assert (len(R), len(edges(R))) == (703, 1350) and len(R) % 9
assert len(edges(g)) == 50
S = square(g)
assert (len(S), len(edges(S))) == (729, 2700)
for label, G, C in [
    ("cell", g, CENTER),
    ("square", S, (CENTER, CENTER)),
    ("shared", R, ()),
]:
    for typ in ["vertex", "pole", "port"]:

        def seed(v):
            if typ == "pole":
                return c.polarity[v]
            u = c.layers["vertices" if typ == "vertex" else "intersections"][0]
            return "+" if v == u else "-" if v == c.opposite[u] else "0"

        s = {u: seed(u if G is g else u[0] if u else CENTER) for u in G}
        for mode in ("core", "wall"):
            run(label, G, typ, s, mode, C)
# Reproduce A/B ownership and sign convention in ensemble_probe.scalar_check.
from validation.active_center.ensemble_probe import ptr
from collections import defaultdict

for n in (4, 6):
    L = defaultdict(set)

    def site(z, u):
        y, v = ptr(z, u)
        return tuple(a % n for a in y), v

    for z in product(range(n), repeat=3):
        for u in g:
            L[site(z, u)].update(site(z, v) for v in g[u])
    assert len(L) == 24 * n**3 and len(edges(L)) == 50 * n**3
    for mode in ("lift", "wall"):
        s = {
            (z, u): (
                ("+" if z[0] == 1 else "-")
                if u == CENTER
                and z[0] in (1, n - 1)
                and max(abs(z[j] - n // 2) for j in (1, 2)) <= 1
                else "0"
            )
            for z, u in L
        }
        run("AB" + str(n), L, "centers", s, mode, limit=100)
out.flush()
check()
E = edges(g)
rng = Random(2703)
for mode in ("core", "wall"):
    H = Counter()
    for i in range(20):
        s = {u: "0" if u == CENTER else rng.choice("-0+") for u in g}
        seen = {}
        counts = []
        while tuple(s[u] for u in g) not in seen:
            seen[tuple(s[u] for u in g)] = len(counts)
            counts.append(stats(E, s)[-2:])
            s = update(g, s, mode, CENTER)
            assert len(counts) < 100
        cycle = counts[seen[tuple(s[u] for u in g)] :]
        H[len(cycle), *(F(sum(x), 50 * len(cycle)) for x in zip(*cycle))] += 1
    print(mode, "T,U,O:frequency", sorted(H.items()))
    assert sum(H.values()) == 20
for f in (F(5, 27), F(2, 9), F(15, 27)):
    assert (50 * f).denominator != 1
z = dict.fromkeys(g, "0")
v = dict.fromkeys(g, "+")
v[CENTER] = "0"
assert step(c, z) == z and step(c, step(c, v)) == v and step(c, v) != v
assert stats(E, v)[-2:] == (14, 0)
assert stats(E, z)[-2:] == (0, 0)
out.close()
with open("walls.csv") as table:
    rows = list(csv.DictReader(table))


def verify(graph, seed, mode, a, p, expected):
    rr = [r for r in rows if (r["graph"], r["seed"], r["mode"]) == (graph, seed, mode)]
    assert len(rr) == a + p + 1
    for i, z in enumerate(expected):
        assert (
            tuple(
                int(rr[a + i][k])
                for k in ("plus", "zero", "minus", "unequal", "opposite")
            )
            == z
        )


for n, d, t in [(3, 1, 0), (9, 1, 9), (9, 2, 8), (9, 4, 9), (27, 6, 31)]:
    k = n * n
    v = k * (n // 2)
    for mode in ("wall", "hold"):
        verify("torus" + str(n), "patch" + str(d), mode, t, 1, [(v, k, v, 3 * k, k)])
verify("open54", "slab", "wall", 0, 1, [(9, 9, 9, 18, 0)])
verify("cell", "pole", "core", 0, 2, [(10, 7, 10, 20, 0)] * 2)
verify("cell", "pole", "wall", 0, 1, [(10, 7, 10, 20, 0)])
verify("cell", "vertex", "core", 3, 2, [(6, 15, 6, 36, 0), (4, 19, 4, 32, 0)])
verify("square", "pole", "wall", 0, 1, [(270, 189, 270, 540, 0)])
verify("square", "vertex", "wall", 3, 1, [(351, 27, 351, 540, 162)])
verify("square", "port", "wall", 2, 1, [(189, 351, 189, 702, 0)])
verify(
    "AB4", "centers", "lift", 6, 2, [(272, 992, 272, 1984, 0), (304, 928, 304, 2624, 0)]
)
verify(
    "AB6",
    "centers",
    "lift",
    12,
    2,
    [(1080, 3024, 1080, 8064, 0), (984, 3216, 984, 8352, 0)],
)
verify(
    "AB6",
    "centers",
    "wall",
    12,
    2,
    [(1080, 3024, 1080, 8064, 0), (1116, 2952, 1116, 9936, 0)],
)
print("PASS")
