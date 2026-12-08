"""Kretov Matrix 3.0: candidate synchronous ternary dynamics.

This rule is a new reproducible baseline, not a reconstruction of
the undocumented historical phase-dependent transition rule.
Copyright (c) 2026 Valentin Alexandrovich Kretov.
"""
from ternary.engine import add, subtract, negate, sign, compare, Rational
from geometry.cell import Cell, CENTER, count

TRITS = "-0+"


def step(cell, state):
    if set(state) != set(cell.nodes):
        raise ValueError("Invalid state domain")
    if state[CENTER] != "0" or any(v not in tuple(TRITS)
                                   for v in state.values()):
        raise ValueError("Expected trits and an invariant center")
    result = {CENTER: "0"}
    for u in cell.nodes:
        if u == CENTER:
            continue
        total = "0"
        for v in cell.adjacency[u]:
            total = add(total, state[v])
        result[u] = sign(negate(total))
    return result


def seed(cell, layer):
    return {u: "+" if u in cell.layers[layer] and u != CENTER
            else "0" for u in cell.nodes}


def activity(state):
    return count(u for u, s in state.items()
                 if u != CENTER and s != "0")


def orbit(cell, initial, limit="+00000"):
    state = dict(initial)
    seen = {}
    prefix = {}
    tick, cumulative = "0", "0"
    while True:
        key = tuple(state[u] for u in cell.nodes)
        if key in seen:
            start = seen[key]
            period = subtract(tick, start)
            inertia = subtract(cumulative, prefix[key])
            return start, period, Rational(inertia, period), inertia
        if compare(tick, limit) != "-":
            return None
        seen[key] = tick
        prefix[key] = cumulative
        cumulative = add(cumulative, activity(state))
        state = step(cell, state)
        tick = add(tick, "+")


def self_test():
    cell = Cell()
    zero = seed(cell, "center")
    assert step(cell, zero) == zero
    assert orbit(cell, zero) == ("0", "+", Rational("0"), "0")
    for layer in ("intersections", "edges", "vertices"):
        initial = seed(cell, layer)
        inverted = {u: negate(s) for u, s in initial.items()}
        assert step(cell, inverted) == {
            u: negate(s) for u, s in step(cell, initial).items()
        }
        result = orbit(cell, initial)
        assert result is not None
        assert orbit(cell, inverted) == result
        print(layer, "transient, period, mean, inertia (BT):", result)
    print("Candidate ternary automaton checks passed.")


if __name__ == "__main__":
    self_test()
