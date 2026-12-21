"""Two independent 13-cell donors, a four-cell receiver and an optional FIFO.

An input bit is encoded by a sustained or clipped four-tick wave. A FIFO
of depth d on the right is updated only with old states. The left input
receives the current donor trit. The initial FIFO is part of the preparation.
"""
from functools import lru_cache
from itertools import product
import verify_branch_cascade as branch
import verify_wave_carrier as carrier
import verify_wave_chain as wave

# Published four-cell collision witness. Order of launches: neither, L, R, both.
CASE = (("++00--", "+-00+-", "-00+", "0-+0", "+00"), 1, "+")
GATE = CASE, wave.Network({1, 2}, False, 4), 0
assert wave.X[0] == "X:ab"

def generator():
    case, net, port = GATE
    joints, sender = branch.branch_topology(net, case, port, "tap")
    trunk = [net.start(case, code) for code in branch.INPUTS]
    idle_cell = trunk[0][0]
    tap = sender + [(4, 0, "+")]
    oscillator = branch.JunctionNetwork(joints + [tap])
    states = [branch.attach(s, (idle_cell,), sender, 0, "+") for s in trunk]
    path, k = branch.frames(oscillator, states)
    assert k == 3 and len(path[k:]) == 4
    return oscillator, tap, port, path[k:]

case, net, read = GATE
orientation = branch.oriented
idle = net.start(case, branch.OFF)

def donor_port(donor):
    return donor[10][2][0]

seen_receiver_states = set()

@lru_cache(None)
def advance(state):
    seen_receiver_states.add(state)
    return net.advance(state)

def output(state):
    return state[0][1][2][read]

def wire(cells, left, right, signs):
    cells = carrier.set_port(cells, 0, case[1], orientation(left, signs[0]))
    return carrier.set_port(cells, 2, case[1], orientation(right, signs[1]))

def setup(left, right, signs='-+', delay=2, history='hold'):
    initial = right if history=='hold' else '0'
    line = (initial,)*delay
    return wire(idle,left,initial if line else right,signs), line

def step(state, left_new, right_old, right_new, signs='-+'):
    cells, line = state
    line = line[1:]+(right_old,) if line else ()
    return wire(advance(cells),left_new,line[0] if line else right_new,signs),line

def donors():
    source, initials, _ = carrier.closed_setup(GATE,GATE,generator(),1,'-','-')
    return lru_cache(None)(source.step),initials[4:]

def original_bit(i):
    return int(i in (0,3))

def check_labelled():
    for cells in seen_receiver_states:
        assert advance(cells)==wave.full_site_step(net,cells)

def check():
    advance_source, states = donors()
    order = tuple(product((0,1), repeat=2))
    tables = {}
    for history,delay in product(('hold','zero'),range(4)):
        row=[]
        for signs in ('++','+-','-+','--'):
            truth = {}
            def tick(state):
                l,r,rc = state
                ln,rn = advance_source(l),advance_source(r)
                return ln,rn,step(rc,donor_port(ln),donor_port(r),donor_port(rn),signs)
            for i,j in product(range(4),repeat=2):
                l,r = states[i],states[j]
                rc = setup(donor_port(l),donor_port(r),signs,delay,history)
                path,k = wave.orbit((l,r,rc),tick)
                words = [output(s[2]) for s in path]
                key = original_bit(i),original_bit(j)
                value = carrier.amplitude(words[k:])
                assert truth.setdefault(key,value)==value
                if (history,delay,signs)==('hold',2,'-+'):
                    high = all(key)
                    assert wave.at(words,k,14)==('+' if high else '0')
                    assert wave.at(words,k,16)==('-' if high else '0')
            row.append(''.join(truth[key] for key in order))
        tables[history,delay]=tuple(row)
        print(history,delay,*row)
    expected={
        ('hold',0):('0000','0101','0011','0000'),
        ('hold',1):('0000','0000','0011','0000'),
        ('hold',2):('0000','1111','0001','0000'),
        ('hold',3):('0000','1111','0000','0000'),
        ('zero',0):('0000','0101','0011','0000'),
        ('zero',1):('1111','0000','0000','0000'),
        ('zero',2):('1111','1111','0000','0000'),
        ('zero',3):('1111','1111','0000','0000'),
    }
    assert tables==expected
    check_labelled()
if __name__=='__main__':
    check()
