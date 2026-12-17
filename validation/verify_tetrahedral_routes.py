"""Run from the root with python -m validation.verify_tetrahedral_routes."""
from collections import Counter, deque
from itertools import combinations, permutations, product

from geometry.cell import CENTER, Cell
from ternary.engine import DIGITS, negate
from verify_pairwise_balance import pair_readout, require


def shortest(cell, source, allowed):
    distance = {source: 0}
    count = {source: 1}
    queue = deque([source])
    while queue:
        v = queue.popleft()
        for w in cell.adjacency[v] & allowed:
            if w not in distance:
                queue.append(w)
                distance[w] = distance[v] + 1
                count[w] = 0
            if distance[w] == distance[v] + 1:
                count[w] += count[v]
    return distance, count


def verify():
    cell = Cell()
    nodes = set(cell.nodes)
    shell = nodes - {CENTER}
    group = []
    for perm in permutations("abcd"):
        labels = dict(zip("abcd", perm))
        renaming = {CENTER: CENTER}
        for v in shell:
            prefix, word = v.rsplit(":", 1)
            renaming[v] = prefix + ":" + "".join(sorted(labels[a] for a in word))
        require(all({renaming[w] for w in cell.adjacency[v]} == cell.adjacency[renaming[v]]
                    for v in nodes), "Relabeling")
        group.append(renaming)
    essential = 0
    antipodes = Counter()
    for u, v in combinations(sorted(shell), 2):
        stabilizer = [p for p in group if p[u] == u and p[v] == v]
        fixed = {w for w in nodes if all(p[w] == w for p in stabilizer)}
        full, counts = shortest(cell, u, nodes)
        require(shortest(cell, u, fixed)[0].get(v) == full[v], "Invariant shortest route")
        needs_center = v not in shortest(cell, u, fixed - {CENTER})[0]
        essential += needs_center
        if cell.opposite[u] == v:
            bypass, ways = shortest(cell, u, shell)
            require(needs_center, "Antipodal routing")
            antipodes[u[0], full[v], counts[v], bypass[v], ways[v]] += 1
    require(essential == 115 and antipodes == {("V", 2, 1, 6, 12): 4,
                                               ("E", 4, 9, 6, 12): 6,
                                               ("X", 2, 1, 6, 8): 3}, "Route census")
    for a in DIGITS:
        require([b for b in DIGITS if pair_readout(a, b)[0] == "0"] == [negate(a)] and
                pair_readout("0", a)[1] == negate(a), "Unique resonant complement")
    words = list(product(DIGITS, repeat=4))
    for sign in "-+":
        for i, j in permutations(range(4), 2):
            start = tuple(sign if k == i else "0" for k in range(4))
            goal = tuple(sign if k == j else "0" for k in range(4))
            changes = [w for w in words if tuple(pair_readout(a, b)[0]
                       for a, b in zip(start, w)) == goal]
            require(changes == [tuple(pair_readout(a, b)[1] for a, b in zip(goal, start))],
                    "Unique transfer")
    print("All 325 pairs checked; center essential for 115 invariant routes, including all 13 axes.")


if __name__ == "__main__":
    verify()
