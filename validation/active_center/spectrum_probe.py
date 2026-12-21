"""Finite-window frequency peaks of the exact signed and occupation responses.

The spectral readout alone uses integer pairs to store a + b*sqrt(3).
Window t=0,...,23; positive-frequency half of the reduced spectrum because
the central response vanishes at odd t. No parameters fitted to the output.
"""
from functools import cmp_to_key
from ensemble_probe import run
COS = ((2,0),(0,1),(1,0),(0,0),(-1,0),(0,-1),(-2,0),(0,-1),(-1,0),(0,0),(1,0),(0,1))

def plus(x,y):
    return x[0]+y[0],x[1]+y[1]

def times(x,y):
    return x[0]*y[0]+3*x[1]*y[1],x[0]*y[1]+x[1]*y[0]

def cmp(x,y):
    a,b=x[0]-y[0],x[1]-y[1]
    if a*b>=0:
        return (a+b>0)-(a+b<0)
    return (1 if a>0 else -1)*((a*a>3*b*b)-(a*a<3*b*b))

def peaks(measurements,h,obs):
    x=[]
    for kernel in measurements[::2]:
        A=B=0
        for z,vals in kernel.items():
            n=sum(i*j for i,j in zip(z,h))
            a,b=COS[n%12]
            A+=vals[obs]*a
            B+=vals[obs]*b
        x.append((A,B))
    assert len(x)==12
    powers=[]
    for k in range(7):
        re=im=(0,0)
        for t,a in enumerate(x):
            re=plus(re,times(a,COS[t*k%12]))
            im=plus(im,times(a,COS[(t*k-3)%12]))
        powers.append(plus(times(re,re),times(im,im)))
    maximum=max(powers,key=cmp_to_key(cmp))
    return tuple(i for i,v in enumerate(powers) if v==maximum)

def audit():
    kernels=run(23)
    assert all(not kernel for kernel in kernels[1::2])
    for kernel in kernels:
        assert all(kernel[tuple(-x for x in z)]==v for z,v in kernel.items())
    hlist=[(1,0,0),(2,0,0),(3,0,0),(4,0,0),(2,2,0),(2,2,1),(2,2,2),(1,2,1),(3,2,1)]
    expected=((6,0),(6,0),(6,0),(6,0),(4,1),(4,1),(4,2),(5,1),(3,1))
    for h,(a,b) in zip(hlist,expected):
        result=peaks(kernels,h,0),peaks(kernels,h,1)
        assert result==((a,),(b,))
        print("h",h,"dominant bins (signed, occupied)",*result)
if __name__=='__main__':
    audit()
