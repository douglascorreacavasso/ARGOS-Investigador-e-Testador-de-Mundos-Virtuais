import json,tempfile,unittest
from pathlib import Path
from argos import interop,release_manager as rm,kinematics
def raw(d):return json.dumps(d).encode()
class InteropTests(unittest.TestCase):
    def audit(self,target,data):return interop.audit(target,raw(data))
    def test_player(self):
        d={'versao':1,'dimensao':'3d','mundo3d':{'objetos':[{'t':'inicio','x':0,'y':0,'z':0},{'t':'chegada','x':3,'y':0,'z':0},{'t':'cubo','x':5,'y':0,'z':0,'w':1,'h':1,'d':1}]}}
        r=self.audit('PLAYER',d);self.assertEqual(r['status'],'passed');self.assertTrue(interop.verify(r))
        d['mundo3d']['objetos'].pop(0);self.assertEqual(self.audit('PLAYER',d)['status'],'failed')
        r['report']['scope']='tampered';self.assertFalse(interop.verify(r))
    def test_studio(self):
        d={'schema':'studio.games.template/1','dimension':'2D','template':'test','layout':{'width':100,'solids':[{'x':0,'y':4,'w':10,'h':2}],'player':{'x':1,'y':1,'w':1,'h':1},'goal':{'x':4,'y':1,'w':1,'h':1}}}
        self.assertEqual(self.audit('Studio Games',d)['status'],'passed')
        d['layout']['solids'][0]['w']=200;self.assertEqual(self.audit('Studio Games',d)['status'],'failed')
    def test_xodo_omission(self):
        self.assertEqual(self.audit('XODÓ',{'version':1,'objects':[{'id':'1','type':'sphere'}]})['status'],'inconclusive')
    def test_cain(self):
        d={'schema':'argos.cain.observations/1','bound':5,'frames':[{'t':0,'bodies':[{'id':0,'x':0,'y':0,'z':0,'r':1}]}]}
        self.assertEqual(self.audit('CAIN',d)['status'],'passed')
        d['frames'][0]['bodies'][0]['x']=5;self.assertEqual(self.audit('CAIN',d)['status'],'failed')
    def test_cinetica(self):
        self.assertEqual(self.audit('CINÉTICA',kinematics.demo(False))['status'],'passed')
        self.assertEqual(self.audit('CINÉTICA',kinematics.demo(True))['status'],'failed')
    def test_bad_input(self):
        for data in (b'',b'{"x":1,"x":2}',b'{"x":NaN}',b'[]',b'x'*8000001):
            with self.subTest(n=len(data)):
                with self.assertRaises(ValueError):interop.audit('PLAYER',data)
    def test_origami(self):
        self.assertEqual(self.audit('ORIGAMI',{'mesh':{'V':[[0,0,0],[1,0,0],[0,1,0]],'F':[[0,1,2]]}})['status'],'passed')
    def test_stl(self):
        import trimesh
        data=trimesh.creation.box().export(file_type='stl')
        self.assertEqual(interop.audit('Mesa3D',data)['status'],'passed')
class ReleaseTests(unittest.TestCase):
    def test_update_rollback_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);data=root/'user.db';data.write_bytes(b'user data')
            for slot in ('v1','v2','bad'):
                p=rm.slot_path(root,slot);p.mkdir(parents=True);(p/'app.py').write_text(slot);rm.make_manifest(p)
            self.assertEqual(rm.activate(root,'v1')['current'],'v1')
            self.assertEqual(rm.activate(root,'v2')['previous'],'v1')
            (rm.slot_path(root,'bad')/'app.py').write_text('changed')
            with self.assertRaises(ValueError):rm.activate(root,'bad')
            self.assertEqual(rm.state(root)['current'],'v2')
            self.assertEqual(rm.rollback(root)['current'],'v1')
            self.assertEqual(rm.rollback(root)['current'],'v2')
            self.assertEqual(data.read_bytes(),b'user data')
    def test_empty_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):rm.rollback(d)
    def test_path_traversal(self):
        for x in ('../bad','..','/tmp','a/b','a\\b'):
            with self.assertRaises(ValueError):rm.slot_path('.',x)
    def test_unlisted_file(self):
        with tempfile.TemporaryDirectory() as d:
            p=rm.slot_path(d,'v');p.mkdir(parents=True);(p/'x').write_text('x');rm.make_manifest(p);(p/'y').write_text('y')
            with self.assertRaises(ValueError):rm.verify(d,'v')
if __name__=='__main__':unittest.main()
