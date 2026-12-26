"""Reproducible small mechanics/flow smoke tests; no ANSYS license needed."""
import unittest
import numpy as np
from mechanical.studies import structural, wind_tunnel

class MechanicalStudyTests(unittest.TestCase):
    def test_elasticity_element(self):
        k=structural.element(.004,structural.constitutive())
        self.assertTrue(np.allclose(k,k.T))
        modes=np.linalg.eigvalsh(k)
        self.assertGreater(modes[6],0)
        self.assertLess(np.max(np.abs(modes[:6]))/modes[-1],1e-12)

    def test_arm_equilibrium(self):
        result,*_=structural.solve(4.)
        self.assertAlmostEqual(result["vertical_reaction_N"],6.,places=6)
        self.assertGreater(result["mean_motor_displacement_mm"],0)
        self.assertGreater(result["peak_element_vm_MPa"],0)
        self.assertAlmostEqual(result["strain_energy_J"],result["external_work_half_J"],places=9)

    def test_planform_and_flow(self):
        self.assertTrue(wind_tunnel.silhouette(np.array([0.]),np.array([0.]))[0])
        self.assertFalse(wind_tunnel.silhouette(np.array([400.]),np.array([0.]))[0])
        x,y,obstacle,solid,rho,u,v,tau,hist=wind_tunnel.run(10.,60.,100)
        self.assertGreater(tau,.5)
        self.assertTrue(np.isfinite(rho).all())
        self.assertTrue(np.all(u[solid]==0) and np.all(v[solid]==0))
        self.assertTrue(np.any(obstacle))
        self.assertEqual(hist[-1]["step"],100)

if __name__ == '__main__': unittest.main()
