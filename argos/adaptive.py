"""Budgeted deterministic risk-guided exploration of an explicit World map.

Learns empirical fault rates by transition category. Memory is JSON, portable
and versioned; no neural training or unknown-world navigation. All execution
and replay steps count against the same budget, including failed steps.
"""
from collections import Counter
from random import Random
from .engine import check,safe_obs,digest
from .world import add

CATEGORIES=('open_horizontal','open_vertical','wall_horizontal','wall_vertical','boundary_horizontal','boundary_vertical')


def category(world,p,a):
    q=add(p,a); kind='boundary' if not world.inside(q) else 'wall' if not world.open(q) else 'open'
    return kind+('_vertical' if a[2] else '_horizontal')


def memory_state(old=None):
    if old is None:return {'schema_version':1,'counts':{c:[0,0] for c in CATEGORIES}}
    if not isinstance(old,dict) or old.get('schema_version')!=1 or set(old.get('counts',{}))!=set(CATEGORIES):raise ValueError('Memória incompatível')
    counts=old['counts']
    if any(not isinstance(v,list) or len(v)!=2 or any(type(n) is not int for n in v) or not 0<=v[1]<=v[0]<=1_000_000 for v in counts.values()):raise ValueError('Contadores inválidos')
    return {'schema_version':1,'counts':{c:counts[c].copy() for c in CATEGORIES}}


def investigate(world,factory,seed=42,budget=500,memory=None,strategy='adaptive'):
    if type(seed) is not int or type(budget) is not int or not 0<=budget<=10000:raise ValueError('Semente/Orçamento inválidos')
    if strategy not in ('adaptive','uniform'):raise ValueError('Estratégia inválida')
    parents=world.paths()
    if len(parents)>2000:raise ValueError('Até 2000 células alcançáveis')
    rng=Random(seed);mem=memory_state(memory); initial=memory_state(mem)
    tested=set();visited={world.start};findings={};attempted=set();used=0;resets=0;episodes=0;first_fault_step=None; reset_errors=[]
    for g in sorted(world.cells('G')-parents.keys()):
        findings[('goal_unreachable',g)]={'code':'goal_unreachable','goal':list(g),'method':'static_bfs'}
    plans=[(p,a,world.path_to(p,parents),category(world,p,a),rng.random()) for p in sorted(parents) for a in world.moves]
    def run(actions,learn=True):
        nonlocal used,resets,first_fault_step
        rows=[];resets+=1
        try:
            adapter=factory(); before=adapter.reset(seed)
            if before.position!=world.start:raise ValueError('Reset não retornou ao início')
        except Exception as e:
            reset_errors.append(type(e).__name__);return rows
        for a in actions:
            if used>=budget:break
            used+=1
            try:
                after=adapter.step(a); codes=check(world,before,a,after)
                row={'action':list(a),'before':safe_obs(before),'after':safe_obs(after),'codes':codes,'step':used}
                p=before.position
                if learn and p in parents:
                    tested.add((p,a)); c=category(world,p,a); n,f=mem['counts'][c]
                    if n>=1_000_000:n,f=n//2,f//2
                    mem['counts'][c]=[n+1,f+bool(codes)]
                if world.open(after.position):visited.add(after.position)
                before=after
            except Exception as e:
                row={'action':list(a),'codes':['adapter_exception'],'error':type(e).__name__,'step':used}
            rows.append(row)
            if row['codes']:
                if first_fault_step is None:first_fault_step=used
                # Stop at first unexpected state rather than treating later
                # actions as valid probes from a corrupted trajectory.
                break
        return rows
    while used<budget and not reset_errors:
        options=[]
        for p,a,path,c,tie in plans:
            if (p,a) in tested or (p,a) in attempted or len(path)+1>budget-used:continue
            n,f=mem['counts'][c]
            # Prioritize empirical risk, unexplored categories and shorter routes.
            # Seeded random ties; uniform uses the same candidates and cost gate.
            score=(f+1)/(n+2)+.25/(n+1)**.5-.015*len(path) if strategy=='adaptive' else 0.
            options.append((score,tie,p,a,path))
        if not options:break
        _,_,p,a,path=max(options,key=lambda k:k[:2])
        attempted.add((p,a));episodes+=1
        actions=path+[a]; rows=run(actions)
        if not rows:break
        last=rows[-1];prefix=actions[:len(rows)]
        new_codes=[c for c in last['codes'] if c not in findings]
        if new_codes:
            rr=run(prefix,learn=False) if len(prefix)<=budget-used else []
            for code in new_codes:
                findings[code]={'code':code,'method':'runtime','actions':[list(x) for x in prefix],
                                'evidence':last,'reproduced':any(code in r['codes'] for r in rr) if rr else None}
    if reset_errors:findings['reset_failure']={'code':'reset_failure','method':'runtime','errors':reset_errors}
    total=len(plans); covered=len(tested)
    out={'schema_version':1,'strategy':strategy,'seed':seed,'world_hash':digest(world.layers),'budget':budget,
         'executed_steps':used,'resets':resets,'episodes':episodes,'first_fault_step':first_fault_step,
         'coverage_transitions':covered/total,'tested_transitions':covered,'total_transitions':total,
         'coverage_cells':len(visited&parents.keys())/len(parents),'findings':list(findings.values()),
         'memory_before':initial,'memory_after':mem,'status':'failed' if findings else 'passed' if covered==total else 'inconclusive',
         'scope':'Known discrete map; empirical transition-category risk; all executed and replay actions count; no autonomous unknown-world perception or neural learning.'}
    out['sha256']=digest(out);return out
