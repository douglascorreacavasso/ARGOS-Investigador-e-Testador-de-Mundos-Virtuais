import unittest, copy
import numpy as np
from argos.mesh_collision import audit,demo,intersects
from argos.engine import digest

class TriangleTests(unittest.TestCase):
    def test_cross(self):self.assertEqual(audit(demo())['status'],'failed')
    def test_clean(self):self.assertEqual(audit(demo(False))['status'],'passed')
    def test_coplanar_overlap(self):
        a=np.array([[0,0,0],[2,0,0],[0,2,0]],float);b=a+.2;b[:,2]=0
        self.assertTrue(intersects(a,b))
    def test_coplanar_disjoint_aabb_overlap(self):
        a=np.array([[0,0,0],[2,0,0],[0,2,0]],float);b=np.array([[2,2,0],[2,.5,0],[.5,2,0]],float)
        self.assertFalse(intersects(a,b))
    def test_touch(self):
        a=np.array([[0,0,0],[1,0,0],[0,1,0]],float);self.assertTrue(intersects(a,a+[1,0,0]))
    def test_parallel(self):
        a=np.array([[0,0,0],[1,0,0],[0,1,0]],float);self.assertFalse(intersects(a,a+[0,0,.01]))
    def test_degenerate(self):
        s=demo();s['mesh_a']['faces'][1]=[3,3,4];self.assertEqual(audit(s)['status'],'inconclusive')
    def test_shared_index_excluded(self):
        s=demo();s['mesh_a']['faces'][1]=[0,1,3];r=audit(s);self.assertEqual(r['skipped_shared_vertex_pairs'],1);self.assertEqual(r['status'],'passed')
    def test_two_mesh(self):
        s=demo();s['mesh_b']=copy.deepcopy(s['mesh_a']);s['mesh_a']['faces']=[[0,1,2]];s['mesh_b']['faces']=[[3,4,5]];self.assertEqual(audit(s)['mode'],'two_mesh_surfaces');self.assertEqual(audit(s)['status'],'failed')
    def test_hash(self):
        r=audit(demo());self.assertEqual(r.pop('sha256'),digest(r))
    def test_invalid(self):
        s=demo();s['mesh_a']['faces'][0]=[0,1,99];self.assertRaises(ValueError,audit,s)
    def test_budget(self):
        s=demo();s['mesh_a']['faces']*=3;s['pair_budget']=1;r=audit(s);self.assertFalse(r['complete']);self.assertTrue(r['budget_exhausted'])
    def test_symmetry_and_translation(self):
        rng=np.random.default_rng(45)
        for _ in range(120):
            a,b=rng.normal(size=(2,3,3));d=intersects(a,b);self.assertEqual(d,intersects(b,a));self.assertEqual(d,intersects(a+100,b+100));self.assertEqual(d,intersects(a[::-1],b))
