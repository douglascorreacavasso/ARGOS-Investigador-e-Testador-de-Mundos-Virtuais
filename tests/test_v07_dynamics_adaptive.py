import unittest,copy
import numpy as np
from argos import dynamics,kinematics,adaptive
from argos.world import World,Demo
from argos.engine import digest
from argos.mesh_collision import intersects

def move(shape,p,q,**extra):
    return {'shape':shape,'samples':[{'t':0,'position':p},{'t':1,'position':q}],**extra}
def scene(a,b,**extra):return {'schema_version':1,'body_a':a,'body_b':b,'tolerance':0,**extra}
class Dynamics(unittest.TestCase):
    def test_tunneling(self):
        r=dynamics.audit(dynamics.demo());self.assertEqual(r['status'],'failed');self.assertTrue(r['findings'][0]['endpoints_clear']);self.assertAlmostEqual(r['first_contact_time'],7/16,7)
    def test_clear(self):self.assertEqual(dynamics.audit(dynamics.demo(False))['status'],'passed')
    def test_asynchronous_knots(self):
        s=dynamics.demo();s['body_b']['samples'].insert(1,{'t':.25,'position':[2,0,0]});self.assertAlmostEqual(dynamics.audit(s)['first_contact_time'],7/16,7)
    def test_initial_overlap(self):
        a=move('sphere',[0,0,0],[2,0,0],radius=1);b=move('sphere',[0,0,0],[0,0,0],radius=1)
        self.assertEqual(dynamics.audit(scene(a,b))['first_contact_time'],0)
    def test_tangent(self):
        a=move('sphere',[-2,2,0],[2,2,0],radius=1);b=move('sphere',[0,0,0],[0,0,0],radius=1)
        self.assertAlmostEqual(dynamics.audit(scene(a,b))['first_contact_time'],.5,7)
    def test_moving_box(self):
        a=move('sphere',[-3,0,0],[3,0,0],radius=.5);b=move('aabb',[1,0,0],[-1,0,0],min=[-.5]*3,max=[.5]*3)
        self.assertAlmostEqual(dynamics.audit(scene(a,b))['first_contact_time'],.375,7)
        self.assertAlmostEqual(dynamics.audit(scene(b,a))['first_contact_time'],.375,7)
    def test_box_corner_clear(self):
        a=move('sphere',[-2,1.4,1.4],[2,1.4,1.4],radius=.5);b=move('aabb',[0]*3,[0]*3,min=[-1]*3,max=[1]*3)
        self.assertEqual(dynamics.audit(scene(a,b))['status'],'passed')
    def test_moving_boxes(self):
        a=move('aabb',[-3,0,0],[3,0,0],min=[-.5]*3,max=[.5]*3);b=move('aabb',[1,0,0],[-1,0,0],min=[-.5]*3,max=[.5]*3)
        self.assertAlmostEqual(dynamics.audit(scene(a,b))['first_contact_time'],.375,7)
    def test_triangles(self):
        m={'vertices':[[0,0,0],[1,0,0],[0,1,0]],'faces':[[0,1,2]]}
        a=move('mesh',[0,0,-1],[0,0,1],mesh=m);b=move('mesh',[0]*3,[0]*3,mesh=m)
        self.assertAlmostEqual(dynamics.audit(scene(a,b))['first_contact_time'],.5,7)
        a['samples'][0]['position'][0]=a['samples'][1]['position'][0]=3;self.assertEqual(dynamics.audit(scene(a,b))['status'],'passed')
    def test_dynamic_sat_independent_sampling(self):
        rng=np.random.default_rng(3)
        # Dense samples only assert no missed sampled intersections, not proof of CCD.
        for _ in range(25):
            a,b=rng.normal(size=(2,3,3));p,q=rng.normal(size=(2,3))
            first=dynamics.first_triangles(a,b,p,q,1e-8)
            hits=[u for u in np.linspace(0,1,101) if intersects(a+p+u*(q-p),b)]
            if hits:self.assertIsNotNone(first);self.assertLessEqual(first,hits[0]+1e-7)
            if first is not None:self.assertTrue(intersects(a+p+first*(q-p),b,2e-8))
    def test_invalid_time(self):
        s=dynamics.demo();s['body_b']['samples'][-1]['t']=2;self.assertRaises(ValueError,dynamics.audit,s)
    def test_rotation_rejected(self):
        s=dynamics.demo();s['body_a']['samples'][0]['rotation']=[0,0,0];self.assertRaises(ValueError,dynamics.audit,s)
    def test_budget(self):
        s=dynamics.demo(False);s['body_a']['samples'].insert(1,{'t':.5,'position':[0,0,0]});s['pair_budget']=1
        self.assertEqual(dynamics.audit(s)['status'],'inconclusive')
    def test_hash(self):
        r=dynamics.audit(dynamics.demo());self.assertEqual(r.pop('sha256'),digest(r))
    def test_kinematics_clean(self):self.assertEqual(kinematics.audit(kinematics.demo(False))['status'],'passed')
    def test_kinematics_drift(self):self.assertEqual(kinematics.audit(kinematics.demo())['status'],'failed')

class Adaptive(unittest.TestCase):
    def setUp(self):self.w=World((('S..','#.G','...'),('...','...','...')))
    def run_agent(self,defect='none',**kw):return adaptive.investigate(self.w,lambda:Demo(self.w,defect),**kw)
    def test_clean(self):self.assertEqual(self.run_agent(budget=3000)['status'],'passed')
    def test_fault_replay(self):
        r=self.run_agent('collision',budget=500);self.assertTrue(any(f['code']=='wall_penetration' and f['reproduced'] for f in r['findings']))
    def test_budget(self):
        for b in (0,1,3,20,100):
            r=self.run_agent('teleport',budget=b);self.assertLessEqual(r['executed_steps'],b)
    def test_zero(self):self.assertEqual(self.run_agent(budget=0)['status'],'inconclusive')
    def test_deterministic(self):self.assertEqual(self.run_agent('collision',seed=13),self.run_agent('collision',seed=13))
    def test_memory(self):
        r=self.run_agent('collision',budget=100);s=self.run_agent('collision',budget=100,memory=r['memory_after'])
        self.assertEqual(s['memory_before'],r['memory_after']);self.assertNotEqual(s['memory_before'],s['memory_after'])
    def test_invalid_memory(self):self.assertRaises(ValueError,self.run_agent,memory={})
    def test_reset_error(self):
        def bad():raise RuntimeError()
        r=adaptive.investigate(self.w,bad);self.assertEqual(r['status'],'failed');self.assertEqual(r['executed_steps'],0)
    def test_uniform(self):self.assertEqual(self.run_agent(strategy='uniform',budget=3000)['status'],'passed')
