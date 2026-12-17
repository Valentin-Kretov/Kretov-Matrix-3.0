"""Finite shell experiments. Run from the root with python -m validation.verify_pair_readouts."""
from collections import Counter, deque
from functools import lru_cache
from itertools import combinations, product

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from ternary.engine import absolute, add, compare, multiply, negate, sign, subtract
from verify_pairwise_balance import require


def verify():
    cell = Cell()
    nodes = tuple(n for n in cell.nodes if n != CENTER)
    vacuum = "0" * len(nodes)
    opposite = [nodes.index(cell.opposite[n]) for n in nodes]
    seeds = ["".join("+" if j == i else "-" if j == opposite[i] else "0"
                     for j in range(len(nodes))) for i in range(len(nodes))]
    inputs = [vacuum] + seeds

    @lru_cache(None)
    def advance(w):
        s = dict(zip(nodes, w))
        s[CENTER] = "0"
        out = step(cell, s)
        return "".join(out[n] for n in nodes)

    def mix(a, b):
        return "".join(sign(add(x, y)) for x, y in zip(a, b))

    def orbit(w):
        states = []
        first = {}
        while w not in first:
            first[w] = len(states)
            states.append(w)
            w = advance(w)
        return states, first[w]

    histories = []
    for w in inputs:
        states, k = orbit(w)
        cycle = states[k:]
        require(k <= 4 and len(cycle) <= 2, "Single-seed horizon")
        histories.append(states + cycle * 6)

    def scores(size, ticks):
        signatures = [[tuple(row[t][i] for t in ticks) for row in histories]
                      for i in range(len(nodes))]
        return [len(set(zip(*(signatures[i] for i in ports))))
                for ports in combinations(range(len(nodes)), size)]

    require([max(scores(k, range(1, 6))) for k in (1, 2)] == [9, 21], "Passive lower bounds")
    require(max(scores(3, (1, 2))) == 25 and scores(3, (1, 2, 3)).count(27) == 96,
            "Three passive sensors")
    require([len({row[t] for row in histories}) for t in range(6)] == [27, 27, 27, 21, 11, 11],
            "Full snapshots")

    # Active-center assay. Only the first two ticks are required for decoding.
    reps = ["V:+:" + a for a in "abcd"]
    reps += ["E:+:" + a for a in ("ab", "ac", "ad", "bc", "bd", "cd")]
    reps += ["X:ab", "X:ac", "X:ad"]
    codes = [w for w in product("0+-", repeat=3) if next((v for v in w if v != "0"), "") == "+"]
    masks = []
    for k in range(3):
        mask = set()
        for v, w in zip(reps, codes):
            if w[k] != "0":
                mask.add(v if w[k] == "+" else cell.opposite[v])
        masks.append(mask)

    def active_step(s):
        result = {}
        for v in cell.nodes:
            h = "0"
            for u in cell.adjacency[v]:
                h = add(h, s[u])
            result[v] = negate(sign(h))
        return result

    decoded = set()
    for w in inputs:
        reading = []
        for mask in masks:
            s = dict(zip(nodes, w))
            s[CENTER] = "0"
            s.update(dict.fromkeys(mask, "0"))
            first = active_step(s)
            second = active_step(first)
            reading.append(first[CENTER] if first[CENTER] != "0" else negate(second[CENTER]))
        decoded.add(tuple(reading))
    require(len(decoded) == 27, "Active-center masks")

    late = []
    for ref in seeds:
        col = []
        for w in inputs:
            states, k = orbit(mix(w, ref))
            cycle = states[k:]
            require(len(cycle) <= 2, "Late phases")
            col.append(tuple(sorted((cycle[0], cycle[-1]))))
        late.append(col)
    for k, expected in ((1, 16), (2, 22), (3, 27)):
        results = [len(set(zip(*cols))) for cols in combinations(late, k)]
        require(max(results) == expected, "Late assay maximum")
    require(results.count(27) == 216, "Complete late designs")
    ports = [nodes.index(n) for n in ("E:+:ab", "E:+:ac", "E:+:ad")]
    references = [nodes.index(n) for n in ("E:+:ab", "E:-:ab", "X:ab")]
    def local_pair(phases):
        return tuple(sorted("".join(w[i] for i in ports) for w in phases))
    require(len({tuple(local_pair(late[i][j]) for i in references)
                 for j in range(len(inputs))}) == 27, "Local late decoder")

    def distances(i):
        d = {nodes[i]: 0, nodes[opposite[i]]: 0}
        queue = deque(d)
        while queue:
            u = queue.popleft()
            for v in cell.adjacency[u] - {CENTER}:
                if v not in d:
                    d[v] = d[u] + 1
                    queue.append(v)
        return [d[n] for n in nodes]

    def cumulative(values, ds):
        bins = ["0"] * (max(ds) + 1)
        for v, d in zip(values, ds):
            bins[d] = add(bins[d], v)
        for i in range(1, len(bins)):
            bins[i] = add(bins[i-1], bins[i])
        return bins

    def position(x, y):
        if x[-1] == "0":
            return "lost"
        signs = {compare(multiply(a, y[-1]), multiply(b, x[-1])) for a, b in zip(x, y)}
        if "+" in signs and "-" in signs:
            return "mixed"
        if "+" in signs:
            return "in"
        return "out" if "-" in signs else "equal"

    onset, late_positions, inward_ticks = Counter(), Counter(), Counter()
    for i, source in enumerate(seeds):
        ds = distances(i)
        for j, probe in enumerate(seeds):
            if j in (i, opposite[i]):
                continue
            s, p, joint = source, probe, mix(source, probe)
            seen = {}
            tags = []
            first = None
            while (s, p, joint) not in seen:
                t = len(tags)
                seen[s, p, joint] = t
                if joint != mix(s, p) and first is None:
                    first = t
                changed = {n for n, (a, b) in enumerate(zip(joint, s)) if a != b}
                require(not t or changed != {i, opposite[i]}, "Axis-only transfer")
                x = cumulative([absolute(subtract(a, b)) for a, b in zip(joint, s)], ds)
                y = cumulative([absolute(v) for v in p], ds)
                tag = position(x, y)
                if tag == "in":
                    inward_ticks[t] += 1
                tags.append(tag)
                s, p, joint = advance(s), advance(p), advance(joint)
            onset[first] += 1
            late_positions[tuple(sorted(set(tags[seen[s, p, joint]:])))] += 1
    require(onset == {None: 432, 2: 132, 3: 60}, "Pair interactions")
    require(inward_ticks == {3: 12}, "Transient inward shifts")
    require(late_positions == {("equal",): 336, ("lost",): 84, ("out",): 156,
                               ("equal", "out"): 48}, "Late radial profiles")
    print("Passive and late assays verified; pair interaction onsets:", dict(onset))
    print("Late radial comparison:", dict(late_positions))


if __name__ == "__main__":
    verify()
