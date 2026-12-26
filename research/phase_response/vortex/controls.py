from check import *


def ordered(r):
    return tuple(r.values())


def run(L):
    G, s, loc = setup(L)
    base = start(s, loc)
    # Uniform sparse preparation.
    keep = {"V:-:a", "V:+:a", "E:-:ab", "E:+:ab"}
    r = {k: v if k[1] in keep else "0" for k, v in s.items()}
    for t in range(4):
        r = tick(G, r)
    assert r == s
    # Delayed central writes produce the same state as two port writes.
    r = s.copy()
    for i, v in enumerate("+-"):
        r[(i, 0, 0), CENTER] = v
    r = tick(G, r)
    for i, v in enumerate("+-"):
        for z in range(2):
            r[(0, i, z), CENTER] = v
    assert r == tick(G, base)
    # Empty shell
    r = start(dict.fromkeys(s, "0"), loc)
    seen = {}
    for t in range(4 * L + 8):
        key = ordered(r)
        if key in seen:
            break
        seen[key] = t
        r = tick(G, r)
    assert seen[key] == 3 * L - 1 and t - seen[key] == 2
    # Disconnected cells
    D = {}
    v = {}
    for z in product(range(L), repeat=3):
        for u in cell.nodes:
            D[z, u] = {(z, p) for p in cell.adjacency[u]}
            v[z, u] = base[loc[z, u]]
    for _ in range(3 * L + 2):
        v = tick(D, v)
    assert np.count_nonzero(center(v, L)) <= 6
    # Read the total per cell and compare to center
    r = base
    for t in range(4 * L):
        r = tick(G, r)
    h, j = section(L)
    kx = 6 - (
        (np.roll(h, 1, 0) != h).astype(int) + (np.roll(h, -1, 0) != h).astype(int)
    )
    ky = 6 - (
        (np.roll(j, 1, 1) != j).astype(int) + (np.roll(j, -1, 1) != j).astype(int)
    )

    def Q(s):
        def val(x):
            t = 0
            for d in x:
                t = 3 * t + "-0+".index(d) - 1
            return t

        return np.array(
            [
                val(reduce(total, (s[loc[z, u]] for u in cell.nodes), "0"))
                for z in product(range(L), repeat=3)
            ]
        ).reshape((L,) * 3)

    a, b = Q(r), Q(tick(G, r))
    assert np.array_equal(a, h - ky * j) and np.array_equal(b, j + kx * h)
    assert (abs(a) == 7).sum() == (L - 4) * L * L // 2
    assert (abs(b) == 7).sum() == (L - 4) * L * L // 2
    assert (a[0, 0, 0], b[0, 0, 0]) == (-4, 6)
    print("PASS controls", L, Counter(a.flat))


for L in (4, 6, 8):
    run(L)
