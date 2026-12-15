import unittest
import numpy as np
from lab.ekf import Attitude
from lab.pid import PID
from lab.control import curves
from lab.flight import simulate
from lab.monte import trial
from lab.dsp import analyze


class Bench(unittest.TestCase):
    def test_filters(self):
        self.assertTrue(np.all(trial(4)<.8))

    def test_attitude(self):
        e = Attitude()
        for _ in range(200):
            q = e.step([0,0,0],[0,.5,np.sqrt(.75)],.005)
        self.assertAlmostEqual(np.linalg.norm(q),1)
        self.assertAlmostEqual(np.degrees(2*np.arctan2(q[1],q[0])),30,delta=.25)
        self.assertGreater(np.linalg.eigvalsh(e.P).min(),0)

    def test_saturation(self):
        loop = PID(1,1,0,3)
        for _ in range(100):
            self.assertEqual(loop.step(10,0,.01),3)
        self.assertEqual(loop.step(0,0,.01),0)

    def test_vibration(self):
        x = np.sin(2*np.pi*65*np.arange(1000)/200)
        f,a,y = analyze(x)
        self.assertEqual(f[a.argmax()],65)
        self.assertLess(np.std(y[100:-100]),.02)

    def test_model(self):
        self.assertLess(curves()[-1].real.max(),0)
        data = np.array(list(simulate()))
        self.assertTrue(np.isfinite(data).all())
        self.assertLess(abs(np.degrees(data[550,4])-8),2)
        self.assertTrue((data[:,3]>.8).all())
