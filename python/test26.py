import unittest
from types import SimpleNamespace
import numpy as np
import detect26
from demo26 import ROOT
class AdapterTest(unittest.TestCase):
    def test_top(self):
        class Boxes:
            conf=np.array([0.25,0.8])
            cls=np.array([0,1])
            def __len__(self):return 2
        r=SimpleNamespace(boxes=Boxes(),names=['a','b'])
        self.assertEqual(detect26.top_label(r),{'name':'b','confidence':0.8})
        r.boxes=[]
        self.assertIsNone(detect26.top_label(r))
    def test_guard(self):
        weights=ROOT/'runs/smoke02/fit/weights/best.pt'
        with self.assertRaises(ValueError):
            detect26.setup(weights,ROOT/'python/chusai41.json',.2,.6)
        detect26.setup(weights,ROOT/'runs/smoke02/dataset/pilot.yaml',.2,.6)
        result=detect26.CVframeReturnLabel(np.zeros((480,640,3),dtype=np.uint8))
        self.assertTrue(result is None or set(result)=={'name','confidence'})
if __name__=='__main__':unittest.main()
