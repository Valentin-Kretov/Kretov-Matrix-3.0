"""Kretov Matrix 3.0: explicit balanced ternary arithmetic.

Numerals are canonical strings of '-', '0', '+' (most significant first).
Host integers are used only for sequence indexing and control, not values.
Copyright (c) 2026 Valentin Alexandrovich Kretov.
"""
from itertools import zip_longest

DIGITS = "-0+"
NEG = {"-": "+", "0": "0", "+": "-"}

# Pair -> (carry, digit)
ADD = {
    "--": ("-", "+"), "-0": ("0", "-"), "-+": ("0", "0"),
    "0-": ("0", "-"), "00": ("0", "0"), "0+": ("0", "+"),
    "+-": ("0", "0"), "+0": ("0", "+"), "++": ("+", "-"),
}

ORDER = {
    "--": "0", "-0": "-", "-+": "-",
    "0-": "+", "00": "0", "0+": "-",
    "+-": "+", "+0": "+", "++": "0",
}


def canonical(x):
    if not isinstance(x, str) or not x or any(t not in DIGITS for t in x):
        raise ValueError("Expected a balanced ternary integer")
    return x.lstrip("0") or "0"


def negate(x):
    return canonical("".join(NEG[t] for t in canonical(x)))


def add(a, b):
    a, b = canonical(a), canonical(b)
    carry = "0"
    out = []

    for x, y in zip_longest(reversed(a), reversed(b), fillvalue="0"):
        c1, digit = ADD[x + y]
        c2, digit = ADD[digit + carry]

        # c1 and c2 cannot both be nonzero for three input trits.
        carry = ADD[c1 + c2][1]
        out.append(digit)

    out.append(carry)
    return canonical("".join(reversed(out)))


def subtract(a, b):
    return add(a, negate(b))


def multiply(a, b):
    a, b = canonical(a), canonical(b)
    result = "0"

    for t in b:
        result = canonical(result + "0")

        if t == "+":
            result = add(result, a)
        elif t == "-":
            result = subtract(result, a)

    return result


def sign(x):
    return canonical(x)[0]


def compare(a, b):
    return sign(subtract(a, b))


def absolute(x):
    x = canonical(x)
    return negate(x) if sign(x) == "-" else x


def divmod_positive(a, b):
    """Exact quotient and remainder for a >= 0, b > 0.

    Quotient digits are selected by ternary shifted subtraction.
    The remainder is always nonnegative and smaller than b.
    """
    a, b = canonical(a), canonical(b)

    if sign(a) == "-" or sign(b) != "+":
        raise ValueError(
            "Require nonnegative dividend and positive divisor"
        )

    q, r, place, scaled = "0", a, "+", b

    while compare(scaled, r) != "+":
        scaled += "0"
        place += "0"

    while True:
        while compare(r, scaled) != "-":
            r = subtract(r, scaled)
            q = add(q, place)

        if place == "+":
            break

        scaled = canonical(scaled[:-1])
        place = canonical(place[:-1])

    return q, r


def gcd(a, b):
    a, b = absolute(a), absolute(b)

    while b != "0":
        _, r = divmod_positive(a, b)
        a, b = b, r

    return a


def exact_quotient(a, b):
    q, r = divmod_positive(absolute(a), absolute(b))

    if r != "0":
        raise ValueError("Non-exact quotient")

    return negate(q) if sign(a) != sign(b) else q


class Rational:
    """Exact rational with canonical trit-string numerator and denominator."""

    def __init__(self, numerator, denominator="+"):
        n, d = canonical(numerator), canonical(denominator)

        if d == "0":
            raise ZeroDivisionError(
                "Arithmetic zero is not a divisor"
            )

        if sign(d) == "-":
            n, d = negate(n), negate(d)

        g = gcd(n, d)

        self.n = exact_quotient(n, g)
        self.d = exact_quotient(d, g)

    def __add__(self, other):
        return Rational(
            add(
                multiply(self.n, other.d),
                multiply(other.n, self.d)
            ),
            multiply(self.d, other.d)
        )

    def __neg__(self):
        return Rational(negate(self.n), self.d)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        return Rational(
            multiply(self.n, other.n),
            multiply(self.d, other.d)
        )

    def __truediv__(self, other):
        return Rational(
            multiply(self.n, other.d),
            multiply(self.d, other.n)
        )

    def __eq__(self, other):
        return (
            isinstance(other, Rational)
            and (self.n, self.d) == (other.n, other.d)
        )

    def __repr__(self):
        return f"{self.n}/{self.d}"


def self_test():
    assert add("+", "+") == "+-"
    assert add("-", "-") == "-+"

    # Fundamental structural identity: shell + center = cell.
    assert add("+00-", "+") == "+000"

    # Vertices + edges + intersections + center.
    assert add(
        add("+0-", "++0"),
        add("+-0", "+")
    ) == "+000"

    # Recursive structural capacity.
    assert multiply("+000", "+000") == "+000000"

    assert subtract("+000", "+") == "+00-"

    # Diametrical pairs.
    assert divmod_positive("+00-", "+-") == ("+++", "0")

    # Exact rational reduction.
    assert Rational("+-0", "+00-") == Rational("+0", "+++")

    assert (
        Rational("+-+", "+000")
        + Rational("+-0", "+000")
        == Rational("+++", "+000")
    )

    assert (
        Rational("+", "+-")
        * Rational("+-", "+")
        == Rational("+")
    )

    assert Rational("0", "+000") == Rational("0")

    # Arithmetic consistency checks.
    samples = (
        "0", "+", "-", "+-", "-+",
        "++", "--", "+00-", "-00+"
    )

    for a in samples:
        for b in samples:
            assert add(a, b) == add(b, a)
            assert subtract(add(a, b), b) == a
            assert multiply(a, b) == multiply(b, a)

            for c in DIGITS:
                assert multiply(
                    a, add(b, c)
                ) == add(
                    multiply(a, b),
                    multiply(a, c)
                )

    print("Balanced ternary self-tests passed.")


if __name__ == "__main__":
    self_test()
