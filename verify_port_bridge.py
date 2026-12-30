"""Exact bridge from face matchings on Gamma27 to the ternary class operator."""
from itertools import combinations
from geometry.gamma27 import ADJACENCY as A, CENTER, laplacian
from geometry.cell import Cell
from validation.active_center.verify_class_operator import projector
from ternary.engine import add, subtract


def require(condition, label):
    if not condition:
        raise ValueError(label)


def trit_sum(values):
    total = "0"
    for value in values:
        total = (add if value > 0 else subtract)(total, "+")
    return total


def layer(u):
    return sum(map(abs, u))


def main():
    cell = Cell()
    labels = cell.layers["intersections"]
    ports = [u for u in A if layer(u) == 1]
    require(len(ports) == len(labels) == 6, "six ports")
    mass = [trit_sum(1 for u in A if layer(u) == i) for i in (1, 2, 3)]
    tested = 0
    for p in ports:
        sides = A[p] - {CENTER}
        ends = {e: {u for u in A[e] if layer(u) == 3} for e in sides}
        corners = set.union(*ends.values())
        require(len(sides) == len(corners) == 4, "square")
        covers = [pair for pair in combinations(sorted(sides), 2)
                  if not ends[pair[0]] & ends[pair[1]] and
                  ends[pair[0]] | ends[pair[1]] == corners]
        require(len(covers) == 2, "two perfect matchings")
        for pair in covers:
            links = [(CENTER, p)] + [(p, e) for e in pair]
            links.extend((e, v) for e in pair for v in ends[e])
            rows = [[int(layer(u) == i) - int(layer(v) == i) for i in (1, 2, 3)]
                    for u, v in links]
            k = [[trit_sum(r[i]*r[j] for r in rows if r[i] and r[j])
                  for j in range(3)] for i in range(3)]
            require(all(projector(cell, x) == (k, mass) for x in labels),
                    "class stiffness or mass differs")
            tested += 1

    # An independent check on the full, unclamped lattice.
    f = {u: 2 - layer(u) for u in A}
    require(laplacian(f) == {u: 3*x for u, x in f.items()}, "radial mode")
    require(9*f[CENTER]**2 == 2*sum(x*x for x in f.values()), "central weight")
    print(f"PASS | {tested} face matchings x 6 ternary ports | radial mode at 3")


if __name__ == "__main__":
    main()
