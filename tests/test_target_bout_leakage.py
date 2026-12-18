"""Target-bout outcome/statistics must not affect its own feature snapshot."""
import unittest
import pandas as pd
from engine import prepared_rows, EXPERIMENTAL_FEATURES


class TargetBoutLeakageTest(unittest.TestCase):
    def test_target_outcome_and_stats_do_not_change_target_features(self):
        def bout(day, fid):
            return dict(event_date=day, fight_id=fid, f1_name="Alpha",
                        f2_name="Beta", result_f1="W", result_f2="L",
                        finish_type="decision", fight_duration_sec=900,
                        f1_tot_sig_str_landed=20, f2_tot_sig_str_landed=10,
                        f1_tot_sig_str_att=40, f2_tot_sig_str_att=30,
                        f1_tot_td_landed=1, f2_tot_td_landed=0,
                        f1_tot_td_att=2, f2_tot_td_att=1)
        rows = [bout("2024-01-01", "a"), bout("2024-02-01", "b"),
                bout("2024-03-01", "c")]
        altered = [dict(row) for row in rows]
        altered[1].update(result_f1="L", result_f2="W",
                          finish_type="ko_tko", fight_duration_sec=60,
                          f1_tot_sig_str_landed=1, f2_tot_sig_str_landed=25)
        original, _ = prepared_rows(pd.DataFrame(rows))
        changed, _ = prepared_rows(pd.DataFrame(altered))
        pd.testing.assert_frame_equal(
            original.loc[:1, EXPERIMENTAL_FEATURES],
            changed.loc[:1, EXPERIMENTAL_FEATURES])
        self.assertNotEqual(original.loc[1, "y"], changed.loc[1, "y"])
        self.assertNotEqual(original.loc[2, "elo_diff"], changed.loc[2, "elo_diff"])
        self.assertNotEqual(original.loc[2, "sig_strikes_per_min_diff"],
                            changed.loc[2, "sig_strikes_per_min_diff"])
