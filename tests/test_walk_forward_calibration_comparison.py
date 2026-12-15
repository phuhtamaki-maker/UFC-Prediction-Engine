import numpy as np
import pandas as pd
import walk_forward as wf


def test_yearly_calibration_comparison_uses_identical_bouts(monkeypatch):
    frame = pd.DataFrame({
        "event_date": pd.to_datetime(["2022-01-01"] * 100 + ["2023-01-01"] * 30 + ["2024-01-01"] * 30),
        "y": [0, 1] * 80,
        "feature": np.arange(160),
    })
    monkeypatch.setattr(wf, "FEATURES", ["feature"])
    monkeypatch.setattr(wf, "prepared_rows", lambda raw: (frame, None))
    calls = []

    class Model:
        def predict_proba(self, x):
            calls.append(x[:, 0].copy())
            p = np.where(x[:, 0] % 2 == 0, 0.3, 0.7)
            return np.column_stack((1 - p, p))

    def train(rows):
        assert len(rows) == 100
        assert rows.event_date.dt.year.max() == 2022
        return Model()

    def fit(p, y):
        assert len(p) == len(y) == 30
        np.testing.assert_array_equal(y, frame.y.iloc[100:130])
        return 2.0

    odds = np.where(np.arange(30) % 3 == 0, np.nan, 0.55)
    monkeypatch.setattr(wf, "train_model", train)
    monkeypatch.setattr(wf, "fit_temperature", fit)
    monkeypatch.setattr(wf, "market_open_probabilities", lambda test: odds)
    monkeypatch.setattr(wf, "confidence_report", lambda *a, **k: {"thresholds": []})
    monkeypatch.setattr(wf, "roi_report", lambda *a: {})
    row = wf.year_by_year(None, 2024, 2024)["years"][0]
    assert row["eligible"]
    assert len(calls) == 2
    np.testing.assert_array_equal(calls[0], np.arange(100, 130))
    np.testing.assert_array_equal(calls[1], np.arange(130, 160))
    y = frame.y.iloc[130:].to_numpy()
    raw = np.where(y == 0, 0.3, 0.7)
    calibrated = wf.apply_temperature(raw, 2.0)
    paired = np.isfinite(odds)
    assert row["model_uncalibrated"] == wf.metrics(y, raw)
    assert row["model"] == wf.metrics(y, calibrated)
    market = row["market_same_bouts"]
    assert market["n"] == 20
    assert market["model_uncalibrated"] == wf.metrics(y[paired], raw[paired])
    assert market["model"] == wf.metrics(y[paired], calibrated[paired])
    assert market["market"] == wf.metrics(y[paired], odds[paired])
