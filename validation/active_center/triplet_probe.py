"""Exact character evaluation in Z[w]/(w*w+w+1), w a primitive cube root.

Represent each ring element by two balanced ternary integers a,b for a+b*w.
Compute the eigenvalues of three Hermitian operators commuting with the
cyclic shift. The examples distinguish permission to split from selection.
"""
from ternary.engine import add, subtract, multiply, negate
ZERO=('0','0')
ONE=('+','0')
W=('0','+')
W2=('-','-')

def plus(x,y):
    return add(x[0],y[0]),add(x[1],y[1])

def times(x,y):
    a,b=x
    c,d=y
    bd=multiply(b,d)
    return subtract(multiply(a,c),bd),subtract(add(multiply(a,d),multiply(b,c)),bd)

def conjugate(x):
    return subtract(*x),negate(x[1])

def spectrum(a,b):
    # a I + b P + conjugate(b) P^2, eigenvalues on the three characters of P.
    return tuple(plus((a,'0'),plus(times(b,z),times(conjugate(b),times(z,z)))) for z in (ONE,W,W2))

def check():
    assert times(W,W)==W2 and times(W,W2)==ONE
    assert spectrum('+',ZERO)==(ONE,ONE,ONE)
    assert spectrum('+0',ONE)==(('+--','0'),('+-','0'),('+-','0'))
    # a=4 and b=1+2*w has conjugate -b. The spectrum is (4,1,7).
    assert spectrum('++',('+','+-'))==( ('++','0'),('+','0'),('+-+','0') )
    print("Exact spectra: (1,1,1), (5,2,2), (4,1,7).")
if __name__=='__main__':
    check()
