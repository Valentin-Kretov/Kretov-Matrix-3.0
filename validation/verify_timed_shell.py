"""Run from the root with python -m validation.verify_timed_shell."""
from collections import Counter
from itertools import combinations, product

from geometry.cell import CENTER, Cell
from validation.verify_delta27_equilibrium import NODES, ZERO, balanced
from validation.verify_layer_observability import fields
from verify_pairwise_balance import TRITS, make_table, require


def audit():
    nodes = sorted(set(NODES) - {ZERO})
    triples = [t for t in combinations(nodes, 3) if balanced(t)]
    local = [t for t in triples if all(v.count("0") == 1 for v in t)]
    mixed = [t for t in triples if t not in local]
    states = set(fields(nodes, mixed))
    require(len(mixed) == 36 and len(local) == 8, "wrong constraints")
    require(len(states) == 7 and states == set(fields(nodes, triples)), "reduction")
    for t in local:
        readings = {tuple(s[nodes.index(v)] for v in t) for s in states}
        require(len(readings) == 7, "ordered anchor cannot decode")

    cell = Cell()
    edge_nodes = set(cell.layers["edges"])
    edges = sorted(v for v in edge_nodes if v < cell.opposite[v])
    rest = sorted(v for v in set(cell.nodes) - edge_nodes - {CENTER}
                  if v < cell.opposite[v])
    ewords = list(product(TRITS, repeat=len(edges)))
    rwords = list(product(TRITS, repeat=len(rest)))
    to_rest = make_table(cell, edges, rest, ewords, {s:i for i,s in enumerate(rwords)})
    multiplicities = Counter(Counter(to_rest).values())
    require(multiplicities == {1:112, 2:72, 3:14, 5:48, 7:13, 10:10},
            "different middle-time fiber")
    print("36 constraints:", len(states), "fields; ordered anchors checked:", len(local))
    print("Initial edge words:", len(ewords), "distinct next rest words:", len(set(to_rest)))


if __name__ == "__main__":
    audit()
