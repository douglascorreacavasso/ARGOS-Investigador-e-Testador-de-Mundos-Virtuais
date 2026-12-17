"""Bounded triangle-surface intersection audit (not solid containment or CCD)."""
import numpy as np
from .engine import digest


def triangles(data):
    if not isinstance(data, dict):
        raise ValueError('Malha deve ser um objeto')
    v, f = data.get('vertices'), data.get('faces')
    if not isinstance(v, list) or not 3 <= len(v) <= 30000 or not isinstance(f, list) or not 1 <= len(f) <= 6000:
        raise ValueError('Limite: 3–30000 vértices e 1–6000 faces por malha')
    if any(not isinstance(p, list) or len(p) != 3 or any(type(x) not in (int,float) or not np.isfinite(x) or abs(x)>1e6 for x in p) for p in v):
        raise ValueError('Vértice inválido')
    if any(not isinstance(p,list) or len(p)!=3 or any(type(x) is not int or not 0<=x<len(v) for x in p) for p in f):
        raise ValueError('Face inválida')
    indices=np.asarray(f,dtype=int)
    return np.asarray(v,dtype=float)[indices], indices


def edges(t):
    return np.roll(t,-1,axis=0)-t


def normal(t, tolerance):
    e=edges(t); length=float(np.max(np.linalg.norm(e,axis=1)))
    n=np.cross(e[0],e[1]); norm=float(np.linalg.norm(n))
    return n/norm if length>tolerance and norm>tolerance*length else None


def intersects(a,b,tolerance=1e-8):
    """SAT: triangle normals, edge cross-products and in-plane edge normals.
    The latter cover coplanar triangles. Contact within tolerance is a hit.
    None means degenerate/near-degenerate input, not clearance.
    """
    na,nb=normal(a,tolerance),normal(b,tolerance)
    if na is None or nb is None:return None
    ea,eb=edges(a),edges(b)
    axes=[na,nb]+[np.cross(x,y) for x in ea for y in eb]+[np.cross(na,x) for x in ea]+[np.cross(nb,y) for y in eb]
    origin=a[0].copy(); a=a-origin;b=b-origin
    for axis in axes:
        length=float(np.linalg.norm(axis))
        if length==0:continue
        p=a@(axis/length);q=b@(axis/length)
        if float(max(p.min()-q.max(),q.min()-p.max()))>tolerance:return False
    return True


def audit(scene):
    if not isinstance(scene,dict) or scene.get('schema_version')!=1:raise ValueError('Contrato de colisão v1 obrigatório')
    tol=scene.get('tolerance',1e-8);budget=scene.get('pair_budget',50000)
    if type(tol) not in (int,float) or not np.isfinite(tol) or not 1e-10<=tol<=.01:raise ValueError('Tolerância: 1e-10–0.01')
    if type(budget) is not int or not 1<=budget<=200000:raise ValueError('Orçamento: 1–200000 pares')
    a,ia=triangles(scene.get('mesh_a'));self_test='mesh_b' not in scene
    b,ib=(a,ia) if self_test else triangles(scene['mesh_b'])
    alo,ahi=a.min(axis=1),a.max(axis=1);blo,bhi=b.min(axis=1),b.max(axis=1)
    invalid_a={i for i,t in enumerate(a) if normal(t,tol) is None};invalid_b=invalid_a if self_test else {i for i,t in enumerate(b) if normal(t,tol) is None}
    findings=[];tested=skipped=0;exhausted=False
    # Broad-phase via vectorized AABB, bounded narrow-phase, no full pair matrix.
    for i in range(len(a)):
        candidates=np.flatnonzero(np.all((blo<=ahi[i]+tol)&(bhi>=alo[i]-tol),axis=1))
        for j0 in candidates:
            j=int(j0)
            if self_test and j<=i:continue
            if self_test and set(ia[i])&set(ib[j]):skipped+=1;continue
            if i in invalid_a or j in invalid_b:continue
            if tested>=budget:exhausted=True;break
            tested+=1
            if intersects(a[i],b[j],tol):
                if len(findings)<200:findings.append({'code':'triangle_surface_contact','face_a':i,'face_b':j})
                # Stop rather than silently truncate evidence or overrun resources.
                if len(findings)==200:exhausted=True;break
        if exhausted:break
    status='failed' if findings else 'inconclusive' if exhausted or invalid_a or invalid_b else 'passed'
    result={'schema_version':1,'mode':'self_nonadjacent' if self_test else 'two_mesh_surfaces','status':status,'complete':not exhausted and not invalid_a and not invalid_b,'faces_a':len(a),'faces_b':len(b),'tested_pairs':tested,'skipped_shared_vertex_pairs':skipped,'degenerate_faces_a':sorted(invalid_a),'degenerate_faces_b':sorted(invalid_b),'findings':findings,'budget_exhausted':exhausted,'input_sha256':digest(scene),'scope':'Static triangle surfaces, contact counts as hit; self-test excludes shared-index faces; no solid containment, dynamic collision or exact arithmetic.'}
    result['sha256']=digest(result);return result


def demo(broken=True):
    return {'schema_version':1,'mesh_a':{'vertices':[[0,0,0],[2,0,0],[0,2,0],[.5,.5,-1],[.5,.5,1],[1,.5,0]] if broken else [[0,0,0],[2,0,0],[0,2,0],[.5,.5,1],[.5,.5,2],[1,.5,1]],'faces':[[0,1,2],[3,4,5]]}}
