"""Periodic readout in the Kretov Matrix 3.0 shell of Valentin Alexandrovich Kretov.

Run from the project root using python -m validation.verify_driven_periods
with Python 3 and NumPy. The center is fixed. Two opposite ports are held at
prescribed opposite trits before each update. All unpinned node values use
the native balanced-ternary rule. Array integers index trit words and times.
"""
from itertools import permutations

import numpy as np

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell, complement
from ternary.engine import DIGITS, negate
from validation.verify_full_shell_dynamics import transition_table


DRIVE = "+0-"
PORTS = ("V:+:a", "E:+:ab", "X:ab")
WITNESS_POSITIVE = ("V:+:a", "V:-:b", "E:+:bc", "E:+:bd",
                    "E:-:ac", "E:-:ad", "X:bc", "X:bd")


def check_symmetry(cell):
    """Check that the tested representatives cover all oriented drive ports."""
    images = {p: set() for p in PORTS}
    for perm in permutations("abcd"):
        relabel = dict(zip("abcd", perm))
        for swap in (False, True):
            rename = {CENTER: CENTER}
            for v in cell.nodes:
                if v == CENTER:
                    continue
                parts = v.split(":")
                labels = sorted(relabel[x] for x in parts[-1])
                if parts[0] == "X":
                    if swap:
                        labels = complement(tuple(labels))
                    rename[v] = "X:" + "".join(labels)
                else:
                    pole = negate(parts[1]) if swap else parts[1]
                    rename[v] = ":".join((parts[0], pole, "".join(labels)))
            assert len(set(rename.values())) == len(cell.nodes)
            for v in cell.nodes:
                assert {rename[w] for w in cell.adjacency[v]} == cell.adjacency[rename[v]]
                assert rename[cell.opposite[v]] == cell.opposite[rename[v]]
            for p in PORTS:
                images[p].add(rename[p])
    assert [len(images[p]) for p in PORTS] == [8, 12, 6]


def unpack(ids, size):
    places = 3 ** np.arange(size - 1, -1, -1)
    return ((ids[:, None] // places) % 3).astype(np.int8)


class DrivenShell:
    def __init__(self):
        self.cell = Cell()
        check_symmetry(self.cell)
        self.edges = sorted(self.cell.layers["edges"])
        self.rest = sorted(set(self.cell.nodes) - set(self.edges) - {CENTER})
        self.nodes = self.edges + self.rest
        self.to_edges = transition_table(self.cell, self.rest, self.edges)
        self.to_rest = transition_table(self.cell, self.edges, self.rest)

    def verify_port(self, port):
        e_source = port in self.edges
        side = self.edges if e_source else self.rest
        other = self.cell.opposite[port]
        pos, neg = [3 ** (len(side) - 1 - side.index(v)) for v in (port, other)]

        def pin(ids, digit):
            # Replace two address digits in the enumeration index.
            i, j = DIGITS.index(digit), DIGITS.index(negate(digit))
            return ids + (i - ids // pos % 3) * pos + (j - ids // neg % 3) * neg

        def three_steps(on_edges):
            size = len(self.to_rest) if on_edges else len(self.to_edges)
            ids = np.arange(size, dtype=np.int32)
            for digit in DRIVE:
                if on_edges == e_source:
                    ids = pin(ids, digit)
                ids = self.to_rest[ids] if on_edges else self.to_edges[ids]
                on_edges = not on_edges
            return pin(ids, DRIVE[0]) if on_edges == e_source else ids

        er, re = three_steps(True), three_steps(False)
        e6, r6 = re[er], er[re]
        labels = []
        for six in (e6, r6):
            twice = six[six]
            four = twice[twice]
            assert np.array_equal(six[four], four)
            labels.append(np.flatnonzero(six == np.arange(len(six))))
        es, rs = labels
        assert np.array_equal(np.sort(er[es]), rs)
        assert np.array_equal(re[er[es]], es)
        size = len(es)

        # One representative per pair of distinct fixed labels. Swapping the
        # labels advances the shell by one full three-tick source word.
        i, j = np.triu_indices(size, 1)
        x, y = es[i], er[es[j]]
        start_x, start_y = x.copy(), y.copy()
        frames = []
        for t in range(6):
            if e_source:
                x = pin(x, DRIVE[t % 3])
            else:
                y = pin(y, DRIVE[t % 3])
            frames.append(np.column_stack((unpack(x, len(self.edges)), unpack(y, len(self.rest)))))
            x, y = self.to_edges[y], self.to_rest[x]
        if e_source:
            x = pin(x, DRIVE[0])
        else:
            y = pin(y, DRIVE[0])
        assert np.array_equal(x, start_x) and np.array_equal(y, start_y)
        frames = np.asarray(frames)
        period2 = (frames == np.roll(frames, 2, axis=0)).all(axis=0)
        period3 = (frames == np.roll(frames, 3, axis=0)).all(axis=0)
        local6 = ~(period2 | period3)
        assert not local6[:, [self.nodes.index(port), self.nodes.index(other)]].any()
        visible = int(local6.any(axis=1).sum())
        cycles = size * (size - 1) // 2

        words = unpack(es, len(self.edges))
        opposite_cols = [self.edges.index(self.cell.opposite[v]) for v in self.edges]
        inv = np.array([DIGITS.index(negate(d)) for d in DIGITS])
        balanced = int((words == inv[words[:, opposite_cols]]).all(axis=1).sum())
        print(port, "period 3:", size, "period 6:", cycles, "visible at one port:", visible,
              "only visible jointly:", cycles - visible, "balanced period 3:", balanced,
              "balanced period 6:", balanced * (balanced - 1) // 2)
        return size, cycles, visible


def least_period(word):
    return next(d for d in range(1, len(word) + 1)
                if len(word) % d == 0 and word == word[:d] * (len(word) // d))


def direct_trial(cell, initial, word):
    state = initial.copy()
    frames, seen = [], {}
    p = "V:+:a"
    while True:
        t = len(frames)
        digit = word[t % len(word)]
        state[p], state[cell.opposite[p]] = digit, negate(digit)
        key = (t % len(word), tuple(state[v] for v in cell.nodes))
        if key in seen:
            first = seen[key]
            break
        seen[key] = t
        frames.append(state)
        state = step(cell, state)
    cycle = frames[first:]
    offset = (-first) % len(cycle)
    cycle = cycle[offset:] + cycle[:offset]
    output = "".join(s["E:+:ab"] for s in cycle)
    period = least_period(output)
    return output[:period], cycle


def check_witness(cell):
    vacuum = dict.fromkeys(cell.nodes, "0")
    background = vacuum.copy()
    for p in WITNESS_POSITIVE:
        assert background[p] == background[cell.opposite[p]] == "0"
        background[p], background[cell.opposite[p]] = "+", "-"
    assert step(cell, background) == background
    for word, periods in (("+0-", (3, 6)), ("0-+", (6, 6)), ("-+0", (6, 3)), ("+-", (2, 2))):
        records = []
        for initial in (vacuum, background):
            reading, cycle = direct_trial(cell, initial, word)
            records.append(reading)
            # Turn off the drive at every possible phase. Each freely evolving
            # balanced state is in a fixed state or a two-cycle by tick five.
            for state in cycle:
                for _ in range(5):
                    state = step(cell, state)
                assert step(cell, step(cell, state)) == state
        assert tuple(map(len, records)) == periods
        if word == "+0-":
            assert records == ["0-0", "+0++++"]
        print("Drive", word, "receiver on vacuum and background:", records)


if __name__ == "__main__":
    shell = DrivenShell()
    for p, expected in zip(PORTS, ((22, 231, 41), (56, 1540, 1488), (80, 3160, 2960))):
        result = shell.verify_port(p)
        assert result == expected
    check_witness(shell.cell)
