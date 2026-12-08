"""Kretov Matrix 3.0: exact cyclotomic phase operator.
Copyright (c) 2026 Valentin Alexandrovich Kretov.
"""
from ternary.engine import add, negate, subtract, multiply, compare
from geometry.cell import Cell, CENTER, vertex, edge, intersection

ORDER = "+000"
OMEGA = "+00"
SHIFT = "+-+"


def residue(k):
    while compare(k, "0") == "-":
        k = add(k, ORDER)
    while compare(k, ORDER) != "-":
        k = subtract(k, ORDER)
    return k


def phase(u, v, omega=True, shift=True):
    if u == CENTER and v.startswith("V:+:"):
        return SHIFT if shift else "0"
    if v == CENTER:
        return negate(phase(v, u, omega, shift)) if u != CENTER else "0"
    if u.startswith("V:") and v.startswith("E:"):
        return multiply(u.split(":")[1], OMEGA) if omega else "0"
    if u.startswith("E:") and v.startswith("V:"):
        return negate(phase(v, u, omega, shift))
    return "0"


def operator(cell, omega=True, shift=True):
    # Entries are (balanced-ternary coefficient, phase exponent).
    # (c, k) represents c*z**k, where z is a primitive 27th root.
    return {
        (u, v): (cell.degree(u), "0") if u == v else
        ("-", residue(phase(u, v, omega, shift)))
        if v in cell.adjacency[u] else ("0", "0")
        for u in cell.nodes for v in cell.nodes
    }


def holonomy(cell, cycle, omega=True, shift=True):
    total = "0"
    for u, v in zip(cycle, cycle[1:] + cycle[:1]):
        if v not in cell.adjacency[u]:
            raise ValueError("Cycle contains a non-edge")
        total = add(total, phase(u, v, omega, shift))
    return residue(total)


def self_test():
    cell = Cell()
    reached = {CENTER}
    frontier = [CENTER]
    while frontier:
        for v in cell.adjacency[frontier.pop()] - reached:
            reached.add(v)
            frontier.append(v)
    assert reached == set(cell.nodes)
    cycle = (CENTER, vertex("+", "a"), edge("+", ("a", "b")),
             intersection(("c", "d")))
    for omega, shift, expected in (
        (False, False, "0"),
        (True, False, "+00"),
        (False, True, "+-+"),
        (True, True, "+--+"),
    ):
        matrix = operator(cell, omega, shift)
        trace = "0"
        for u in cell.nodes:
            trace = add(trace, matrix[u, u][0])
            for v in cell.nodes:
                c, k = matrix[u, v]
                assert matrix[v, u] == (c, residue(negate(k)))
        assert trace == cell.degree_sum() == "++-0+"
        h = holonomy(cell, cycle, omega, shift)
        assert h == expected
        assert holonomy(cell, cycle[::-1], omega, shift) == residue(negate(h))
        print("Omega:", omega, "Shift:", shift,
              "Holonomy (BT):", h, "Trace (BT):", trace)
    print("Exact phase checks passed.")


if __name__ == "__main__":
    self_test()
