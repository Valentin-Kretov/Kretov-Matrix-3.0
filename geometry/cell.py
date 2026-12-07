"""Kretov Matrix 3.0: labelled dual-tetrahedral cell.

Topology v1: center-to-vertices and center-to-intersections,
vertex-to-edge incidence, edge-to-intersection incidence.
No geometric positions are merged. Counts use the ternary engine.
Copyright (c) 2026 Valentin Alexandrovich Kretov.
"""

from itertools import combinations
from ternary.engine import add, multiply

LABELS = ("a", "b", "c", "d")
PAIRS = tuple(combinations(LABELS, 2))
CENTER = "C"


def complement(pair):
    return tuple(
        label for label in LABELS if label not in pair
    )


def vertex(pole, label):
    return f"V:{pole}:{label}"


def edge(pole, pair):
    return f"E:{pole}:{''.join(pair)}"


def intersection(pair):
    return f"X:{''.join(pair)}"


def count(items):
    result = "0"

    for _ in items:
        result = add(result, "+")

    return result


class Cell:
    def __init__(self):
        self.layers = {
            "center": (CENTER,),
            "vertices": tuple(
                vertex(p, v)
                for p in "-+" for v in LABELS
            ),
            "edges": tuple(
                edge(p, e)
                for p in "-+" for e in PAIRS
            ),
            "intersections": tuple(
                intersection(e) for e in PAIRS
            ),
        }

        self.nodes = tuple(
            n for layer in self.layers.values()
            for n in layer
        )

        self.adjacency = {
            n: set() for n in self.nodes
        }

        self.polarity = {CENTER: "0"}
        self.opposite = {CENTER: CENTER}

        for p, q in (("-", "+"), ("+", "-")):
            for v in LABELS:
                n = vertex(p, v)

                self.polarity[n] = p
                self.opposite[n] = vertex(q, v)

                self.connect(CENTER, n)

            for e in PAIRS:
                n = edge(p, e)

                self.polarity[n] = p
                self.opposite[n] = edge(q, e)

                for v in e:
                    self.connect(n, vertex(p, v))

        for e in PAIRS:
            n = intersection(e)

            self.polarity[n] = "0"
            self.opposite[n] = intersection(
                complement(e)
            )

            self.connect(CENTER, n)
            self.connect(n, edge("-", e))

            self.connect(
                n,
                edge("+", complement(e))
            )

    def connect(self, a, b):
        if a == b:
            raise ValueError(
                "Self-connections are forbidden"
            )

        self.adjacency[a].add(b)
        self.adjacency[b].add(a)

    def degree(self, node):
        return count(self.adjacency[node])

    def degree_sum(self):
        result = "0"

        for n in self.nodes:
            result = add(
                result,
                self.degree(n)
            )

        return result

    def connections(self):
        seen = set()

        for a in self.nodes:
            for b in sorted(self.adjacency[a]):
                key = frozenset((a, b))

                if key not in seen:
                    seen.add(key)
                    yield a, b


def self_test():
    cell = Cell()

    expected = {
        "center": "+",
        "vertices": "+0-",
        "edges": "++0",
        "intersections": "+-0",
    }

    # Structural layer cardinalities.
    for layer, value in expected.items():
        assert count(cell.layers[layer]) == value

    # Complete structural cell.
    assert count(cell.nodes) == "+000"

    # Peripheral architecture.
    assert count(
        set(cell.nodes) - {CENTER}
    ) == "+00-"

    # Total connection count.
    assert count(
        cell.connections()
    ) == "+-0--"

    # Central connectivity.
    assert cell.degree(CENTER) == "+---"

    # Vertex connectivity.
    for n in cell.layers["vertices"]:
        assert cell.degree(n) == "++"

    # Edge and intersection connectivity.
    for layer in ("edges", "intersections"):
        for n in cell.layers[layer]:
            assert cell.degree(n) == "+0"

    # Antipodal symmetry.
    pairs = set()

    for a in cell.nodes:
        b = cell.opposite[a]

        assert cell.opposite[b] == a

        assert cell.adjacency[b] == {
            cell.opposite[n]
            for n in cell.adjacency[a]
        }

        if a != CENTER:
            assert a != b
            pairs.add(frozenset((a, b)))

        assert a not in cell.adjacency[a]

        for n in cell.adjacency[a]:
            assert a in cell.adjacency[n]

    assert count(pairs) == "+++"

    # Ternary structural degree identity.
    assert cell.degree_sum() == "++-0+"

    assert cell.degree_sum() == multiply(
        "+-",
        count(cell.connections())
    )

    # Connectivity verification.
    reached = {CENTER}
    frontier = [CENTER]

    while frontier:
        n = frontier.pop()

        for b in cell.adjacency[n] - reached:
            reached.add(b)
            frontier.append(b)

    assert reached == set(cell.nodes)

    print("Dual tetrahedral cell self-tests passed.")
    print("Nodes (BT):", count(cell.nodes))
    print("Connections (BT):", count(cell.connections()))
    print("Degree sum (BT):", cell.degree_sum())
    print("Antipodal pairs (BT):", count(pairs))


if __name__ == "__main__":
    self_test()
