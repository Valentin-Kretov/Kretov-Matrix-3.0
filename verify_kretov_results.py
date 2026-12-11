"""Finite ternary checks for Kretov Matrix 3.0. Python 3, standard library.

All states, field operations and resonance operations use symbolic trits.
Host integers count cases and index finite lists. Run without python -O.
"""
from collections import Counter
from itertools import permutations, product

T = "-0+"
V = tuple(map("".join, product(T, repeat=3)))
PAIRS = tuple(map("".join, product(T, repeat=2)))
ZERO = "000"
NEG = str.maketrans("-0+", "+0-")
CYCLIC = dict(zip(PAIRS, "+-0-0+0+-"))
RESONANCE = dict(zip(PAIRS, "--0-0+0++"))
PRODUCT = dict(zip(PAIRS, "+0-000-0+"))
FRAME = ("+++", "+--", "-+-", "--+")


def neg(word):
    return word.translate(NEG)


def sub(x, y):
    return CYCLIC[x + neg(y)]


def dot(x, y):
    result = "0"
    for a, b in zip(x, y):
        result = CYCLIC[result + PRODUCT[a + b]]
    return result


def relations(x):
    a, b, c = x
    return sub(a, c) + sub(b, c)


def trace(x):
    a, b, c = x
    return sub(sub(c, a), b)


def step(x):
    a, b, c = x
    p, q = RESONANCE[a + b], RESONANCE[a + neg(b)]
    return neg(p + RESONANCE[q + c] + RESONANCE[q + neg(c)])


def swap(x):
    return x[1] + x[0] + x[2]


def mirror(x):
    return swap(step(swap(x)))


def opposite_representatives(words):
    return [w for w in words if w.lstrip("0").startswith("+")]


def cycle_lengths(mapping):
    seen = set()
    sizes = []
    for x in mapping:
        if x in seen:
            continue
        count = 0
        while x not in seen:
            seen.add(x)
            count += 1
            x = mapping[x]
        sizes.append(count)
    return sorted(sizes)


def local_search():
    reps = opposite_representatives(PAIRS)
    slots = tuple(permutations(range(3), 2))
    hits, full = set(), set()
    passes = attempts = 0
    for images in permutations(reps):
        for signs in product("-+", repeat=4):
            gate = {"00": "00"}
            for u, v, sign in zip(reps, images, signs):
                y = v if sign == "+" else neg(v)
                gate[u], gate[neg(u)] = y, neg(y)
            for slots1, slots2 in product(slots, repeat=2):
                for sign in "-+":
                    attempts += 1
                    mapping = {}
                    for x in V:
                        w = list(x)
                        for i, j in (slots1, slots2):
                            w[i], w[j] = gate[w[i] + w[j]]
                        y = "".join(w)
                        if sign == "-":
                            y = neg(y)
                        if trace(y) != RESONANCE[relations(x)]:
                            break
                        mapping[x] = y
                    else:
                        passes += 1
                        signature = tuple(mapping.values())
                        hits.add(signature)
                        if cycle_lengths(mapping) == [1, 26]:
                            full.add(signature)
    assert (attempts, passes, len(hits), len(full)) == (27648, 8, 4, 2)
    assert full == {tuple(fun(x) for x in V) for fun in (step, mirror)}
    return attempts, passes, len(hits), len(full)


def frame_check():
    counts = Counter()
    seen = set()
    for x in V:
        q = "".join(dot(t, x) for t in FRAME)
        assert dot(q, "++++") == "0" and q[3] == trace(x)
        assert x == "".join(dot(q, "".join(col)) for col in zip(*FRAME))
        counts[q.count("0")] += 1
        seen.add(q)
    assert len(seen) == 27 and counts == {4: 1, 0: 6, 2: 12, 1: 8}
    return sorted(counts.items())


def choices_check():
    outgoing = {x: {step(x), mirror(x)} for x in V}
    incoming = {x: {p for p in V if x in outgoing[p]} for x in V}
    degrees = Counter((len(incoming[x]), len(outgoing[x])) for x in V)
    forks = [x for x in V if (len(incoming[x]), len(outgoing[x])) == (2, 2)]
    for x in V:
        assert {RESONANCE[relations(p)] for p in incoming[x]} == {trace(x)}
    distinguished = sum(len({relations(p) for p in incoming[x]}) == 2 for x in forks)
    assert len(forks) == 22 and distinguished == 16
    assert incoming["00+"] == {"-++", "+-+"}
    assert outgoing["00+"] == {"0-+", "-0+"}
    for x in V:
        u, v = relations(x)
        e = trace(x)
        c = sub(sub(neg(u), v), e)
        assert x == sub(neg(v), e) + sub(neg(u), e) + c
    assert step("-++") == mirror("+-+") == "00+"
    assert (step("00+"), mirror("00+")) == ("0-+", "-0+")
    return sorted(degrees.items()), distinguished


def geometry_check():
    directions = opposite_representatives(V)
    zeros = {v: {r for r in directions if dot(v, r) == "0"} for v in directions}
    assert len(directions) == 13 and all(len(z) == 4 for z in zeros.values())
    assert all(len(zeros[v] & zeros[w]) == 1 for v, w in permutations(directions, 2))


if __name__ == "__main__":
    assert CYCLIC["--"] == "+" and CYCLIC["-0"] == "-" and CYCLIC["++"] == "-"
    print("Local search (tested, passed, distinct, full-cycle):", local_search())
    print("Frame (zero count, number of words):", frame_check())
    print("Histories (degree classes, distinguishable forks):", choices_check())
    geometry_check()
    print("All checks passed.")
