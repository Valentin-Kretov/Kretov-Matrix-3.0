"""Independent bit-mask component search for the pinned-center case."""

from geometry.cell import Cell, CENTER
from itertools import combinations

if not __debug__:
    raise RuntimeError("Enable assertions")
c = Cell()
n = c.nodes
assert n[0] == CENTER
full = (1 << 27) - 1
adj = {1 << i: sum(1 << n.index(v) for v in c.adjacency[u]) for i, u in enumerate(n)}


def bits(x):
    while x:
        b = x & -x
        yield b
        x -= b


for k in (1, 3, 5, 7):
    valid = 0
    ok = []
    for cut in combinations(list(adj)[1:], k - 1):
        z = 1 + sum(cut)
        live = remaining = full ^ z
        choices = [0]
        while remaining:
            front = remaining & -remaining
            group = 0
            while front:
                remaining ^= front
                group |= front
                following = 0
                for bit in bits(front):
                    following |= adj[bit]
                front = following & remaining
            choices += [x | group for x in choices]
        for positive in choices:
            if 2 * positive.bit_count() != 27 - k:
                continue
            valid += 1
            neg = live ^ positive
            if all(adj[i] & live for i in bits(live)) and all(
                (adj[i] & positive).bit_count() == (adj[i] & neg).bit_count()
                for i in cut
            ):
                ok.append((z, positive))
    print(k, valid, len(ok))
    assert (valid, len(ok)) == ((442, 2) if k == 7 else (0, 0))
for z, p in ok:
    assert {n[b.bit_length() - 1] for b in bits(z)} == {
        CENTER,
        *c.layers["intersections"],
    }
    assert len({c.polarity[n[b.bit_length() - 1]] for b in bits(p)}) == 1
    assert (adj[1] & p).bit_count() == (adj[1] & (full ^ z ^ p)).bit_count() == 4
print("PASS independent")
