import unittest
import pandas as pd
from engine import prepared_rows


class SameDayTimestampTests(unittest.TestCase):
    def test_same_calendar_day_snapshots_exclude_earlier_timestamp(self):
        rows = pd.DataFrame([
            dict(fight_id="a", event_date="2020-01-01 10:00:00", f1_name="A", f2_name="B", result_f1="W", result_f2="L"),
            dict(fight_id="b", event_date="2020-01-01 20:00:00", f1_name="A", f2_name="C", result_f1="W", result_f2="L"),
            dict(fight_id="c", event_date="2020-01-02 10:00:00", f1_name="A", f2_name="D", result_f1="W", result_f2="L"),
        ])
        observations, _ = prepared_rows(rows)
        assert len(observations) == 3
        assert observations.ufc_fights_diff.abs().tolist() == [0, 0, 2]
        assert observations.elo_diff.iloc[:2].abs().tolist() == [0, 0]
        assert observations.win_rate_diff.iloc[:2].abs().tolist() == [0, 0]
