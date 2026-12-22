import unittest,tempfile,statistics
from pathlib import Path
from argos.campaign_learning import train,compare,save,load
from argos.world import World,Demo

def world(i):
    p=i%7
    cells=[list('..........') for _ in range(6)]
    cells[3][4]='S'
    cells[0][9]='G'
    for x,y in [(p,1),(p+1,1),(p+2,2),(i//7,5)]:
        cells[y][x]='#'
    return World((tuple(''.join(r) for r in cells),))

def case(i, kind='collision',budget=110):
    w=world(i)
    return w,lambda:Demo(w,kind),160+i,budget

class CampaignTest(unittest.TestCase):
    def test_real_replay_and_heldout(self):
        model=train(case(i) for i in range(6))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'graph-risk.json'
            save(model,p);self.assertEqual(model,load(p))
        self.assertRaises(ValueError,compare,model,*case(1))
        cold=[];learned=[]
        for i in range(8,20):
            r=compare(model,*case(i))
            for a,key in [(cold,'baseline'),(learned,'guided')]:
                x=r[key];self.assertLessEqual(x['executed_steps'],110)
                self.assertTrue(any(f['code']=='wall_penetration' and f['reproduced'] for f in x['findings']))
                a.append(x['first_fault_step'])
        # Do not count an incomplete clean world as success.
        r=compare(model,*case(20,'none',25))
        self.assertNotEqual(r['guided']['status'],'passed')
        print('cold',cold,'warm',learned,'medians',statistics.median(cold),statistics.median(learned))
        self.assertLessEqual(statistics.median(learned),statistics.median(cold))
