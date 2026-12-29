"""Finite expression synthesis from numerical examples. Linux only."""
import ast,ctypes,math,sys,json,resource,keyword,re,itertools

def isolate():
    resource.setrlimit(resource.RLIMIT_CPU,(3,4))
    resource.setrlimit(resource.RLIMIT_AS,(128<<20,128<<20))
    lib=ctypes.CDLL('libseccomp.so.2')
    lib.seccomp_init.restype=ctypes.c_void_p
    ctx=ctypes.c_void_p(lib.seccomp_init(0x00050001))
    if not ctx:raise RuntimeError('seccomp init')
    for name in 'write close brk mmap munmap mprotect mremap madvise futex clock_gettime exit exit_group rt_sigreturn sigaltstack rt_sigaction getpid gettid'.split():
        nr=lib.seccomp_syscall_resolve_name(name.encode())
        if nr<0 or lib.seccomp_rule_add(ctx,0x7fff0000,nr,0):raise RuntimeError('seccomp rules')
    if lib.seccomp_load(ctx):raise RuntimeError('seccomp unavailable')
    import os
    try:os.open('/etc/hostname',os.O_RDONLY)
    except PermissionError:return
    raise RuntimeError('isolation failed')

def spec(obj):
    name=obj['name']
    args=obj['args']
    if not isinstance(args,list) or not 1<=len(args)<=3:raise ValueError('1..3 args')
    names=[name]+args
    if len(set(names))!=len(names) or any(not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,40}',x) or keyword.iskeyword(x) or x in ('abs','min','max','math','f') for x in names):raise ValueError('identifier')
    rows=obj['examples']
    if not isinstance(rows,list) or not 2<=len(rows)<=32:raise ValueError('2..32 examples')
    for r in rows:
        if not isinstance(r,list) or len(r)!=len(args)+1 or any(type(x) not in (int,float) or not abs(x)<=1e6 for x in r):raise ValueError('bounded numbers only')
    return name,args,rows

def generate(args):
    atoms=args+['0','1','2']
    yield from atoms
    for a in args:yield f'abs({a})'
    def combine(a,b):
        for op in ('+','-','*','/','//','%'):
            yield f'({a} {op} {b})'
        for op in ('min','max'):yield f'{op}({a}, {b})'
    first=[e for a in args for b in atoms for e in combine(a,b)]
    yield from first
    for e in first:
        yield f'abs({e})'
        for a in atoms:
            yield from combine(e,a)
            yield from combine(a,e)
    for a,b in itertools.product(args,repeat=2):
        yield f'({a} * {a} + {b} * {b})'

def solve(obj,emit):
    name,args,rows=spec(obj)
    scope={'__builtins__':{},'max':max,'min':min,'abs':abs,'math':math}
    tests=''.join(f'assert math.isclose({name}({", ".join(map(repr,r[:-1]))}), {r[-1]!r}, rel_tol=1e-8, abs_tol=1e-8)\n' for r in rows)
    checks=[compile(t,'example','exec') for t in tests.splitlines()]
    priority=[0]
    for i,e in enumerate(generate(args)):
        if i%100==0:emit('Проверка',f'{i} кандидатов')
        code=f'def {name}({", ".join(args)}):\n    return {e}\n'
        try:
            exec(compile(ast.parse(code),'candidate','exec'),scope)
            for j in priority:exec(checks[j],scope)
            for j,check in enumerate(checks):
                if j not in priority:exec(check,scope)
        except (ArithmeticError,AssertionError):
            if j not in priority:
                priority.insert(0,j)
                emit('Новый контрпример',str(j+1))
            continue
        emit('Принято',str(i+1))
        return code+'\nimport math\n'+tests
    return 'Нет программы, прошедшей все проверки.'

if __name__=='__main__':
    obj=json.loads(sys.stdin.read(65536))
    isolate()
    if not __debug__:raise RuntimeError('assert disabled')
    out=solve(obj,lambda p,t:None)
    if 'hidden' in obj:
        scope={}
        exec(out,scope)
        for row in obj['hidden']:
            assert math.isclose(scope[obj['name']](*row[:-1]),row[-1],abs_tol=1e-8)
    print(out)
