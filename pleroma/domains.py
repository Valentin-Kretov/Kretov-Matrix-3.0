"""Generate reproducible synthetic records, never presented as measurements."""
import math,random,json
from pathlib import Path
import numpy as np
from corpus import tokenizer,load
rng=random.Random(2711)
encode=tokenizer(load())
laws=[
 ('area','rectangle','m2','x * y'),('distance','uniform motion','m','x * y'),
 ('kinetic_energy','translation','J','x * y * y / 2'),('pressure','surface','Pa','x / y'),
 ('volume','cylinder','m3','3.141592653589793 * x * x * y'),
 ('impulse','constant force','Ns','x * y'),('frequency','oscillation','Hz','1 / x'),
 ('resistance','conductor','ohm','x / y'),('work','spring','J','x * y * y / 2'),
 ('density','sample','kg/m3','x / y'),('hypotenuse','right triangle','m','(x*x+y*y)**0.5'),
 ('power','circuit','W','x * y')]
counts={k:0 for k in 'EPMHC'}
with open('data/domain.ids','wb') as f:
    i=0
    while sum(counts.values())<2600000:
        name,system,unit,expr=laws[i%len(laws)]
        x,y=rng.randint(1,99),rng.randint(1,60)
        z=eval(expr,{'__builtins__':{}},{'x':x,'y':y})
        sigma=.02*z
        obs=rng.gauss(z,sigma)
        alt=z*(1+.04*math.sin(y))
        for key,text in [
            ('E',f'Synthetic trial {i}, {system}. Measured {name} {obs:.5g} {unit}, sigma {sigma:.4g}.'),
            ('P',f'{name} in {unit}: {expr} at x={x}, y={y}. Inputs positive.'),
            ('M',f'Ideal {system} model predicts {z:.6g} {unit}. Standardized residual {(obs-z)/sigma:.3f}.'),
            ('H',f'Testable modulation 4 percent times sine of y in radians gives {alt:.6g} {unit}. Residual {obs-alt:.4g}.'),
            ('C',f'def {name}_{i}(x, y):\n    return {expr}\nassert abs({name}_{i}({x}, {y}) - {z!r}) < 1e-6')]:
            ids=encode(f'[{key}] {text}\n'.encode())
            counts[key]+=len(ids)
            f.write(np.asarray(ids,dtype='<u2').tobytes())
        i+=1
print(json.dumps(dict(records=i,counts=counts,total=sum(counts.values()))))
