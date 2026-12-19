"""Paired route readings in Valentin Alexandrovich Kretov's Kretov Matrix 3.0.

Run with Python 3, from the project root:
    python -m validation.verify_staggered_clock_readout

Local trit updates and changes accumulated by the readers use the project's
balanced ternary engine. Python integers index, compare and count test cases.
Requires the validation and geometry modules from the project.
"""
from collections import Counter
from itertools import combinations, product

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from ternary.engine import add, subtract
from validation.verify_event_distances import fixed_backgrounds

START = "E:+:ab"


def as_integer(word):
    value = 0
    for digit in word:
        value = 3 * value + {"-": -1, "0": 0, "+": 1}[digit]
    return value


def count_changes(word):
    total = "0"
    for first, second in zip(word, word[1:]):
        if first != second:
            total = add(total, "+")
    return total


def shortest_route(cell, fixed):
    """Minimize edges of one common, predetermined walk with a fixed start.

    At each endpoint a bit set records precisely the pairs of fixed fields
    that still agree along the entire walk. Equal search states have the
    same possible continuations. All shell edges and backtracks are allowed.
    """
    pairs = list(combinations(fixed, 2))
    agree = {
        node: sum(1 << i for i, (a, b) in enumerate(pairs) if a[node] == b[node])
        for node in cell.nodes if node != CENTER
    }
    frontier = {(START, agree[START]): (START,)}
    bounds = []
    while frontier:
        bounds.append(min(mask.bit_count() for _, mask in frontier))
        for (_, mask), path in frontier.items():
            if mask == 0:
                return path, bounds
        following = {}
        for (endpoint, mask), path in frontier.items():
            for node in sorted(cell.adjacency[endpoint] - {CENTER}):
                key = node, mask & agree[node]
                following.setdefault(key, path + (node,))
        frontier = following
    raise RuntimeError("No identifying walk found")


def main():
    cell = Cell()
    fields = list(fixed_backgrounds(cell))
    assert len(fields) == 61
    route, bounds = shortest_route(cell, fields)
    assert bounds == [590, 252, 103, 32, 10, 2, 0]
    print("Least indistinguishable field pairs by walk length:", bounds)
    print("First shortest route:", " -> ".join(route))

    edges = set(cell.layers["edges"])
    routes = (route + (route[-1],), (route[0],) + route)
    histories = set()
    gaps = Counter()
    example_found = False
    for first, second in product(fields, repeat=2):
        even = {v: first[v] if v in edges else second[v] for v in cell.nodes}
        odd = step(cell, even)
        assert all(odd[v] == (second[v] if v in edges else first[v]) for v in cell.nodes)
        assert step(cell, odd) == even
        readings = []
        for walk in routes:
            word = "".join((even, odd)[tick % 2][v] for tick, v in enumerate(walk))
            readings.append(word)
        a, b = readings
        assert a[:-1] == "".join(first[v] for v in route)
        assert b[1:] == "".join(second[v] for v in route)
        histories.add((a, b))
        gap = as_integer(subtract(count_changes(a), count_changes(b)))
        gaps[gap] += 1
        if (a, b) == ("0+0-+-00", "00000000"):
            assert gap == 6
            example_found = True

    assert len(histories) == 3721 and example_found
    assert (sum(gaps.values()), gaps[0]) == (3721, 1089)
    print("Unique paired records:", len(histories))
    print("Difference of change counters (first minus second):", sorted(gaps.items()))
    print("Verified example 0+0-+-00 versus 00000000: 6 versus 0 changes.")


if __name__ == "__main__":
    main()
