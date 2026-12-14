"""Verify the interlayer equality graph. Run from the repository root."""
from itertools import combinations
from validation.verify_layer_observability import NODES, ZERO, balanced, fields
from ternary.engine import add, negate, multiply, subtract, exact_quotient


def layer(v):
    return sum(a != "0" for a in v)


def endpoint_pair(triple):
    middle, = (v for v in triple if layer(v) == 2)
    corner = [v for v in triple if layer(v) == 3]
    return middle, corner[0] if corner else middle.index("0")


def tree_count(edges):
    vertices = list(dict.fromkeys(v for edge in edges for v in edge))
    n = len(vertices)
    matrix = [["0"] * n for _ in vertices]
    for a, b in edges:
        i, j = vertices.index(a), vertices.index(b)
        matrix[i][i] = add(matrix[i][i], "+")
        matrix[j][j] = add(matrix[j][j], "+")
        matrix[i][j] = subtract(matrix[i][j], "+")
        matrix[j][i] = subtract(matrix[j][i], "+")
    # Matrix-tree cofactor, evaluated by fraction-free elimination.
    m = [row[:-1] for row in matrix[:-1]]
    last = "+"
    for k in range(n-2):
        pivot = m[k][k]
        assert pivot.startswith("+")
        for i in range(k+1, n-1):
            for j in range(k+1, n-1):
                numerator = subtract(multiply(pivot, m[i][j]), multiply(m[i][k], m[k][j]))
                m[i][j] = exact_quotient(numerator, last)
        last = pivot
    return m[-1][-1]


def cut_field(cut, nodes):
    """Trit witness from a cut containing at most one axis hub."""
    indicator = lambda vertex: "+" if vertex in cut else "0"
    inner = {(i,s): negate(indicator(i)) if s == "+" else "0"
             for i in range(3) for s in "-+"}
    result = []
    for v in nodes:
        axes = [i for i in range(3) if v[i] != "0"]
        if len(axes) == 1:
            i, = axes
            value = inner[i,v[i]]
        elif len(axes) == 2:
            i = v.index("0")
            value = add(indicator(i), negate(indicator(v)))
            for j in axes:
                value = add(value, negate(inner[j,negate(v[j])]))
        else:
            value = indicator(v)
            for i in axes:
                value = add(value, inner[i,v[i]])
        assert value in ("-", "0", "+")
        result.append(value)
    return tuple(result)


def main():
    nodes = sorted(set(NODES) - {ZERO})
    triples = [t for t in combinations(nodes, 3) if balanced(t)
               and any(layer(v) != 2 for v in t)]
    edges = [endpoint_pair(t) for t in triples]
    vertices = set(v for e in edges for v in e)
    assert (len(vertices), len(set(edges))) == (23,36)
    components = {v: {v} for v in vertices}
    tree = []
    for t,(a,b) in zip(triples,edges):
        if b not in components[a]:
            merged = components[a] | components[b]
            for v in merged:
                components[v] = merged
            tree.append(t)
    assert len(tree) == 22 and set(fields(nodes, tree)) == set(fields(nodes, triples))
    for omitted in tree:
        reachable = {endpoint_pair(omitted)[0]}
        for _ in vertices:
            for t in tree:
                a,b = endpoint_pair(t)
                if t != omitted and (a in reachable or b in reachable):
                    reachable.update((a,b))
        cut = reachable if len(reachable & {0,1,2}) <= 1 else vertices - reachable
        w = dict(zip(nodes,cut_field(cut,nodes)))
        for t,(a,b) in zip(triples,edges):
            residual = add(add(w[t[0]],w[t[1]]),w[t[2]])
            assert (residual == "0") == ((a in cut) == (b in cut))
    count = tree_count(edges)
    decimal = 0  # Output conversion only.
    for digit in count:
        decimal = 3 * decimal + {"-": -1, "0": 0, "+": 1}[digit]
    assert decimal == 222264000
    print("Minimum:", len(tree), "optimal subsets (balanced ternary, decimal):", count, decimal)


if __name__ == "__main__":
    main()
