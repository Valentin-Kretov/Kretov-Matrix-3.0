"""Run from the root with python -m validation.verify_shell_seed_costs."""
from itertools import product

import numpy as np

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from ternary.engine import negate
from validation.verify_full_shell_dynamics import transition_table


def verify_two_seeds(cell, edges, rest):
    trials = 0
    for e, r, a, b in product(edges, rest, "-+", "-+"):
        state = dict.fromkeys(cell.nodes, "0")
        state[e], state[r] = a, b
        for _ in range(5):
            assert any(state[v] == "0" for v in edges + rest)
            state = step(cell, state)
        assert all(state[v] == negate(b) for v in edges)
        assert all(state[v] == negate(a) for v in rest)
        after = step(cell, state)
        assert after == ({v: negate(x) for v, x in state.items()} if a == b else state)
        trials += 1
    assert trials == 672
    return trials


def least_cost(labels, width, nlabels):
    # Counts of nonzero digits in the word order used by transition_table.
    weights = np.array([0], dtype=np.int16)
    for _ in range(width):
        weights = np.concatenate((weights + 1, weights, weights + 1))
    costs = np.full(nlabels, width + 1, dtype=np.int16)
    np.minimum.at(costs, labels, weights)
    return costs


def main():
    cell = Cell()
    edges = sorted(cell.layers["edges"])
    rest = sorted(set(cell.nodes) - {CENTER} - set(edges))
    print("Signed two-seed trials:", verify_two_seeds(cell, edges, rest))
    g = transition_table(cell, edges, rest)
    f = transition_table(cell, rest, edges)
    twice = f[g]
    ids = np.arange(len(g))
    fixed = ids[twice == ids]
    labels = ids
    for _ in range(9):  # The full-shell entry bound is 18 single ticks.
        labels = twice[labels]
    assert np.array_equal(twice[labels], labels)
    a = least_cost(labels, len(edges), len(g))[fixed]
    b = least_cost(labels[f], len(rest), len(g))[fixed]
    fixed_hist = np.bincount(a + b, minlength=27)
    cycle_hist = np.zeros(27, dtype=np.int64)
    for i in range(len(fixed) - 1):
        choices = np.minimum(a[i] + b[i+1:], b[i] + a[i+1:])
        cycle_hist += np.bincount(choices, minlength=27)
    assert (fixed_hist.sum(), cycle_hist.sum()) == (2391, 2857245)
    assert tuple(fixed_hist[:3]) == (1, 0, 2) and tuple(cycle_hist[:2]) == (0, 2)
    assert not any(fixed_hist[22:]) and not any(cycle_hist[22:])
    assert (fixed_hist[21], cycle_hist[21]) == (96, 4560)
    print("Cost | fixed states | two-cycles")
    for cost in range(22):
        print(cost, fixed_hist[cost], cycle_hist[cost])


if __name__ == "__main__":
    main()
