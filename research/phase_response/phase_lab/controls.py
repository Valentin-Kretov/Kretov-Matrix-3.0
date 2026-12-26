from dynamics_check import *

if not __debug__:
    raise RuntimeError("Enable assertions")
# A clamped observer can be erased exactly by an intervention at a measured tick.
for x, y in [("ac", "cd"), ("cd", "ac"), ("ac", "ac"), ("cd", "cd")]:
    z = prepare((tuple("ab"), tuple(x)), (tuple("ab"), tuple(y)))

    free = z
    pinned = z
    totals = []
    for t in range(10):
        totals.append(num(Q(pinned)))
        if t == 4:
            assert "0" + free[1:] == s
            assert move("0" + free[1:]) == rev
        free = move(free)
        pinned = word(step(c, dict(zip(nodes, pinned))))
    assert pinned == s
    print(x, y, totals, pinned == s)
# Every one of the 1152 minimum preparations tested at each setting, including sign.
for free in (False, True):
    h = Counter()
    for i, j, u, v, pol in product("abcd", "abcd", PAIRS, PAIRS, ("-", "+")):
        w = word(
            dict.fromkeys(nodes, "0")
            | {
                vertex("-", i): pol,
                vertex("+", j): negate(pol),
                edge("-", u): pol,
                edge("+", v): negate(pol),
            }
        )
        t = 0
        while w not in (s, rev):
            w = move(w) if free else word(step(c, dict(zip(nodes, w))))
            t += 1
            assert t <= 4
        h[t] += 1
    assert h == {3: 192, 4: 960}
    print("PASS minimum", free, h)


@lru_cache(None)
def pin(w):
    return word(step(c, dict(zip(nodes, w))))


h = Counter()
for l, r, i, j in product(
    combinations(PAIRS, 2), combinations(PAIRS, 2), "abcd", "abcd"
):
    w = prepare(l, r, i, j)
    for t in range(10):
        if w in (s, rev):
            break
        w = pin(w)
    else:
        raise AssertionError
    h[t] += 1
print("pinned 3600", h)
assert h == {3: 336, 4: 3264}
