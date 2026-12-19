"""A phase and first-response audit for Valentin Alexandrovich Kretov's labelled shell.

Use Python 3 and NumPy from the Kretov-Matrix-3.0 root:
    python -m validation.verify_clock_onset

States use indices into the project's balanced-trit alphabet. The original
transition tables obtain trit values by native balanced addition, negation and
sign. Other integers index states, graph vertices, observation times and counts.
The output separates antipodally balanced backgrounds from the entire shell.
"""
from collections import Counter, deque
from itertools import product

import numpy as np

from dynamics.ternary_automaton import step
from geometry.cell import Cell, CENTER
from ternary.engine import DIGITS, add, negate
from validation.verify_full_shell_dynamics import transition_table


ROUTE = ("E:+:ab", "V:+:a", "E:+:ac", "V:+:c", "E:+:bc", "V:+:b", "E:+:bd")
HORIZON = 18
ZERO = DIGITS.index("0")


def decode(ids, size):
    places = 3 ** np.arange(size - 1, -1, -1)
    return ((ids[:, None] // places) % 3).astype(np.int8)


def encode(rows):
    return rows @ (3 ** np.arange(rows.shape[1] - 1, -1, -1))


def edit_table(trit):
    words = [add(digit, trit) for digit in DIGITS]
    return np.array([DIGITS.index(w) if len(w) == 1 else -1 for w in words], dtype=np.int8)


def distances(cell, launch, opposite):
    result = {launch: 0, opposite: 0}
    queue = deque(result)
    while queue:
        v = queue.popleft()
        for w in cell.adjacency[v] - {CENTER}:
            if w not in result:
                result[w] = result[v] + 1
                queue.append(w)
    return result


def phase_check(fields, nodes):
    columns = [nodes.index(v) for v in ROUTE]
    hist = Counter()
    for a, b in product(fields[:, columns], repeat=2):
        change_a = np.count_nonzero(a[1:] != a[:-1])
        change_b = np.count_nonzero(b[1:] != b[:-1])
        start, end = int(a[0] != b[0]), int(a[-1] != b[-1])
        # Each early reader waits at the last address; each late one at the first.
        forward = (change_a + end) - (change_b + start)
        reversed_phase = (change_b + end) - (change_a + start)
        assert forward + reversed_phase == 2 * (end - start)
        hist[end - start] += 1
    assert hist == {-1: 818, 0: 2085, 1: 818}
    print("Balanced phase-averaged route gaps:", sorted(hist.items()))


def check_example(cell, nodes, example):
    port, receiver, fixed_word, vacuum_trace, source_trace = example
    for word, expected in (("0" * len(nodes), vacuum_trace), (fixed_word, source_trace)):
        state = dict(zip(nodes, word))
        state[CENTER] = "0"
        assert step(cell, state) == state
        other = cell.opposite[port]
        state[port] = add(state[port], "+")
        state[other] = add(state[other], "-")
        observed = []
        for tick in range(len(expected)):
            observed.append(state[receiver])
            state = step(cell, state)
        assert "".join(observed) == expected


def audit():
    cell = Cell()
    e = sorted(cell.layers["edges"])
    r = sorted(set(cell.nodes) - set(e) - {CENTER})
    nodes = e + r
    ne = len(e)
    g = transition_table(cell, e, r)
    f = transition_table(cell, r, e)
    fixed_e = np.flatnonzero(f[g] == np.arange(len(g)))
    bases = np.column_stack((decode(fixed_e, ne), decode(g[fixed_e], len(r))))
    antipodes = [nodes.index(cell.opposite[v]) for v in nodes]
    inverse = np.array([DIGITS.index(negate(d)) for d in DIGITS])
    balanced = (bases == inverse[bases[:, antipodes]]).all(axis=1)
    vacuum = (bases == ZERO).all(axis=1)
    assert (len(bases), balanced.sum(), vacuum.sum()) == (2391, 61, 1)
    phase_check(bases[balanced], nodes)
    plus, minus = edit_table("+"), edit_table("-")
    seen_bases = set()
    names = ("balanced", "full")
    trials = Counter()
    activity = {name: Counter() for name in names}
    delays = {name: Counter() for name in names}
    counter_offsets = {name: Counter() for name in names}
    first_counter_joint = {name: Counter() for name in names}
    examples = {}
    for p, q in enumerate(antipodes):
        valid = (plus[bases[:, p]] >= 0) & (minus[bases[:, q]] >= 0)
        seen_bases.update(np.flatnonzero(valid).tolist())
        base = bases[valid]
        init = base.copy()
        init[:, p], init[:, q] = plus[base[:, p]], minus[base[:, q]]
        ei, ri = encode(init[:, :ne]), encode(init[:, ne:])
        frames = []
        for tick in range(HORIZON + 3):
            frame = np.column_stack((decode(ei, ne), decode(ri, len(r))))
            frames.append(frame)
            # Opposite launch endpoints are on the same side of the partition.
            edited_side = (np.arange(len(nodes)) < ne) == (p < ne)
            untouched = ~edited_side if tick % 2 == 0 else edited_side
            assert np.array_equal(frame[:, untouched], base[:, untouched])
            ei, ri = f[ri], g[ei]
        assert np.array_equal(frames[HORIZON], frames[HORIZON + 2])
        frames = np.asarray(frames)
        hit = frames != base
        first = np.where(hit.any(axis=0), hit.argmax(axis=0), -1)
        osc = frames[HORIZON] != frames[HORIZON + 1]
        changes = np.count_nonzero(frames[1:HORIZON+1] != frames[:HORIZON], axis=0)
        ctrl = int(np.flatnonzero(vacuum[valid])[0])
        distance_map = distances(cell, nodes[p], nodes[q])
        distance = np.array([distance_map[v] for v in nodes])
        assert np.all((first[ctrl] == -1) | (first[ctrl] == distance))
        assert np.all((first == -1) | (first >= distance))
        # A continuing response can depart from the static background only
        # on one parity of ticks. Count missed opportunities after first arrival.
        ticks = np.arange(len(frames))[:, None, None]
        permitted = (ticks % 2) == (distance % 2)
        assert not np.any(hit & ~permitted)
        misses = np.count_nonzero(permitted & (ticks > first) & ~hit, axis=0)
        assert np.all(misses[ctrl, osc[ctrl]] == 0)
        remote = (np.arange(len(nodes)) != p) & (np.arange(len(nodes)) != q)
        for name in names:
            rows = ~vacuum[valid]
            if name == "balanced":
                rows = rows & balanced[valid]
            trials[name] += int(rows.sum())
            slots = rows[:, None] & remote
            for in_vac, in_run in product((False, True), repeat=2):
                count = np.count_nonzero(slots & (osc[ctrl] == in_vac) & (osc == in_run))
                activity[name][in_vac, in_run] += int(count)
            both = slots & osc[ctrl] & osc
            arrival_gap = (first - first[ctrl])[both]
            count_gap = (changes - changes[ctrl])[both]
            assert np.all(arrival_gap >= 0) and np.all(arrival_gap % 2 == 0)
            holes = misses[both]
            assert np.array_equal(-count_gap, arrival_gap + 2 * holes)
            for tag, cond in (("twelve ticks", arrival_gap == 12),
                              ("one missing response", holes == 1)):
                if name == "full" and tag not in examples and cond.any():
                    row, col = np.argwhere(both)[np.flatnonzero(cond)[0]]
                    def trace(index):
                        return "".join(DIGITS[x] for x in frames[:, index, col])
                    examples[tag] = (nodes[p], nodes[col], "".join(DIGITS[x] for x in base[row]),
                                     trace(ctrl), trace(row))
            delays[name].update(arrival_gap.tolist())
            counter_offsets[name].update(count_gap.tolist())
            first_counter_joint[name].update(zip(arrival_gap.tolist(), count_gap.tolist()))

    print("Backgrounds admitting a lossless launch, including vacuum:",
          len(seen_bases), "balanced:", sum(bool(balanced[i]) for i in seen_bases))
    for name in names:
        print(name, "nonvacuum launches:", trials[name])
        print("Late activity (vacuum, source):", sorted(activity[name].items()))
        print("First-arrival delay:", sorted(delays[name].items()))
        print("Cumulative change offsets:", sorted(counter_offsets[name].items()))
        print("Joint (arrival delay, cumulative offset):", sorted(first_counter_joint[name].items()))
    for label, example in examples.items():
        check_example(cell, nodes, example)
        print(label, "(launch, receiver, fixed word in E/R order, vacuum, experiment):", example)
    assert len(seen_bases) == 2389 and trials["full"] == 23830
    assert first_counter_joint["full"] == {
        (0, 0): 109248, (0, -2): 2400, (2, -2): 16416, (4, -4): 9840,
        (6, -6): 3984, (8, -8): 4416, (10, -10): 2112, (12, -12): 384,
    }
    assert trials["balanced"] == 1010
    assert first_counter_joint["balanced"] == {(0, 0): 5472, (2, -2): 672}


if __name__ == "__main__":
    audit()
