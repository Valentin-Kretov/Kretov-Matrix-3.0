import http.client,json,subprocess,os,time
p=subprocess.Popen([os.environ.get('BINARY','./pleroma'),'serve','18073'],stderr=subprocess.PIPE)
try:
    banner=p.stderr.readline()
    assert b'127.0.0.1' in banner,banner
    def call(data):
        c=http.client.HTTPConnection('127.0.0.1',18073,timeout=10)
        c.request('POST','/v1/chat/completions',json.dumps(data),{'Content-Type':'application/json'})
        r=c.getresponse()
        result=r.status,r.read().decode()
        c.close()
        return result
    c=http.client.HTTPConnection('127.0.0.1',18073,timeout=10)
    c.request('POST','/v1/chat/completions','{}',{'Origin':'https://example.org'})
    assert c.getresponse().status==400
    c.close()
    args={'messages':[{'role':'user','content':'Пример кода "def"\n你好'}],'max_tokens':12,'temperature':0}
    status,raw=call(args)
    assert status==200
    normal=json.loads(raw)
    assert normal['usage']['completion_tokens']==12
    status,raw=call(dict(args,stream=True))
    assert status==200 and raw.endswith('data: [DONE]\n\n')
    chunks=[json.loads(line[6:]) for line in raw.splitlines() if line and '[DONE]' not in line]
    events=[chunk['choices'][0]['delta']['telemetry'] for chunk in chunks if 'telemetry' in chunk['choices'][0]['delta']]
    assert events[0]['angle']==0 and events[-2]['angle']==360 and events[-1]['angle']==720
    assert any(e['width'] and e['rate']>0 for e in events)
    assert chunks[-1]['choices'][0]['finish_reason']=='length'
    assert ''.join(x['choices'][0]['delta'].get('content','') for x in chunks)==normal['choices'][0]['message']['content']
    assert call({'messages':[]})[0]==400
    assert call(dict(args,max_tokens=-1))[0]==400
    status,raw=call(dict(args,pleroma_mode="numeric",messages=[{'role':'system','content':'signal_tau = 293\ncopy_tau = signal_tau'},{'role':'user','content':'What is copy_tau?'}]))
    assert status==200 and json.loads(raw)['choices'][0]['message']['content']=='293'
    status,raw=call(dict(args,pleroma_mode="python",messages=[{'role':'user','content':'def calculate(items):\n    '}],max_tokens=40))
    assert status==200 and len(json.loads(raw)['choices'][0]['message']['content'])>0
    c=http.client.HTTPConnection("127.0.0.1",18073,timeout=10)
    c.request("GET","/");assert b"<canvas" in c.getresponse().read();c.close()
    for key,text,expected in [("analyze","[B] 12 -5","-7"),("solve",json.dumps(dict(name="area",args=["x"],examples=[[4,16],[5,25]])),"return (x * x)")]:
        status,raw=call(dict(args,stream=True,pleroma_mode=key,max_tokens=1024,messages=[{"role":"user","content":text}]))
        parts=[json.loads(line[6:])["choices"][0]["delta"] for line in raw.splitlines() if line and "[DONE]" not in line]
        assert status==200 and any("telemetry" in r for r in parts) and expected in "".join(r.get("content","") for r in parts),raw[:300]
    for path in ['/manifest.webmanifest','/sw.js','/icon-192.png','/icon-512.png','/status']:
        c=http.client.HTTPConnection('127.0.0.1',18073,timeout=10)
        c.request('GET',path)
        rr=c.getresponse()
        assert rr.status==200 and rr.read()
        c.close()
    for mode,text,expected in [('jit','energy kinetic mass speed','energy'),('sat','a=1;a->b;b=-1','UNSAT'),('jit','power voltage\n---\nx=1;x=-1','UNSAT')]:
        status,raw=call(dict(args,stream=True,pleroma_mode=mode,max_tokens=1024,messages=[{'role':'user','content':text}]))
        parts=[json.loads(line[6:])['choices'][0]['delta'] for line in raw.splitlines() if line and '[DONE]' not in line]
        assert status==200 and any('backend' in r.get('telemetry',{}) for r in parts)
        assert expected in ''.join(r.get('content','') for r in parts)
    print('PWA, JIT, SAT OK')
    print('HTTP JSON, UTF-8, SSE, deterministic decode, invalid input OK')
finally:
    p.terminate()
    p.wait()
    rest=p.stderr.read()
    assert not rest,rest
