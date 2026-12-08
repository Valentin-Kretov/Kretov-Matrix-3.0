"""Kretov Matrix 3.0: recursive common-center topology.

Each shell node labels a child cell. All cell centers are
identified with one global center. Shell nodes remain distinct
at every scale. Parent-child labels are not extra graph edges.
This is an explicit candidate realization of the hierarchy.
Copyright (c) 2026 Valentin Alexandrovich Kretov.
"""
from ternary.engine import add, subtract, multiply, compare, canonical
from geometry.cell import Cell, CENTER, count

ORIGIN = ()


def dimensions(depth):
    depth = canonical(depth)
    if compare(depth, "+") == "-":
        raise ValueError("Depth must be positive")
    cell = Cell()
    shell = count(u for u in cell.nodes if u != CENTER)
    size = count(cell.nodes)
    edges = count(cell.connections())
    copies, shell_power, nominal, level = "0", "+", "+", "0"
    while compare(level, depth) == "-":
        copies = add(copies, shell_power)
        shell_power = multiply(shell_power, shell)
        nominal = multiply(nominal, size)
        level = add(level, "+")
    return {
        "nominal_addresses": nominal,
        "cell_copies": copies,
        "distinct_nodes": add("+", multiply(shell, copies)),
        "connections": multiply(edges, copies),
        "deepest_shell_nodes": shell_power,
        "center_degree": multiply(cell.degree(CENTER), copies),
    }


def build(depth):
    depth = canonical(depth)
    expected = dimensions(depth)
    cell = Cell()
    shell = tuple(u for u in cell.nodes if u != CENTER)
    graph = {ORIGIN: set()}
    frontier = [ORIGIN]
    level = "0"
    while compare(level, depth) == "-":
        children = []
        for parent in frontier:
            local = {CENTER: ORIGIN}
            for u in shell:
                node = parent + (u,)
                local[u] = node
                graph[node] = set()
                children.append(node)
            for u, v in cell.connections():
                a, b = local[u], local[v]
                graph[a].add(b)
                graph[b].add(a)
        frontier = children
        level = add(level, "+")
    assert count(graph) == expected["distinct_nodes"]
    return graph


def self_test():
    for depth in ("+", "+-", "+0"):
        d = dimensions(depth)
        graph = build(depth)
        degree_sum = "0"
        for u, neighbors in graph.items():
            assert u not in neighbors
            assert all(u in graph[v] for v in neighbors)
            degree_sum = add(degree_sum, count(neighbors))
        assert degree_sum == multiply("+-", d["connections"])
        assert count(graph[ORIGIN]) == d["center_degree"]
        reached = {ORIGIN}
        frontier = [ORIGIN]
        while frontier:
            u = frontier.pop()
            for v in graph[u] - reached:
                reached.add(v)
                frontier.append(v)
        assert reached == set(graph)
        print("Depth (BT):", depth, d)
    print("Recursive common-center topology checks passed.")


if __name__ == "__main__":
    self_test()
