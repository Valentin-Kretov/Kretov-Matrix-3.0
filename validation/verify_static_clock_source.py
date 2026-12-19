"""Phase and polarity controls for the Kretov Matrix 3.0 shell.

From the project root run python -m validation.verify_static_clock_source
with Python 3 and NumPy. Trit values are evolved by the project's native
balanced-ternary rule. Array integers index state words, samples and periods.
"""
from collections import Counter
from functools import reduce
from itertools import product

import numpy as np

from dynamics.ternary_automaton import step
from geometry.cell import Cell, CENTER
from ternary.engine import DIGITS, add, negate
from validation.verify_full_shell_dynamics import transition_table


WORDS = ("+-", "+0-", "+-00", "+0-0", "++--")


def starts(word):
    opposite = "".join(negate(d) for d in word)
    return sorted({w[k:] + w[:k] for w in (word, opposite) for k in range(len(w))})


class Experiment:
    def __init__(self):
        self.cell = Cell()
        self.edges = sorted(self.cell.layers["edges"])
        self.rest = sorted(set(self.cell.nodes) - set(self.edges) - {CENTER})
        self.nodes = self.edges + self.rest
        self.op = np.array([self.nodes.index(self.cell.opposite[n]) for n in self.nodes])
        self.to_edges = transition_table(self.cell, self.rest, self.edges)
        self.to_rest = transition_table(self.cell, self.edges, self.rest)
        self.places = np.array([3 ** k for n in (len(self.edges), len(self.rest))
                                for k in reversed(range(n))])
        self.axes = [i for i, j in enumerate(self.op) if i < j]
        self.zero = tuple((len(table) - 1) // 2 for table in (self.to_rest, self.to_edges))
        self.inverse = np.array([DIGITS.index(negate(d)) for d in DIGITS])

    def clamp(self, state, ports, trits):
        """One specified oriented antipodal pair per row; replace two word indices."""
        for ids, mask in zip(state, (ports < len(self.edges), ports >= len(self.edges))):
            a = self.places[ports[mask]]
            b = self.places[self.op[ports[mask]]]
            old = ids[mask]
            digit = np.broadcast_to(trits, ports.shape)[mask]
            ids[mask] = old + (digit - old // a % 3) * a + (self.inverse[digit] - old // b % 3) * b

    def unpack(self, state):
        return np.column_stack([(ids[:, None] // places) % 3 for ids, places in
                zip(state, (self.places[:len(self.edges)], self.places[len(self.edges):]))]).astype(np.int8)

    def cycle(self, initial, clock, word, source=None, level=None):
        state = tuple(ids.copy() for ids in initial)
        history, seen = [], {}
        while True:
            tick = len(history)
            if source is not None:
                self.clamp(state, source, level)
            if clock is not None:
                self.clamp(state, clock, DIGITS.index(word[tick % len(word)]))
            key = (tick % len(word), state[0].tobytes(), state[1].tobytes())
            if key in seen:
                start = seen[key]
                return history[start:]
            seen[key] = tick
            history.append(state)
            state = self.to_edges[state[1]], self.to_rest[state[0]]

    def periods(self, cycle):
        frames = np.asarray([self.unpack(s) for s in cycle])
        length = len(frames)
        period = np.full(frames.shape[1:], length, dtype=np.int16)
        for d in range(1, length):
            if length % d == 0:
                repeats = (frames == np.roll(frames, d, axis=0)).all(axis=0)
                period[(period == length) & repeats] = d
        return period


def classify(controls, tests, eligible):
    c, t = np.asarray(controls), np.asarray(tests)
    live = eligible & ((c > 1) & (t > 1)).all(axis=0)
    invariant = live & (t * c[0] == c * t[0]).all(axis=0)
    absolute = invariant & ((t == t[0]) & (c == c[0])).all(axis=0)
    return {
        "eligible": int(eligible.sum()), "live": int(live.sum()),
        "equal": int((invariant & (c[0] == t[0])).sum()),
        "ratios": Counter(zip(c[0][invariant & (t[0] != c[0])].tolist(),
                              t[0][invariant & (t[0] != c[0])].tolist())),
        "absolute": Counter(zip(c[0][absolute & (t[0] != c[0])].tolist(),
                                t[0][absolute & (t[0] != c[0])].tolist())),
    }, absolute & (t[0] != c[0])


def primitive(word):
    for d in range(1, len(word) + 1):
        if len(word) % d == 0 and word[:d] * (len(word) // d) == word:
            return word[:d]


def check_word_list():
    target = set()
    for n in (2, 3, 4):
        for letters in product(DIGITS, repeat=n):
            w = "".join(letters)
            if reduce(add, w, "0") == "0" and primitive(w) == w:
                target.add(w)
    assert target == set().union(*(starts(w) for w in WORDS))


def doubled_shape(exp, control, sample, control_period):
    # Compare local words cyclically. The source and receiver trits are never relabelled.
    c, t = [np.array([exp.unpack(cycle[k % len(cycle)]) for k in range(4)])
            for cycle in (control, sample)]
    fast = np.where((control_period == 2)[None, :, :], c, t)
    slow = np.where((control_period == 2)[None, :, :], t, c)
    stretched = fast[[0, 0, 1, 1]]
    exact = np.logical_or.reduce([
        (slow == np.roll(stretched, k, axis=0)).all(axis=0) for k in range(4)])
    changes = slow != np.roll(slow, 1, axis=0)
    equal_run_lengths = ((changes[0] != changes[1]) & (changes[0] == changes[2])
                         & (changes[1] == changes[3]))
    return exact, equal_run_lengths


def fixed_loads(exp):
    pairs = [(s, d) for s in exp.axes for d in exp.axes if s != d]
    s, d = map(np.array, zip(*pairs))
    vacuum = tuple(np.full(len(s), z) for z in exp.zero)
    quiescent = exp.cycle(vacuum, None, "0", s, DIGITS.index("+"))
    assert len(quiescent) == 1
    sites = np.arange(len(exp.nodes))[None, :]
    eligible = np.ones((len(s), len(exp.nodes)), dtype=bool)
    for reserved in (s, d, exp.op[s], exp.op[d]):
        eligible &= sites != reserved[:, None]
    assert eligible.sum() == 3432
    expected = {"+-": (0, 0), "+0-": (0, 0), "+-00": (240, 24),
                "+0-0": (360, 0), "++--": (0, 0)}
    for word in WORDS:
        ref, test = [], []
        exact = eligible.copy()
        equal_runs = eligible.copy()
        for w in starts(word):
            c = exp.cycle(vacuum, d, w, s, DIGITS.index("0"))
            t = exp.cycle(quiescent[0], d, w, s, DIGITS.index("+"))
            ref.append(exp.periods(c))
            test.append(exp.periods(t))
            if len(word) == 4:
                literal, shape = doubled_shape(exp, c, t, ref[-1])
                exact &= literal
                equal_runs &= shape
        result, hits = classify(ref, test, eligible)
        ratios = result["ratios"]
        assert result["absolute"] == ratios
        assert (ratios[2, 4], ratios[4, 2]) == expected[word]
        assert sum(ratios.values()) == sum(expected[word])
        assert not (hits & exact).any() and not (hits & equal_runs).any()
        print("Static source", word, "running at all starts:", result["live"],
              "identical period:", result["equal"], "robust unequal pairs:", dict(ratios))


def preparations(exp):
    # Check the three representative clock addresses on all fixed configurations.
    ei = np.flatnonzero(exp.to_edges[exp.to_rest] == np.arange(len(exp.to_rest)))
    ri = exp.to_rest[ei]
    vacuum = np.flatnonzero(ei == exp.zero[0]).item()
    assert len(ei) == 2391
    for name in ("E:+:ab", "V:+:a", "X:ab"):
        p = exp.nodes.index(name)
        ports = np.full(len(ei), p)
        eligible = np.ones((len(ei), len(exp.nodes)), dtype=bool)
        eligible[:, [p, exp.op[p]]] = False
        eligible[vacuum] = False
        for word in WORDS:
            ref, test = [], []
            for w in starts(word):
                per = exp.periods(exp.cycle((ei, ri), ports, w))
                ref.append(np.broadcast_to(per[vacuum], per.shape))
                test.append(per)
            stats, _ = classify(ref, test, eligible)
            if len(word) <= 3 or word == "++--":
                assert not stats["ratios"]
            print("Initially fixed only", name, word, "robust unequal pairs:", dict(stats["ratios"]))


def check_finite_pulse(cell):
    """Two applications of a clamp; the source sites evolve freely after release."""
    clock, source, receiver = "X:ac", "X:ab", "E:+:ac"
    word = "+0-0"
    zero = dict.fromkeys(cell.nodes, "0")

    def snapshot(state, phase, level):
        current = state.copy()
        digit = word[phase]
        current[clock], current[cell.opposite[clock]] = digit, negate(digit)
        if level is not None:
            current[source], current[cell.opposite[source]] = level, negate(level)
        return current

    def orbit(state, phase, level=None):
        seen, history = {}, []
        while True:
            current = snapshot(state, phase, level)
            key = phase, tuple(current[v] for v in cell.nodes)
            if key in seen:
                return history[seen[key]:]
            seen[key] = len(history)
            history.append((phase, current))
            state = step(cell, current)
            phase = (phase + 1) % len(word)

    def read(cycle):
        w = primitive("".join(st[receiver] for _, st in cycle))
        return min(w[i:] + w[:i] for i in range(len(w)))

    results = {n: set() for n in (0, 1, 2)}
    for start in range(len(word)):
        control = orbit(zero, start)
        before = read(control)
        assert before in ("-0", "+0")
        for phase, base in control:
            for level in ("+", "-"):
                ph, state = phase, base
                for length in (0, 1, 2):
                    result = read(orbit(state, ph))
                    results[length].add((before, result))
                    if length == 2:
                        # One excursion per four ticks, preserving the excursion sign.
                        target = before[0] + "000"
                        assert result == target == read(orbit(base, phase, level))
                    state = step(cell, snapshot(state, ph, level))
                    ph = (ph + 1) % len(word)
    assert {len(y) for x, y in results[1]} == {2, 4}
    print("Finite source held for 0, 1 and 2 ticks, then released:", results)


if __name__ == "__main__":
    check_word_list()
    experiment = Experiment()
    fixed_loads(experiment)
    preparations(experiment)
    check_finite_pulse(experiment.cell)
