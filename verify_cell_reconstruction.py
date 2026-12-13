"""Verify reconstruction of the Kretov Matrix cell from its shell."""

from itertools import combinations, combinations_with_replacement, permutations, product
from random import Random

SIGNS = "-0+"
BALANCED = {("0", "0", "0"), *permutations(SIGNS)}


def equilibrium(rows):
    return all(column in BALANCED for column in zip(*rows))


def readings(size, relations):
    """Enumerate all sign assignments consistent with the given triples."""
    def search(state):
        while True:
            changed = False
            for triple in relations:
                choices = [
                    pattern for pattern in BALANCED
                    if all(state[i] in (None, sign)
                           for i, sign in zip(triple, pattern))
                ]
                if not choices:
                    return
                if len(choices) == 1:
                    for i, sign in zip(triple, choices[0]):
                        if state[i] is None:
                            state[i] = sign
                            changed = True
            if not changed:
                break
        if None not in state:
            yield tuple(state)
            return
        i = state.index(None)
        for sign in SIGNS:
            branch = state.copy()
            branch[i] = sign
            yield from search(branch)

    return list(search([None] * size))


def reconstruct(shell):
    labels = sorted({node for triple in shell for node in triple})
    index = {node: i for i, node in enumerate(labels)}
    relations = [tuple(index[node] for node in triple) for triple in shell]
    modes = readings(len(labels), relations)
    dual = [
        t for t in combinations_with_replacement(range(len(modes)), 3)
        if equilibrium([modes[i] for i in t])
    ]
    states = set(readings(len(modes), dual))
    observed = dict(zip(labels, zip(*modes)))
    if len(set(observed.values())) != len(labels):
        raise AssertionError("Two shell nodes have the same readings")
    missing, = states - set(observed.values())
    if not set(observed.values()) <= states or any(s != "0" for s in missing):
        raise AssertionError("Unexpected reconstructed states")
    # None is a new label for the unique missing state.
    observed[None] = missing
    triples = {
        frozenset(t) for t in combinations(observed, 3)
        if equilibrium([observed[node] for node in t])
    }
    return len(modes), len(states), triples


def verify():
    nodes = list(product(SIGNS, repeat=3))
    center = ("0", "0", "0")
    original = [t for t in combinations(nodes, 3) if equilibrium(t)]
    rng = Random(27)
    ids = list(range(26))
    rng.shuffle(ids)
    name = dict(zip((x for x in nodes if x != center), ids))
    name[center] = None
    shell = [tuple(rng.sample([name[x] for x in t], 3))
             for t in original if center not in t]
    rng.shuffle(shell)

    modes, states, recovered = reconstruct(shell)
    expected = {frozenset(name[x] for x in t) for t in original}
    if (len(shell), modes, states, len(recovered)) != (44, 7, 27, 57):
        raise AssertionError("Unexpected reconstruction counts")
    if recovered != expected:
        raise AssertionError("The reconstructed triples differ from the originals")
    print("44 shell triples -> 7 readings -> 27 states.")
    print("All 57 triples match, including all 13 through the recovered center.")


if __name__ == "__main__":
    verify()
