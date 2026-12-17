"""Inspect externally supplied indexed triangular mesh. No automatic repair."""
import math
from .engine import digest

def audit(data):
    import numpy as np, trimesh
    if data.get('schema_version')!=1:raise ValueError('Contrato de malha v1 obrigatório')
    v,f=data['vertices'],data['faces']
    if not 3<=len(v)<=30000 or not 1<=len(f)<=60000:raise ValueError('Limite de vértices/faces')
    if any(not isinstance(p,list) or len(p)!=3 or any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>1e6 for x in p) for p in v):raise ValueError('Vértice inválido')
    if any(not isinstance(p,list) or len(p)!=3 or any(type(x) is not int or not 0<=x<len(v) for x in p) for p in f):raise ValueError('Índice de face inválido')
    mesh=trimesh.Trimesh(vertices=v,faces=f,process=False)
    require_closed=data.get('require_closed',True)
    if type(require_closed) is not bool:raise ValueError('require_closed deve ser booleano')
    edges=np.sort(mesh.edges,axis=1); _,counts=np.unique(edges,axis=0,return_counts=True)
    degenerate=int(np.count_nonzero(mesh.area_faces<=1e-12)); duplicate=len(f)-len({tuple(sorted(p)) for p in f})
    boundary=int(np.count_nonzero(counts==1)); nonmanifold=int(np.count_nonzero(counts>2)); unused=len(v)-len({i for face in f for i in face})
    findings=[]
    for code,n in [('degenerate_faces',degenerate),('duplicate_faces',duplicate),('nonmanifold_edges',nonmanifold),('inconsistent_winding',int(not mesh.is_winding_consistent)),('open_boundary',boundary if require_closed else 0)]:
        if n:findings.append({'code':code,'count':n})
    out={'schema_version':1,'vertices':len(v),'faces':len(f),'boundary_edges':boundary,'nonmanifold_edges':nonmanifold,'degenerate_faces':degenerate,'duplicate_faces':duplicate,'unused_vertices':unused,'watertight':bool(mesh.is_watertight),'winding_consistent':bool(mesh.is_winding_consistent),'require_closed':require_closed,'status':'failed' if findings else 'passed','findings':findings,'input_sha256':digest(data),'scope':'indexed topology only; self-intersection and inter-mesh collision not tested'}
    out['sha256']=digest(out);return out
