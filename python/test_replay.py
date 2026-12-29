"""Execute only the legacy detection method against in-memory I/O doubles."""
import ast
import random
import unittest
from pathlib import Path
from types import SimpleNamespace
from replay import Replay, ROUTES

def legacy():
    src=Path(__file__).with_name('final.py')
    tree=ast.parse(src.read_text(encoding='utf-8-sig'))
    method=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='detection')
    output=[]
    ctx=dict(ex_index=0,index=0,i=0,ser=SimpleNamespace(write=output.append),
             time=SimpleNamespace(sleep=lambda _:None),print=lambda *args:None,
             detect=SimpleNamespace(CVframeReturnLabel=lambda f:f))
    exec(compile(ast.Module(body=[method],type_ignores=[]),str(src),'exec'),ctx)
    ui=SimpleNamespace(**{n:lambda:None for n in ('yh','khs','qt','cy')})
    def step(name):
        output.clear()
        ui.cap_cam=SimpleNamespace(read=lambda:(True,{'name':name} if name else None))
        ctx['detection'](ui)
        return output.copy(),ctx['i'],ctx['ex_index']
    return step

class ReplayTest(unittest.TestCase):
    def test_timing(self):
        r=Replay()
        self.assertEqual([i for i in range(1,13) if r.observe('chuyu')],[6,11])
    def test_unknown(self):
        with self.assertRaises(KeyError):Replay().observe('other')
    def test_equivalence(self):
        names={'youhai':'batteryOne','khs':'can','qita':'tile','chuyu':'carrot',None:None}
        ref=legacy()
        sim=Replay()
        rng=random.Random(405)
        sequence=[k for k in ROUTES for _ in range(12)]
        sequence += ['youhai']*3+[None]*2+['youhai']*3
        sequence += [rng.choice(list(names)) for _ in range(1000)]
        for n in sequence:
            command=sim.observe(n)
            self.assertEqual(ref(names[n]),([command] if command else [],sim.count,sim.previous))
if __name__=='__main__': unittest.main()
