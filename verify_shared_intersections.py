"""Balanced fixed states of two Kretov Matrix 3.0 cells sharing C and six X sites.
Place in the project root and run with Python 3.9+ and assertions enabled.
Cells A and B have separate labels. Each common address is identified by name.
"""
from collections import defaultdict
from functools import lru_cache, reduce
from itertools import product
from types import SimpleNamespace

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell, count
from ternary.engine import DIGITS, add, negate, sign, multiply, exact_quotient, subtract

cell = Cell()
ports = tuple(cell.layers["intersections"])
port_reps = tuple(p for p in ports if p < cell.opposite[p])
edge_reps = tuple(p for p in cell.layers["edges"] if p.startswith("E:+:"))
shared = {CENTER, *ports}


def name(local, copy, seam=shared):
    return local if local in seam else (copy, local)


def joined_graph(seam=shared):
    adjacency = defaultdict(set)
    for copy in ("A", "B"):
        for u, v in cell.connections():
            a, b = name(u, copy, seam), name(v, copy, seam)
            adjacency[a].add(b)
            adjacency[b].add(a)
    return SimpleNamespace(nodes=tuple(adjacency), adjacency=adjacency)


def expand(field, representatives, word):
    for p, trit in zip(representatives, word):
        field[p] = trit
        field[cell.opposite[p]] = negate(trit)


def sum_at(field, p):
    return reduce(add, (field[q] for q in cell.adjacency[p]), "0")


def response(h):
    return negate(sign(h))


def candidates():
    # Fixed vertices are determined by the six independent edge trits.
    # A port word may be imposed during this one-cell enumeration. Its
    # actual fixed-state equation is evaluated once both cells are present.
    by_word = defaultdict(list)
    for edges in product(DIGITS, repeat=len(edge_reps)):
        field = dict.fromkeys(cell.nodes, "0")
        expand(field, edge_reps, edges)
        for v in cell.layers["vertices"]:
            field[v] = response(sum_at(field, v))
        inputs = tuple(sum_at(field, p) for p in port_reps)
        for word in product(DIGITS, repeat=len(port_reps)):
            expand(field, port_reps, word)
            if all(field[e] == response(sum_at(field, e)) for e in edge_reps):
                by_word[word].append((field.copy(), inputs))
    return by_word


def decimal(word):
    value = 0
    for t in word:
        value = 3 * value + {"-": -1, "0": 0, "+": 1}[t]
    return value


@lru_cache(maxsize=None)
def lookup_response(word):
    return response(reduce(add, word, "0"))


def independent_fixed_count(graph, opposite):
    # Enumerate the opposite half of the bipartition from the first search.
    # Each free node has neighbors only in the other half (center fixed at zero).
    visited = {CENTER}
    edges, rest = [], []
    for site in graph.nodes:
        if site in visited:
            continue
        visited.update((site, opposite[site]))
        local = site if site in shared else site[1]
        (edges if local in cell.layers["edges"] else rest).append(site)
    state = dict.fromkeys(graph.nodes, "0")
    neighbors = {u: tuple(graph.adjacency[u] - {CENTER}) for u in edges + rest}
    total = "0"
    for word in product(DIGITS, repeat=len(rest)):
        for u, t in zip(rest, word):
            state[u], state[opposite[u]] = t, negate(t)
        for u in edges:
            t = lookup_response(tuple(state[v] for v in neighbors[u]))
            state[u], state[opposite[u]] = t, negate(t)
        if all(state[u] == lookup_response(tuple(state[v] for v in neighbors[u])) for u in rest):
            total = add(total, "+")
    return total


def check_face_example():
    # One labelled face of the positive tetrahedron: its vertices and edge
    # sites. The six X intersections are a different choice of seam.
    seam = {CENTER, "V:+:a", "V:+:b", "V:+:c", "E:+:ab", "E:+:ac", "E:+:bc"}
    graph = joined_graph(seam)
    sample = dict.fromkeys(cell.nodes, "0")
    for p in cell.layers["edges"]:
        sample[p] = cell.polarity[p]
    for p in cell.layers["vertices"]:
        sample[p] = negate(cell.polarity[p])
    state = {name(p, copy, seam): sample[p] for copy in ("A", "B") for p in cell.nodes}
    assert step(graph, state) == state


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions for this verifier")
    check_face_example()
    graph = joined_graph()
    opposite = {name(u, copy): name(cell.opposite[u], copy)
                for copy in ("A", "B") for u in cell.nodes}
    assert all({opposite[v] for v in graph.adjacency[u]} == graph.adjacency[opposite[u]]
               for u in graph.nodes)
    tally = defaultdict(lambda: "0")
    example = None
    single_total = "0"
    for word, choices in candidates().items():
        single_total = add(single_total, count(1 for field, h in choices if step(cell, field) == field))
        for (a, ha), (b, hb) in product(choices, repeat=2):
            reading = tuple(response(add(x, y)) for x, y in zip(ha, hb))
            if reading != word:
                continue
            field = {name(u, copy): part[u] for copy, part in (("A", a), ("B", b)) for u in cell.nodes}
            assert all(field[opposite[u]] == negate(field[u]) for u in graph.nodes)
            assert step(graph, field) == field
            failures = count(part for part in (a, b) if step(cell, part) != part)
            tally[failures] = add(tally[failures], "+")
            if example is None and failures == "+-" and all(x == "0" for x in word):
                example = ("".join(a[u] for u in edge_reps), "".join(b[u] for u in edge_reps), ha, hb)
    fixed = reduce(add, tally.values(), "0")
    assert fixed == independent_fixed_count(graph, opposite)
    assert tuple(decimal(tally[k]) for k in ("0", "+", "+-")) == (227, 472, 138)
    two_cycles = exact_quotient(multiply(fixed, subtract(fixed, "+")), "+-")
    print("Nodes, isolated balanced fixed states:", decimal(count(graph.nodes)), decimal(single_total))
    print("Joined fixed states by number of restrictions that change in isolation:")
    for k in ("0","+","+-"):
        print(decimal(k), decimal(tally[k]))
    print("Balanced fixed states and distinct two-cycles:", decimal(fixed), decimal(two_cycles))
    print("Opposing inputs at neutral ports, edge words A and B:", example)


if __name__ == "__main__":
    main()
