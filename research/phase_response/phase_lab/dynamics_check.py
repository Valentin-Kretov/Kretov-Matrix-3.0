from probe import *
from geometry.cell import PAIRS, edge, vertex
from ternary.engine import subtract, multiply, Rational
from geometry.cell import count
import csv

if not __debug__:
    raise RuntimeError("Enable assertions")


def Q(w):
    return reduce(add, w, "0")


def num(v):
    r = 0
    for d in v:
        r = 3 * r + DIGITS.index(d) - 1
    return r


def prepare(l, r, i="a", j="a"):
    return word(
        dict.fromkeys(nodes, "0")
        | {vertex("-", i): "-", vertex("+", j): "+"}
        | {edge(h, e): h for h, z in [("-", l), ("+", r)] for e in z}
    )


def experiment():
    N = count(nodes)
    X = count(c.layers["intersections"])
    for bg, h, j in product((s, rev), DIGITS, DIGITS):
        w = h + bg[1:-6] + j * 6
        assert (
            move(w) == negate(j) + move(bg)[1:-6] + negate(h) * 6 and move(move(w)) == w
        )
        assert Q(w) == add(h, multiply(X, j))
        assert subtract(Q(w), Q(move(w))) == multiply(add("+", X), add(h, j))
    print("PASS invariant sector 18 states")
    hist = Counter()
    delays = Counter()
    classes = Counter()
    with open("starts.csv", "w", newline="") as file:
        out = csv.writer(file)
        out.writerow(
            [
                "V-",
                "V+",
                "E-",
                "E+",
                "Q0",
                "Q1",
                "Q2",
                "Q3",
                "Q4",
                "Q5",
                "entry",
                "C4",
                "Q4-Q5",
            ]
        )
        for l, r in product(combinations(PAIRS, 2), repeat=2):
            for i, j in product("abcd", repeat=2):
                w = prepare(l, r, i, j)
                f = [w]
                for _ in range(6):
                    f.append(move(f[-1]))
                q = tuple(num(Q(z)) for z in f)
                a, b, t = dest(w)
                assert (
                    t in (3, 4)
                    and f[6] == f[4]
                    and f[4][1:-6] == s[1:-6]
                    and f[4][-6:] == "0" * 6
                )
                d = f[4][0]
                assert d == (negate(sign(Q(f[1]))) if q[1] else sign(Q(f[2])))
                assert f[5][0] == "0" and f[5][-6:] == negate(d) * 6
                assert Rational(subtract(Q(f[4]), Q(f[5])), N) == Rational(
                    multiply(add("+", X), d), N
                )
                left = bool(set(l[0]) & set(l[1]))
                right = bool(set(r[0]) & set(r[1]))
                if left != right:
                    assert d == ("+" if left else "-") and t == 3
                if not left and not right:
                    assert d == "0" and t == 3
                classes[left, right, d] += 1
                hist[q[:5]] += 1
                delays[t] += 1
                out.writerow([i, j, str(l), str(r), *q[:6], t, d, q[4] - q[5]])
    assert hist == {
        (0, 0, 0, 0, 0): 1680,
        (0, -1, 2, -6, 1): 576,
        (0, 1, -2, 6, -1): 576,
        (0, 0, -1, 1, -1): 384,
        (0, 0, 1, -1, 1): 384,
    }
    print("PASS 3600", hist, delays, classes)
    for bg in (s, rev):
        assert dest(bg)[2] == 0
        immediate = Counter()
        pairs = Counter()
        for u, d, w in edit(bg):
            assert dest(w)[0] not in (s, rev)
            immediate[dest(w)[2]] += 1
            for delay in range(8):
                if delay >= 1:
                    p = "0" + move("0" + w[1:])[1:]
                    assert (dest(p)[0] in (s, rev)) == (u[0] != "V" or d == "0")
                w = move(w)
        for u, v in combinations(nodes, 2):
            for d, e in product(DIGITS, repeat=2):
                i, j = nodes.index(u), nodes.index(v)
                if d == bg[i] or e == bg[j]:
                    continue
                z = list(bg)
                z[i] = d
                z[j] = e
                pairs[dest("".join(z))[0] in (s, rev)] += 1
        assert pairs == {True: 238, False: 1166} and immediate == {
            0: 2,
            1: 20,
            2: 24,
            5: 8,
        }
    print(
        "PASS 54 one-site and 1404 two-site changes per phase; double reset 46/54 for delays >=1"
    )
    for p in [("ac", "cd"), ("cd", "ac"), ("ac", "ac"), ("cd", "cd")]:
        w = prepare((tuple("ab"), tuple(p[0])), (tuple("ab"), tuple(p[1])))
        print(p)
        for t in range(6):
            print(t, w, num(Q(w)))
            w = move(w)


if __name__ == "__main__":
    experiment()
