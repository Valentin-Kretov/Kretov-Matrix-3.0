"""Opt-in Crossref metadata reader. No promotion or write API."""
import sys,json,urllib.request,urllib.parse,ssl,resource,subprocess,tempfile,pathlib,re,hashlib,os,ctypes
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        raise ValueError('redirect blocked')
def readonly():
    resource.setrlimit(resource.RLIMIT_FSIZE,(0,0))
    resource.setrlimit(resource.RLIMIT_AS,(160<<20,160<<20))
    resource.setrlimit(resource.RLIMIT_CPU,(4,4))
    lib=ctypes.CDLL('libseccomp.so.2')
    lib.seccomp_init.restype=ctypes.c_void_p
    ctx=ctypes.c_void_p(lib.seccomp_init(0x7fff0000))
    if not ctx: raise RuntimeError('seccomp init')
    class Arg(ctypes.Structure):
        _fields_=[('arg',ctypes.c_uint),('op',ctypes.c_uint),('mask',ctypes.c_uint64),('value',ctypes.c_uint64)]
    def deny(name,arg=None):
        num=lib.seccomp_syscall_resolve_name(name.encode())
        if num>=0 and lib.seccomp_rule_add_array(ctx,0x50001,num,int(arg is not None),ctypes.byref(arg) if arg else None):
            raise RuntimeError(name)
    for name in 'unlink unlinkat rename renameat renameat2 link linkat symlink symlinkat mkdir mkdirat rmdir creat openat2 truncate ftruncate chmod fchmod fchmodat execve execveat io_uring_setup'.split():
        deny(name)
    for name,i in [('open',1),('openat',2)]:
        for bit in (os.O_WRONLY,os.O_RDWR,os.O_CREAT,os.O_TRUNC,os.O_APPEND):
            deny(name,Arg(i,7,bit,bit))
    if lib.seccomp_load(ctx):raise RuntimeError('filter')
    lib.seccomp_release(ctx)
def clean(items):
    seen=set()
    for item in items[:32]:
        if not isinstance(item,dict):continue
        doi,title=item.get('DOI'),item.get('title')
        if not isinstance(doi,str) or not re.fullmatch(r'10\.\d{4,9}/[A-Za-z0-9._/-]{1,125}',doi):continue
        if not isinstance(title,list) or not title or not isinstance(title[0],str):continue
        t=title[0].strip()
        if not 3<=len(t)<=400 or not t.isprintable() or '<' in t or '>' in t or doi.lower() in seen:continue
        seen.add(doi.lower())
        yield [doi,t]
if sys.argv[1:2]==['--worker']:
    opener=urllib.request.build_opener(NoRedirect,urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    readonly()
    if sys.argv[2]=='--fixture':
        items=[dict(DOI='10.1234/'+str(i),title=[t]) for i,t in enumerate(['sample title','<script>','bad\nline'])]
        items+=[items[0],{},None]
        try:open('forbidden','w')
        except PermissionError:pass
        else:raise RuntimeError('write allowed')
    else:
        query=urllib.parse.urlencode({'query.bibliographic':sys.argv[2],'rows':16,'select':'DOI,title'})
        with opener.open('https://api.crossref.org/works?'+query,timeout=6) as r:
            raw=r.read(262145)
            if len(raw)>262144:raise ValueError('oversize')
            items=json.loads(raw)['message']['items']
    print(json.dumps(list(clean(items))))
else:
    if len(sys.argv)!=2 or not 1<=len(sys.argv[1])<=240:sys.exit('harvest.py "query" | --fixture')
    def fingerprint():
        return [hashlib.sha256(pathlib.Path(f).read_bytes()).digest() for f in ('model.p13','data/crystal.bin')]
    before=fingerprint()
    with tempfile.TemporaryDirectory() as d:
        cmd=[sys.executable,'-IS',os.path.abspath(__file__),'--worker',sys.argv[1]]
        r=subprocess.run(cmd,cwd=d,capture_output=True,timeout=10,env={'LANG':'C.UTF-8'})
        if r.returncode:sys.exit(r.stderr.decode().splitlines()[-1])
        rows=json.loads(r.stdout)
        if sys.argv[1]=='--fixture':assert len(rows)==1
        data=''.join(t+'\n' for _,t in rows).encode()
        out=subprocess.check_output([os.path.abspath('./sync'),'quarantine','-'],cwd=d,input=data,timeout=5).decode().splitlines()
        assert len(rows)==len(out) and not os.listdir(d)
        for (doi,_),sig in zip(rows,out):
            assert len(sig)==128
            print(json.dumps(dict(doi=doi,signature=sig,promoted=False)))
    assert before==fingerprint()
