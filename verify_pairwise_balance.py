"""Verify the pairwise-balanced shell in Kretov Matrix 3.0. Run from repo root."""
from collections import Counter
from itertools import product

from dynamics.ternary_automaton import step
from geometry.cell import CENTER, Cell
from ternary.engine import add, negate, sign

TRITS = "-0+"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def pair_readout(a, b):
    return sign(add(a, b)), sign(add(a, negate(b)))


def read_side(state, representatives):
    return tuple(state[u] for u in representatives)


def make_table(cell, inputs, outputs, input_words, output_ids):
    table = []
    for word in input_words:
        state = dict.fromkeys(cell.nodes, "0")
        for u, value in zip(inputs, word):
            state[u] = value
            state[cell.opposite[u]] = negate(value)
        after = step(cell, state)
        require(all(after[cell.opposite[u]] == negate(after[u]) for u in cell.nodes),
                "A balanced input produced an unbalanced output")
        table.append(output_ids[read_side(after, outputs)])
    return table


def main():
    for a, b in product(TRITS, repeat=2):
        require(pair_readout(*pair_readout(a, b)) == (a, b), "Pair inversion failed")
    cell = Cell()
    edge_nodes = set(cell.layers["edges"])
    shell = set(cell.nodes) - {CENTER}
    for u in shell:
        opposite = cell.opposite[u]
        require(opposite != u and cell.opposite[opposite] == u, "Invalid pairing")
        require({cell.opposite[v] for v in cell.adjacency[u]} == cell.adjacency[opposite],
                "Opposite neighborhoods differ")
        require(all((u in edge_nodes) != (v in edge_nodes)
                    for v in cell.adjacency[u] if v != CENTER), "Unexpected shell edge")
    edges = sorted(u for u in edge_nodes if u < cell.opposite[u])
    rest = sorted(u for u in shell - edge_nodes if u < cell.opposite[u])
    require((len(edges), len(rest)) == (6, 7), "Unexpected shell dimensions")
    edge_words = list(product(TRITS, repeat=len(edges)))
    rest_words = list(product(TRITS, repeat=len(rest)))
    edge_ids = {word: i for i, word in enumerate(edge_words)}
    rest_ids = {word: i for i, word in enumerate(rest_words)}
    to_edges = make_table(cell, rest, edges, rest_words, edge_ids)
    to_rest = make_table(cell, edges, rest, edge_words, rest_ids)
    polar = (edge_ids[read_side(cell.polarity, edges)], rest_ids[read_side(cell.polarity, rest)])
    polar_next = (to_edges[polar[1]], to_rest[polar[0]])
    fixed = periodic = polar_basin = 0
    entry_times = Counter()
    for edge_id, rest_id in product(range(len(edge_words)), range(len(rest_words))):
        e, r = edge_id, rest_id
        for t in range(6):
            next_e, next_r = to_edges[r], to_rest[e]
            if (to_edges[next_r], to_rest[next_e]) == (e, r):
                entry_times[t] += 1
                if t == 0:
                    periodic += 1
                    fixed += (next_e, next_r) == (e, r)
                polar_basin += (e, r) in (polar, polar_next)
                break
            e, r = next_e, next_r
        else:
            raise AssertionError(f"Outside the claimed five-step bound: {edge_id}, {rest_id}")
    cycles = (periodic - fixed) // 2
    require((sum(entry_times.values()), fixed, periodic, cycles, polar_basin) ==
            (1594323, 61, 3721, 1830, 114076), "Enumeration disagrees with reported counts")
    require(max(entry_times) == 5 and periodic == fixed**2, "Cycle classification failed")
    print("Balanced states:", sum(entry_times.values()))
    print("Fixed states:", fixed)
    print("Two-cycles:", cycles)
    print("First entry at steps 0 through 5:", [entry_times[t] for t in range(6)])
    print("States reaching the polarity cycle:", polar_basin)


if __name__ == "__main__":
    main()
