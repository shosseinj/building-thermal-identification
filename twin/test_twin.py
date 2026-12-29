import unittest
import numpy as np
import pandas as pd
from experiment import update, matrices, control, TRUE, field, HERE


class Twin(unittest.TestCase):
    def test_isothermal_state(self):
        a,b,d = matrices(TRUE)
        np.testing.assert_allclose(a @ np.array([21.,21.])+d*21, [21,21])

    def test_thermal_input_limits(self):
        action = control(matrices(TRUE), np.array([17,17]), [3]*12, np.ones(12))
        self.assertAlmostEqual(action, 7.)

    def test_innovation_rejection(self):
        x, p = np.array([22.,21.]), np.eye(2)*.01
        for obs, flag in [(22.05,False),(24.5,True)]:
            y,q,rejected = update(x,p,obs,True)
            self.assertEqual(rejected, flag)
            self.assertTrue(np.all(np.linalg.eigvalsh(q)>0))
            if rejected:
                np.testing.assert_array_equal(x,y)

    def test_holdout(self):
        d = field()
        self.assertEqual(len(d),672)
        np.testing.assert_allclose(d.measured_C[:-1],d.persistence_C[1:])
        self.assertAlmostEqual(abs(d.measured_C-d.coupled_C).mean(),.10046,4)

    def test_clean_pairs(self):
        r = pd.read_csv(HERE/'runs.csv')
        self.assertEqual(len(r),20)
        pairs = r[~r.fault].pivot(index="seed",columns="gated",values="degree_hours")
        np.testing.assert_allclose(pairs.iloc[:,0],pairs.iloc[:,1])
