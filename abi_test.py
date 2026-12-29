import ctypes as c
p=c.CDLL('./tmp/mobile.so')
p.pl_open.argtypes=[c.c_char_p]
p.pl_open.restype=c.c_void_p
p.pl_close.argtypes=[c.c_void_p]
p.pl_ask.argtypes=[c.c_void_p,c.c_char_p,c.c_char_p,c.c_size_t]
p.pl_ask.restype=c.c_size_t
p.pl_sat.argtypes=p.pl_ask.argtypes[1:]
p.pl_sat.restype=c.c_size_t
db=p.pl_open(b'data/crystal.bin')
assert db and not p.pl_open(b'absent.bin')
buf=c.create_string_buffer(4096)
n=p.pl_ask(db,b'kinetic energy mass speed',buf,1)
assert 1<n<4096 and not buf.value
assert p.pl_ask(db,b'kinetic energy mass speed',buf,n)==n and b'energy' in buf.value
assert p.pl_sat(b'a=1;a->b;b=-1',buf,4096)>0 and b'UNSAT' in buf.value
p.pl_close(db)
print('C ABI OK')
db=p.pl_open(b'data/crystal.bin')
for q in [b'kinetic energy mass speed x=2 y=3',b'kinetic energy mass speed x=2 y=3\n---\nx=-1;x=1',b'right triangle hypotenuse x=3 y=4']:
    assert p.pl_ask(db,q,buf,4096)
    print(q,buf.value.decode().splitlines()[0])
    if b'---' in q:assert buf.value.startswith(b'UNSAT')
    elif b'triangle' in q:assert b'5 [m]' in buf.value
    else:assert b'9 [J]' in buf.value
p.pl_close(db)
