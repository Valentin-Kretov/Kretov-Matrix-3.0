"""Small controlled vocabulary. Text column is independent of test prompts."""
from pathlib import Path
import random
# Label, vocabulary, Python expression, unit, independent validation wording.
laws=[
('area','rectangle surface width height площадь прямоугольника ширина высота','x*y','m²','rectangle surface area from width and height'),
('distance','travel path uniform speed duration путь движение скорость время','x*y','m','travel at uniform speed over duration'),
('energy','kinetic energy motion mass speed энергия кинетическая масса скорость','x*y*y/2','J','motion kinetic energy given mass and speed'),
('pressure','gas pressure force contact area давление сила площадь','x/y','Pa','force per contact area gas pressure'),
('volume','cylinder volume radius height объём цилиндра радиус высота','3.141592653589793*x*x*y','m³','volume for cylinder radius and height'),
('impulse','impulse force duration collision импульс сила длительность','x*y','N s','collision impulse from force and duration'),
('frequency','oscillation frequency period cycle частота период колебания','1/x','Hz','frequency of oscillation per cycle period'),
('resistance','resistance conductor voltage current сопротивление проводник напряжение ток','x/y','ohm','conductor resistance from voltage and current'),
('spring','spring potential stiffness extension пружина жёсткость растяжение','x*y*y/2','J','spring potential given stiffness and extension'),
('density','density sample mass volume плотность масса объём','x/y','kg/m³','density from sample mass and volume'),
('diagonal','triangle hypotenuse right legs гипотенуза катеты треугольник','(x*x+y*y)**0.5','m','right triangle hypotenuse from two legs'),
('power','electric power circuit voltage current мощность цепь напряжение ток','x*y','W','electric circuit power from voltage and current'),
('flow','water flow pipe section velocity расход воды сечение скорость','x*y','m³/s','water flow with section and velocity'),
('moment','torque lever arm perpendicular force момент плечо сила','x*y','N m','perpendicular force on lever arm torque'),
('capacitance','capacitor capacitance charge voltage заряд ёмкость напряжение','x/y','F','charge and voltage capacitor capacitance'),
('wavelength','wavelength wave propagation speed frequency волна длина частота','x/y','m','wave propagation wavelength speed frequency'),
('slope','slope line vertical horizontal displacement наклон прямая смещение','x/y','1','line slope vertical and horizontal displacement'),
('acceleration','acceleration velocity change interval duration ускорение изменение скорости время','x/y','m/s²','velocity change over interval acceleration')]
def write():
    r=random.Random(120)
    with open('data/knowledge.tsv','w') as f,open('data/questions.tsv','w') as test:
        for i,(name,words,expr,unit,q) in enumerate(laws):
            for j in range(120):
                bank='EPMHC'[j%5]
                x,y=r.randint(1,90),r.randint(1,40)
                val=eval(expr,{'__builtins__':{}},{'x':x,'y':y})
                msg=dict(E=f'Synthetic observation x={x}, y={y}: {val:.5g} {unit}',P=f'Positive SI inputs x, y. {name} = {expr} [{unit}]',M=f'Idealized relation {expr}, output in {unit}',H=f'Unverified perturbation: multiply {expr} by {1+r.uniform(-.05,.05):.4f}',C=f'def {name}(x, y): return {expr}')[bank]
                tokens=r.sample(words.split(),min(5,len(words.split())))
                print(bank,name,' '.join(tokens),msg,sep='\t',file=f)
            for prompt in [q,'evaluate '+q.replace(' and ',' with '),' '.join(q.split()[::-1]),'compute '+q.split()[0]+' '+q.split()[-1],words.split()[-2]+' '+words.split()[-1]]:
                print('base' if i<12 else 'new',name,prompt,sep='\t',file=test)
if __name__=='__main__':write()
