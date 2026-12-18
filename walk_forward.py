"""Repeated chronological UFC evaluation.

Each evaluation year is predicted using:
  training: fights BEFORE the previous calendar year
  calibration: the PREVIOUS calendar year only
  test: the stated calendar year only

All feature snapshots are constructed sequentially by engine.prepared_rows.
This reports every eligible year rather than selecting the strongest one.
No positive betting returns are presumed.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from audit_bout_duplicates import audit
from calibration import apply_temperature, fit_temperature, fit_guarded_temperature
from engine import (FEATURES, prepared_rows, train_model, metrics,
                    market_open_probabilities, roi_report)
from selective_evaluation import confidence_report


def raw_validity_audit(raw):
    """Report date and outcome exclusions without changing preprocessing."""
    required = {"event_date", "result_f1", "result_f2"}
    if not required <= set(raw.columns):
        return {"status": "unavailable", "missing_columns": sorted(required - set(raw.columns))}
    dates = pd.to_datetime(raw.event_date, errors="coerce")
    left = raw.result_f1.astype(str).str.strip().str.upper()
    right = raw.result_f2.astype(str).str.strip().str.upper()
    decisive = ((left == "W") & (right == "L")) | ((left == "L") & (right == "W"))
    pairs = pd.DataFrame({"left": left, "right": right}).value_counts()
    return {
        "rows": len(raw),
        "invalid_or_missing_dates": int(dates.isna().sum()),
        "non_decisive_or_unrecognized_outcomes": int((~decisive).sum()),
        "invalid_date_and_non_decisive": int((dates.isna() & ~decisive).sum()),
        "outcome_pairs": [{"f1": a, "f2": b, "n": int(n)}
                          for (a, b), n in pairs.items()],
    }


def year_by_year(raw, start_year=2018, end_year=2026):
    required = {"event_date", "f1_name", "f2_name"}
    duplicate_audit = (audit(raw.to_dict("records")) if required <= set(raw.columns)
                       else {"status": "unavailable", "missing_columns": sorted(required - set(raw.columns))})
    frame, _ = prepared_rows(raw)
    if frame.empty:
        raise ValueError("No completed bouts in input")
    rows = []
    for year in range(int(start_year), int(end_year) + 1):
        train = frame[frame.event_date.dt.year < year - 1]
        calibration = frame[frame.event_date.dt.year == year - 1]
        test = frame[frame.event_date.dt.year == year]
        if len(train) < 100 or len(calibration) < 30 or len(test) < 30:
            rows.append(dict(year=year, eligible=False, training_n=len(train),
                             calibration_n=len(calibration), test_n=len(test),
                             reason="Insufficient training, calibration or evaluation bouts"))
            continue
        model = train_model(train)
        p_val = model.predict_proba(calibration[FEATURES].to_numpy(float))[:, 1]
        temp = fit_temperature(p_val, calibration.y.to_numpy(int))
        p_raw = model.predict_proba(test[FEATURES].to_numpy(float))[:, 1]
        p_test = apply_temperature(p_raw, temp)
        guarded_temp = fit_guarded_temperature(
            p_val, calibration.y.to_numpy(int), calibration.event_date.to_numpy())
        p_guarded = apply_temperature(p_raw, guarded_temp)
        # Exploratory sensitivity: refit without physical measurements on identical splits.
        measurement_free_columns = [c for c in FEATURES
                                    if c not in {"age_diff", "reach_diff", "height_diff"}]
        measurement_free_model = train_model(train, feature_columns=measurement_free_columns)
        p_measurement_free_val = measurement_free_model.predict_proba(
            calibration[measurement_free_columns].to_numpy(float))[:, 1]
        measurement_free_temp = fit_temperature(p_measurement_free_val, calibration.y.to_numpy(int))
        p_measurement_free_raw = measurement_free_model.predict_proba(
            test[measurement_free_columns].to_numpy(float))[:, 1]
        p_measurement_free = apply_temperature(p_measurement_free_raw, measurement_free_temp)
        # Exploratory sensitivity: refit retaining age but excluding height and reach on identical splits.
        age_retained_columns = [c for c in FEATURES
                                    if c not in {"reach_diff", "height_diff"}]
        age_retained_model = train_model(train, feature_columns=age_retained_columns)
        p_age_retained_val = age_retained_model.predict_proba(
            calibration[age_retained_columns].to_numpy(float))[:, 1]
        age_retained_temp = fit_temperature(p_age_retained_val, calibration.y.to_numpy(int))
        p_age_retained_raw = age_retained_model.predict_proba(
            test[age_retained_columns].to_numpy(float))[:, 1]
        p_age_retained = apply_temperature(p_age_retained_raw, age_retained_temp)
        outcomes = test.y.to_numpy(int)
        odds = market_open_probabilities(test)
        paired = np.isfinite(odds)
        market = {}
        if paired.any():
            market = dict(n=int(paired.sum()),
                          model=metrics(outcomes[paired], p_test[paired]),
                          model_uncalibrated=metrics(outcomes[paired], p_raw[paired]),
                          model_guarded_experimental=metrics(outcomes[paired], p_guarded[paired]),
                          model_measurement_free_experimental=metrics(outcomes[paired], p_measurement_free[paired]),
                          model_age_retained_experimental=metrics(outcomes[paired], p_age_retained[paired]),
                          model_measurement_free_raw_experimental=metrics(outcomes[paired], p_measurement_free_raw[paired]),
                          model_age_retained_raw_experimental=metrics(outcomes[paired], p_age_retained_raw[paired]),
                          market=metrics(outcomes[paired], odds[paired]))
        confident = confidence_report(outcomes, p_test, odds,
                                      thresholds=(0.6, 0.7, 0.8))
        rows.append(dict(year=year, eligible=True, training_n=len(train),
                         calibration_n=len(calibration), test_n=len(test),
                         temperature=temp,
                         guarded_temperature_experimental=guarded_temp,
                         model_guarded_experimental=metrics(outcomes, p_guarded),
                         measurement_free_temperature_experimental=measurement_free_temp,
                         age_retained_temperature_experimental=age_retained_temp,
                         model_measurement_free_experimental=metrics(outcomes, p_measurement_free),
                         model_age_retained_experimental=metrics(outcomes, p_age_retained),
                         model_measurement_free_raw_experimental=metrics(outcomes, p_measurement_free_raw),
                         model_age_retained_raw_experimental=metrics(outcomes, p_age_retained_raw),
                         model=metrics(outcomes, p_test),
                         model_uncalibrated=metrics(outcomes, p_raw),
                         market_same_bouts=market,
                         confidence=confident["thresholds"],
                         roi_illustrative=roi_report(test, p_test)))
    eligible = [row for row in rows if row["eligible"]]
    return {
        "method": "Expanding training ending before previous-year calibration; no same-year outcome labels used",
        "years": rows,
        "raw_duplicate_audit": duplicate_audit,
        "raw_validity_audit": raw_validity_audit(raw),
        "evaluated_years": len(eligible),
        "caveats": [
            "Age-retained comparison excludes height/reach; age derivation is documented but historical source snapshots are not verified.",
            "Measurement-free comparison is exploratory and does not establish historical measurement provenance.",
            "Guarded calibration is exploratory on previously inspected years; prospective confirmation is required.",
            "Yearly overlapping training sets are NOT independent experiments.",
            "Earlier public data can contain corrections and pre-fight availability cannot always be verified.",
            "This does not establish a betting edge. Historical opening odds may not be executable.",
            "Do not choose the best year or best confidence threshold post hoc.",
            "80% target must include selected number of fights, coverage and uncertainty.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fights", default="data/ufc_all_fights_wide.csv")
    parser.add_argument("--out", default="results/walk_forward.json")
    parser.add_argument("--start-year", type=int, default=2018)
    parser.add_argument("--end-year", type=int, default=2026)
    args = parser.parse_args()
    df = pd.read_csv(args.fights, low_memory=False)
    result = year_by_year(df, args.start_year, args.end_year)
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
