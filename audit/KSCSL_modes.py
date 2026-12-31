"""K-SCSL. Rotating-frame band curvature. Python 3 + NumPy."""
import numpy as np
from itertools import product
X=list(product((-1,0,1), repeat=3))
C=13
g,b,s,W=.3,.2,1.25,11/16
def f(t):
    return (t-1)*(3*t-1)
U = float(b)*np.array(X)/np.sqrt(18)
U[C] = float(g)*np.array([1, 3, 9])/np.sqrt(91)
# One positive bond per site and direction. Only intercell bonds pick up a phase.
bonds = []
for i, x in enumerate(X):
    for k in range(3):
        t = list(x)
        t[k] = (x[k]+2)%3-1
        bonds.append((i, X.index(tuple(t)), k, 3 if x[k]==1 else 0))


def blocks(u, frequency):
    L = np.eye(27)*6
    for i, j, _, _ in bonds:
        L[i,j] = L[j,i] = -1
    H = L-u@u.T/(3-frequency)
    y = np.full(27, np.sqrt(float(s)))
    for _ in range(10):
        r = y*y
        h = f(r)-frequency
        y -= np.linalg.solve(H+np.diag(h+2*r*(6*r-4)), H@y+h*y)
    r = y*y
    a = np.r_[y, -u.T@y/(3-frequency)]
    P = np.block([[L+np.diag(f(r)-frequency), u],
                  [u.T, (3-frequency)*np.eye(3)]])
    R = P+np.diag(np.r_[2*r*(6*r-4), np.zeros(3)])
    assert np.linalg.norm(P@a)<1e-12 and min(y)>0
    assert np.linalg.eigvalsh(P)[1]>0 and np.linalg.eigvalsh(R)[0]>0
    return a, P, R


def response(u, frequency):
    a, P, R = blocks(u, frequency)
    B = np.zeros((30,3))
    A = np.zeros((3,3))
    for i, j, k, shift in bonds:
        B[i,k] -= shift*a[j]
        B[j,k] += shift*a[i]
        A[k,k] += shift**2*a[i]*a[j]
    assert np.linalg.norm(a@B)<1e-12
    stiffness = A-B.T@np.linalg.pinv(P)@B
    chi = a@a+4*frequency*(a@np.linalg.solve(R,a))
    return chi/27, stiffness/27


def spectrum(w=W,u=U,k=None):
    a,P,R=blocks(u,w)
    I=np.eye(30)
    Z=0*I
    H=np.block([[R,Z],[Z,P]])
    J=2*np.sqrt(w)*np.block([[Z,I],[I,Z]])
    if k is not None:
        H=H.astype(complex)
        for i,j,r,t in bonds:
            for d0 in [0,30]:
                H[i+d0,j+d0]=-np.exp(1j*t*k[r])
                H[j+d0,i+d0]=H[i+d0,j+d0].conjugate()
    E=np.linalg.eigvals(np.block([[0*H,np.eye(60)],[H,J]]))
    assert max(abs(E.imag))<2e-6
    return np.sort(E.real)[60:],H,J

def curvature(index,u=U):
    E,H,J=spectrum(u=u)
    e=E[index]
    Q=H+e*J-e**2*np.eye(60)
    values,V=np.linalg.eigh(Q)
    assert min(abs(values))<1e-10 and sorted(abs(values))[1]>1e-6
    v=V[:,np.argmin(abs(values))]
    A=np.zeros((3,3))
    B=np.zeros((60,3))
    for i,j,r,t in bonds:
        for d0 in [0,30]:
            a,c=i+d0,j+d0
            A[r,r]+=2*t*t*v[a]*v[c]
            B[a,r]-=t*v[c]
            B[c,r]+=t*v[a]
    invmass=(A-2*B.T@np.linalg.pinv(Q,rcond=1e-11)@B)/(2*e-v@J@v)
    return invmass

def charge(sigma):
    a=blocks(U,sigma*sigma)[0]
    return sigma*(a@a)/27

def run():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    # An orthogonal basis change allows T=[I|0]. Test the isolated direction.
    G=np.column_stack((U,np.zeros(27)))
    for t in (0.,.2,1.3):
        q=np.array([0.,0.,0.,np.cos(np.sqrt(3)*t)])
        vel=np.array([0.,0.,0.,-np.sqrt(3)*np.sin(np.sqrt(3)*t)])
        assert np.linalg.norm(G@q)==0 and abs((vel@vel+3*q@q)/2-1.5)<1e-14
    chi,K=response(U,W)
    print("chi, squared phase speeds",chi,np.linalg.eigvalsh(K)/chi)
    E,H,J=spectrum()
    print("direct gap neighbours", E[32:35])
    assert np.allclose(curvature(33,0*U),np.eye(3)*57/46/np.sqrt(11.5))
    for t in np.linspace(0,1,21):
        levels=spectrum(u=t*U)[0]
        assert levels[32]<3<levels[33]<3.8<levels[34]
    for h in [1e-4,1e-5]:
        dq=(charge(np.sqrt(W)+h)-charge(np.sqrt(W)-h))/(2*h)
        print("dQ/dsigma",dq)
        assert abs(chi-dq)<1e-7
    for j in [1,33]:
        T=curvature(j)
        print("band",j,"gap",E[j],"inverse masses",np.linalg.eigvalsh(T))
        print("mass tensor eigenvalues",1/np.linalg.eigvalsh(T))
        print("normalized curvature",np.linalg.eigvalsh(E[j]*T))
        for h in [1e-4,1e-5]:
            slope=(spectrum(W+h)[0][j]-spectrum(W-h)[0][j])/(2*h)
            print("slope and acceleration coefficient eigenvalues",slope,np.linalg.eigvalsh(-slope*T))
        for h in [.002,.001]:
            errors=[]
            for n in np.eye(3).tolist()+[[1,2,3]]:
                n=n/np.linalg.norm(n)
                val=2*(spectrum(k=h*n)[0][j]-E[j])/h**2
                errors.append(abs(val-n@T@n))
            assert max(errors)<3e-7
            print("step, max curvature error",h,max(errors))
    print("static radial lower bound at k=0",np.linalg.eigvalsh(blocks(U,W)[2])[0])
if __name__=="__main__":
    run()
