from itertools import combinations
from geometry.cell import Cell, CENTER
from dynamics.ternary_automaton import step
from ternary.engine import negate

if not __debug__:
    raise RuntimeError("Enable assertions")
c = Cell()
G = c.adjacency


def components(cut):
    pool = set(G) - set(cut)
    parts = []
    while pool:
        todo = [pool.pop()]
        part = set(todo)
        while todo:
            new = G[todo.pop()] & pool
            part.update(new)
            pool -= new
            todo.extend(new)
        parts.append(part)
    return parts


valid = stable = anti = 0
keep = []
for k in (1, 3, 5, 7):
    n = 0
    ex = None
    for cut in combinations(c.nodes, k):
        parts = components(cut)
        sizes = {0}
        for p in parts:
            sizes |= {i + len(p) for i in sizes}
        if (27 - k) // 2 in sizes:
            n += 1
            ex = cut
            if CENTER not in cut:
                continue
            for mask in range(1, 1 << len(parts), 2):
                plus = set().union(*(p for i, p in enumerate(parts) if mask >> i & 1))
                if len(plus) != 10:
                    continue
                valid += 1
                state = {u: "0" if u in cut else "+" if u in plus else "-" for u in G}
                assert not any(
                    state[u] + state[v] in ("+-", "-+") for u in G for v in G[u]
                )
                if all(state[c.opposite[u]] == negate(state[u]) for u in G):
                    anti += 1
                if step(c, state) == {u: negate(v) for u, v in state.items()}:
                    stable += 1
                    keep.append(cut)
    print(k, n, ex, flush=True)
    assert n == {1: 0, 3: 0, 5: 0, 7: 211}[k]
print("center included, anti, sign flip", valid, anti, stable, keep[:2])
B = {CENTER, *c.layers["intersections"]}
P = components(B)
assert len(P) == 2 and sorted(map(len, P)) == [10, 10]
assert all({c.polarity[v] for v in p} in ({"+"}, {"-"}) for p in P)
assert all(G[x] & P[0] and G[x] & P[1] for x in B)
s = c.polarity.copy()
assert step(c, s) == {u: negate(v) for u, v in s.items()} and step(c, step(c, s)) == s
print("PASS pole")
assert (valid, anti, stable) == (221, 59, 1) and set(keep[0]) == B
