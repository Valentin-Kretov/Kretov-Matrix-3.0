from collections import Counter
from itertools import combinations, permutations, product
from random import Random

SIGNS = "-0+"
FLIP = str.maketrans("-+", "+-")
PATTERNS = {"000"} | {"".join(p) for p in permutations(SIGNS)}


def reconstruct(triples):
    """Recover opposite pairs using only the surviving triples."""
    counts = Counter(node for triple in triples for node in triple)
    poles = {node for node in counts if counts[node] == 8}
    neighbors = {node: set() for node in counts}
    for triple in triples:
        for a, b in combinations(triple, 2):
            neighbors[a].add(b)
            neighbors[b].add(a)

    axes = []
    remaining = poles.copy()
    while remaining:
        a = min(remaining)
        b, = poles - {a} - neighbors[a]
        axes.append((a, b))
        remaining.difference_update((a, b))

    by_address = {}
    for node in counts:
        signs = []
        for a, b in axes:
            if node in poles:
                sign = "+" if node == a else "-" if node == b else "0"
            elif a not in neighbors[node]:
                sign = "+"
            elif b not in neighbors[node]:
                sign = "-"
            else:
                sign = "0"
            signs.append(sign)
        by_address["".join(signs)] = node

    return {frozenset((node, by_address[address.translate(FLIP)]))
            for address, node in by_address.items()}


def verify():
    nodes = ["".join(p) for p in product(SIGNS, repeat=3)]
    full = [t for t in combinations(nodes, 3)
            if all("".join(column) in PATTERNS for column in zip(*t))]
    shell = [t for t in full if "000" not in t]
    if (len(full), len(shell)) != (57, 44):
        raise AssertionError("Unexpected triple counts")

    for seed in range(100):
        rng = Random(seed)
        labels = list(range(len(nodes)))
        rng.shuffle(labels)
        name = dict(zip(nodes, labels))
        hidden = [tuple(name[x] for x in t) for t in shell]
        hidden = [tuple(rng.sample(t, 3)) for t in hidden]
        rng.shuffle(hidden)

        recovered = reconstruct(hidden)
        expected = {frozenset(name[x] for x in t if x != "000")
                    for t in full if "000" in t}
        if len(recovered) != 13 or recovered != expected:
            raise AssertionError(f"Reconstruction failed for seed {seed}")

    print("57 total triples; 44 survive center deletion.")
    print("All 13 opposite pairs recovered in 100 relabelings.")


if __name__ == "__main__":
    verify()
