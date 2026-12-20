"""Wave-to-wave carrier audit for Valentin Alexandrovich Kretov's Kretov Matrix 3.0.

Run python verify_wave_carrier.py in the repository root with Python 3.9+
and assertions enabled. Uses verify_wave_chain.py and verify_branch_cascade.py
from revision e65486a55b01d5bc9e4ca75cf2c86d9f65b74999. Field arithmetic uses
the project's native balanced-ternary engine. Integer indices count ticks.

The readout is fixed before testing: the receiver's central shared X port.
A carrier-dependent response compares the four original preparations against
the same running-clock control. The freeze intervention preserves the initial
signed port values. Equality of traces includes the entire transient and a
common recurrent period; it is stronger than equality of decoded outputs.
The original prepared receiver and its unforced stationary state are both
tested in the two-oscillator experiment. No energy observable is specified.
"""
from collections import Counter
from functools import lru_cache
from itertools import product
from math import lcm

import verify_wave_chain as w
import verify_branch_cascade as b


def scan(gates):
    source_words = Counter()
    clocks = Counter()
    quiet = Counter()
    generator = None
    for case, net, port in gates:
        trace, k = w.comparison(net, case, b.INPUTS)
        assert k == 9 and len(trace) == 13
        assert all(g[0] == g[3] for g in trace[k:])
        source_words[tuple("".join(g[i][1][2][port] for g in trace) for i in range(4))] += 1
        joints, sender = b.branch_topology(net, case, port, "tap")
        trunk = [net.start(case, code) for code in b.INPUTS]
        for bg, axis, polarity in product((b.ZERO_CELL, trunk[0][0], trunk[0][1]), range(3), "+-"):
            tap = sender + [(4, axis, polarity)]
            machine = b.JunctionNetwork(joints + [tap])
            path, start = b.frames(machine, [b.attach(s, (bg,), sender, axis, polarity) for s in trunk])
            if not b.branch_observations(path, start)[-1]:
                continue
            cycle = path[start:]
            assert len(cycle) == 4 and len({g[0] for g in cycle}) == 1
            clocks["".join(g[3][1][2][port] for g in cycle)] += 1
            terms = tuple(b.oriented(w.inputs[cycle[0][0][j][0]][i], p) for j,i,p in tap)
            quiet[terms] += 1
            if generator is None:
                generator = machine, tap, port, cycle
    assert sum(clocks.values()) == 384 and generator is not None
    return source_words, clocks, quiet, generator


def set_port(state, left_cell, axis, digit):
    cells = list(state)
    for i in (left_cell, left_cell + 1):
        cells[i] = b.edit(cells[i], axis, digit)
    return tuple(cells)


def replay(receiver, source, clock, phase, data_sign, clock_sign, freeze=False):
    """Prescribe the two traces at the existing input pairs at each tick.
    Store the common forcing phase as well as receiver states before testing
    for recurrence. Input conventions: four data words with clock off, then on.
    """
    case, net, output = receiver
    samples, start, source_port = source
    _, _, carrier_port, cycle = clock
    idle = net.start(case, b.OFF)
    advance = lru_cache(maxsize=256)(net.advance)

    def impose(cells, tick, i):
        data = samples[tick][i % 4][1][2][source_port]
        cg = cycle[(phase if freeze else tick+phase) % 4][0 if i < 4 else 3]
        reference = cg[1][2][carrier_port]
        cells = set_port(cells, 0, case[1], b.oriented(data, data_sign))
        return set_port(cells, 2, case[1], b.oriented(reference, clock_sign))

    def step(state):
        tick, cells = state
        tick = start if tick+1 == len(samples) else tick+1
        return tick, tuple(impose(advance(s), tick, i) for i,s in enumerate(cells))

    initial = tuple(impose(idle, 0, i) for i in range(8))
    path, k = w.orbit((0,initial), step)
    return [tuple(s[1][2][output] for s in cells) for _,cells in path], k


def offset(joint, n):
    return [(j+n,p,s) for j,p,s in joint]


def closed_setup(receiver, source_gate, clock, phase, data_sign, clock_sign):
    """Source cells 0..3, free-running carrier 4..8, receiver 9..12.
    Merge source readout with receiver input one; merge the generator's shared
    X site with input two. The shared-site positive sign rule now reads four
    or five cells respectively. After assembly there are no clamped sites
    other than the original pinned center. A port identification gives donors
    priority over the two initial receiver trits; all other receiver trits
    start identically. Source and carrier are never reset or rephased.
    """
    sc, sn, sp = source_gate
    rc, rn, rp = receiver
    oscillator, tap, cp, cycle = clock
    left = b.old_joints(sn)
    source_junction = [(1,sp,"+"),(2,sp,"+")]
    left.remove(source_junction)
    middle = [offset(j,4) for j in oscillator.joints if tuple(j) != tuple(tap)]
    right = b.old_joints(rn,9)
    for j in (9,11):
        right.remove([(j,rc[1],"+"),(j+1,rc[1],"+")])
    data_join = source_junction + [(j,rc[1],data_sign) for j in (9,10)]
    clock_join = offset(tap,4) + [(j,rc[1],clock_sign) for j in (11,12)]
    machine = b.JunctionNetwork(left+middle+right+[data_join,clock_join])
    initial = []
    for mode in (0,3):
        oscillator_state = cycle[phase][mode]
        reference = b.oriented(oscillator_state[1][2][cp],clock_sign)
        for code in b.INPUTS:
            source_state = sn.start(sc,code)
            rx = set_port(rn.start(rc,b.OFF),0,rc[1],b.oriented(source_state[1][2][sp],data_sign))
            initial.append(source_state + oscillator_state + set_port(rx,2,rc[1],reference))
    return machine, initial, clock_join


def simulate(net, initial, clamps=(), validate=False):
    if clamps:
        def held_step(s):
            out = list(net.step(s))
            for joint in clamps:
                donor, axis, p = joint[0]
                held = b.oriented(s[donor][2][axis],p)
                for j,i,p in joint:
                    out[j] = b.edit(out[j],i,b.oriented(held,p))
            return tuple(out)
        cached = lru_cache(maxsize=256)(held_step)
        return w.orbit(tuple(initial),lambda group: tuple(cached(s) for s in group))
    path,k = b.frames(net,initial)
    if validate:
        b.check_physical_graph(net,path,k)
    return path,k


def output_trace(path,k,cell,port):
    return [tuple(s[cell][2][port] for s in group) for group in path], k


def closed(receiver, source_gate, clock, phase, data_sign, clock_sign, validate=False, freeze=False):
    net, initial, joint = closed_setup(receiver,source_gate,clock,phase,data_sign,clock_sign)
    path,k = simulate(net,initial,(joint,) if freeze else (),validate=validate)
    return output_trace(path,k,10,receiver[2])


def classify(rows, k):
    """Separate data dependence, clock-enabled detection, nonlinear interaction
    and a persistent nonzero relative phase change of the four-tick output.
    For the last test compare carrier-only and data+carrier at the same tick.
    """
    data_off = any(any(r[i] != r[0] for i in (1,2,3)) for r in rows)
    data_on = any(any(r[i+4] != r[4] for i in (1,2,3)) for r in rows)
    mixed = any(w.nonlinear(r[0],r[i],r[4],r[4+i]) for r in rows for i in (1,2,3))
    recurring = rows[k:]
    carrier = tuple(r[4] for r in recurring)
    shift = False
    if w.least_period(carrier) == 4:
        for i in (5,6,7):
            sequence = tuple(r[i] for r in recurring)
            if sequence != carrier and any(sequence == carrier[d:] + carrier[:d] for d in (1,2,3)):
                shift = True
    return data_off, data_on, mixed, shift



def two_clocks(receiver, generator, phase_a, phase_b, data_sign, clock_sign,
               settled=False, validate=False, hold=()):
    """Two copies of the five-cell oscillator feed a single four-cell receiver.
    Off/on is encoded by each donor's exact stationary/cyclic configuration.
    They run freely after a single port identification. No wave is replayed.
    """
    rc, rn, readout = receiver
    oscillator, tap, cp, cycle = generator
    receiver_state = rn.start(rc, b.OFF)
    if settled:
        history, k = w.orbit(receiver_state, rn.advance)
        assert len(history) == k+1
        receiver_state = history[k]
    local_joints = [j for j in oscillator.joints if j != tuple(tap)]
    joints = list(local_joints) + [offset(j,5) for j in local_joints]
    tail = b.old_joints(rn,10)
    drives = []
    for start, donor_offset, polarity in ((10,0,data_sign),(12,5,clock_sign)):
        tail.remove([(start,rc[1],"+"),(start+1,rc[1],"+")])
        drives.append(offset(tap,donor_offset) + [(i,rc[1],polarity) for i in (start,start+1)])
    joints.extend(drives)
    net = b.JunctionNetwork(joints + tail)
    initial = []
    for on_a,on_b in ((0,0),(3,0),(0,3),(3,3)):
        a, b_state = cycle[phase_a][on_a], cycle[phase_b][on_b]
        rx = set_port(receiver_state,0,rc[1],b.oriented(a[1][2][cp],data_sign))
        rx = set_port(rx,2,rc[1],b.oriented(b_state[1][2][cp],clock_sign))
        initial.append(a+b_state+rx)
    path,k = simulate(net,initial,tuple(drives[i] for i in hold),validate=validate)
    return output_trace(path,k,11,readout)


def amplitude(words):
    """Accept an exact zero word or the known four-tick carrier at any phase."""
    if set(words) == {"0"}:
        return "0"
    if w.least_period(words) == 4 and "".join(words[:4]) in ("0-0+", "-0+0", "0+0-", "+0-0"):
        return "1"
    return "?"


def final_code(rows,k):
    return "".join(amplitude(word) for word in zip(*rows[k:]))



def same_trace(first, second):
    path,k = first
    other,h = second
    stop = max(k,h) + lcm(len(path)-k,len(other)-h)
    return all(w.at(path,k,t) == w.at(other,h,t) for t in range(stop))


def warm_test(receiver, source_gate, clock, phase, ds, cs):
    """Wait for a live clock on the assembled graph, then edit only the source."""
    net, initial, joint = closed_setup(receiver,source_gate,clock,phase,ds,cs)
    rest,k = simulate(net,(initial[0],initial[4]))
    cycle = rest[k:]
    actual_clock = tuple(g[1][joint[0][0]][2][joint[0][1]] for g in cycle)
    if w.least_period(actual_clock) != 4:
        return []
    sc = source_gate[0]
    outcomes = []
    for idle in cycle:
        group = []
        # The antipodal labels are implicit. Require an effective input edit.
        if any(s[j][2][sc[1]] == sc[2] for s in idle for j in (0,2)):
            outcomes.append("edit already present")
            continue
        for state in idle:
            for code in b.INPUTS:
                launch = state
                for port in code:
                    launch = set_port(launch,port,sc[1],sc[2])
                group.append(launch)
        dynamic = output_trace(*simulate(net,group),10,receiver[2])
        held = output_trace(*simulate(net,group,(joint,)),10,receiver[2])
        outcomes.append((classify(*dynamic)[1],same_trace(dynamic,held)))
    return outcomes


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions for this verifier")
    gates = list(b.cases())
    assert len(gates) == 96
    words, clocks, quiet, generator = scan(gates)
    print("Source histories, order: none, left, right, both:", words)
    print("Unloaded recurrent tap words:", clocks, "idle tap contributions:", quiet)
    # First historical gate and first resonating tap in the repository's fixed
    # enumeration. Equal unloaded traces do not imply equal loaded dynamics.
    # All historical receiver gates, four carrier phases, both port orientations.
    source_gate = gates[0]
    sc, sn, sp = source_gate
    source_path, start = w.comparison(sn,sc,b.INPUTS)
    source = source_path, start, sp
    assert clocks == {"0-0+": 192, "0+0-": 192}
    assert quiet == {("0","0","0"): 384}
    assert len(words) == 4 and all(count == 24 for count in words.values())
    for mode in ("replay", "closed"):
        counts = Counter()
        enabled_code = Counter()
        for j, phase, ds, cs in product(range(len(gates)), range(4), "+-", "+-"):
            if mode == "replay":
                args = gates[j], source, generator, phase, ds, cs
                live, frozen = replay(*args), replay(*args, freeze=True)
            else:
                args = gates[j], source_gate, generator, phase, ds, cs
                live = closed(*args, validate=(j == 0 and phase in (0,1) and ds == cs == "-"))
                frozen = closed(*args, freeze=True)
            status = classify(*live)
            counts[status] += 1
            if status[1]:
                enabled_code[final_code(*live)] += 1
            assert same_trace(live, frozen)
        assert counts == {(False, False, False, False): 1344, (False, True, True, False): 192}
        assert enabled_code == {("00000111" if mode == "replay" else "00001001"): 192}
        print(mode, "data without / with clock, mixed, persistent phase shift:", counts)
        print("Recurrent words decoded with clock off then on:", enabled_code)

    for settled in (False, True):
        codes = Counter()
        for j, a, b_phase, ds, cs in product(range(len(gates)), range(4), range(4), "+-", "+-"):
            args = gates[j], generator, a, b_phase, ds, cs
            example = j == 0 and a == b_phase == 1 and ds == cs == "-"
            live = two_clocks(*args, settled=settled, validate=example)
            held = two_clocks(*args, settled=settled, hold=(0,1))
            assert same_trace(live, held)
            codes[final_code(*live)] += 1
            if example:
                path,k = live
                sample = ["".join(w.at(path, k, t)[i] for t in range(12,16)) for i in range(4)]
                print("Two clocks, receiver settled:", settled, "ticks 12..15:", sample)
        expected = {"0000": 6144} if settled else {"0000": 3456, "0101": 1152, "0011": 1152, "0110": 384}
        assert codes == expected
        print("Two clocks, receiver settled:", settled, "recurrent logic:", codes)

    warm = Counter()
    for j, phase, ds, cs in product(range(len(gates)), range(4), "+-", "+-"):
        trials = warm_test(gates[j], source_gate, generator, phase, ds, cs)
        assert len(trials) == 4
        warm.update(trials)
    assert warm == {(False, True): 5760, (False, False): 384}
    print("Launch after entrainment (data distinguished, same trace if held):", warm)


if __name__ == "__main__":
    run()
