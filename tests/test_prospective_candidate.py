"""Prospective candidate must not alter baseline output."""
import unittest
import numpy as np
import pandas as pd
from predict import run_predictions


class ProspectiveCandidateTest(unittest.TestCase):
    def test_candidate_is_opt_in_and_preserves_baseline(self):
        rows = []
        for i, day in enumerate(pd.date_range("2022-01-01", periods=80, freq="10D")):
            rows.append(dict(event_date=day, fight_id=str(i),
                             f1_name="Alpha", f2_name="Beta",
                             result_f1="W" if i % 2 else "L",
                             result_f2="L" if i % 2 else "W",
                             finish_type="decision", fight_duration_sec=900))
        # Ten-day spacing supplies 25 short-history bouts and, for the
        # long case, 37 training and 36 validation bouts before the card.
        history = pd.DataFrame(rows)
        for day in ("2022-09-01", "2024-01-01"):
            with self.subTest(day=day):
                card = pd.DataFrame([dict(event_date=day, f1_name="Alpha",
                                          f2_name="Beta", f1_age=30, f2_age=33,
                                          f1_height_cm=180, f2_height_cm=175,
                                          f1_reach_cm=185, f2_reach_cm=178)])
                baseline = run_predictions(history, card)
                self.assertEqual(baseline.calibration_status.iloc[0],
                                 "NOT calibrated (insufficient history)" if day == "2022-09-01"
                                 else "validation-year calibrated")
                candidate = run_predictions(history, card, experimental=True)
                pd.testing.assert_frame_equal(baseline, candidate[baseline.columns])
                prefix = "experimental_age_retained_"
                self.assertEqual(set(candidate.columns) - set(baseline.columns),
                                 {prefix + "p_fighter_1", prefix + "p_fighter_2",
                                  prefix + "temperature"})
                p = candidate[[prefix + "p_fighter_1", prefix + "p_fighter_2"]].to_numpy()
                self.assertTrue(np.isfinite(p).all())
                self.assertTrue(((p >= 0) & (p <= 1)).all())
                np.testing.assert_allclose(p.sum(axis=1), 1.0, atol=0.0001)
                self.assertTrue((candidate[prefix + "temperature"] > 0).all())
                changed = card.assign(f1_height_cm=195, f2_reach_cm=200)
                other = run_predictions(history, changed, experimental=True)
                pd.testing.assert_frame_equal(candidate.filter(like=prefix),
                                              other.filter(like=prefix))
