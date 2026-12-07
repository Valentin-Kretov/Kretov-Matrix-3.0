"""Kretov Matrix 3.0: exact balanced ternary graph operator.

Run from the repository root: python operator/generative.py
Copyright (c) 2026 Valentin Alexandrovich Kretov.
"""

from pathlib import Path
import sys

# Import path handling only; not part of numerical computation.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from geometry.cell import Cell, CENTER
from ternary.engine import add, subtract, multiply, negate


def total(values):
    result = "0"

    for value in values:
        result = add(result, value)

    return result


class GenerativeOperator:
    def __init__(self, cell=None):
        self.cell = Cell() if cell is None else cell
        self.nodes = self.cell.nodes

        # Structural adjacency matrix.
        self.A = {
            a: {
                b: "+" if b in self.cell.adjacency[a] else "0"
                for b in self.nodes
            }
            for a in self.nodes
        }

        # Structural degree matrix.
        self.D = {
            a: {
                b: self.cell.degree(a) if a == b else "0"
                for b in self.nodes
            }
            for a in self.nodes
        }

        # Unified generative operator: L = D - A.
        self.L = {
            a: {
                b: subtract(self.D[a][b], self.A[a][b])
                for b in self.nodes
            }
            for a in self.nodes
        }

    def apply(self, vector):
        """Apply the operator using native ternary arithmetic."""

        if set(vector) != set(self.nodes):
            raise ValueError(
                "Vector must cover every structural node"
            )

        return {
            a: total(
                multiply(self.L[a][b], vector[b])
                for b in self.nodes
            )
            for a in self.nodes
        }

    def trace(self):
        """Return the exact balanced ternary trace."""

        return total(
            self.L[n][n]
            for n in self.nodes
        )

    def quadratic_form(self, vector):
        """Evaluate the exact structural quadratic form."""

        applied = self.apply(vector)

        return total(
            multiply(vector[n], applied[n])
            for n in self.nodes
        )

    def edge_energy(self, vector):
        """Evaluate the sum of squared differences across connections."""

        return total(
            multiply(
                subtract(vector[a], vector[b]),
                subtract(vector[a], vector[b])
            )
            for a, b in self.cell.connections()
        )


def self_test():
    op = GenerativeOperator()

    # Structural consistency and antipodal symmetry.
    for a in op.nodes:
        assert total(op.L[a].values()) == "0"

        for b in op.nodes:
            assert op.L[a][b] == op.L[b][a]

            assert op.L[a][b] == op.L[
                op.cell.opposite[a]
            ][
                op.cell.opposite[b]
            ]

            assert op.L[a][b] == subtract(
                op.D[a][b],
                op.A[a][b]
            )

    # Uniform zero mode.
    uniform = {
        n: "+"
        for n in op.nodes
    }

    assert all(
        v == "0"
        for v in op.apply(uniform).values()
    )

    # Exact structural trace without normalization.
    assert op.trace() == "++-0+"
    assert op.trace() == op.cell.degree_sum()

    # Verify every basis vector and pair of basis vectors.
    for a in op.nodes:
        v = {
            n: "+" if n == a else "0"
            for n in op.nodes
        }

        assert op.apply(v) == {
            n: op.L[n][a]
            for n in op.nodes
        }

        assert op.quadratic_form(v) == op.edge_energy(v)

        for b in op.nodes:
            if a == b:
                continue

            w = {
                n: "+" if n == a else "-" if n == b else "0"
                for n in op.nodes
            }

            assert op.quadratic_form(w) == op.edge_energy(w)

    # Central impulse.
    central = {
        n: "+" if n == CENTER else "0"
        for n in op.nodes
    }

    assert op.quadratic_form(central) == "+---"
    assert op.edge_energy(central) == "+---"

    print("Generative operator self-tests passed.")
    print("Trace (BT):", op.trace())
    print("Uniform mode: zero")

    print(
        "Central impulse quadratic form (BT):",
        op.quadratic_form(central)
    )


if __name__ == "__main__":
    self_test()
