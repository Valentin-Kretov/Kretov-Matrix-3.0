from KSCSL_modes import *
from fractions import Fraction as Q
from math import factorial
from itertools import combinations
F=np.array(X)/np.sqrt(18)
c=np.eye(27)[:,C]
L=6*np.eye(27)
for i,j,k,t in bonds:L[i,j]=L[j,i]=-1
axes=np.eye(3)
w=np.array([1.,3.,9.])/np.sqrt(91)
unit=lambda v: np.asarray(v)/np.linalg.norm(v)
def moments(weights,normalized=True):
    a=b=Q(0)
    for x in X[C+1:]:
        r=sum(v*v for v in x)
        p=Q(weights[r-1])/(r*r if normalized else 1)
        a+=p*x[0]**4
        b+=p*x[0]**2*x[1]**2
    return a,b,a-3*b
def shell():
    triples=[t for t in combinations(X[:C]+X[C+1:],3) if all(sum(x)==0 for x in zip(*t))]
    assert len(triples)==44
    degrees=[sum(x in t for t in triples) for x in [(1,0,0),(1,1,0),(1,1,1)]]
    print('44 incidence',degrees)
    for weight in [(1,1,1),(4,8,9),(16,16,9),(13,10,9),degrees]:
        print('unit',weight,*moments(weight))
    for weight in [(4,2,1),(16,4,1),(10,1,1)]:
        print('raw',weight,*moments(weight,False))
    assert moments((1,1,1))[2]==-Q(7,18)
    assert moments((16,16,9))[2]==moments((13,10,9))[2]==0
def gram(v):
    u=b*F+g*np.outer(c,v)
    return u@u.T
def calc(D,d):
    W=3-d
    a=np.full(27,np.sqrt((2+np.sqrt(1+3*W))/3))
    for _ in range(30):
        s=a*a
        P=L+np.diag(f(s)-W)-D/d
        if np.linalg.norm(P@a)<1e-12:break
        a-=np.linalg.solve(P+np.diag(2*s*(6*s-4)),P@a)
    assert np.linalg.norm(P@a)<1e-10 and np.linalg.eigvalsh(P)[1]>0.01
    B=np.zeros((27,3)); A=np.zeros((3,3))
    for i,j,k,t in bonds:
        B[i,k]-=t*a[j]
        B[j,k]+=t*a[i]
        A[k,k]+=t*t*a[i]*a[j]
    K=(A-B.T@np.linalg.pinv(P,rcond=1e-10)@B)/27
    return a,P,K
def quartic(D,d,n):
    a,P,K=calc(D,d)
    n=unit(n)
    v=[a]
    Dk=[]
    for l in range(1,5):
        h=np.zeros_like(P,dtype=complex)
        for i,j,r,t in bonds:
            h[i,j]=-(1j*n[r]*t)**l/factorial(l)
            h[j,i]=h[i,j].conjugate()
        Dk.append(h)
        rhs=sum(Dk[j]@v[l-j-1] for j in range(l))
        coef=(a@rhs).real/27
        if l==2:assert abs(coef-n@K@n)<1e-9
        v.append(-np.linalg.pinv(P,rcond=1e-10)@rhs)
    return coef
def root(D):
    lo,hi=.03,.09
    for _ in range(44):
        d=(lo+hi)/2
        if np.linalg.eigvalsh(calc(D,d)[2])[0]>0:hi=d
        else:lo=d
    return hi
def directional(D,d):
    a,P,K=calc(D,d)
    return np.linalg.eigvalsh(K),[quartic(D,d,n) for n in [[1,0,0],[1,1,0],[1,1,1]]]
def bloch(P,k):
    M=P.astype(complex)
    for i,j,r,t in bonds:
        M[i,j]+=1-np.exp(1j*t*k[r])
        M[j,i]=M[i,j].conjugate()
    return M
avg=sum(gram(s*n) for n in axes for s in (-1,1))/6
if __name__=='__main__':
    shell()
    print('rank U, rank c row, rank avg',np.linalg.matrix_rank(U),np.linalg.matrix_rank(U[C:C+1]),np.linalg.matrix_rank(avg))
    for name,D in [('original',gram(w)),('diagonal',gram(unit([1,1,1]))),('positive mean',gram(axes.mean(0))),('signed average of Gram',avg),('g=0',gram(np.zeros(3)))]:
        d=root(D)
        print(name,d,directional(D,d))
        P=calc(D,d)[1]
        print('axis eigenvalues', [np.linalg.eigvalsh(bloch(P,[q,0,0]))[0] for q in [.1,.5,1.]])
