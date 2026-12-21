"""Oriented port experiment. The squared gap is exact for this class form.

The three amplitudes are independent displacements on ports, edges and
vertices of the published cell. Select one oriented port, fix the center and
retain only outgoing center-port, port-edge and edge-vertex incidences of its
two neighboring edges. Use the complete shell norm for the three displacements.
"""
from pathlib import Path
import sys
from itertools import product

sys.path.insert(1, str(Path(__file__).resolve().parents[2]))
from geometry.cell import Cell, CENTER, count
from ternary.engine import add, subtract, multiply, Rational, DIGITS

def projector(cell, port):
    classes = [cell.layers[k] for k in ('intersections','edges','vertices')]
    links = []
    if port is not None:
        edges = set(cell.layers['edges']) & cell.adjacency[port]
        links = [(CENTER,port)] + [(port,e) for e in edges]
        links += [(e,v) for e in edges for v in cell.adjacency[e] if v in cell.layers['vertices']]
    # Class incidence vectors give K=B^T B. The fixed center has zero coordinates.
    stiffness = [['0']*3 for _ in classes]
    for u,v in links:
        row = [subtract('+' if v in nodes else '0','+' if u in nodes else '0') for nodes in classes]
        for i,j in product(range(3),repeat=2):
            stiffness[i][j] = add(stiffness[i][j],multiply(row[i],row[j]))
    return stiffness, [count(nodes) for nodes in classes]

def determinant(matrix):
    (a,b,c),(d,e,f),(g,h,i)=matrix
    return (a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g))

def check_symmetric_census():
    # Port of the direct symmetric 3x3 census from the earlier simplex study.
    singular='0'
    for a,b,c,d,e,f in product(DIGITS, repeat=6):
        matrix=[[a,d,e],[d,b,f],[e,f,c]]
        if determinant([[Rational(x) for x in row] for row in matrix]) == Rational('0'):
            singular=add(singular,'+')
    assert Rational(singular,'+000000')==Rational('+0-0-','+00000') # 71/243
    print('Direct symmetric ternary operators: 213 of 729 singular over Q (71/243).')

def check():
    cell=Cell()
    ports=cell.layers['intersections']
    idle,G0=projector(cell,None)
    assert all(value=='0' for row in idle for value in row)
    K,G=projector(cell,ports[0])
    assert G0==G and len(set(G))==3
    # A regular action of a group of order 27 on its own addresses is
    # transitive. These unequal vertex degrees preclude that action on edges.
    assert {len(cell.adjacency[n]) for n in cell.nodes} == {3,4,14}
    assert all(projector(cell,port)==(K,G) for port in ports)
    assert K == [['+0','-+','0'],['-+','+-0','--'],['0','--','++']]
    assert G == ['+-0','++0','+0-']
    half=Rational('+','+-')
    assert all(Rational(K[i][i],G[i])==half for i in range(3))
    assert K[0][2]==K[2][0]=='0' and all(K[i][j]==K[j][i] for i,j in product(range(3),repeat=2))
    squared_gap=Rational('0')
    for i,j in ((0,1),(1,2)):
        squared_gap += Rational(multiply(K[i][j],K[i][j]),multiply(G[i],G[j]))
    port_fraction=Rational(count(ports),count(cell.nodes))
    assert squared_gap == port_fraction == Rational('+-','+00')
    assert (half*half - squared_gap).n[0]=='+'
    # Both sides have degree at most three. Four distinct exact arguments
    # certify det(K-xG)/det(G) = (1/2-x)((1/2-x)^2-2/9) identically.
    for x in (Rational('0'), half, Rational('+'), port_fraction):
        m=[[Rational(K[i][j])-(x*Rational(G[i]) if i==j else Rational('0'))
            for j in range(3)] for i in range(3)]
        shifted=half-x
        assert determinant(m)/Rational(multiply(multiply(G[0],G[1]),G[2])) == shifted*(shifted*shifted-squared_gap)
    print('All six oriented ports: normalized class eigenvalues 1/2, 1/2 +/- sqrt(2/9).')
    print('Squared gap = 6/27 = 2/9. Protocol selects an oriented port externally.')
    check_symmetric_census()

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    check()
