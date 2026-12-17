"""Independent local demo agents, per-agent seeds and bounded parallel execution."""
from concurrent.futures import ThreadPoolExecutor
from .world import Demo
from .engine import investigate

def run(world,defect='none',agents=4,seed=42,budget=500):
    if type(agents) is not int or not 1<=agents<=16:raise ValueError('1–16 agentes')
    if not 0<=budget<=100000:raise ValueError('Orçamento global inválido')
    configs=[(i,seed+i,budget//agents+(i<budget%agents)) for i in range(agents)]
    def one(cfg):
        i,s,b=cfg;r=investigate(world,lambda:Demo(world,defect),s,b,'hybrid');return {'agent':i,'report':r}
    with ThreadPoolExecutor(max_workers=min(agents,4)) as pool:results=list(pool.map(one,configs))
    return {'agents':agents,'global_budget':budget,'executed_steps':sum(x['report']['executed_steps'] for x in results),'findings':sorted({f['code'] for x in results for f in x['report']['findings']}),'results':results}
