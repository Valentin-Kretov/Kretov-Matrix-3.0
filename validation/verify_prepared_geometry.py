"""Run from the root with python -m validation.verify_prepared_geometry."""
from collections import Counter
from itertools import combinations

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell, complement
from ternary.engine import negate
from validation.verify_tetrahedral_routes import shortest
from verify_pairwise_balance import require


def verify():
    cell = Cell()
    shell = set(cell.nodes) - {CENTER}
    dist = {n: shortest(cell, n, shell)[0] for n in shell}
    total = Counter()
    for prefix in ("E:+:", "E:-:", "X:"):
        for label in ("ab", "ac", "ad"):
            u, v = prefix + label, prefix + "".join(complement(label))
            for g in "-+":
                base = dict.fromkeys(cell.nodes, "0")
                for w in shell:
                    a, b = dist[u][w], dist[v][w]
                    if a != b:
                        value = g if a < b else negate(g)
                        base[w] = negate(value) if min(a, b) % 2 else value
                s = dict.fromkeys(cell.nodes, "0")
                s[u], s[v] = g, negate(g)
                final_tick = 2 if prefix == "X:" else 3
                for t in range(final_tick + 1):
                    for w in shell:
                        expected = base[w] if min(dist[u][w], dist[v][w]) <= t else "0"
                        require(s[w] == expected, "Wavefront mismatch")
                    if t < final_tick:
                        s = step(cell, s)
                        if t == 0:
                            s[u], s[v] = g, negate(g)
                require(s == base and step(cell, s) == s, "Fixed target")
                ports = sorted(w for w in shell if s[w] == "0")
                require(len(ports) == 12, "Neutral ports")
                times = {}
                for p in ports:
                    for sign in "-+":
                        state = base.copy()
                        state[p] = sign
                        seen, arrivals = set(), {}
                        while (key := tuple(state[n] for n in cell.nodes)) not in seen:
                            for q in ports:
                                if state[q] != "0":
                                    arrivals.setdefault(q, len(seen))
                            seen.add(key)
                            state = step(cell, state)
                        times[p, sign] = arrivals
                for p, q in combinations(ports, 2):
                    a, b = p.rsplit(":", 1)
                    x, y = q.rsplit(":", 1)
                    strand_p = b if a == "E:+" else complement(b)
                    strand_q = y if x == "E:+" else complement(y)
                    predicted = None
                    if set(strand_p).isdisjoint(strand_q):
                        if a == x:
                            predicted = 8
                        elif "X" in (a, x):
                            predicted = 7
                    reads = [times[i, h].get(j) for i, j in ((p, q), (q, p)) for h in "-+"]
                    actual = reads[0]
                    if actual is None or actual <= dist[p][q] or len(set(reads)) != 1:
                        actual = None
                    require(predicted == actual, "Strand prediction")
                    total[actual] += 1
    require(total == {None: 936, 7: 144, 8: 108}, "Geometry census")
    print("All 18 preparations and 1,188 neutral port pairs verified.")


if __name__ == "__main__":
    verify()
