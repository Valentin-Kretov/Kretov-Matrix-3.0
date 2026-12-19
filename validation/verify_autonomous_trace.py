"""Autonomous records after drive removal in Valentin Alexandrovich Kretov's shell.

Run python -m validation.verify_autonomous_trace from the project root.
Requires Python 3 and the project modules. Assertions must be enabled.
The native trit rule supplies all dynamical transitions. Integers count test
cases, ticks and addresses. A zero input in the vacuum write is a prescribed
zero trit. The no-intervention control in the reference experiment is free.
"""
from functools import lru_cache
from itertools import product

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, add, negate, multiply

CELL = Cell()
NODES = tuple(CELL.nodes)
INDEX = {p: i for i, p in enumerate(NODES)}
EDGES = set(CELL.layers["edges"])
EMPTY = "0" * len(NODES)
REFERENCE = "+0-0"


@lru_cache(None)
def update(state):
    result = step(CELL, dict(zip(NODES, state)))
    return "".join(result[v] for v in NODES)


def clamp(state, port, value):
    out = list(state)
    out[INDEX[port]] = value
    out[INDEX[CELL.opposite[port]]] = negate(value)
    return "".join(out)


def write(state, port, digits):
    for digit in digits:
        state = update(clamp(state, port, digit))
    return state


@lru_cache(None)
def orbit(state, phase=0, clock=None):
    """Sample before the next clamp: stopping here performs no extra write."""
    seen, history = {}, []
    while (phase, state) not in seen:
        seen[phase, state] = len(history)
        history.append((phase, state))
        if clock is not None:
            state = clamp(state, clock, REFERENCE[phase])
            phase = (phase + 1) % len(REFERENCE)
        state = update(state)
    start = seen[phase, state]
    return tuple(history[:start]), tuple(history[start:])


def vacuum_test():
    for port in NODES:
        if port == CENTER:
            continue
        fixed = write(EMPTY, port, "++")
        for _ in range(4):
            fixed = update(fixed)
        assert update(fixed) == fixed and fixed[INDEX[port]] == "+"
        size = sum(d != "0" for d in fixed) // 2
        assert size == (7 if port.startswith("X:") else 10)
        for a, b in product(DIGITS, repeat=2):
            released = write(EMPTY, port, a+b)
            history, cycle = orbit(released)
            assert len(history) <= 3
            assert len(cycle) == (1 if a == b else 2)
            for t, (_, w) in enumerate(history + cycle + cycle):
                assert w[INDEX[port]] == (a, b)[t % 2]
            # Verify the full profile after an even number of free updates.
            w = released
            for _ in range(4):
                w = update(w)
            phases = (w, update(w))
            for t, y in enumerate(phases):
                for i, p in enumerate(NODES):
                    same_part = (p in EDGES) == (port in EDGES)
                    factor = (a, b)[t if same_part else 1 - t]
                    assert y[i] == multiply(factor, fixed[i])
            two_counts = sum(sum(d != "0" for d in y) // 2 for y in phases)
            assert two_counts == size * ((a != "0") + (b != "0"))
    print("All 26 oriented ports and all nine words verified (234 trials).")


def canonical_phase_set(cycle):
    return tuple(sorted(w for _, w in cycle))


def clock_histories(clock, source):
    controls = set()
    for start in range(len(REFERENCE)):
        controls.update(orbit(EMPTY, start, clock)[1])
    traces = {n: {digit: set() for digit in DIGITS} for n in (0, 1, 2)}
    for phase, base in controls:
        for digit in DIGITS:
            k, w = phase, base
            ticks = 0
            seen = set()
            while (min(ticks, 2), k, w) not in seen:
                # The category 2 contains every duration of at least two ticks.
                key = min(ticks, 2), k, w
                seen.add(key)
                transient, driven = orbit(w, k, clock)
                for _, released in transient + driven:
                    free_transient, free_cycle = orbit(released)
                    assert not free_transient
                    traces[key[0]][digit].add(canonical_phase_set(free_cycle))
                w = clamp(w, clock, REFERENCE[k])
                if digit != "0":
                    w = clamp(w, source, digit)
                w = update(w)
                k = (k + 1) % len(REFERENCE)
                ticks += 1
    return traces


def local_period(cycle, port):
    readings = "".join(w[INDEX[port]] for _, w in cycle)
    return next(d for d in range(1, len(readings) + 1)
                if len(readings) % d == 0 and readings[:d] * (len(readings) // d) == readings)


def phase_words(states, p):
    i = INDEX[p]
    return {w[i] + update(w)[i] for w in states}


def check_shutdown(clock, source, length, attractors):
    states = {d: {w for cyc in cs for w in cyc} for d, cs in attractors.items()}
    edge = "E:+:" + source.split(":")[1]
    receiver = "E:+:" + clock.split(":")[1]
    for digit in DIGITS:
        if length == 0 or digit == "0":
            expected = {"00"}
        elif length == 1:
            expected = {digit+"0", "0"+digit}
        else:
            expected = {digit+digit}
        observed = phase_words(states[digit], edge)
        assert observed == expected
        expected_sum = ("0", digit, add(digit, digit))[length]
        assert {add(x, y) for x, y in observed} == {expected_sum}
        if length == 2:
            periods = {local_period(orbit(w, k, clock)[1], receiver)
                       for w in states[digit] for k in range(len(REFERENCE))}
            assert periods == ({1, 2} if digit == "0" else {4})
    if length == 2:
        label = source.split(":")[1]
        opp = CELL.opposite[source].split(":")[1]
        preserved = {source: "+", CELL.opposite[source]: "-",
                     "E:+:"+label: "+", "E:-:"+label: "-",
                     "E:+:"+opp: "-", "E:-:"+opp: "+"}
        decoders = set()
        for v in NODES:
            vals = {g: {w[INDEX[v]] for w in states[g]} for g in DIGITS}
            if all(len(x) == 1 for x in vals.values()) and len(set.union(*vals.values())) == 3:
                decoders.add(v)
        assert decoders == set(preserved)
        for p, orientation in preserved.items():
            for g in DIGITS:
                assert all(w[INDEX[p]] == multiply(g, orientation) for w in states[g])
        assert [len(attractors[g]) for g in "0+-"] == [2, 3, 3]
        assert [len(states[g]) for g in "0+-"] == [4, 5, 5]
    return states


def first_arrival(background, port, receiver, sign):
    assert background[INDEX[port]] == background[INDEX[receiver]] == "0"
    baseline, altered = background, list(background)
    altered[INDEX[port]] = sign
    altered = "".join(altered)
    seen = set()
    while (baseline, altered) not in seen:
        if baseline[INDEX[receiver]] != altered[INDEX[receiver]]:
            return len(seen)
        seen.add((baseline, altered))
        baseline, altered = update(baseline), update(altered)
    return None


def occupied_pairs(state):
    """Count active antipodal pairs in a balanced background."""
    for port in NODES:
        if port != CENTER:
            assert state[INDEX[CELL.opposite[port]]] == negate(state[INDEX[port]])
    return sum(d != "0" for d in state) // 2


def radar_controls(clock_states):
    source = "X:ab"
    recorded = {w for a, b in product("+-", repeat=2)
                for _, w in orbit(write(EMPTY, source, a + b))[1]}
    for p, q in (("E:-:ad", "E:-:bc"), ("E:-:bc", "E:-:ad")):
        def times(xs):
            return {first_arrival(w, p, q, h) for w in xs for h in "+-"}
        assert times({EMPTY}) == {4}
        assert times(recorded) == {8}
        assert times(clock_states["0"]) == {4, 8}
        for g in "+-":
            assert times(clock_states[g]) == {8, None}
        # Compare two launches separated by one free tick on the same orbit.
        # Each entry gives the occupied pairs and the first remote deviation.
        expected = {
            "0": {(2, 8), (5, 4)},
            "+": {(6, 8), (7, 8), (9, None)},
            "-": {(6, 8), (7, 8), (9, None)},
        }
        for g, backgrounds in clock_states.items():
            for h in "+-":
                observations = {(occupied_pairs(w), first_arrival(w, p, q, h))
                                for w in backgrounds}
                assert observations == expected[g]
            for w in backgrounds:
                following = update(w)
                assert following in backgrounds
                first, second = occupied_pairs(w), occupied_pairs(following)
                if g == "0":
                    assert {first, second} == {2, 5}
                elif following == w:
                    assert first == 7
                else:
                    assert {first, second} == {6, 9}
    print("Both directions and probe signs: vacuum 4, two nonzero writes 8.")
    print("After reference history: control 4 or 8, written 8 or never.")


if __name__ == "__main__":
    vacuum_test()
    cases = 0
    for clock, source in product(CELL.layers["intersections"], repeat=2):
        if source in (clock, CELL.opposite[clock]):
            continue
        traces = clock_histories(clock, source)
        for duration in (0, 1, 2):
            states = check_shutdown(clock, source, duration, traces[duration])
        cases += 1
        if (clock, source) == ("X:ac", "X:ab"):
            radar_controls(states)
    assert cases == 24
    print("All 24 oriented intersection-port placements passed the shutdown tests.")
