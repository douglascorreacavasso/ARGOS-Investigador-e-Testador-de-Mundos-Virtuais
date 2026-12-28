import json,sqlite3,subprocess,sys,tempfile,unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
from argos.world import World,Demo
from argos.engine import investigate,investigate_civil_fixture

class CainCoverage(unittest.TestCase):
    def setUp(self):self.w=World((("S...",".#..","..G.","...."),))
    def test_fair_coverage_and_baseline(self):
        r=investigate_civil_fixture(self.w,budget=80,baseline_budget=30)
        expected=investigate(self.w,lambda:Demo(self.w),budget=30)
        fair=investigate(self.w,lambda:Demo(self.w),budget=80)
        self.assertEqual(r['baseline'],expected)
        self.assertGreater(r['cain']['coverage_transitions'],fair['coverage_transitions'])
        self.assertLessEqual(r['baseline']['executed_steps']+r['cain']['executed_steps'],80)
        self.assertFalse(r['cain']['findings'])
    def test_reproduced_virtual_collision(self):
        w=World((('S...','....','..#G','....'),))
        r=investigate_civil_fixture(w,defect='collision',budget=80,baseline_budget=4)
        self.assertEqual(r['baseline']['status'],'inconclusive')
        self.assertEqual(r['cain']['status'],'failed')
        self.assertTrue(r['cain']['findings'][0]['reproduced'])
        self.assertIn('wall_penetration',r['cain']['findings'][0]['codes'])
        self.assertLessEqual(r['baseline']['executed_steps']+r['cain']['executed_steps'],80)
    def test_scope_and_no_extra_when_pass(self):
        w=World((('SG',),))
        with patch('argos.cain_coverage.verify',side_effect=AssertionError):
            self.assertIsNone(investigate_civil_fixture(w,budget=40,baseline_budget=30)['cain'])
        with self.assertRaises(ValueError):investigate_civil_fixture(World((('S',),('G',))))
        with self.assertRaises(ValueError):investigate_civil_fixture(self.w,defect='teleport')
    def test_memory_and_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'cain.sqlite'
            result=investigate_civil_fixture(self.w,budget=50,baseline_budget=16,db=p)
            with closing(sqlite3.connect(p)) as db:
                n=db.execute('SELECT COUNT(*) FROM receipts').fetchone()[0]
                self.assertGreater(n,0)
                graph=json.loads(db.execute('SELECT state FROM graph').fetchone()[0])
                self.assertEqual(graph['projeto'],'argos-cain-virtual-fixture')
                self.assertEqual(sum(e['acertos'] for e in graph['arestas']),n)
            self.assertFalse((Path(tmp)/'other.sqlite').exists())
            with patch('argos.cain_coverage.plan',side_effect=OSError):
                r=investigate_civil_fixture(self.w,budget=50,baseline_budget=16)
                self.assertEqual(r['cain']['status'],'engine_unavailable')
                self.assertEqual(r['cain']['coverage_transitions'],r['baseline']['coverage_transitions'])
    def test_example_entrypoint(self):
        r=json.loads(subprocess.check_output([sys.executable,'-B','-m','examples.publication_demo','--cain-civil-fixture'],encoding='utf-8'))
        self.assertEqual(r['baseline']['status'],'inconclusive')
        self.assertGreater(r['cain']['new_edges'],0)
if __name__=='__main__':unittest.main()
