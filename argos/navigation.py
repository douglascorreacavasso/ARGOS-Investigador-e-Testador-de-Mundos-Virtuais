"""3D six-connected route planning and alternate routes on existing World grids."""
from heapq import heappush, heappop
from collections import deque
from .world import World, add
from .engine import digest


def astar(world,start,goal,blocked_edge=None):
    if not world.open(start) or not world.open(goal): return None
    h=lambda p:sum(abs(a-b) for a,b in zip(p,goal))
    queue=[(h(start),0,start)]; cost={start:0}; prev={}
    while queue:
        _,g,p=heappop(queue)
        if g!=cost[p]:continue
        if p==goal:
            path=[p]
            while p!=start:p=prev[p];path.append(p)
            return list(reversed(path))
        for a in world.moves:
            q=add(p,a)
            if (p,q)==blocked_edge or (q,p)==blocked_edge or not world.open(q):continue
            if g+1<cost.get(q,float('inf')):
                cost[q]=g+1;prev[q]=p;heappush(queue,(g+1+h(q),g+1,q))
    return None


def audit(scene):
    if not isinstance(scene,dict) or scene.get('schema_version')!=1:raise ValueError('Contrato v1 obrigatório')
    w=World.from_dict(scene['world'])
    max_alt=scene.get('alternative_budget',20)
    if type(max_alt) is not int or not 0<=max_alt<=50:raise ValueError('Orçamento de alternativas: 0–50')
    opens=w.cells('.SG'); reached=set(w.paths())
    remaining=opens-reached; components=[]
    while remaining:
        start=min(remaining); remaining.remove(start); q=deque([start]); n=0
        while q:
            p=q.popleft();n+=1
            for a in w.moves:
                nxt=add(p,a)
                if nxt in remaining:remaining.remove(nxt);q.append(nxt)
        components.append({'representative':list(start),'cells':n})
    goals=sorted(w.cells('G'))
    if len(goals)>100 or len(opens)*max_alt*max(1,len(goals))>2_000_000:raise ValueError('Limite de trabalho de navegação')
    routes=[];findings=[]
    for goal in goals:
        path=astar(w,w.start,goal); alternatives=[]; attempts=0
        if path is None:findings.append({'code':'goal_unreachable','goal':list(goal)})
        else:
            seen={tuple(path)}
            for e in list(zip(path,path[1:]))[:max_alt]:
                attempts+=1; candidate=astar(w,w.start,goal,e)
                if candidate is not None and tuple(candidate) not in seen:
                    seen.add(tuple(candidate));alternatives.append(candidate)
        routes.append({'goal':goal,'path':path,'length':len(path)-1 if path else None,
                       'alternatives':alternatives,'alternative_attempts':attempts})
    out={'schema_version':1,'input_sha256':digest(scene),'status':'failed' if findings else 'passed' if goals else 'inconclusive',
         'scope':'Discrete 2D/3D grid; six-connected unit cost; alternatives bounded, not exhaustive; no mesh navmesh or physical radius.',
         'reachable_cells':len(reached),'open_cells':len(opens),'unreachable_regions':components,
         'routes':routes,'findings':findings}
    out['sha256']=digest(out);return out


def demo(broken=True):
    return {'schema_version':1,'world':{'layers':[['S.#','..#','..#'],['..#','..#','##G' if broken else '..G']]}}
