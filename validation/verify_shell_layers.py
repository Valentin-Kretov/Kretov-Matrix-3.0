"""Run from the repository root: python -m validation.verify_shell_layers"""
from itertools import combinations

from geometry.cell import count
from ternary.engine import add
from validation.verify_delta27_equilibrium import NODES, ZERO, balanced, check


def verify():
    shell = {p: count(t for t in p if t != "0") for p in NODES if p != ZERO}
    counts = {}
    for triple in combinations(shell, 3):
        if balanced(triple):
            # Preserve multiplicities: the fixed positions below correspond
            # to distances one, two and three, respectively.
            profile = tuple(count(p for p in triple if shell[p] == d)
                            for d in ("+", "+-", "+0"))
            counts[profile] = add(counts.get(profile, "0"), "+")
    expected = {("+-", "+", "0"): "++0", ("+", "+", "+"): "+0-0",
                ("0", "+0", "0"): "+0-"}
    check(counts == expected, "Unexpected shell triple profiles")
    for profile, total in expected.items():
        print(profile, total)


if __name__ == "__main__":
    verify()
