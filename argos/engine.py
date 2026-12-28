"""Budgeted exploration, independent oracles, exact replay and failure reduction."""
from dataclasses import asdict
from random import Random
from collections import Counter
import math, json, hashlib
from .world import add

def canonical(obj): return json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))
def digest(obj): return hashlib.sha256(canonical(obj).encode()).hexdigest()
def safe_obs(o):
    return {'position':list(o.position),'score':o.score if math.isfinite(o.score) else str(o.score),'health':o.health if math.isfinite(o.health) else str(o.health)}

def check(world,b,a,o):
    out=[]
    if not world.inside(o.position): out.append('out_of_bounds')
    elif not world.open(o.position): out.append('wall_penetration')
    target=add(b.position,a)
    if o.position!=(target if world.open(target) else b.position): out.append('unexpected_transition')
    if not math.isfinite(o.score) or not math.isfinite(o.health): out.append('nonfinite_state')
    if math.isfinite(o.score) and o.score<0: out.append('negative_score')
    if math.isfinite(o.health) and not 0<=o.health<=100: out.append('invalid_health')
    return out

def replay(world,adapter,seed,actions):
    rows=[]; b=adapter.reset(seed)
    for a in actions:
        a=tuple(a)
        try:
            o=adapter.step(a); codes=check(world,b,a,o); rows.append({'action':list(a),'before':safe_obs(b),'after':safe_obs(o),'codes':codes}); b=o
        except Exception as e:
            rows.append({'action':list(a),'codes':['adapter_exception'],'error':type(e).__name__}); break
    return rows

def minimize(world,factory,seed,actions,code,limit=100):
    actions=list(actions); calls=0; i=0
    while i<len(actions) and calls<limit:
        candidate=actions[:i]+actions[i+1:]; calls+=1
        if any(code in r['codes'] for r in replay(world,factory(),seed,candidate)): actions=candidate; i=0
        else: i+=1
    return actions,calls

def investigate(world,factory,seed=42,budget=500,strategy='systematic',reduce=False):
    if type(budget) is not int or not 0<=budget<=100000: raise ValueError('Orçamento: 0–100000')
    if strategy not in ('systematic','random','hybrid'): raise ValueError('Estratégia inválida')
    rng=Random(seed); parents=world.paths(); findings={}; trace=[]; visited={world.start}; tested=set(); total=0; planned=len(parents)*len(world.moves)
    for g in sorted(world.cells('G')-parents.keys()):
        findings[('goal_unreachable',g)]={'code':'goal_unreachable','severity':'high','position':list(g),'method':'static_bfs'}
    def episode(actions):
        nonlocal total
        actions=list(actions)[:budget-total]
        if not actions:return
        records=replay(world,factory(),seed,actions); total+=len(records); trace.append(records)
        prefix=[]
        for r in records:
            prefix.append(r['action'])
            if 'after' in r:
                p=tuple(r['after']['position']); visited.add(p)
                b=tuple(r['before']['position']); tested.add((b,tuple(r['action'])))
            for code in r['codes']:
                if code not in findings:
                    f={'code':code,'severity':'high' if code!='negative_score' else 'medium','actions':prefix.copy(),'evidence':r,'method':'runtime'}
                    rr=replay(world,factory(),seed,prefix); f['reproduced']=any(code in t['codes'] for t in rr)
                    if reduce and f['reproduced']:
                        f['minimal_actions'],f['reduction_attempts']=minimize(world,factory,seed,prefix,code)
                    findings[code]=f
    if strategy in ('systematic','hybrid'):
        cap=budget if strategy=='systematic' else budget//2
        for p in parents:
            if total>=cap:break
            path=world.path_to(p,parents)
            for a in world.moves:
                if total+len(path)+1>cap: continue
                if (p,a) not in tested:episode(path+[a])
    if strategy in ('random','hybrid'):
        while total<budget:
            episode([rng.choice(world.moves) for _ in range(min(64,budget-total))])
    result={'schema_version':2,'seed':seed,'strategy':strategy,'world_hash':digest(world.layers),'world':world.layers,'budget':budget,'executed_steps':total,'coverage_cells':len(visited&parents.keys())/len(parents),'coverage_transitions':sum(p in parents for p,a in tested)/planned,'reachable_cells':len(parents),'visited_cells':sorted(visited),'findings':list(findings.values()),'episodes':trace}
    result['status']='failed' if findings else ('passed' if result['coverage_transitions']==1 else 'inconclusive'); result['sha256']=digest(result); return result

def regression(before,after):
    comparable=all(before.get(k)==after.get(k) for k in ('world_hash','seed','strategy','budget','schema_version'))
    def keys(r):return {(f['code'],tuple(f.get('position',[])) if f.get('method')=='static_bfs' else ()) for f in r['findings']}
    a,b=keys(before),keys(after)
    return {'comparable':comparable,'new':sorted(b-a),'persistent':sorted(a&b),'not_observed_again':sorted(a-b),'coverage_delta':after['coverage_transitions']-before['coverage_transitions'],'gate':'inconclusive' if not comparable or after['coverage_transitions']<before['coverage_transitions'] else ('failed' if b else ('passed' if after['status']=='passed' else 'inconclusive'))}

def investigate_civil_fixture(world,defect='none',seed=42,budget=80,baseline_budget=30,db=None):
    """Normal QA then optional CAIN in a bounded synthetic 2D fixture, never a physical adapter."""
    from .cain_coverage import run
    return run(world,defect,seed,budget,baseline_budget,db)
