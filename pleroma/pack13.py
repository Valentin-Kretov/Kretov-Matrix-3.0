"""Lossless conversion. Refuse an embedding table that cannot be regenerated."""
from pathlib import Path
import numpy as np,struct
def unpack(buf):
    return ((np.frombuffer(buf,np.uint8)[:,None]>>np.array([0,2,4,6],np.uint8))&3).reshape(-1)
def pack(x):
    assert x.max()<3
    return (np.pad(x,(0,(-len(x))%5)).reshape(-1,5)@np.array([1,3,9,27,81],np.uint8)).tobytes()
def convert(seed=27):
    data=Path(f'model-{seed}.p8').read_bytes()
    assert data[:8]==b'PLEROMA8'
    n=8192*640
    gen=np.random.RandomState(seed)
    assert np.array_equal(gen.randint(0,2**32,n,dtype=np.uint32)%3,unpack(data[8:8+n//4]))
    p=8+n//4
    end=p+(640*640+n)//4
    stack=Path('stack.bin').read_bytes()
    off=8209*24*4
    values,index=np.unique(np.frombuffer(stack[:off],'<u4'),return_inverse=True)
    assert len(values)<256
    with open('model.p13','wb') as f:
        f.write(b'PLEROM13'+struct.pack('<I',seed))
        f.write(pack(unpack(data[p:end])))
        f.write(data[end:])
        f.write(bytes([len(values)])+values.tobytes()+index.astype('u1').tobytes())
        for rows,cols in [(8,8)]*3+[(8192,24)]:
            k=off+rows*cols//4
            f.write(pack(unpack(stack[off:k])))
            off=k+rows*4
            f.write(stack[k:off])
        assert off==len(stack)
    print(Path('model.p13').stat().st_size)
if __name__=='__main__':convert()
