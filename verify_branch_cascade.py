"""Branch and cascade audit for Valentin Alexandrovich Kretov's Kretov Matrix 3.0.

Run python verify_branch_cascade.py from the project root (Python 3.9+).
Requires verify_wave_chain.py. Reconstructs every four-cell collision from
that verifier. No floating point, readout-driven updates or reinjection.

The reference chain is A--B--C--D. Its readout is the B--C intersection.
Test one additional cell E, then a second gate E--F--G--H with F--G as its
declared readout. A side port can be repurposed at B, or the B--C site
itself can be shared. At every junction the original positive-sign sum
extends to all incident cells. Private addresses retain the negative-sign
rule. All cells share one pinned neutral center. Connecting two different
preparations gives the sender's initial trit to the identified site; the
receiver otherwise starts with the same preparation for all four inputs.
Each matched set of trajectories runs through the first repeated joint
state. Opposite addresses carry opposite trits throughout.

The release check disconnects E after each reachable tick. For an isolated
cell write W for minus the symmetric adjacency on the unpinned sites. Each
new trit s uniquely maximizes 2*s*h - s*s for its integer input h. Hence
2*y^T W x - ||x||^2 - ||y||^2 increases strictly from (z,x) to (x,y)
unless y=z. This finite system eventually has period one or two.
"""
from collections import Counter
from functools import lru_cache, reduce

import verify_wave_chain as wave
from ternary.engine import add, negate, sign

OFF, LEFT, RIGHT, BOTH = (), (0,), (2,), (0, 2)
INPUTS = (OFF, LEFT, RIGHT, BOTH)
ZERO_CELL = ("0" * len(wave.E), "0" * len(wave.V), "0" * len(wave.X))
FREE_X = {edges: tuple(map(wave.response, fields)) for edges, fields in wave.inputs.items()}


@lru_cache(maxsize=None)
def oriented(value, polarity):
    return value if polarity == "+" else negate(value)


@lru_cache(maxsize=None)
def joint_value(contributions):
    return sign(reduce(add, contributions, "0"))


class JunctionNetwork:
    """A junction identifies its labelled addresses, including their antipodes.

    Each leg is (cell, X-pair index, polarity relative to the junction).
    Shared sites use sign of their incident sum, as in the two-cell rule.
    This extends that rule to three cells when the readout itself is tapped.
    """
    def __init__(self, joints):
        self.joints = tuple(tuple(j) for j in joints)
        ports = [(k, i) for joint in self.joints for k, i, _ in joint]
        if len(ports) != len(set(ports)):
            raise ValueError("A local X pair cannot belong to two junctions")

    def step(self, state):
        edges, vertices, xs = zip(*state)
        out = [list(FREE_X[e]) for e in edges]
        for joint in self.joints:
            value = joint_value(tuple(oriented(wave.inputs[edges[k]][i], p)
                                      for k, i, p in joint))
            for k, i, p in joint:
                out[k][i] = oriented(value, p)
        return tuple((wave.edge[v, x], wave.vertex[e], "".join(y))
                     for e, v, x, y in zip(edges, vertices, xs, out))


def old_joints(network, start=0):
    return [[(start+a, i, "+"), (start+b, i, "+")]
            for a, b, pairs in network.seams for i in pairs]


def cases():
    for case in wave.launches():
        for single in range(len(wave.X)):
            mask = ({single} if single == case[1] else set(range(len(wave.X)))-{single})
            network = wave.Network(mask, False, 4)
            path, start = wave.comparison(network, case, INPUTS)
            gates = wave.gate_addresses(network, path, start)
            for name, early, late in gates:
                assert early[0] == late[0] == "0"
                # Normalize the signed OR response to plus. Its sum with the
                # later signed XOR is then the carry, read over two ticks.
                assert tuple(oriented(add(a,b),early[1]) for a,b in zip(early,late)) == (
                    "0", "0", "0", "+")
                # Search transient and full joint cycle for a raw carry:
                # 00, 10 and 01 agree while 11 differs at one address.
                assert not any(d[0] == d[1] == d[2] != d[3]
                               for group in path for cells in zip(*group)
                               for words in zip(*cells) for d in zip(*words))
                yield case, network, wave.X.index(name)


def branch_topology(network, case, output, mode):
    launch = case[1]
    spare, = set(range(len(wave.X))) - {launch, output}
    joints = old_joints(network)
    if mode == "separate":
        # Keep the launch and the readout. Reassign B's third pair to B--E.
        # Its former partner in the trunk becomes a free boundary address.
        old = next(joint for joint in joints if (1, spare, "+") in joint)
        joints.remove(old)
        return joints, [(1, spare, "+")]
    if mode == "tap":
        old = next(joint for joint in joints if (1, output, "+") in joint)
        joints.remove(old)
        return joints, old
    raise ValueError(mode)


def edit(cell, pair, value):
    e, v, x = cell
    return e, v, wave.swap_digit(x, pair, value)


def attach(trunk, tail, sender, pair, polarity):
    source, axis, _ = sender[0]
    value = oriented(trunk[source][2][axis], polarity)
    return trunk + (edit(tail[0], pair, value),) + tuple(tail[1:])


def frames(net, initial):
    advance = lru_cache(maxsize=256)(net.step)
    return wave.orbit(tuple(initial), lambda group: tuple(advance(s) for s in group))


def check_physical_graph(net, path, start):
    """Cross-check representative complete orbits on the explicit labelled graph."""
    cell = wave.CELL
    names = [{n: (k, n) for n in cell.nodes} for k in range(len(path[0][0]))]
    for local in names:
        local[wave.CENTER] = wave.CENTER
    shared = set()
    for j, joint in enumerate(net.joints):
        for k, i, polarity in joint:
            n = wave.X[i]
            names[k][n] = ("X", j, polarity)
            names[k][cell.opposite[n]] = ("X", j, negate(polarity))
        shared.update([("X", j, "+"), ("X", j, "-")])
    neighbors = {}
    for local in names:
        for n in cell.nodes:
            neighbors.setdefault(local[n], set()).update(local[q] for q in cell.adjacency[n])
    def unpack(state):
        values = {}
        for local, words in zip(names, state):
            for sites, word in zip((wave.E, wave.V, wave.X), words):
                for n, value in wave.expand(sites, word).items():
                    address = local[n]
                    assert values.setdefault(address, value) == value
        return values
    for tick, group in enumerate(path):
        later = wave.at(path, start, tick+1)
        for state, following in zip(group, later):
            values = unpack(state)
            expected = {wave.CENTER: "0"}
            for n, adj in neighbors.items():
                if n != wave.CENTER:
                    total = reduce(add, (values[q] for q in adj), "0")
                    expected[n] = sign(total) if n in shared else negate(sign(total))
            assert unpack(following) == expected


def gate_preserved(path, start, output):
    old = tuple(s[1][2][output] for s in wave.at(path, start, 4))
    new = tuple(s[1][2][output] for s in wave.at(path, start, 6))
    return (old[0] == new[0] == new[3] == "0" and old[1] == old[2] == old[3] != "0"
            and new[1] == new[2] != "0")


@lru_cache(maxsize=None)
def released_period(cell):
    """Release every E port at once, keeping its current trits and pinned center."""
    isolated = JunctionNetwork([])
    path, start = wave.orbit((cell,), isolated.step)
    return len(path) - start


def branch_observations(path, start):
    # Private node data exclude all X addresses, including the shared signal.
    arrival = next((t for t, group in enumerate(path)
                    if any(s[4][:2] != group[0][4][:2] for s in group[1:])), None)
    contact = any(wave.nonlinear(*digits)
                  for group in path for words in zip(*(s[4][:2] for s in group))
                  for digits in zip(*words))
    period_four = []
    for trial in (1, 2, 3):
        history = [s[trial][4][:2] for s in path[start:]]
        background = [s[0][4][:2] for s in path[start:]]
        period_four.append(wave.least_period(history) == 4 and len(set(background)) == 1
                           and any(a != b for a, b in zip(history, background)))
    # Disconnect E after each reachable tick, including transient phases.
    assert all(released_period(s[4]) in (1, 2) for group in path for s in group)
    return arrival, contact, any(period_four[:2]), period_four[2]


def side_tests(case, network, output, mode, results, validate=False):
    joints, sender = branch_topology(network, case, output, mode)
    trunk = [network.start(case, code) for code in INPUTS]
    # Three declared environments for E: resting trits or a copy of A or B.
    backgrounds = (ZERO_CELL, trunk[0][0], trunk[0][1])
    for background in backgrounds:
        for i in range(len(wave.X)):
            for polarity in ("+", "-"):
                net = JunctionNetwork(joints + [sender + [(4, i, polarity)]])
                initial = [attach(state, (background,), sender, i, polarity) for state in trunk]
                assert len({s[4] for s in initial}) == 1
                path, start = frames(net, initial)
                if validate:
                    check_physical_graph(net, path, start)
                observation = branch_observations(path, start)
                results[(mode, gate_preserved(path, start, output), *observation)] += 1


def cascade_tests(source_gate, receiver_gate, mode, results, direct=False, validate=False):
    case, network, output = source_gate
    receiver_case, receiver_net, receiver_output = receiver_gate
    joints, sender = branch_topology(network, case, output, mode)
    trunk = [network.start(case, code) for code in INPUTS]
    tail = receiver_net.start(receiver_case, OFF)
    # Attach an idle second gate via a free E port, or directly to the
    # canonical E--F input junction. Test both antipodal identifications.
    axes = [receiver_case[1]] if direct else sorted(set(range(len(wave.X))) - receiver_net.mask)
    wiring = mode + ("_to_input" if direct else "_via_E")
    for i in axes:
        for polarity in ("+", "-"):
            receiver = old_joints(receiver_net, 4)
            landing = [(4, i, polarity)]
            if direct:
                # Identify the sending junction with the canonical E--F
                # input pair itself. Extend the same signed-sum rule.
                receiver.remove([(4, i, "+"), (5, i, "+")])
                landing.append((5, i, polarity))
            net = JunctionNetwork(joints + receiver + [sender + landing])
            initial = [attach(state, tail, sender, i, polarity) for state in trunk]
            if direct:
                initial = [s[:5] + (edit(s[5], i, s[4][2][i]),) + s[6:] for s in initial]
            assert len({s[4:] for s in initial}) == 1
            path, start = frames(net, initial)
            if validate:
                check_physical_graph(net, path, start)
            private_f = any(any(s[5][:2] != group[0][5][:2] for s in group[1:]) for group in path)
            # If no first-gate signal reaches even the second readout without
            # z, neither nonconstant composition can satisfy its z=0 rows.
            readout_reached = any(len({s[5][2][receiver_output] for s in group}) > 1
                                  for group in path)
            results[(wiring, gate_preserved(path, start, output), private_f, readout_reached)] += 1


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    side, cascade = Counter(), Counter()
    gates = list(cases())
    assert len(gates) == 96
    for source in gates:
        case, network, output = source
        for mode in ("separate", "tap"):
            check = source is gates[0]
            side_tests(case, network, output, mode, side, validate=check)
            for receiver in gates:
                validate = check and receiver is source
                cascade_tests(source, receiver, mode, cascade, validate=validate)
                cascade_tests(source, receiver, mode, cascade, direct=True, validate=validate)
    assert side == {
        ("separate", True, None, False, False, False): 960,
        ("separate", True, 9, False, False, False): 768,
        ("tap", False, None, False, False, False): 576,
        ("tap", False, 5, True, True, True): 384,
        ("tap", False, 5, True, False, False): 768,
    }
    assert sum(cascade.values()) == 92160
    assert all(not reached for _, _, _, reached in cascade)
    assert sum(n for (_, _, private_f, _), n in cascade.items() if private_f) == 13824
    print("Source collision preparations:", len(gates))
    print("Five cells: (wiring, original gate, first private E arrival, nonlinear E, single-input period four, two-input period four)")
    for row, count in side.items():
        print(count, row)
    print("Eight cells: (wiring, original gate, private F reached, F/G readout reached with the other input idle)")
    for row, count in cascade.items():
        print(count, row)
    print("Eight-cell wirings checked:", sum(cascade.values()))


if __name__ == "__main__":
    main()
