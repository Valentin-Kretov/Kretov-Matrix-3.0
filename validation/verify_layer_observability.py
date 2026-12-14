"""Finite shell observability audit. Run: python -m validation.verify_layer_observability"""
from collections import Counter
from itertools import combinations, permutations

from validation.verify_delta27_equilibrium import NODES, ZERO, balanced

ALLOWED = set(permutations("-0+")) | {("0", "0", "0")}


def fields(nodes, triples):
    solutions = []
    def visit(values):
        domains = {v: set("-0+") for v in nodes if v not in values}
        for t in triples:
            choices = [p for p in ALLOWED if all(v not in values or values[v] == a
                                                 for v, a in zip(t, p))]
            if not choices:
                return
            for i, v in enumerate(t):
                if v in domains:
                    domains[v].intersection_update(p[i] for p in choices)
        if not domains:
            solutions.append(tuple(values[v] for v in nodes))
            return
        v = min(domains, key=lambda x: (len(domains[x]), x))
        for a in sorted(domains[v]):
            visit(values | {v: a})
    visit({})
    return solutions


def project(word, indices):
    return tuple(word[i] for i in indices)


def audit():
    nodes = sorted(set(NODES) - {ZERO})
    mid = [v for v in nodes if v.count("0") == 1]
    triples = [t for t in combinations(nodes, 3) if balanced(t)]
    local = [t for t in triples if all(v in mid for v in t)]
    mwords = fields(mid, local)
    words = fields(nodes, triples)
    print("local and shell fields", len(mwords), len(words))
    print("local degrees", Counter(v for t in local for v in t))
    for k in range(len(mid)+1):
        bases = [s for s in combinations(range(len(mid)),k)
                 if len({project(w,s) for w in mwords}) == len(mwords)]
        if bases:
            print("minimum size, number, first basis", k, len(bases), project(mid,bases[0]))
            break
    ids = [nodes.index(v) for v in mid]
    fiber = Counter(project(w, ids) for w in words)
    print("extension multiplicity: number of middle fields",
          Counter(fiber[m] for m in mwords))
    for layer in (1,3):
        histograms = set()
        for v in nodes:
            if 3-v.count("0") == layer:
                sizes = Counter(project(w, ids + [nodes.index(v)]) for w in words)
                histograms.add(tuple(sorted(Counter(sizes.values()).items())))
        print("anchor layer, fiber histograms",layer,histograms)
    assert (len(local),len(triples),len(mwords),len(words)) == (8,44,69,7)
    assert Counter(fiber[m] for m in mwords) == {0:62,1:7}
    assert k == 5 and len(bases) == 384
    # Follow the all-zero branch of any adaptive four-query strategy.
    minimum_zero_fiber = min(sum(all(w[i] == "0" for i in s) for w in mwords)
                             for s in combinations(range(len(mid)), 4))
    assert minimum_zero_fiber == 3
    coordinates = {tuple(v[i] for v in nodes) for i in range(3)}
    flip = {"+":"-", "-":"+", "0":"0"}
    signed = coordinates | {tuple(flip[a] for a in w) for w in coordinates}
    assert set(words) == signed | {("0",)*len(nodes)}
    pair = [nodes.index("++0"), nodes.index("+0+")]
    assert len({project(w,pair) for w in words}) == 7
    for v in ("+00","+++"):
        print("single anchor fibers at its own tick", v,
              Counter(w[nodes.index(v)] for w in words))
    print("triples",Counter(tuple(sorted(3-v.count("0") for v in t)) for t in triples))


if __name__ == "__main__":
    audit()
