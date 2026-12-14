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


def dot(x, y):
    total = "0"
    for a, b in zip(x, y):
        total = add(total, multiply(a, b))
    return total[-1]


def scaled(trit, x):
    return "".join(multiply(trit, a) for a in x)


def flag_generators(p, normal):
    # Adapt a basis to the axis p in the plane with the given normal.
    b = next(x for x in NODES if dot(normal, x) == "0" and x not in (ZERO, p, opposite(p)))
    c = next(x for x in NODES if dot(normal, x) != "0")
    basis = {
        (i, j, k): field_sum(field_sum(scaled(i, p), scaled(j, b)), scaled(k, c))
        for i, j, k in product(DIGITS, repeat=3)
    }
    upper = {x: basis[add(i, j)[-1], j, k] for (i, j, k), x in basis.items()}
    lower_index = {x: basis[i, add(j, k)[-1], k] for (i, j, k), x in basis.items()}
    return upper, lower_index


def line_orbit(start, generators):
    reached = {start}
    pending = [start]
    while pending:
        line = pending.pop()
        for transform in generators:
            image = frozenset(transform[x] for x in line)
            if image not in reached:
                reached.add(image)
                pending.append(image)
    return reached


def verify_switching(lines, equilibrium, central):
    axes = [p for p in NODES if "0" not in p and p.startswith("+")]
    modes = {p: flag_generators(p, p) for p in axes}
    outer = lines - central
    shell = equilibrium - central
    for p, q in combinations(axes, 2):
        generators = modes[p] + modes[q]
        check(line_orbit(next(iter(central)), generators) == central, "central orbit")
        check(line_orbit(next(iter(shell)), generators) == outer, "outer orbit")

    q = "++-"
    before = ("+00", "-++", "0--")
    after = tuple(field_sum(x, scaled(dot(q, x), q)) for x in before)
    check(frozenset(before) in shell and frozenset(after) in outer - shell,
          "one-step loss of exact balance")
    print("All six mode pairs verified. Outer / balanced / carry counts (balanced ternary):",
          count(outer), count(shell), count(outer - shell))


def verify_carry_reconstruction(outer):
    directions = [x for x in NODES if x != ZERO and x < opposite(x)]
    observed = {}
    for line in outer:
        hits = {}
        for r in directions:
            a, b, c = (dot(r, x) for x in line)
            total = add(add(a, b), c)
            if total != "0":
                check(total in ("+0", "-0"), "unexpected carry")
                hits[r] = total[0]
        check(count(hits) == "+0", "carry support size")
        axis, = (d for d in directions if all(dot(r, d) == "0" for r in hits))
        normal, = (r for r in directions if dot(r, axis) == "0" and r not in hits)
        observed.setdefault((axis, normal), set()).add(line)

        for r, s in combinations(hits, 2):
            recovered = frozenset(x for x in NODES
                                  if dot(r, x) == hits[r] and dot(s, x) == hits[s])
            check(recovered == line, "signed probes failed to recover the line")

    flags = {(d, m) for d in directions for m in directions if dot(d, m) == "0"}
    check(set(observed) == flags, "unobserved or spurious flag")
    for d, m in flags:
        pair = observed[d, m]
        line = next(iter(pair))
        check(pair == {line, frozenset(opposite(x) for x in line)}, "opposite lines")
        generators = flag_generators(d, m)
        fixed = {t for t in outer
                 if all(frozenset(g[x] for x in t) == t for g in generators)}
        check(fixed == pair, "carry pair differs from generator-fixed lines")
    print("Carry reconstruction verified for every outer line and every flag.")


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

    verify_switching(lines, equilibrium, central)
    verify_carry_reconstruction(lines - central)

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
