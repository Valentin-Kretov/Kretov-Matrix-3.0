"""Kretov Matrix 3.0: exact audit of proposed physical relations.

These are author-proposed mappings, not physical derivations.
CODATA 2022 benchmarks: https://physics.nist.gov/cuu/pdf/all.pdf
Copyright (c) 2026 Valentin Alexandrovich Kretov.
"""
from ternary.engine import Rational, add, multiply, negate
from geometry.cell import Cell, CENTER, count


def proposals(cell):
    one = Rational(count(cell.layers["center"]))
    two = Rational(count(("-", "+")))
    three = Rational(count(("-","0","+")))
    vertices = Rational(count(cell.layers["vertices"]))
    edges = Rational(count(cell.layers["edges"]))
    intersections = Rational(count(cell.layers["intersections"]))
    shell = vertices + edges + intersections
    size = shell + one
    square = size * size
    axes = shell / two
    four = vertices / two
    faces = vertices  # tetrahedral face count equals vertex count
    rays = vertices + faces + one
    phase = one + intersections
    alpha = faces * intersections + edges * intersections + rays
    alpha = alpha + shell / square
    cycle = two * size
    return {
        "weak_mixing_candidate": intersections / shell,
        "inverse_alpha_geometric": alpha,
        "generation_classes": three,
        "muon_electron_candidate": intersections / four * alpha + one,
        "tau_electron_candidate": shell * alpha - vertices *
            (four + intersections + one),
        "solar_mixing_candidate": four / axes,
        "reactor_mixing_candidate": (vertices + faces) / square,
        "cp_phase_turns_candidate": -phase / size,
        "strong_coupling_candidate": three / shell + two / square,
        "higgs_vev_ratio_candidate": (one + axes) / size - phase / square,
        "dark_energy_fraction_candidate": (cycle - rays) / cycle,
        "matter_fraction_candidate": rays / cycle,
    }


def decimal_input(s):
    """Convert a published decimal string at the input boundary."""
    digits = dict(zip("0123456789",
                      ("0", "+", "+-", "+0", "++",
                       "+--", "+-0", "+-+", "+0-", "+00")))
    ten = "+0+"
    n, d = "0", "+"
    fractional = False
    for char in s:
        if char == ".":
            if fractional:
                raise ValueError("Repeated decimal point")
            fractional = True
            continue
        n = add(multiply(n, ten), digits[char])
        if fractional:
            d = multiply(d, ten)
    return Rational(n, d)


def main():
    p = proposals(Cell())
    assert p["dark_energy_fraction_candidate"] + p[
        "matter_fraction_candidate"] == Rational("+")
    assert p["generation_classes"] == Rational("+0")
    for name, value in p.items():
        print(name, "(BT):", value)
    references = {
        "inverse_alpha_geometric": "137.035999177",
        "muon_electron_candidate": "206.7682827",
    }
    for name, raw in references.items():
        ref = decimal_input(raw)
        difference = p[name] - ref
        print(name, "signed residual (BT):", difference)
    print("Exact formula audit completed.")


if __name__ == "__main__":
    main()
