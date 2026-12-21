"""Continuous collision audit over piecewise-linear, translation-only motion.

Spheres, axis-aligned boxes and triangle-surface pairs; no rotation/deformation.
Contact within tolerance is reported, including tangency. No solver/response.
"""
import math
from bisect import bisect_right
import numpy as np
from .spatial import vector,number,distance2,segment_min
from .mesh_collision import triangles,edges,normal
from .engine import digest


def parse(body):
    shape=body.get('shape'); samples=body['samples']
    if not isinstance(samples,list) or not 2<=len(samples)<=2000:raise ValueError('2–2000 amostras')
    times=[number(s['t']) for s in samples]
    if any(abs(t)>1e9 for t in times) or any(y<=x for x,y in zip(times,times[1:])):raise ValueError('Tempos estritamente crescentes')
    pts=np.array([vector(s['position']) for s in samples])
    if any(set(s)-{'t','position'} for s in samples):raise ValueError('Amostras aceitam apenas t e position; rotação não suportada')
    if shape=='sphere':
        r=number(body['radius'])
        if not 1e-5<=r<=10000:raise ValueError('Raio inválido')
        geometry=r
    elif shape=='aabb':
        geometry=tuple(np.asarray(vector(body[k])) for k in ('min','max'))
        if np.any(geometry[0]>=geometry[1]):raise ValueError('Caixa inválida')
    elif shape=='mesh':geometry=triangles(body['mesh'])[0]
    else:raise ValueError('Forma não suportada')
    return shape,geometry,times,pts


def pos(tm,ps,t):
    i=min(len(tm)-2,bisect_right(tm,t)-1)
    u=(t-tm[i])/(tm[i+1]-tm[i]);return ps[i]+u*(ps[i+1]-ps[i])


def first_sphere(a,b,r):
    d=b-a; dd=float(d@d)
    if float(a@a)<=r*r:return 0.
    u=float(np.clip(-float(a@d)/dd,0,1)) if dd else 0.
    if float((a+u*d)@(a+u*d))>r*r:return None
    lo,hi=0.,u
    for _ in range(52):
        m=(lo+hi)/2; p=a+m*d
        if float(p@p)<=r*r:hi=m
        else:lo=m
    return hi


def first_sphere_box(a,b,r,lo,hi):
    if distance2(a,lo,hi)<=r*r:return 0.
    val,u=segment_min(a,b,lo,hi)
    if val>r*r:return None
    left,right=0.,u
    for _ in range(52):
        m=(left+right)/2
        if distance2(a+m*(b-a),lo,hi)<=r*r:right=m
        else:left=m
    return right


def slab_time(lo,hi,d,entry=0.,exit=1.):
    # Enforce lo <= u*d <= hi.
    if d==0:return (entry,exit) if lo<=0<=hi else None
    a,b=sorted((lo/d,hi/d));entry=max(entry,a);exit=min(exit,b)
    return (entry,exit) if entry<=exit else None


def first_boxes(a,b,alo,ahi,blo,bhi,tol):
    interval=(0.,1.)
    for i,d in enumerate(b-a):
        interval=slab_time(float(blo[i]-ahi[i]-a[i]-tol),float(bhi[i]-alo[i]-a[i]+tol),float(d),*interval)
        if interval is None:return None
    return interval[0]


def first_triangles(a,b,relative_start,relative_end,tol):
    na,nb=normal(a,tol),normal(b,tol)
    if na is None or nb is None:return None
    ea,eb=edges(a),edges(b)
    axes=[na,nb]+[np.cross(x,y) for x in ea for y in eb]+[np.cross(na,x) for x in ea]+[np.cross(nb,y) for y in eb]
    origin=b[0];a=a-origin;b=b-origin
    interval=(0.,1.)
    for axis in axes:
        length=float(np.linalg.norm(axis))
        if length==0:continue
        axis=axis/length
        p,q=a@axis,b@axis;s=float(relative_start@axis);d=float((relative_end-relative_start)@axis)
        interval=slab_time(float(q.min()-p.max()-s-tol),float(q.max()-p.min()-s+tol),d,*interval)
        if interval is None:return None
    return interval[0]


def audit(scene):
    if not isinstance(scene,dict) or scene.get('schema_version')!=1:raise ValueError('Contrato v1 obrigatório')
    tol=number(scene.get('tolerance',1e-8));budget=scene.get('pair_budget',50000)
    if not 0<=tol<=.01 or type(budget) is not int or not 1<=budget<=200000:raise ValueError('Tolerância/orçamento inválido')
    sa,ga,ta,pa=parse(scene['body_a']); sb,gb,tb,pb=parse(scene['body_b'])
    if sa=='aabb' and sb=='sphere':
        sa,sb,ga,gb,ta,tb,pa,pb=sb,sa,gb,ga,tb,ta,pb,pa
    if (sa,sb) not in [('sphere','sphere'),('sphere','aabb'),('aabb','aabb'),('mesh','mesh')]:
        raise ValueError('Pares suportados: esfera/esfera, esfera/AABB, AABB/AABB, malha/malha')
    if ta[0]!=tb[0] or ta[-1]!=tb[-1]:raise ValueError('Trajetórias devem cobrir o mesmo intervalo')
    cuts=sorted(set(ta+tb));events=[];checked=0;exhausted=False
    invalid=False
    if sa=='mesh':
        gt=max(tol,1e-10)
        invalid=any(normal(t,gt) is None for t in ga) or any(normal(t,gt) is None for t in gb)
        alo,ahi=ga.min(axis=1),ga.max(axis=1);blo,bhi=gb.min(axis=1),gb.max(axis=1)
        # Limit the broad-phase pair scans as well as expensive SAT work.
        if (len(cuts)-1)*len(ga)*len(gb)>30_000_000:raise ValueError('Limite de trabalho de malhas dinâmicas')
    for k,(t0,t1) in enumerate(zip(cuts,cuts[1:])):
        p0,p1=pos(ta,pa,t0)-pos(tb,pb,t0),pos(ta,pa,t1)-pos(tb,pb,t1)
        if len(events)>=200:exhausted=True;break
        if sa=='mesh':
            best=None
            for i,a in enumerate(ga):
                low=alo[i]+np.minimum(p0,p1);high=ahi[i]+np.maximum(p0,p1)
                for jj in np.flatnonzero(np.all((blo<=high+tol)&(bhi>=low-tol),axis=1)):
                    j=int(jj)
                    if checked>=budget:exhausted=True;break
                    checked+=1
                    u=first_triangles(a,gb[j],p0,p1,gt)
                    if u is not None and (best is None or u<best[0]):best=(u,i,j)
                if exhausted:break
            if best is not None:
                u,i,j=best;events.append({'code':'moving_triangle_contact','segment':k,'time':t0+(t1-t0)*u,'face_a':i,'face_b':j,'first_in_segment_complete':not exhausted})
        else:
            if checked>=budget:exhausted=True;break
            checked+=1
            if sa==sb=='sphere':
                collide=lambda a,b:first_sphere(a,b,ga+gb+tol)
            elif sa=='sphere':
                collide=lambda a,b:first_sphere_box(a,b,ga+tol,*gb)
            else:
                collide=lambda a,b:first_boxes(a,b,*ga,*gb,tol)
            u=collide(p0,p1)
            if u is not None:
                hidden=collide(p0,p0) is None and collide(p1,p1) is None
                events.append({'code':'inter_sample_contact' if hidden else 'moving_contact','segment':k,
                               'time':t0+(t1-t0)*u,'endpoints_clear':hidden,
                               'relative_position':(p0+u*(p1-p0)).tolist()})
        if exhausted:break
    out={'schema_version':1,'input_sha256':digest(scene),'status':'failed' if events else 'inconclusive' if exhausted or invalid else 'passed',
         'complete':not exhausted and not invalid,'budget_exhausted':exhausted,'degenerate_mesh':bool(invalid),
         'checked_pairs':checked,'segments':len(cuts)-1,'first_contact_time':min((e['time'] for e in events),default=None),
         'findings':events,'scope':'Continuous linear translation; tolerance-based contact including tangency; mesh tests surfaces only; no rotation, deformation, containment or collision response.'}
    out['sha256']=digest(out);return out


def demo(broken=True):
    return {'schema_version':1,'body_a':{'shape':'sphere','radius':.5,'samples':[{'t':0,'position':[-4,0,0]},{'t':1,'position':[4,0,0]}]},
            'body_b':{'shape':'sphere','radius':.5,'samples':[{'t':0,'position':[4,0 if broken else 3,0]},{'t':1,'position':[-4,0 if broken else 3,0]}]}}
