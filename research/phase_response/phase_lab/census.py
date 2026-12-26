"""Exhaust all half-words. No sample of full words is used for basin counts."""

from functools import reduce
from itertools import product
from collections import Counter
import numpy as np
from geometry.cell import Cell, CENTER
from ternary.engine import add, negate, sign, DIGITS
from validation.verify_full_shell_dynamics import transition_table
from dynamics.ternary_automaton import step

if not __debug__:
    raise RuntimeError("Enable assertions")
c = Cell()
E = sorted(c.layers["edges"])
R = sorted(set(c.nodes) - set(E) - {CENTER})


def code(seq, s):
    return sum(DIGITS.index(s[u]) * 3**i for i, u in enumerate(seq[::-1]))


def unpack(seq, j):
    return {u: DIGITS[(j // 3**i) % 3] for i, u in enumerate(seq[::-1])}


def tick(s, free):
    if not free:
        return step(c, s)
    return {
        u: negate(sign(reduce(add, (s[v] for v in ns), "0")))
        for u, ns in c.adjacency.items()
    }


def central():
    # sum R in blocks via native ternary carry tables
    labels = ["0"]
    z = np.zeros(1, dtype=np.int8)
    for _ in R:
        new = sorted({add(a, d) for a in labels for d in DIGITS})
        tab = np.array(
            [[new.index(add(a, d)) for d in DIGITS] for a in labels], dtype=np.int8
        )
        z = tab[z].ravel()
        labels = new
    return np.array([DIGITS.index(negate(sign(v))) for v in labels], np.int32)[z]


def analyze(free):
    A = E + ([CENTER] if free else [])
    f = transition_table(c, R, E)
    if not free:
        g = transition_table(c, E, R)
    else:
        f = f * 3 + central()
        # compute R with central input retained
        g = np.zeros(3 ** len(A), np.int32)
        ids = np.arange(len(g), dtype=np.int32)
        for u in R:
            ns = sorted(c.adjacency[u])
            lut = np.array(
                [
                    DIGITS.index(negate(sign(reduce(add, w, "0"))))
                    for w in product(DIGITS, repeat=len(ns))
                ],
                np.int32,
            )
            j = np.zeros_like(ids)
            for v in ns:
                j = 3 * j + (ids // (3 ** (len(A) - 1 - A.index(v)))) % 3
            g = 3 * g + lut[j]
    print("free", free, "sizes", len(g), len(f), flush=True)
    a, b = code(A, c.polarity), code(R, c.polarity)
    na, nb = len(g) - 1 - a, len(f) - 1 - b
    assert (f[b], g[a], f[nb], g[na]) == (na, nb, a, b)
    ids = np.arange(len(g), dtype=np.int32)
    twice = f[g]
    label = ids.copy()
    for n in range(100):
        if np.array_equal(label, twice[label]):
            break
        label = twice[label]
    assert np.array_equal(label, twice[label])
    ra = label[f]
    fixed = int((ids == twice).sum())
    print("two-step convergence", n, "fixed", fixed)

    def summary(seq, x, target):
        ix = np.flatnonzero(x == target)
        w = np.zeros(len(ix), int)
        for i in range(len(seq)):
            w += (ix // 3**i) % 3 != 1
        best = ix[w == w.min()]
        print(
            "half",
            len(seq),
            "basin",
            len(ix),
            "min",
            w.min(),
            "choices",
            len(best),
            "hist",
            np.bincount(w),
        )
        return len(ix), [unpack(seq, j) for j in best]

    m, L = summary(A, label, a)
    k, M = summary(R, ra, na)
    assert (label == na).sum() == m and (ra == a).sum() == k
    print(
        "oscillating basin",
        2 * m * k,
        "of",
        len(g) * len(f),
        "minimum starts",
        2 * len(L) * len(M),
    )
    print("sample", [(u, x) for u, x in (L[0] | M[0]).items() if x != "0"])
    hist = Counter()
    for l, r in product(L, M):
        s = {CENTER: "0"} | l | r
        for t in range(2 * n + 3):
            if s == c.polarity or s == {u: negate(x) for u, x in c.polarity.items()}:
                break
            s = tick(s, free)
        else:
            raise AssertionError
        hist[t] += 1
    print("half of minimum seeds: entry times", hist)
    # exact joint distribution of first entry to the two-cycle via phase matched backwards sets
    U = np.zeros(len(g), np.int8)
    V = np.zeros(len(f), np.int8)
    U[a], U[na] = 1, -1
    V[b], V[nb] = 1, -1
    acc = 0
    entry = []
    for t in range(2 * n + 3):
        now = 2 * int((U == 1).sum()) * int((V == 1).sum())
        entry.append(now - acc)
        acc = now
        if now == 2 * m * k:
            break
        U, V = V[g], U[f]
    assert acc == 2 * m * k and min(entry) >= 0
    print("entry histogram", entry)

    # Hamming shells around a single phase, in both signs
    def distances(seq, labels, target):
        d = np.zeros(len(labels), np.int8)
        idx = np.arange(len(labels), dtype=np.int32)
        for i, u in enumerate(seq[::-1]):
            d += (idx // 3**i) % 3 != DIGITS.index(c.polarity[u])
        return [
            np.bincount(d[labels == v], minlength=len(seq) + 1)
            for v in (target, len(g) - 1 - target)
        ]

    x, y = distances(A, label, a)
    u, v = distances(R, ra, na)
    kept = np.convolve(x, u) + np.convolve(y, v)
    assert kept.sum() == 2 * m * k
    print("return by distance", kept.tolist())
    one = Counter()
    for u in A + R:
        for d in DIGITS:
            if d == c.polarity[u]:
                continue
            s = c.polarity | {u: d}
            match = (label[code(A, s)], ra[code(R, s)]) in ((a, na), (na, a))
            one[u[0], d == "0", bool(match)] += 1
    print("one", one)
    assert (fixed, m, k, len(L), len(M), entry, int(kept[1])) == EXPECTED[free]
    expected_L = [
        dict.fromkeys(A, "0") | {u: "+", v: "-"}
        for u, v in product(E, E)
        if c.polarity[u] == "+" and c.polarity[v] == "-"
    ]
    expected_M = [
        dict.fromkeys(R, "0") | {u: "+", v: "-"}
        for u, v in product(R, R)
        if c.polarity[u] == "+" and c.polarity[v] == "-"
    ]
    assert all(x in expected_L for x in L) and all(x in expected_M for x in M)
    assert hist == {3: 96, 4: 480}
    if free:

        def details(seq, states, goal):
            ix = np.flatnonzero(states == goal)
            weights = np.zeros(len(ix), np.int8)
            for i in range(len(seq)):
                weights += (ix // 3**i) % 3 != 1
            idx = ix[weights == weights.min()]
            return len(ix), int(weights.min()), len(idx), unpack(seq, idx[0])

        for h, j in product(DIGITS, repeat=2):
            pol = c.polarity | {CENTER: h} | dict.fromkeys(c.layers["intersections"], j)
            i = code(A, pol)
            l = code(R, pol)
            assert twice[i] == i and g[f[l]] == l
            q1, w1, r1, p1 = details(A, label, i)
            q2, w2, r2, p2 = details(R, ra, f[l])
            size = 2 * q1 * q2
            cost = w1 + w2
            prep = 2 * r1 * r2
            assert (size, cost, prep) == {
                (False, False): (146774796, 4, 1152),
                (True, False): (261141870, 6, 3072),
                (False, True): (229857824, 6, 13392),
                (True, True): (408963280, 8, 35712),
            }[h != "0", j != "0"]
            print(
                h,
                j,
                "basin",
                2 * q1 * q2,
                "min",
                w1 + w2,
                "starts",
                2 * r1 * r2,
                "example",
                [(u, x) for u, x in (p1 | p2).items() if x != "0"],
            )
            state = p1 | p2
            for _ in range(2 * n):
                state = tick(state, True)
            assert state == pol
    print("PASS census", free)


EXPECTED = {
    False: (
        2391,
        26520,
        238381,
        36,
        16,
        [
            2,
            443974,
            28352064,
            644316180,
            3092449140,
            4063014720,
            3115351200,
            1501670016,
            182855424,
            15275520,
        ],
        44,
    ),
    True: (
        755,
        4606,
        15933,
        36,
        16,
        [2, 110050, 2559424, 22033124, 47771028, 40641984, 23489136, 10170048],
        0,
    ),
}
if __name__ == "__main__":
    for free in (False, True):
        analyze(free)
