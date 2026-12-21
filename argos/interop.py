"""Read-only, explicit adapters for native project artifacts; no target code execution.

AABB results are candidates, not confirmed collisions. Unsupported objects
are counted and force a scoped inconclusive result. Input bytes are bounded.
"""
import argparse, hashlib, io, json, math
from pathlib import Path
from . import geometry, solid, mesh_import, kinematics
from .engine import digest

MAX_BYTES=8_000_000
TARGETS=('PLAYER','Studio Games','XODÓ','ORIGAMI','Mesa3D','ROBOFICINA','CAIN','CINÉTICA')
def finite(x):
    if type(x) not in (int,float) or not math.isfinite(x) or abs(x)>1e6:raise ValueError('Coordenada/número inválido')
    return float(x)
def strict_json(raw):
    def obj(pairs):
        result={}
        for k,v in pairs:
            if k in result:raise ValueError('Chave JSON duplicada')
            result[k]=v
        return result
    def bad(_):raise ValueError('Número JSON não finito')
    return json.loads(raw.decode('utf-8-sig'),object_pairs_hook=obj,parse_constant=bad)
def box(name,center,size):
    p=[finite(x) for x in center];s=[finite(x) for x in size]
    if any(v<=0 for v in s):raise ValueError('Dimensão não positiva')
    return {'id':name,'min':[x-v/2 for x,v in zip(p,s)],'max':[x+v/2 for x,v in zip(p,s)]}
def boxes_report(boxes,invalid,omitted,details):
    if len(boxes)>500:raise ValueError('Limite de 500 caixas na integração')
    r=geometry.inspect({'objects':boxes})
    hits=r['findings']; candidates=hits[:200]
    return {'status':'failed' if invalid else 'inconclusive' if omitted or hits or not boxes else 'passed',
            'findings':invalid+candidates,'candidate_count':len(hits),'examined_boxes':len(boxes),
            'omitted':omitted,'details':details,'scope':'AABB estático, candidatos não confirmam colisão; sem execução do jogo.'}
def player(d):
    if d.get('versao')!=1 or d.get('dimensao')!='3d':raise ValueError('Projeto PLAYER 3D v1 esperado')
    objs=d['mundo3d']['objetos']
    if not isinstance(objs,list) or len(objs)>500:raise ValueError('Limite de objetos')
    boxes=[];invalid=[];omitted=[];marks={}
    for i,o in enumerate(objs):
        name=f'obj-{i}';kind=o.get('t')
        try:
            if kind in ('inicio','chegada','moeda'):
                for k in 'xyz':finite(o[k])
                marks[kind]=marks.get(kind,0)+1
            elif kind in ('chao','cubo') and not o.get('rot',0):
                boxes.append(box(name,[o[k] for k in 'xyz'],[o[k] for k in 'whd']))
            else:omitted.append({'id':name,'type':kind})
        except (KeyError,ValueError,TypeError):invalid.append({'code':'invalid_object','id':name})
    if marks.get('inicio')!=1:invalid.append({'code':'start_count','value':marks.get('inicio',0)})
    if marks.get('chegada')!=1:invalid.append({'code':'goal_count','value':marks.get('chegada',0)})
    return boxes_report(boxes,invalid,omitted,{'landmarks':marks,'project':d.get('id')})
def studio(d):
    if d.get('schema')!='studio.games.template/1' or d.get('dimension')!='2D' or not isinstance(d.get('layout'),dict):raise ValueError('Template Studio 2D com layout explícito esperado')
    l=d['layout'];solids=l['solids'];boxes=[];invalid=[];omitted=[]
    if not isinstance(solids,list) or len(solids)>500:raise ValueError('Limite de sólidos')
    width=finite(l['width'])
    if width<=0:raise ValueError('Largura inválida')
    for i,o in enumerate(solids):
        try:
            x,y,w,h=[finite(o[k]) for k in ('x','y','w','h')]
            boxes.append(box(f'solid-{i}',[x+w/2,y+h/2,0],[w,h,1]))
            if x<0 or x+w>width:invalid.append({'code':'solid_outside_layout','id':i})
        except (ValueError,KeyError,TypeError):invalid.append({'code':'invalid_rectangle','id':i})
    for k in ('player','goal'):
        try:
            o=l[k];x,y,w,h=[finite(o[a]) for a in ('x','y','w','h')]
            if w<=0 or h<=0 or x<0 or x+w>width:raise ValueError()
        except (KeyError,ValueError,TypeError):invalid.append({'code':'invalid_landmark','id':k})
    return boxes_report(boxes,invalid,omitted,{'width':width,'template':d['template'],'item_count':len(l.get('items',[]))})
def xodo(d):
    if d.get('version')!=1 or not isinstance(d.get('objects'),list) or len(d['objects'])>500:raise ValueError('Mundo XODÓ v1 esperado')
    boxes=[];bad=[];omitted=[];ids=set()
    for i,o in enumerate(d['objects']):
        name=o.get('id')
        if not isinstance(name,str) or name in ids:bad.append({'code':'invalid_or_duplicate_id','index':i});continue
        ids.add(name)
        if o.get('type') not in ('box','slab') or o.get('rot',0)!=0:
            omitted.append({'id':name,'type':o.get('type')});continue
        try:
            x,y,z=[finite(o[k]) for k in 'xyz'];w,h,depth=[finite(o[k]) for k in 'whd']
            boxes.append(box(name,[x,y+h/2,z],[w,h,depth]))
        except (ValueError,KeyError,TypeError):bad.append({'code':'invalid_object','id':name})
    return boxes_report(boxes,bad,omitted,{'world':d.get('id'),'anchor_y':'base','overlap_may_be_intentional':True})
def mesh_report(v,f,closed):
    data={'schema_version':1,'vertices':v,'faces':f,'require_closed':closed}
    top=mesh_import.audit(data)
    if len(f)>6000:
        cross={'status':'inconclusive','complete':False,'findings':[],'scope':'Limite 6000 faces para intersecções'}
    else:cross=solid.audit({'schema_version':1,'mesh_a':{'vertices':v,'faces':f},'pair_budget':15000})
    status='failed' if top['status']=='failed' or cross['status']=='failed' else 'inconclusive' if cross['status']!='passed' else 'passed'
    return {'status':status,'findings':top['findings']+cross['findings'],'topology':top,'surface':cross,'scope':'Topologia e contatos de superfícies estáticas; sem reparo, movimento ou certificação.'}
def origami(d):
    if isinstance(d,list):raise ValueError('Exporte uma máscara por arquivo')
    m=d.get('mesh',d)
    return mesh_report(m['V'],m['F'],False)
def stl(raw):
    # STL contains no external material references. Preserve coordinates; weld
    # exact duplicate points so STL triangle soup has indexed topology.
    import numpy as np,trimesh
    m=trimesh.load_mesh(io.BytesIO(raw),file_type='stl',process=False)
    if not isinstance(m,trimesh.Trimesh) or not 1<=len(m.faces)<=60000:raise ValueError('STL fora do limite')
    v,idx=np.unique(np.asarray(m.vertices),axis=0,return_inverse=True)
    return mesh_report(v.tolist(),idx[np.asarray(m.faces)].tolist(),True)
def cain(d):
    if d.get('schema')!='argos.cain.observations/1':raise ValueError('Contrato de observações CAIN necessário')
    frames=d['frames'];bound=finite(d['bound'])
    if not 1<=len(frames)<=2000 or not 0<bound<=1000:raise ValueError('Limite de quadros')
    bad=[];checks=0;prev=-1
    for f in frames:
        t=finite(f['t'])
        if t<=prev:raise ValueError('Tempos inválidos')
        prev=t;bs=f['bodies']
        if not 1<=len(bs)<=200:raise ValueError('Limite de corpos')
        ids=set()
        for b in bs:
            id=b['id'];r=finite(b['r']);p=[finite(b[k]) for k in 'xyz'];checks+=1
            if id in ids or not 0<r<=bound:raise ValueError('Corpo inválido')
            ids.add(id)
            if max(abs(x)+r for x in p)>bound+1e-6 and len(bad)<200:bad.append({'code':'body_outside_world','id':id,'time':t})
    return {'status':'failed' if bad else 'passed','findings':bad,'checks':checks,'frames':len(frames),'scope':'Amostras CAIN: finitude e limites por raio; contatos permitidos; não prova colisões entre amostras.'}
def audit(target,raw):
    if target not in TARGETS or not isinstance(raw,bytes) or not 0<len(raw)<=MAX_BYTES:raise ValueError('Alvo/tamanho inválido')
    if target in ('Mesa3D','ROBOFICINA'):r=stl(raw)
    else:
        d=strict_json(raw)
        if not isinstance(d,dict):raise ValueError('Objeto JSON esperado')
        fn={'PLAYER':player,'Studio Games':studio,'XODÓ':xodo,'ORIGAMI':origami,'CAIN':cain,'CINÉTICA':kinematics.audit}[target]
        r=fn(d)
    result={'schema':'argos.interop.report/1','target':target,'input_sha256':hashlib.sha256(raw).hexdigest(),
            'input_bytes':len(raw),'status':r['status'],'report':r,'scope':'Auditoria parcial de artefato/observações, não homologação integral do aplicativo.'}
    result['sha256']=digest(result);return result
def verify(report):
    if not isinstance(report,dict) or report.get('schema')!='argos.interop.report/1':return False
    return report.get('sha256')==digest({k:v for k,v in report.items() if k!='sha256'}) and report.get('status')==report.get('report',{}).get('status')
def main():
    p=argparse.ArgumentParser();p.add_argument('target',choices=TARGETS);p.add_argument('file',type=Path);p.add_argument('--out',type=Path)
    a=p.parse_args()
    with a.file.open('rb') as f:raw=f.read(MAX_BYTES+1)
    r=audit(a.target,raw);s=json.dumps(r,ensure_ascii=False,indent=2)
    if a.out:a.out.write_text(s,encoding='utf-8')
    else:print(s)
    return 0 if r['status']=='passed' else 2 if r['status']=='inconclusive' else 3
if __name__=='__main__':raise SystemExit(main())
