"""Static AABB diagnostics. Positive overlap is not proof of mesh intersection."""
import math,itertools

def inspect(snapshot,tolerance=1e-6):
    if not math.isfinite(tolerance) or tolerance<0:raise ValueError('Tolerância inválida')
    objects=snapshot['objects']; findings=[]; valid=[]; ids=set()
    if len(objects)>2000:raise ValueError('Limite de 2000 caixas')
    for obj in objects:
        name=obj['id']; lo=obj['min']; hi=obj['max']
        if name in ids: raise ValueError('ID duplicado')
        ids.add(name)
        if len(lo)!=3 or len(hi)!=3 or any(not isinstance(v,(int,float)) or not math.isfinite(v) for v in [*lo,*hi]) or any(a>=b for a,b in zip(lo,hi)):
            findings.append({'code':'invalid_aabb','id':name});continue
        valid.append(obj)
    for a,b in itertools.combinations(valid,2):
        if a.get('allow_overlap') or b.get('allow_overlap'):continue
        overlap=[min(x,y)-max(u,v) for x,y,u,v in zip(a['max'],b['max'],a['min'],b['min'])]
        if min(overlap)>tolerance:findings.append({'code':'aabb_overlap_candidate','ids':[a['id'],b['id']],'overlap':overlap,'confirmed_mesh_collision':False})
    return {'objects':len(objects),'findings':findings,'scope':'static_aabb_only'}
