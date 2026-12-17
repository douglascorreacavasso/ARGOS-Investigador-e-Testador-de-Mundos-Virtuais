"""Audit a measured sphere trajectory against static axis-aligned solids.
Piecewise quadratic squared Euclidean distance, not an expanded-box approximation.
Interpolation is linear between supplied samples; no claim about unobserved curved motion.
"""
import math
from .engine import digest

def vector(x):
    if not isinstance(x,list) or len(x)!=3 or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e6 for v in x): raise ValueError('Vetor XYZ inválido')
    return tuple(float(v) for v in x)
def number(x):
    if type(x) not in (float,int) or not math.isfinite(x):raise ValueError('Número inválido')
    return float(x)
def distance2(p,lo,hi):return sum((max(l-x,0,x-h))**2 for x,l,h in zip(p,lo,hi))
def segment_min(a,b,lo,hi):
    d=tuple(y-x for x,y in zip(a,b)); cuts={0.,1.}
    for x,v,l,h in zip(a,d,lo,hi):
        if v:
            for q in (l,h):
                t=(q-x)/v
                if 0<t<1:cuts.add(t)
    cuts=sorted(cuts); best=(float('inf'),0.)
    for s,e in zip(cuts,cuts[1:]):
        m=(s+e)/2; coeff=[]
        for x,v,l,h in zip(a,d,lo,hi):
            p=x+v*m
            if p<l:coeff.append((x-l,v))
            elif p>h:coeff.append((x-h,v))
        aa=sum(v*v for _,v in coeff); bb=sum(c*v for c,v in coeff)
        t=max(s,min(e,-bb/aa)) if aa else s
        for t in (s,t,e):
            val=distance2(tuple(x+v*t for x,v in zip(a,d)),lo,hi)
            best=min(best,(val,t))
    return best

def audit(scene):
    if scene.get('schema_version')!=1:raise ValueError('Contrato espacial v1 obrigatório')
    r=number(scene['radius']); tol=number(scene.get('tolerance',1e-6))
    if not 1e-5<=r<=10000 or not 0<=tol<r:raise ValueError('Raio ou tolerância inválidos')
    samples=scene['samples']; boxes=scene['obstacles']
    if not 2<=len(samples)<=2000 or not 1<=len(boxes)<=200 or (len(samples)-1)*len(boxes)>100000:raise ValueError('Limite: 2–2000 amostras, 1–200 sólidos e 100 mil pares')
    points=[(number(s['t']),vector(s['position'])) for s in samples]
    if any(abs(t)>1e9 for t,_ in points):raise ValueError('Tempo fora do intervalo suportado')
    if any(b[0]<=a[0] for a,b in zip(points,points[1:])):raise ValueError('Tempos devem crescer estritamente')
    solids=[]; ids=set()
    for box in boxes:
        name=box['id'];lo,hi=vector(box['min']),vector(box['max'])
        if not isinstance(name,str) or not name or len(name)>100 or name in ids or any(a>=b for a,b in zip(lo,hi)):raise ValueError('Obstáculo inválido ou duplicado')
        ids.add(name);solids.append((name,lo,hi))
    findings=[]; contacts=0; checks=0
    for i,((t0,a),(t1,b)) in enumerate(zip(points,points[1:])):
        for name,lo,hi in solids:
            checks+=1; val,u=segment_min(a,b,lo,hi); dist=math.sqrt(max(0,val)); depth=r-dist
            if depth>tol:
                start=distance2(a,lo,hi);end=distance2(b,lo,hi)
                hidden=start>=r*r and end>=r*r
                findings.append({'code':'inter_sample_penetration' if hidden else 'sample_or_swept_penetration','obstacle':name,'segment':i,'time_at_min_distance':t0+(t1-t0)*u,'position_at_min_distance':[x+(y-x)*u for x,y in zip(a,b)],'center_distance_m':dist,'radial_overlap_m':depth,'endpoints_clear':hidden})
            elif abs(depth)<=tol:contacts+=1
    out={'schema_version':1,'scope':'sphere vs static AABB; linear interpolation; no dynamics or arbitrary mesh collision','status':'failed' if findings else 'passed','segments':len(points)-1,'obstacles':len(solids),'checks':checks,'contact_pairs':contacts,'finding_count':len(findings),'findings':findings,'scene':scene}
    out['sha256']=digest(out);return out

def demo(broken=True):
    return {'schema_version':1,'radius':.35,'tolerance':1e-6,'obstacles':[{'id':'parede','min':[2,-1,0],'max':[2.2,1,2]}],'samples':[{'t':0,'position':[0,0,1]},{'t':.1,'position':[4,0,1]},{'t':.2,'position':[5,0,1]}] if broken else [{'t':0,'position':[0,2,1]},{'t':.1,'position':[4,2,1]},{'t':.2,'position':[5,2,1]}]}
