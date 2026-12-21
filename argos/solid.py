"""Closed-shell containment and self-intersection audit (floating point).

Reuses the V0.5 triangle predicates. Shared-index pairs are now inspected:
only their common vertex or edge is permitted. Does not silently clear
degenerate, nonmanifold, disconnected, or budget-limited shells.
"""
from collections import defaultdict, Counter
import math
import numpy as np
from .mesh_collision import triangles, normal, intersects
from .engine import digest


def topology(faces, ts, tol):
    edges = defaultdict(list)
    links = defaultdict(list)
    for i, (a,b,c) in enumerate(faces.tolist()):
        for u,v,w in ((a,b,c),(b,c,a),(c,a,b)):
            edges[tuple(sorted((u,v)))].append((i,u,v))
            links[u].append((v,w))
    bad = []
    if any(normal(t,tol) is None for t in ts): bad.append('degenerate_faces')
    if len({tuple(sorted(f)) for f in faces.tolist()}) != len(faces): bad.append('duplicate_faces')
    if any(len(e)!=2 for e in edges.values()): bad.append('nonclosed_or_nonmanifold_edges')
    if any(len(e)==2 and e[0][1:]==e[1][1:] for e in edges.values()): bad.append('inconsistent_winding')
    adjacency = defaultdict(set)
    for e in edges.values():
        if len(e)==2:
            x,y=e[0][0],e[1][0]; adjacency[x].add(y); adjacency[y].add(x)
    visited={0}; stack=[0]
    while stack:
        for j in adjacency[stack.pop()]-visited:
            visited.add(j); stack.append(j)
    if len(visited)!=len(faces): bad.append('multiple_or_disconnected_shells')
    # Vertex link must be one cycle, not separate fans at a pinched vertex.
    for pairs in links.values():
        deg=Counter(x for p in pairs for x in p)
        graph=defaultdict(set)
        for x,y in pairs: graph[x].add(y); graph[y].add(x)
        seen={pairs[0][0]}; stack=list(seen)
        while stack:
            for j in graph[stack.pop()]-seen: seen.add(j); stack.append(j)
        if len(seen)!=len(deg) or any(d!=2 for d in deg.values()):
            bad.append('nonmanifold_vertex'); break
    return bad


def edge_triangle_points(p,q,t,n,tol):
    """Clip an edge to a filled triangle, including coplanar overlap."""
    h0,h1=float((p-t[0])@n),float((q-t[0])@n)
    inward=[]
    for i in range(3):
        e=t[(i+1)%3]-t[i]
        side=np.cross(n,e); side/=np.linalg.norm(side)
        inward.append((side,t[i]))
    def inside(x): return all(float((x-o)@s)>=-tol for s,o in inward)
    if abs(h0)<=tol and abs(h1)<=tol:
        low,high=0.,1.
        for s,o in inward:
            a,b=float((p-o)@s),float((q-o)@s)
            if a < -tol and b < -tol: return []
            if a < -tol: low=max(low,(-tol-a)/(b-a))
            if b < -tol: high=min(high,(-tol-a)/(b-a))
            if low>high: return []
        return [p+u*(q-p) for u in (low,high)]
    if h0*h1>0 and min(abs(h0),abs(h1))>tol: return []
    if h0==h1: return []
    u=min(1.,max(0.,h0/(h0-h1))); x=p+u*(q-p)
    return [x] if abs(float((x-t[0])@n))<=tol and inside(x) else []


def beyond_shared(a,b,shared,tol):
    """Return witness of overlap beyond the allowable shared simplex."""
    if len(shared)==3: return a[0]
    na,nb=normal(a,tol),normal(b,tol)
    for src,dst,n in ((a,b,nb),(b,a,na)):
        for i in range(3):
            for p in edge_triangle_points(src[i],src[(i+1)%3],dst,n,tol):
                if len(shared)==1: nearest=shared[0]
                else:
                    d=shared[1]-shared[0]
                    dd=float(d@d)
                    nearest=shared[0]+(np.clip(float((p-shared[0])@d)/dd,0,1) if dd else 0)*d
                if np.linalg.norm(p-nearest)>tol*8:
                    return p
    return None


def self_audit(mesh,tol=1e-8,budget=50000):
    ts,faces=triangles(mesh); vertices=np.asarray(mesh['vertices'],float)
    lo,hi=ts.min(axis=1),ts.max(axis=1)
    invalid={i for i,t in enumerate(ts) if normal(t,tol) is None}
    findings=[]; count=adjacent=0; exhausted=False
    for i,a in enumerate(ts):
        for jj in np.flatnonzero(np.all((lo<=hi[i]+tol)&(hi>=lo[i]-tol),axis=1)):
            j=int(jj)
            if j<=i or i in invalid or j in invalid: continue
            if count>=budget or len(findings)>=200:
                exhausted=True; break
            count+=1
            shared=sorted(set(faces[i])&set(faces[j]))
            if shared:
                adjacent+=1
                witness=beyond_shared(a,ts[j],vertices[shared],tol)
                if witness is not None:
                    findings.append({'code':'adjacent_overlap','face_a':i,'face_b':j,'witness':witness.tolist()})
            elif intersects(a,ts[j],tol):
                findings.append({'code':'nonadjacent_surface_contact','face_a':i,'face_b':j})
        if exhausted: break
    return {'findings':findings,'tested_pairs':count,'adjacent_pairs':adjacent,
            'degenerate_faces':sorted(invalid),'complete':not exhausted and not invalid,
            'budget_exhausted':exhausted}


def winding(point,ts):
    """Oriented solid angle / 4π. Reversal of whole shell is supported."""
    a,b,c=np.moveaxis(ts-np.asarray(point),1,0)
    x,y,z=(np.linalg.norm(t,axis=1) for t in (a,b,c))
    numerator=np.einsum('ij,ij->i',a,np.cross(b,c))
    dot=lambda u,v:np.einsum('ij,ij->i',u,v)
    denominator=x*y*z+dot(a,b)*z+dot(b,c)*x+dot(c,a)*y
    return float(np.arctan2(numerator,denominator).sum()/(2*math.pi))


def audit(scene):
    if not isinstance(scene,dict) or scene.get('schema_version')!=1: raise ValueError('Contrato v1 obrigatório')
    tol=scene.get('tolerance',1e-8); budget=scene.get('pair_budget',50000)
    if type(tol) not in (int,float) or not math.isfinite(tol) or not 1e-10<=tol<=.01: raise ValueError('Tolerância inválida')
    if type(budget) is not int or not 1<=budget<=200000: raise ValueError('Orçamento inválido')
    a,ia=triangles(scene['mesh_a'])
    sa=self_audit(scene['mesh_a'],tol,budget)
    out={'schema_version':1,'input_sha256':digest(scene),'self_a':sa,'findings':list(sa['findings']),
         'scope':'Static indexed triangle surfaces; adjacent overlap; containment only for single connected, closed, oriented, non-self-intersecting shells; tolerance-based floating point.'}
    if 'mesh_b' not in scene:
        out.update(status='failed' if sa['findings'] else 'passed' if sa['complete'] else 'inconclusive',complete=sa['complete'])
    else:
        b,ib=triangles(scene['mesh_b'])
        sb=self_audit(scene['mesh_b'],tol,max(0,budget-sa['tested_pairs']))
        out['self_b']=sb
        out['findings'] += [{**f,'mesh':'b'} for f in sb['findings']]
        bad_a,bad_b=topology(ia,a,tol),topology(ib,b,tol)
        out['topology_a'],out['topology_b']=bad_a,bad_b
        remaining=budget-sa['tested_pairs']-sb['tested_pairs']
        from .mesh_collision import audit as old_audit
        cross=old_audit({**scene,'pair_budget':remaining}) if remaining>0 else {'findings':[],'complete':False,'tested_pairs':0}
        out['surface_test']=cross; out['findings']+=cross['findings']
        valid=not bad_a and not bad_b and sa['complete'] and sb['complete'] and cross['complete']
        if out['findings']: relation='surface_or_self_contact'
        elif not valid: relation='unknown'
        else:
            # With connected, disjoint closed surfaces the inside/outside state
            # is constant over each surface. A single vertex of each suffices.
            wa,wb=abs(winding(a[0,0],b)),abs(winding(b[0,0],a))
            out['absolute_winding']={'a_in_b':wa,'b_in_a':wb}
            def classify(w): return 'inside' if abs(w-1)<1e-5 else 'outside' if w<1e-5 else 'uncertain'
            ca,cb=classify(wa),classify(wb)
            relation=('a_inside_b' if ca=='inside' and cb=='outside' else
                      'b_inside_a' if cb=='inside' and ca=='outside' else
                      'disjoint' if ca==cb=='outside' else 'unknown')
            if relation in ('a_inside_b','b_inside_a'): out['findings'].append({'code':'solid_containment','relation':relation})
        out.update(relation=relation,complete=valid and relation!='unknown',
                   status='failed' if out['findings'] else 'passed' if valid and relation=='disjoint' else 'inconclusive')
    out['sha256']=digest(out); return out


def box(center=(0,0,0),half=1.):
    # outward oriented closed unit cube
    v=np.asarray([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
                  [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],float)*half+center
    f=[[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],
       [1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]]
    return {'vertices':v.tolist(),'faces':f}


def demo(broken=True):
    return {'schema_version':1,'mesh_a':box(half=2),'mesh_b':box((0,0,0) if broken else (5,0,0),.5)}
