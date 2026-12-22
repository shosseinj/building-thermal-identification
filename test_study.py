import unittest
from study import *


class ThermalTests(unittest.TestCase):
    def test_equilibrium(self):
        for model in (TRUE, [2, 3]):
            np.testing.assert_allclose(rollout(model, [21] * 48, [0] * 48), 21)

    def test_heat_balance(self):
        self.assertAlmostEqual(rollout(TRUE, [21, 21], [5.6, 0])[1], 22)

    def test_identification(self):
        est = fit(generate().iloc[:TRAIN], 2)
        np.testing.assert_allclose(est, TRUE, rtol=0.15)

    def test_causality(self):
        x = generate()
        y = rollout(TRUE, x.outdoor_C, x.heat_kW)
        x.loc[TRAIN:, "heat_kW"] = 0
        np.testing.assert_array_equal(
            y[: TRAIN + 1], rollout(TRUE, x.outdoor_C, x.heat_kW)[: TRAIN + 1]
        )
