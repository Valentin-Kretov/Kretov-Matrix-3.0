"""One simultaneous opposite reading calibrates a four-tick trace."""
from collections import Counter
from itertools import combinations_with_replacement, product

from ternary.engine import add, negate, sign
from validation.verify_active_center import ANCHORS, opposite, residue
from validation.verify_two_pulse_bridge import read


def backgrounds(addresses):
    yield "0" * len(addresses)
    for i in range(3):
        word = "".join(v[i] for v in addresses)
        yield word
        yield "".join(negate(a) for a in word)


def check_rule(combine):
    offsets = Counter()
    for pair in combinations_with_replacement(product(range(4), "-+"), 2):
        shift = ["0"] * 4
        for t, a in pair:
            shift[t] = combine(shift[t], a)
        offsets[tuple(shift)] += 1
    for anchor in ANCHORS:
        for i in range(3):
            plain, calibrated = Counter(), Counter()
            for word in backgrounds((*anchor, opposite(anchor[i]))):
                for shifts, ways in offsets.items():
                    trace = tuple(read(word[:3], s) for s in shifts)
                    plain[trace] += ways
                    extra = residue(word[3], shifts[0])
                    recovered = negate(residue(trace[0][i], extra))
                    assert recovered == shifts[0]
                    assert read(trace[0], negate(recovered)) == word[:3]
                    calibrated[trace, extra] += ways
            assert Counter(plain.values()) == {1:152, 2:36, 4:7}
            assert Counter(calibrated.values()) == {1:224, 4:7}
    print("All eight anchors and all three opposite choices verified.")


if __name__ == "__main__":
    check_rule(residue)
    check_rule(lambda a,b: sign(add(a,b)))
