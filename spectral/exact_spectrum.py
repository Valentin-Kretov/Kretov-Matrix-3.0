"""Kretov Matrix 3.0: exact characteristic polynomial and multiplicities.

Run: python spectral/exact_spectrum.py
All numerical coefficients are balanced ternary strings.
Copyright (c) 2026 Valentin Alexandrovich Kretov.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from geometry.cell import Cell, count
from ternary.engine import (
    add,
    subtract,
    multiply,
    negate,
    gcd,
    exact_quotient,
    Rational,
)


def total(values):
    result = "0"

    for value in values:
        result = add(result, value)

    return result


def characteristic(cell):
    """Faddeev-LeVerrier recurrence with exact trit arithmetic."""

    nodes = cell.nodes

    degrees = {
        a: cell.degree(a)
        for a in nodes
    }

    B = {
        a: {
            b: "+" if a == b else "0"
            for b in nodes
        }
        for a in nodes
    }

    coefficients = ["+"]
    k = "0"

    for _ in nodes:
        k = add(k, "+")

        C = {
            a: {
                b: subtract(
                    multiply(degrees[a], B[a][b]),
                    total(
                        B[n][b]
                        for n in cell.adjacency[a]
                    )
                )
                for b in nodes
            }
            for a in nodes
        }

        c = exact_quotient(
            negate(
                total(C[a][a] for a in nodes)
            ),
            k
        )

        coefficients.append(c)

        for a in nodes:
            C[a][a] = add(C[a][a], c)

        B = C

    assert all(
        v == "0"
        for row in B.values()
        for v in row.values()
    )

    # Coefficients in ascending powers.
    return tuple(reversed(coefficients))


def trim(p):
    p = list(p)

    while p and p[-1] == "0":
        p.pop()

    return tuple(p)


def primitive(p):
    p = trim(p)

    if not p:
        return p

    g = "0"

    for c in p:
        g = gcd(g, c)

    if p[-1].startswith("-"):
        g = negate(g)

    return tuple(
        exact_quotient(c, g)
        for c in p
    )


def derivative(p):
    k = "0"
    out = []

    for c in p[1:]:
        k = add(k, "+")
        out.append(multiply(k, c))

    return trim(out)


def pseudo_remainder(a, b):
    a, b = trim(a), trim(b)

    if not b:
        raise ZeroDivisionError("Zero polynomial")

    while a and len(a) >= len(b):

        # Host integers are used for sequence indexing only.
        shift = len(a) - len(b)

        leading = a[-1]

        r = [
            multiply(c, b[-1])
            for c in a
        ]

        for i, c in enumerate(b, shift):
            r[i] = subtract(
                r[i],
                multiply(leading, c)
            )

        a = primitive(r)

    return a


def polynomial_gcd(a, b):
    while b:
        a, b = b, pseudo_remainder(a, b)

    return primitive(a)


def divide_exact(a, b):
    a, b = trim(a), trim(b)

    if not b:
        raise ZeroDivisionError("Zero polynomial")

    q = ["0"] * max(
        0, len(a) - len(b) + 1
    )

    while a and len(a) >= len(b):
        shift = len(a) - len(b)

        c = exact_quotient(
            a[-1],
            b[-1]
        )

        q[shift] = c

        r = list(a)

        for i, v in enumerate(b, shift):
            r[i] = subtract(
                r[i],
                multiply(c, v)
            )

        a = trim(r)

    if a:
        raise ValueError(
            "Non-exact polynomial division"
        )

    return trim(q)


def square_free(p):
    """Extract exact spectral multiplicities without target roots."""

    g = polynomial_gcd(
        p,
        derivative(p)
    )

    w = divide_exact(p, g)
    m = "+"

    while w != ("+",):

        y = polynomial_gcd(w, g)
        z = divide_exact(w, y)

        if z != ("+",):
            yield m, z

        w = y
        g = divide_exact(g, y)

        m = add(m, "+")


def polynomial_multiply(a, b):
    out = ["0"] * (
        len(a) + len(b) - 1
    )

    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = add(
                out[i + j],
                multiply(x, y)
            )

    return trim(out)


def main():
    cell = Cell()

    # Derive the complete characteristic polynomial.
    p = characteristic(cell)

    # Monicity and exact trace verification.
    assert p[-1] == "+"
    assert p[-2] == negate(cell.degree_sum())

    # Verify exactly one zero eigenvalue.
    assert p[0] == "0"
    assert p[1] != "0"

    # For p(x) = x*q(x):
    # sum(1/lambda) = -q'(0)/q(0).
    reciprocal = Rational(
        negate(p[2]),
        p[1]
    )

    # Proposed physical projection from the source framework.
    candidate = (
        Rational(count(cell.nodes), "+-")
        * reciprocal
    )

    print(
        "Characteristic polynomial (BT, ascending):",
        p,
        flush=True
    )

    print(
        "Reciprocal sum (BT):",
        reciprocal,
        flush=True
    )

    print(
        "Spectral alpha candidate (BT):",
        candidate,
        flush=True
    )

    # Independently recover spectral multiplicities.
    rebuilt = ("+",)

    for m, factor in square_free(p):

        print(
            "Multiplicity (BT):",
            m,
            "Factor (BT, ascending):",
            factor,
            flush=True
        )

        remaining = m

        while remaining != "0":
            rebuilt = polynomial_multiply(
                rebuilt,
                factor
            )

            remaining = subtract(
                remaining,
                "+"
            )

    # Verify the complete exact factorization.
    assert rebuilt == p

    print("Exact factorization verified.")


if __name__ == "__main__":
    main()
