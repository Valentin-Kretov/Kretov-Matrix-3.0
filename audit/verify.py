"""K-SCSL. Exact checks in the 44-balance subspace. Python 3 and SymPy."""
from itertools import product,combinations
from math import comb
import sympy as sp

X=sp.Matrix(list(product((-1,0,1),repeat=3)))
c=sp.eye(27)[:,13]
n=sp.Matrix([1,3,9])
a=sp.Matrix(sp.symbols('x y z',real=True))
s=a.dot(a)
p=[x**2 for x in a]
e2=sum(u*v for u,v in combinations(p,2))
e3=sp.prod(p)
triples=[t for t in combinations([i for i in range(27) if i!=13],3)
         if X[t[0],:]+X[t[1],:]+X[t[2],:]==sp.zeros(1,3)]
M=sp.Matrix([[int(i in t) for i in range(27)] for t in triples])
assert len(triples)==44 and M*X==sp.zeros(44,3) and M.rank()==23
z=X*a
for k,form in [(2,18*s),(4,18*s**2+36*e2),(6,18*s**3+126*s*e2+234*e3)]:
    assert sp.expand(sum(t**k for t in z)-form)==0
    print(k,form)
weights=[40,32,27]
for k in range(1,4):
    assert sp.expand(sum(weights[int(X[i,:].dot(X[i,:]))-1]*z[i]**(2*k)/X[i,:].dot(X[i,:])**k for i in range(14,27))-sp.Rational(420,2*k+1)*s**k)==0
S=sp.symbols('S')
A,B=126*S-72,234*S
assert sp.solve(A,S)==[sp.Rational(4,7)]
assert sp.solve(9*A+4*B,S)==[sp.Rational(36,115)]
# Verify Schur's nonnegative decomposition for ordered squares p0 >= p1 >= p2.
u,v,w=p
assert sp.expand(s**3+9*e3-4*s*e2-(u-v)**2*(u+v-w)-w*(u-w)*(v-w))==0
h=lambda t:t-4*t**3+3*t**5
t=sp.symbols('t')
v=X*sp.Matrix([3,-1,0])
assert sp.expand(-(X*n).dot((t*v).applyfunc(h))-432*t**3*(70*t**2-4))==0
def lap(periodic):
    L=sp.zeros(27)
    for i,j in combinations(range(27),2):
        delta=[abs(x) for x in X[i,:]-X[j,:]]
        if sum(delta)==1 or (periodic and delta.count(0)==2):
            L[i,i]+=1
            L[j,j]+=1
            L[i,j]=L[j,i]=-1
    return L

g,b=sp.Rational(3,10),sp.Rational(1,5)
U=g*c*n.T/sp.sqrt(91)+b*X/sp.sqrt(18)
for periodic,lam in [(False,1),(True,3)]:
    L=lap(periodic)
    assert L*X==lam*X
    for direction in [[3,-1,0],[0,3,-1],[9,0,-1]]:
      v=X*sp.Matrix(direction)
      norm=sum(x*x for x in direction)
      for t2 in [sp.Rational(1,35),sp.Rational(2,35),sp.Rational(3,35)]:
        t2=10*t2/norm
        amp=sp.sqrt(t2)
        field=[amp*v]
        q=[sp.zeros(3,1)]
        def conv(F,G,m):
            return sum((comb(2*m,2*j)*F[j].multiply_elementwise(G[m-j]) for j in range(m+1)),sp.zeros(27,1))
        sq,cube=[],[]
        for m in range(4):
            sq.append(conv(field,field,m))
            cube.append(conv(sq,field,m))
            force=field[m]-4*cube[m]+3*conv(sq,cube,m)
            field.append((-L*field[m]-force-U*q[m]).applyfunc(sp.simplify))
            q.append((-3*q[m]-U.T*field[m]).applyfunc(sp.simplify))
        out=[sp.simplify(x[13]*sp.sqrt(1638)/(g*b*amp)) for x in field]
        assert out[:3]==[0]*3
        assert out[3]==sp.expand(-(X*n).dot((amp*v).applyfunc(h))/amp)
        if norm*t2==sp.Rational(4,7):
            assert out[3]==0 and out[4]!=0
        if direction==[3,-1,0] and t2==sp.Rational(2,35):
            assert out[4]==sp.Rational(-56913408 if lam==1 else -175454208,300125)
        print('lambda',lam,'dir',direction,'s',norm*t2,'scaled center derivatives 0,2,4,6,8:',out)
