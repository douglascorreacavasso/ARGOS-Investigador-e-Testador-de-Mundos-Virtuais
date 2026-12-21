"""Repeatable direct HTTP concurrency campaign. No simulated performance numbers."""
import json, os, tempfile, threading, time, urllib.request, statistics, resource
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from argos import workbench as w,interop
from argos.store import Store
out=Path('evidence/v08');rows=[];errors=[]
with tempfile.TemporaryDirectory() as d,patch.object(w,'HOME',Path(d)):
    server=w.serve(0,False);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}'
    with urllib.request.urlopen(base+'/api/init') as r:token=json.load(r)['token']
    def request(i):
        ts=time.perf_counter()
        op=['interop','dynamics','solid','navigation','run','adaptive','kinematics','triangles'][i%8]
        p={'budget':100,'seed':i,'broken':i%16>=8,'defect':'none'}
        expected='passed' if not p['broken'] else 'failed'
        if op=='interop':p={'target':'PLAYER','sample':True};expected='passed'
        try:
            req=urllib.request.Request(base+'/api/action',json.dumps({'op':op,'params':p}).encode(),{'X-Argos-Token':token,'Content-Type':'application/json'},method='POST')
            with urllib.request.urlopen(req,timeout=45) as response:r=json.load(response)['result']
            if op=='interop':assert interop.verify(r)
            if op in ('dynamics','solid','navigation','kinematics','triangles'):assert r['report']['status']==expected,(op,r['report']['status'],expected)
            if op in ('run','adaptive'):assert 'sha256'in r
            return {'id':i,'op':op,'seconds':time.perf_counter()-ts,'ok':True}
        except Exception as e:return {'id':i,'op':op,'seconds':time.perf_counter()-ts,'ok':False,'error':repr(e)}
    start=time.perf_counter()
    try:
        with ThreadPoolExecutor(max_workers=8) as pool:rows=list(pool.map(request,range(240)))
        elapsed=time.perf_counter()-start
        s=Store(Path(d)/'runs.db')
        try:stored=len(s.list());assert stored==30,stored
        finally:s.close()
        memory=json.loads((Path(d)/'adaptive-memory-v1.json').read_text())
        assert isinstance(memory,dict)
    finally:server.shutdown();server.server_close();thread.join()
times=sorted(r['seconds'] for r in rows)
r={'requests':len(rows),'workers':8,'passed':sum(x['ok'] for x in rows),'failed':sum(not x['ok'] for x in rows),'elapsed_s':round(elapsed,3),'p50_s':round(statistics.median(times),4),'p95_s':round(times[int(.95*len(times))-1],4),'max_s':round(max(times),4),'max_rss_kib_linux':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'sqlite_unique_runs':stored,'memory_valid':True,'rows':rows}
(out/'stress.json').write_text(json.dumps(r,indent=2));print({k:v for k,v in r.items() if k!='rows'})
assert r['failed']==0
