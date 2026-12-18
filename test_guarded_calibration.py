import unittest
from unittest.mock import patch

import numpy as np
from calibration import fit_guarded_temperature


class GuardedCalibrationTests(unittest.TestCase):
    def setUp(self):
        self.days = np.repeat(np.array(["2025-01-01", "2025-01-02", "2025-01-03"]), 30)
        self.p = np.full(90, 0.8)

    def test_accepts_improvement_on_later_days(self):
        self.assertEqual(fit_guarded_temperature(self.p, np.ones(90), self.days), 0.5)

    def test_rejects_reversal_on_later_days(self):
        y = np.r_[np.ones(60), np.zeros(30)]
        self.assertEqual(fit_guarded_temperature(self.p, y, self.days), 1.0)

    def test_whole_days_and_unsorted_rows(self):
        y = np.ones(90)
        order = np.arange(90)[::-1]
        with patch("calibration.fit_temperature", return_value=0.5) as fit:
            result = fit_guarded_temperature(self.p[order], y[order], self.days[order])
        self.assertEqual(result, 0.5)
        self.assertEqual(len(fit.call_args.args[0]), 60)

    def test_insufficient_confirmation_returns_identity(self):
        self.assertEqual(fit_guarded_temperature(self.p[:-1], np.ones(89), self.days[:-1]), 1.0)


if __name__ == "__main__":
    unittest.main()
