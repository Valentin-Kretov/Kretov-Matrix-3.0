"""One-shot synchronous cascade for Kretov Matrix 3.0.

A fixed write-enable at tick 14 copies one signed port sample onto a prepared
13-cell module. Its right launch is already present. The third donor and the
second receiver are enabled with this module. No amplitude decoder drives a
site. After release every transition is the original site rule or link FIFO.
"""
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
import cascade_probe as circuit

SAMPLE_TICK = 14

def lower_read(advance, left, right, tick):
    stage = circuit.setup(circuit.donor_port(left), circuit.donor_port(right))
    for _ in range(tick):
        before = circuit.donor_port(right)
        left, right = advance(left), advance(right)
        stage = circuit.step(stage, circuit.donor_port(left), before,
                             circuit.donor_port(right))
    return circuit.output(stage)

def check():
    advance, donors = circuit.donors()
    # The right-only launch provides the fixed reference at the writing port.
    idle = donors[2]
    def prepare(reading):
        return circuit.carrier.set_port(idle, 0, circuit.case[1], reading)
    assert prepare('0') == idle and prepare('+') == donors[3]
    assert len(idle) == 13

    @lru_cache(None)
    def downstream(reading, third):
        regen = prepare(reading)
        gate = circuit.setup(circuit.donor_port(regen), circuit.donor_port(third))
        def tick(system):
            r, c, gate = system
            rn, cn = advance(r), advance(c)
            return rn, cn, circuit.step(gate, circuit.donor_port(rn),
                                        circuit.donor_port(c), circuit.donor_port(cn))
        path, start = circuit.wave.orbit((regen, third, gate), tick)
        regen_trace = tuple(circuit.donor_port(s[0]) for s in path)
        out = tuple(circuit.output(s[2]) for s in path)
        return (circuit.carrier.amplitude(regen_trace[start:]),
                circuit.carrier.amplitude(out[start:]),
                circuit.wave.at(out, start, 14), circuit.wave.at(out, start, 16))

    table = {}
    for i, j in product(range(4), repeat=2):
        sample = lower_read(advance, donors[i], donors[j], SAMPLE_TICK)
        a,b = circuit.original_bit(i),circuit.original_bit(j)
        assert sample == ('+' if a and b else '0')
        for k, third in enumerate(donors):
            c = circuit.original_bit(k)
            carrier, out, plus, minus = downstream(sample, third)
            assert carrier == str(a*b)
            assert out == str(a*b*c)
            assert (plus, minus) == (('+','-') if out=='1' else ('0','0'))
            assert downstream('0', third)[1] == '0'  # disconnect control
            assert table.setdefault((a,b,c),out) == out
    circuit.check_labelled()
    truth = ''.join(table[key] for key in product((0,1), repeat=3))
    assert truth == '00000001'
    print('Clocked 13-cell regeneration: 64 launches, 8 logical inputs.')
    print('Cascade (a AND b) AND c:', truth, '| disconnected write: 00000000')
    print('Single launch; write at tick 14; raw readouts at ticks 28 and 30.')

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    check()
