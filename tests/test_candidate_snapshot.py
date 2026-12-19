"""Focused snapshot contract tests; model fitting is covered separately."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
from freeze_candidate import create_candidate_snapshot, UTC


class CandidateSnapshotTest(unittest.TestCase):
    def test_snapshot_contract(self):
        now = dt.datetime.now(UTC)
        cutoff = (now + dt.timedelta(days=1)).isoformat()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            history, card, out = (root / n for n in ("history.csv", "card.csv", "snapshot"))
            history.write_text("event_date\n" + str(now.date() - dt.timedelta(days=1)) + "\n")
            card.write_text("event_date,f1_name,f2_name\n" +
                            str(now.date() + dt.timedelta(days=2)) + ",Alpha,Beta\n")
            forecast = pd.DataFrame({"fighter_1": ["Alpha"], "fighter_2": ["Beta"],
                                     "p_fighter_1": [0.6], "p_fighter_2": [0.4]})
            with patch("freeze_candidate.run_predictions", return_value=forecast) as predict:
                with self.assertRaises(ValueError):
                    create_candidate_snapshot(history, card, out, (now - dt.timedelta(days=1)).isoformat())
                predict.assert_not_called()
                self.assertFalse(out.exists())
                manifest = create_candidate_snapshot(history, card, out, cutoff)
                self.assertTrue(predict.call_args.kwargs["experimental"])
                payload = (out / "paired_predictions.csv").read_bytes()
                self.assertEqual(manifest, json.loads((out / "candidate_manifest.json").read_text()))
                for key, data in (("predictions_sha256", payload),
                                  ("card_sha256", card.read_bytes()),
                                  ("historical_data_sha256", history.read_bytes())):
                    self.assertEqual(manifest[key], hashlib.sha256(data).hexdigest())
                self.assertEqual(manifest["prediction_count"], 1)
                with self.assertRaises(FileExistsError):
                    create_candidate_snapshot(history, card, out, cutoff)
                self.assertEqual(payload, (out / "paired_predictions.csv").read_bytes())
                predict.return_value = pd.DataFrame({"fighter_1": ["Alpha", " beta "],
                                                     "fighter_2": ["Beta", "ALPHA"]})
                duplicate = root / "duplicate"
                with self.assertRaisesRegex(ValueError, "Duplicate bouts"):
                    create_candidate_snapshot(history, card, duplicate, cutoff)
                self.assertFalse(duplicate.exists())
