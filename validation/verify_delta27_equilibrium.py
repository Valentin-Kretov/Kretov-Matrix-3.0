"""Run from the repository root: python -m validation.verify_delta27_equilibrium"""
from itertools import combinations, product

from geometry.cell import count
from ternary.engine import DIGITS, add, multiply, negate, subtract

ZERO = "000"
NODES = tuple("".join(word) for word in product(DIGITS, repeat=3))


def opposite(x):
    return "".join(negate(t) for t in x)


def field_sum(x, y):
    # The units trit is the balanced representative modulo three.
    return "".join(add(a, b)[-1] for a, b in zip(x, y))


def compose(x, y):
    a, b, _ = x
    u, v, _ = y
    i, j, k = field_sum(x, y)
    twist = subtract(multiply(b, u), multiply(a, v))
    return i + j + add(k, twist)[-1]


def balanced(triple):
    return all(add(add(a, b), c) == "0" for a, b, c in zip(*triple))


def translates(operation):
    return {
        frozenset((x, operation(x, y), operation(x, opposite(y))))
        for x in NODES for y in NODES if y != ZERO
    }


def loop(operation, x, y):
    return operation(operation(operation(x, y), opposite(x)), opposite(y))


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def verify():
    shell_nodes = set(NODES) - {ZERO}
    for x in NODES:
        check(compose(x, ZERO) == compose(ZERO, x) == x, "identity")
        check(compose(x, opposite(x)) == ZERO, "inverse")
        check(compose(x, x) == opposite(x), "square")
        for y in NODES:
            for z in NODES:
                check(compose(compose(x, y), z) == compose(x, compose(y, z)),
                      "associativity")

    lines = translates(compose)
    check(lines == translates(field_sum), "different translated triples")
    equilibrium = {frozenset(t) for t in combinations(NODES, 3) if balanced(t)}
    check({t for t in lines if balanced(t)} == equilibrium, "equilibrium mismatch")
    central = {t for t in equilibrium if ZERO in t}
    check(central == {frozenset((ZERO, x, opposite(x))) for x in shell_nodes},
          "opposite pairs")
    sizes = tuple(count(group) for group in (lines, equilibrium, central, equilibrium - central))
    check(sizes == ("+++00", "+-0+0", "+++", "+--0-"), "triple counts")

    outcomes = {}
    for x, y in product(NODES, repeat=2):
        residue = loop(compose, x, y)
        a, b, _ = x
        u, v, _ = y
        expected = "00" + subtract(multiply(a, v), multiply(b, u))[-1]
        check(residue == expected and loop(field_sum, x, y) == ZERO, "loop")
        outcomes[residue] = add(outcomes.get(residue, "0"), "+")
    check(loop(compose, "+00", "0+0") == "00+", "orientation")
    print("Translated / equilibrium / central / shell counts (balanced ternary):", *sizes)
    print("Loop outcomes (node: balanced ternary count):", sorted(outcomes.items()))


if __name__ == "__main__":
    verify()
