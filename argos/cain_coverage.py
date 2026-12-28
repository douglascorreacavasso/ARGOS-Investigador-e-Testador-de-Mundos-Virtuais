"""CAIN R24 supplemental QA of tiny synthetic 2D civil game fixtures only."""
import hashlib,json,sqlite3,subprocess
from pathlib import Path
from contextlib import closing
from .world import World,Demo,add
from .engine import investigate,replay,digest
ENGINE=Path(__file__).resolve().parent/'cain24'
DOMAIN='argos-cain-virtual-fixture'

def verify():
    for name,sha in json.loads((ENGINE/'MANIFEST.json').read_text('utf-8')).items():
        if hashlib.sha256((ENGINE/name).read_bytes()).hexdigest()!=sha:raise ValueError('CAIN integrity')
def memory(path):
    c=sqlite3.connect(path,timeout=5)
    try:
        c.execute('CREATE TABLE IF NOT EXISTS receipts(id TEXT PRIMARY KEY,kind TEXT NOT NULL,ok INTEGER NOT NULL)')
        c.execute('CREATE TABLE IF NOT EXISTS graph(id INTEGER PRIMARY KEY CHECK(id=1),state TEXT NOT NULL)')
        return c
    except Exception:c.close();raise
def record(path,entries):
    with closing(memory(path)) as db,db:
        n=0
        for rid,kind,ok in entries:n+=db.execute('INSERT OR IGNORE INTO receipts VALUES (?,?,?)',(rid,kind,int(ok))).rowcount
        if not n and db.execute('SELECT 1 FROM graph WHERE id=1').fetchone():return
        events=[dict(id=i,kind=k,ok=bool(v)) for i,k,v in db.execute('SELECT id,kind,ok FROM receipts ORDER BY id')]
        r=subprocess.run(['node',str(Path(__file__).with_name('cain_coverage_graph.cjs'))],input=json.dumps(events),encoding='utf-8',capture_output=True,check=True,timeout=10)
        graph=json.loads(r.stdout)
        if graph.get('projeto')!=DOMAIN:raise ValueError('invalid graph')
        db.execute('INSERT INTO graph VALUES (1,?) ON CONFLICT(id) DO UPDATE SET state=excluded.state',(json.dumps(graph),))
def seen_transitions(rows,parents):
    return {(tuple(r['before']['position']),tuple(r['action'])) for episode in rows for r in episode if 'before' in r and tuple(r['before']['position']) in parents}
def plan(world,parents,targets,horizon):
    points=list(parents);idx={p:i for i,p in enumerate(points)};lookup={};actions=[]
    for i,p in enumerate(points):
        for j,a in enumerate(world.moves):
            next_=add(p,a);dest=idx[next_] if next_ in idx else i
            name=f'p{i}-a{j}';lookup[name]=(p,a,points[dest])
            assign=[[0,dest]]+[[k+1,1] for k,edge in enumerate(targets) if edge==(p,a)]
            actions.append(dict(id=name,role=f'virtual-{j}',requires=[[0,i,i]],delta=[],assign=assign))
    q=dict(version=3,goal='plan',id='civil-fixture',context=dict(domain=DOMAIN,initial=[0]+[0]*len(targets),limits=[len(points)-1]+[1]*len(targets),target=[[k+1,1,1] for k in range(len(targets))],actions=actions,horizon=horizon),constraints=dict(budget=1000,alternatives=1))
    r=subprocess.run(['node',str(ENGINE/'bridge-r24.cjs')],input=json.dumps(dict(action='request',request=q,memory={})),encoding='utf-8',capture_output=True,check=True,timeout=10)
    r=json.loads(r.stdout)
    if not r.get('ok'):raise ValueError('CAIN refused')
    r=r['result']
    if r.get('id')!='civil-fixture' or r.get('version')!=3 or r.get('used',1001)>1000:raise ValueError('invalid reply')
    if not r.get('alternatives'):return None
    path=r['alternatives'][0]['path'];current=world.start;covered=set();steps=[]
    if not 1<=len(path)<=horizon:raise ValueError('invalid length')
    for name in path:
        before,action,after=lookup[name]
        if before!=current:raise ValueError('invalid virtual transition')
        covered.add((before,action));current=after;steps.append(action)
    if not set(targets)<=covered:raise ValueError('unverified target')
    return steps
def run(world,defect='none',seed=42,budget=80,baseline_budget=30,db=None):
    # This API cannot receive external adapter, physical geometry, vehicle or device.
    if type(world) is not World or world.size[2]!=1 or world.size[0]*world.size[1]>16 or defect not in ('none','collision'):
        raise ValueError('Only tiny synthetic 2D civil fixture')
    if type(budget)is not int or type(baseline_budget)is not int or not 1<=baseline_budget<=budget<=500:raise ValueError('Invalid budget')
    factory=lambda:Demo(world,defect)
    base=investigate(world,factory,seed=seed,budget=baseline_budget,strategy='systematic',reduce=False)
    report={'baseline':base,'cain':None,'total_budget':budget,'scope':'QA de mundo virtual civil sintetico, sem dispositivo ou jogo real'}
    if base['status']!='inconclusive' or base['executed_steps']>=budget:return report
    parents=world.paths();all_edges={(p,a) for p in parents for a in world.moves}
    initial=seen_transitions(base['episodes'],parents);covered=set(initial);remaining=budget-base['executed_steps']
    supplement={'motor':'CAIN R24 symbolic','status':'inconclusive','episodes':[],'findings':[],'initial_coverage':len(initial)/len(all_edges),'executed_steps':0,'new_edges':0}
    report['cain']=supplement;entries=[];attempts=0
    try:
        verify()
        priority=['pair','single']
        if db and Path(db).is_file():
            with closing(memory(db)) as c:
                row=c.execute('SELECT state FROM graph WHERE id=1').fetchone()
                if row:
                    scores={e['acao']:e['acertos']-e['erros'] for e in json.loads(row[0])['arestas']}
                    priority.sort(key=lambda k:(-scores.get(k,0),k))
        while covered!=all_edges and remaining>0 and attempts<20:
            missing=sorted(all_edges-covered,key=lambda edge:(len(world.path_to(edge[0],parents)),edge))
            steps=None;kind=None;targets=None
            for mode in priority:
                if mode=='pair' and len(missing)<2:continue
                chosen=missing[:2] if mode=='pair' else missing[:1]
                attempts+=1;candidate=plan(world,parents,chosen,min(16,remaining))
                if candidate:steps=candidate;kind=mode;targets=chosen;break
            if steps is None:break
            rows=replay(world,factory(),seed,steps);remaining-=len(rows)
            new=seen_transitions([rows],parents)-covered
            covered.update(new)
            supplement['episodes'].append({'kind':kind,'actions':steps,'targets':targets,'rows':rows,'new_edges':len(new)})
            bad=sorted({code for row in rows for code in row['codes']})
            ok=bool(new)
            entries.append((digest({'world':world.layers,'seed':seed,'defect':defect,'targets':targets,'actions':steps,'new':len(new)}),kind,ok))
            if bad:
                # Independent replay is charged against the same total budget.
                verified=False
                if remaining>=len(steps):
                    again=replay(world,factory(),seed,steps);remaining-=len(again)
                    verified=any(code in row['codes'] for code in bad for row in again)
                supplement['findings'].append({'codes':bad,'reproduced':verified})
                break
            if not new:break
        if entries and db:record(db,entries)
    except (ValueError,KeyError,TypeError,OSError,sqlite3.Error,subprocess.SubprocessError):
        supplement['status']='engine_unavailable'
    supplement['executed_steps']=budget-base['executed_steps']-remaining
    supplement['new_edges']=len(covered-initial);supplement['coverage_transitions']=len(covered)/len(all_edges)
    if supplement['status']!='engine_unavailable':
        supplement['status']='failed' if any(x['reproduced'] for x in supplement['findings']) else 'passed' if covered==all_edges and not supplement['findings'] else 'inconclusive'
    supplement['sha256']=digest(supplement)
    return report
