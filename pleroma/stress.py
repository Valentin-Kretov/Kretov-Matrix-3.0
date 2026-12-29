"""Full loopback SSE round trips with alternating SAT results."""
import time,subprocess,http.client,json
p=subprocess.Popen(['./pleroma','serve','18079'],stderr=subprocess.PIPE)
try:
    assert b'18079' in p.stderr.readline()
    def rss():
        with open(f'/proc/{p.pid}/status') as f:
            return {k:int(v.split()[0]) for k,v in (l.split(':',1) for l in f) if k in ('VmRSS','VmHWM')}
    req=[json.dumps(dict(messages=[dict(role='user',content='a=1;a->b;b='+x)],pleroma_mode='sat',stream=True,max_tokens=256)) for x in ('1','-1')]
    for group in range(10):
        start=time.monotonic()
        for i in range(1000):
            c=http.client.HTTPConnection('127.0.0.1',18079,timeout=5)
            c.request('POST','/v1/chat/completions',req[i%2],{'Content-Type':'application/json'})
            r=c.getresponse()
            raw=r.read().decode()
            c.close()
            assert r.status==200 and raw.endswith('data: [DONE]\n\n')
            ds=[json.loads(line[6:])['choices'][0]['delta'] for line in raw.splitlines() if line and '[DONE]' not in line]
            phases=[d['telemetry']['angle'] for d in ds if 'angle' in d.get('telemetry',{})]
            answer=''.join(d.get('content','') for d in ds)
            assert phases[0]==0 and phases[-2:]==[360,720] and 'SAT' in answer and ('UNSAT' in answer)==bool(i%2)
        print(json.dumps(dict(n=(group+1)*1000,mean_ms=time.monotonic()-start,**rss())),flush=True)
finally:
    p.terminate();p.wait()
