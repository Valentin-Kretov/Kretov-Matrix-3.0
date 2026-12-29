"""Loopback HTTP latency includes request parsing, response and client."""
import time,os,subprocess,http.client,statistics,json
p=subprocess.Popen(['./pleroma','serve','18078'],stderr=subprocess.PIPE)
try:
    assert b'18078' in p.stderr.readline()
    def read_ticks():
        fields=open(f'/proc/{p.pid}/stat').read().split()
        return int(fields[13])+int(fields[14])
    before=read_ticks();start=time.monotonic();time.sleep(2)
    duty=(read_ticks()-before)/os.sysconf('SC_CLK_TCK')/(time.monotonic()-start)
    times=[]
    for i in range(50):
        time.sleep(.005)
        t=time.perf_counter_ns()
        c=http.client.HTTPConnection('127.0.0.1',18078,timeout=2)
        c.request('GET','/status')
        r=c.getresponse();assert r.status==200;r.read();c.close()
        times.append((time.perf_counter_ns()-t)/1e6)
    print(json.dumps(dict(idle_percent=duty*100,median_ms=statistics.median(times),p95_ms=sorted(times)[47],ticks_per_sec=os.sysconf('SC_CLK_TCK'),samples=times)))
finally:
    p.terminate();p.wait()
