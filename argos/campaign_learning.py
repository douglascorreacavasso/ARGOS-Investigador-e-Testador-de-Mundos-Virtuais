"""Freeze and compare empirical ARGOS risk memories on disjoint virtual maps."""
import json
from pathlib import Path
from .adaptive import investigate, memory_state
from .engine import digest

SCHEMA='argos.audit-risk-campaign/1'
MINIMUM_CAMPAIGNS=2
MAX_CASES=128

def _model(value):
    if not isinstance(value,dict) or value.get('schema')!=SCHEMA:
        raise ValueError('Memória de campanha incompatível')
    body={k:v for k,v in value.items() if k!='sha256'}
    if value.get('sha256')!=digest(body):
        raise ValueError('Integridade da memória inválida')
    rows=body['training']
    if not isinstance(rows,list) or not MINIMUM_CAMPAIGNS<=len(rows)<=MAX_CASES:
        raise ValueError('Volume inválido')
    seen=set()
    for r in rows:
        key=(r['mapa'],r['seed'])
        if key in seen:raise ValueError('Campanha duplicada')
        seen.add(key)
    if len({r['mapa'] for r in rows})<MINIMUM_CAMPAIGNS:
        raise ValueError('Ajuste exige pelo menos dois mapas distintos')
    return memory_state(body['risk'])

def train(cases):
    """Each case is (world, adapter factory, seed, budget).
    Only fully covered clean runs or runs with replay-confirmed failures count.
    """
    risk=memory_state(); provenance=[];seen=set()
    for i,(world,factory,seed,budget) in enumerate(cases):
        if i>=MAX_CASES:raise ValueError('Campanha excedeu limite')
        k=(digest(world.layers),seed)
        if k in seen:raise ValueError('Campanha duplicada')
        seen.add(k)
        report=investigate(world,factory,seed,budget,strategy='uniform')
        if report['status']!='passed' and not (
            report['findings'] and all(f.get('method')=='runtime' and f.get('reproduced') is True
                                      for f in report['findings'])):
            continue
        for c,(n,f) in report['memory_after']['counts'].items():
            risk['counts'][c][0]+=n
            risk['counts'][c][1]+=f
        provenance.append({'mapa':k[0],'seed':seed,'report':report['sha256'],
                           'steps':report['executed_steps']})
    model={'schema':SCHEMA,'risk':risk,'training':provenance}
    model['sha256']=digest(model)
    _model(model)
    return model

def save(model,path):
    _model(model)
    with Path(path).open('x',encoding='utf-8') as f:
        json.dump(model,f,ensure_ascii=False,sort_keys=True,allow_nan=False)

def load(path):
    with Path(path).open(encoding='utf-8') as f:
        payload=f.read(131073)
    if len(payload)>131072:raise ValueError('Arquivo excede limite')
    model=json.loads(payload)
    _model(model)
    return model

def compare(model,world,factory,seed,budget):
    """Run the original audit with cold and frozen prior. Never certify a clean run."""
    prior=_model(model)
    if digest(world.layers) in {r['mapa'] for r in model['training']}:
        raise ValueError('Mapa de ajuste não pode ser holdout')
    cold=investigate(world,factory,seed,budget,strategy='adaptive')
    warm=investigate(world,factory,seed,budget,memory=prior,strategy='adaptive')
    return {'baseline':cold,'guided':warm,'prior':model['sha256']}
