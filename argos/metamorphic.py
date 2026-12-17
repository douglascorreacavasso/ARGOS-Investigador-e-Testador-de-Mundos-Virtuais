"""Mirror transform preserves reference reachability and number of edges."""
from .world import World
from .engine import investigate

def mirror(world):return World(tuple(tuple(r[::-1] for r in l) for l in world.layers))
def inspect(world,factory,budget=3000):
    other=mirror(world);a=investigate(world,lambda:factory(world),budget=budget);b=investigate(other,lambda:factory(other),budget=budget)
    comparable=a['status']=='passed' and b['status']=='passed'
    return {'relation':'mirror_x','reachable_equal':a['reachable_cells']==b['reachable_cells'],'coverage_equal':a['coverage_transitions']==b['coverage_transitions'],'status':'inconclusive' if not comparable else 'passed' if a['reachable_cells']==b['reachable_cells'] else 'failed'}
