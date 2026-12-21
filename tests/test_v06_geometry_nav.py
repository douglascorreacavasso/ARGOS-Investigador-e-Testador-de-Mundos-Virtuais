import unittest, copy
import numpy as np
from argos import solid, navigation
from argos.world import World
from argos.engine import digest
from argos.mesh_collision import audit as old

class Solids(unittest.TestCase):
    def test_inside(self):
        r=solid.audit(solid.demo());self.assertEqual(r['relation'],'b_inside_a');self.assertTrue(r['complete'])
    def test_reverse(self):
        s=solid.demo();s['mesh_a'],s['mesh_b']=s['mesh_b'],s['mesh_a'];self.assertEqual(solid.audit(s)['relation'],'a_inside_b')
    def test_disjoint(self):self.assertEqual(solid.audit(solid.demo(False))['status'],'passed')
    def test_contact(self):
        s=solid.demo();s['mesh_b']=solid.box((2,0,0),.5);self.assertEqual(solid.audit(s)['relation'],'surface_or_self_contact')
    def test_touch(self):
        s=solid.demo();s['mesh_b']=solid.box((2.5,0,0),.5);self.assertEqual(solid.audit(s)['status'],'failed')
    def test_open(self):
        s=solid.demo();s['mesh_a']['faces'].pop();r=solid.audit(s);self.assertEqual(r['status'],'inconclusive')
    def test_reversed_winding(self):
        s=solid.demo();s['mesh_a']['faces']=[x[::-1] for x in s['mesh_a']['faces']];self.assertEqual(solid.audit(s)['relation'],'b_inside_a')
    def test_bad_winding(self):
        s=solid.demo();s['mesh_a']['faces'][0].reverse();self.assertEqual(solid.audit(s)['status'],'inconclusive')
    def test_closed_adjacency(self):
        r=solid.audit({'schema_version':1,'mesh_a':solid.box()});self.assertEqual(r['status'],'passed');self.assertGreater(r['self_a']['adjacent_pairs'],0)
    def test_shared_edge_overlap(self):
        s={'schema_version':1,'mesh_a':{'vertices':[[0,0,0],[2,0,0],[0,2,0],[.5,.5,0]],'faces':[[0,1,2],[0,1,3]]}}
        self.assertEqual(old(s)['status'],'passed')
        self.assertEqual(solid.audit(s)['findings'][0]['code'],'adjacent_overlap')
    def test_vertex_contact_only(self):
        s={'schema_version':1,'mesh_a':{'vertices':[[0,0,0],[1,0,0],[0,1,0],[-1,0,0],[0,-1,0]],'faces':[[0,1,2],[0,3,4]]}}
        self.assertEqual(solid.audit(s)['status'],'passed')
    def test_vertex_cross(self):
        s={'schema_version':1,'mesh_a':{'vertices':[[0,0,0],[2,0,0],[0,2,0],[1,1,-1],[1,1,1]],'faces':[[0,1,2],[0,3,4]]}}
        self.assertEqual(solid.audit(s)['findings'][0]['code'],'adjacent_overlap')
    def test_duplicate(self):
        s={'schema_version':1,'mesh_a':solid.box()};s['mesh_a']['faces'].append(s['mesh_a']['faces'][0]);self.assertEqual(solid.audit(s)['status'],'failed')
    def test_budget(self):
        s=solid.demo();s['pair_budget']=1;r=solid.audit(s);self.assertFalse(r['complete']);self.assertEqual(r['status'],'inconclusive')
    def test_degenerate(self):
        s=solid.demo();s['mesh_b']['faces'][0]=[0,0,1];r=solid.audit(s);self.assertFalse(r['complete'])
    def test_hash(self):
        r=solid.audit(solid.demo());self.assertEqual(r.pop('sha256'),digest(r))
    def test_transform(self):
        for shift in ([100,100,100],[-10,0,1000]):
            s=solid.demo()
            for k in ('mesh_a','mesh_b'):s[k]['vertices']=(np.array(s[k]['vertices'])*.3+shift).tolist()
            self.assertEqual(solid.audit(s)['relation'],'b_inside_a')

class Navigation(unittest.TestCase):
    def test_unreachable(self):self.assertEqual(navigation.audit(navigation.demo())['status'],'failed')
    def test_route(self):
        s=navigation.demo(False);w=World.from_dict(s['world']);r=navigation.audit(s);p=r['routes'][0]['path']
        self.assertEqual(p[0],w.start);self.assertTrue(all(w.open(a) for a in p));self.assertTrue(any(a[2]!=b[2] for a,b in zip(p,p[1:])))
        self.assertTrue(all(sum(abs(x-y) for x,y in zip(a,b))==1 for a,b in zip(p,p[1:])))
        self.assertEqual(len(p)-1,len(w.path_to(p[-1],w.paths())))
    def test_alternatives(self):
        r=navigation.audit(navigation.demo(False));route=r['routes'][0];self.assertTrue(route['alternatives']);self.assertNotIn(route['path'],route['alternatives'])
    def test_zero_alternative_budget(self):
        s=navigation.demo(False);s['alternative_budget']=0;self.assertEqual(navigation.audit(s)['routes'][0]['alternatives'],[])
    def test_no_goal(self):
        r=navigation.audit({'schema_version':1,'world':{'layers':[['S.']]}});self.assertEqual(r['status'],'inconclusive')
    def test_isolated_components(self):
        r=navigation.audit({'schema_version':1,'world':{'layers':[['S#G#.']]}});self.assertEqual(len(r['unreachable_regions']),2)
