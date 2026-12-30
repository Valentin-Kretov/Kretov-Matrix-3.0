"""Frozen core benchmarks of Valentin Alexandrovich Kretov's Kretov Matrix 3.0.

Run: python -B verify_all.py (Python 3.10+). Every test must complete before
the success line is printed. The neutrino benchmark checks transcription
and arithmetic of the 3D baseline and the K-SCSL 11D prediction. Empirical tests are separate.
"""
from functools import lru_cache
from itertools import product
from pathlib import Path
import subprocess
import sys
from ternary.engine import add, negate, subtract, multiply, Rational, DIGITS
from geometry.cell import count

ROOT = Path(__file__).resolve().parent
AUDIT = ROOT / 'validation' / 'active_center'

@lru_cache(None)
def ternary_step(a,b):
    return add(a,b)[-1]

def axis_memory():
    """Reproduce the two-snapshot h=-1 experiment in the companion phase model."""
    sites=tuple(product(DIGITS,repeat=3))
    origin=('0',)*3
    def opposite(v):
        return tuple(negate(x) for x in v)
    axes=[v for v in sites if v<opposite(v)]
    assert len(axes)==13
    def endpoint(site,v):
        return tuple(ternary_step(x,y) for x,y in zip(site,v))
    neighbors={s:[(endpoint(s,v),endpoint(s,opposite(v))) for v in axes] for s in sites}
    def tick(previous,current):
        future={}
        for s in sites:
            proposals=[subtract(current[l],current[s])[-1] for l,r in neighbors[s]
                       if current[l]==current[r]]
            pos=count(x for x in proposals if x=='+')
            neg=count(x for x in proposals if x=='-')
            if (pos,neg)==('++0','0'):
                h='-'
            elif (pos,neg)==('0','++0'):
                h='+'
            else:
                h=subtract(pos,neg)[-1]
            future[s]=ternary_step(subtract(add(current[s],current[s]),previous[s])[-1],h)
        return future
    empty=dict.fromkeys(sites,'0')
    for axis,kick in product(axes,'+-'):
        marked={axis,opposite(axis)}
        seed=empty|dict.fromkeys(marked,kick)
        first=tick(empty,seed)
        second=tick(seed,first)
        assert first[origin]==second[origin]==kick
        for s in sites:
            if s!=origin:
                assert subtract(first[s],first[origin])[-1]==negate(kick)
                assert subtract(second[s],second[origin])[-1]==(kick if s in marked else negate(kick))
    print('Companion phase model: recovered all 13 marked axes at tick two for both signs.')

def exact_decimal(text):
    """Import a published decimal literal at the observation boundary."""
    whole, _, part = text.partition('.')
    ten = '+0+'  # 10
    numerator, denominator = '0','+'
    for ch in whole+part:
        digit=count(range(int(ch)))
        numerator=add(multiply(numerator,ten),digit)
    for _ in part:
        denominator=multiply(denominator,ten)
    return Rational(numerator,denominator)

def neutrino_report():
    masses=('0.36','8.62','50.15')
    total=sum(map(exact_decimal,masses),Rational('0'))
    assert total==exact_decimal('59.13')
    light,mid,heavy=map(exact_decimal,masses)
    assert (mid-light).n[0]==(heavy-mid).n[0]=='+'
    assert exact_decimal('68.4')+exact_decimal('120')==exact_decimal('188.4')
    assert exact_decimal('45')*exact_decimal('4')==exact_decimal('180')
    # The 3D balance is the reference. K-SCSL relation 14 uses six ports over eleven dimensions.
    half = exact_decimal("1") / exact_decimal("2")
    sin2 = exact_decimal("6") / exact_decimal("11")
    assert sin2 - half == exact_decimal("1") / exact_decimal("22")
    assert (sin2 - exact_decimal("0.5454545")).n[0] == "+"
    assert (exact_decimal("0.5454555") - sin2).n[0] == "+"
    print("K-SCSL arithmetic benchmark: normal ordering;")
    print('m1,m2,m3 = 0.36, 8.62, 50.15 meV; sum = 59.13 meV;')
    print("Primary 11D: sin^2(theta23) = 6/11 ~ 0.545455 (upper octant, theta23 ~ 47.61 degrees).")
    print("Zeroth-order 3D cell: sin^2(theta23) = 1/2 (45 degrees).")
    print("delta_PMNS = 188.4 +/- 3.0 degrees.")

def main():
    if not __debug__:
        raise RuntimeError('Please run without -O so all assertions execute.')
    for file in ('verify_audit.py','verify_regenerated_cascade.py','verify_class_operator.py'):
        print(f'Running {file}',flush=True)
        subprocess.run([sys.executable,'-B',str(AUDIT/file)],cwd=ROOT,check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/"verify_fullness.py")],cwd=ROOT,check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/"verify_incidence.py")],cwd=ROOT,check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/"verify_port_bridge.py")],cwd=ROOT,check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/"verify_axial_modes.py")],cwd=ROOT,check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/"verify_six_orbits.py")],cwd=ROOT,check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/"verify_tetrahedral_pairs.py")],cwd=ROOT,check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/"verify_corner_modes.py")],cwd=ROOT,check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/"verify_mass_channels.py")],cwd=ROOT,check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/"verify_delta_phases.py")],cwd=ROOT,check=True)
    subprocess.run([sys.executable, "-B", str(ROOT/"verify_geometry.py")], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "-B", str(ROOT/"verify_ray_filter.py")], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "-B", str(ROOT/"verify_projective_shell.py")], cwd=ROOT, check=True)
    axis_memory()
    neutrino_report()
    print('ALL BENCHMARKS VERIFIED')

if __name__=='__main__':
    main()
