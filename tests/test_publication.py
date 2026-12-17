import unittest
from argos.world import World, Demo
from argos.engine import investigate, regression, digest
from argos.spatial import audit, demo
from argos.mesh_import import audit as mesh
from argos.store import Store

class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.world = World((("S..","#.G","..."),("...","...","...")))
    def run_world(self, defect="none", budget=3000):
        return investigate(self.world, lambda: Demo(self.world,defect), budget=budget, reduce=True)
    def test_clean(self):
        self.assertEqual(self.run_world()["status"],"passed")
    def test_collision(self):
        r=self.run_world("collision")
        self.assertTrue(any(f["code"]=="wall_penetration" and f["reproduced"] for f in r["findings"]))
    def test_insufficient_coverage(self):
        self.assertEqual(self.run_world(budget=0)["status"],"inconclusive")
    def test_regression(self):
        self.assertEqual(regression(self.run_world(),self.run_world())["gate"],"passed")
    def test_sweep(self):
        self.assertEqual(audit(demo(True))["findings"][0]["code"],"inter_sample_penetration")
        self.assertEqual(audit(demo(False))["status"],"passed")
    def test_mesh(self):
        data={"schema_version":1,"vertices":[[0,0,0],[1,0,0],[0,1,0]],"faces":[[0,1,2]],"require_closed":True}
        self.assertEqual(mesh(data)["status"],"failed")
    def test_store(self):
        s=Store(":memory:")
        try:
            r=self.run_world(); h=s.put(r); self.assertEqual(s.get(h)["sha256"],h)
        finally:
            s.close()
