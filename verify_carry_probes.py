"""Verify fixed-probe reconstruction for the Kretov Matrix finite cell."""
from collections import Counter
from itertools import combinations

from ternary.engine import add
from validation.verify_delta27_equilibrium import (
    NODES, ZERO, check, dot, field_sum, opposite, translates,
)


def reading(line, direction):
    total = "0"
    for node in line:
        total = add(total, dot(direction, node))
    return {"-0": "-", "0": "0", "+0": "+"}[total]


def verify():
    probes = tuple(r for r in NODES if r != ZERO and r < opposite(r))
    lines = [line for line in translates(field_sum) if ZERO not in line]
    words = [tuple(reading(line, r) for r in probes) for line in lines]
    check(len(words) == len(set(words)) == 104, "outer line signatures")
    indices = range(len(probes))
    differences = Counter(
        frozenset(i for i in indices if a[i] != b[i])
        for a, b in combinations(words, 2)
    )
    distances = Counter()
    for positions, multiplicity in differences.items():
        distances[len(positions)] += multiplicity
    check(distances == {3: 364, 4: 1404, 5: 1404, 6: 2184}, "distance counts")

    # A collision occurs exactly when every differing coordinate is erased.
    good = Counter()
    for size in range(len(probes) + 1):
        for omitted in combinations(indices, size):
            erased = frozenset(omitted)
            unique = all(not positions <= erased for positions in differences)
            if size == 3:
                coplanar = any(all(dot(probes[i], n) == "0" for i in omitted)
                               for n in probes)
                check(unique == (not coplanar), "three-erasure criterion")
            if unique:
                good[len(probes) - size] += 1
    check(good == {10: 234, 11: 78, 12: 13, 13: 1}, "fixed-probe counts")
    print("Line pairs by distance:", dict(sorted(distances.items())))
    print("Successful probe sets by size:", dict(sorted(good.items())))


if __name__ == "__main__":
    verify()
