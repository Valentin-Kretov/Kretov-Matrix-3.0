from census import *
from itertools import combinations
from functools import lru_cache

nodes = c.nodes


def word(s):
    return "".join(s[u] for u in nodes)


@lru_cache(None)
def move(w):
    return word(tick(dict(zip(nodes, w)), True))


@lru_cache(None)
def dest(w):
    t = 0
    while move(move(w)) != w:
        w = move(w)
        t += 1
        assert t <= 14
    return w, move(w), t


s = word(c.polarity)
rev = s.translate(str.maketrans("+-", "-+"))


def edit(w):
    for i, u in enumerate(nodes):
        for d in DIGITS:
            if d != w[i]:
                yield u, d, w[:i] + d + w[i + 1 :]


def shape(w):
    return (w[0], w.count("+"), w.count("-"))
