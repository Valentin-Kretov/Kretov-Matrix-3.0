"""No-shift kernel and independent compensator sweep, no floating-point angles."""

from functools import partial
from phase import exact_phase as kernel
from geometry.cell import Cell, CENTER
from phase.exact_phase import residue, OMEGA, ORDER
phase = partial(kernel.phase, shift=False)
operator = partial(kernel.operator, shift=False)
holonomy = partial(kernel.holonomy, shift=False)
from geometry.cell import count
from ternary.engine import add, subtract, multiply, negate
from collections import Counter

if not __debug__:
    raise RuntimeError("Enable assertions")
c = Cell()
V, E, X = [c.layers[k] for k in ("vertices", "edges", "intersections")]
B = set(X) | {CENTER}
ints = [count(range(i)) for i in range(len(c.nodes))]
assert ORDER == count(c.nodes)
assert all(
    residue(add(phase(u, v), phase(c.opposite[u], c.opposite[v]))) == "0"
    for u in c.nodes
    for v in c.adjacency[u]
)
cycles = []
for v in V:
    for e in c.adjacency[v] - {CENTER}:
        (x,) = set(X) & c.adjacency[e]
        cycles.append((CENTER, v, e, x))
assert len(cycles) == 24
for on in (False, True):
    M = operator(c, on)
    h = Counter(holonomy(c, l, on) for l in cycles)
    assert h == ({OMEGA: 12, residue(negate(OMEGA)): 12} if on else {"0": 24})
    assert all(
        residue(add(holonomy(c, l, on), holonomy(c, tuple(map(c.opposite.get, l)), on)))
        == "0"
        for l in cycles
    )
    print("omega", on, "loops", h, "pair sum 0")

    # Basis for equal amplitudes within each class, testing lambda 1 and 6.
    # zeta**t denotes a unit complex phase. Each row has <=2 distinct
    # exponents after collecting terms. For odd order opposite roots cannot occur.
    def entry(u, v, d):
        a, k = M[u, v]
        if u == CENTER and v in V and c.polarity[v] == "+":
            k = add(k, d)
        if v == CENTER and u in V and c.polarity[u] == "+":
            k = subtract(k, d)
        return a, residue(k)

    for lam, ampv, ampe in [("+", "+", "+"), ("+-0", "-0", "+-")]:

        def value(v):
            if v in B:
                return "0", "0"
            if v in E:
                return multiply(c.polarity[v], ampe), "0"
            e = next(iter(c.adjacency[v] - {CENTER}))
            return multiply(c.polarity[v], ampv), phase(v, e, on)

        def zero_row(u, d):
            terms = {}
            for v in c.adjacency[u] | {u}:
                a, k = entry(u, v, d)
                b, l = value(v)
                if u == v:
                    a = subtract(a, lam)
                t = residue(add(k, l))
                terms[t] = add(terms.get(t, "0"), multiply(a, b))
            nz = [t for t, val in terms.items() if val != "0"]
            assert len(nz) <= 2
            return not nz

        success = []
        for i, d in enumerate(ints):
            assert all(zero_row(u, d) for u in c.nodes if u != CENTER)
            if zero_row(CENTER, d):
                success.append(i)
        assert success == ([9] if on else [0])
        print("lambda (balanced)", lam, "compensator indices", success)
print("PASS phase")
