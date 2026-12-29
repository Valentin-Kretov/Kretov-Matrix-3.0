import subprocess,json,sys,ast
tasks=[
('total',['left','right'],lambda x,y:x+y),
('change',['current','previous'],lambda x,y:x-y),
('area',['width','height'],lambda x,y:x*y),
('distance',['a','b'],lambda x,y:abs(x-y)),
('average',['a','b'],lambda x,y:(x+y)/2),
('affine',['value','scale','bias'],lambda x,y,z:x*y+z),
('squared_length',['x','y'],lambda x,y:x*x+y*y),
('clipped',['v','low','high'],lambda x,y,z:min(max(x,y),z))]
train=[(2,5,8),(-7,-3,4),(22,7,10),(0,-1,1),(3,2,6)]
hold=[(11,-4,9),(-5,3,6),(4,1,7),(0,0,2),(-2,-3,-1),(9,9,10),(1.5,.5,2)]
for name,args,fn in tasks:
    def rows(data):
        return [list(row[:len(args)])+[fn(*row[:len(args)])] for row in data]
    obj=dict(name=name,args=args,examples=rows(train),hidden=rows(hold))
    result=subprocess.run([sys.executable,'-IS','solver.py'],input=json.dumps(obj),capture_output=True,timeout=6,text=True)
    print(json.dumps(dict(name=name,passed=result.returncode==0 and bool(ast.parse(result.stdout).body),program=result.stdout,error=result.stderr)))
