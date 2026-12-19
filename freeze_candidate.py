"""Opt-in paired forecast snapshot; never writes production archive paths."""
import argparse
import datetime as dt
import hashlib
import io
import json
import os
from pathlib import Path

import pandas as pd
from freeze_predictions import parse_cutoff, UTC
from predict import run_predictions


def digest(data):
    return hashlib.sha256(data).hexdigest()


def create_candidate_snapshot(history_csv, card_csv, out_dir, cutoff_text):
    cutoff = parse_cutoff(cutoff_text)
    now = dt.datetime.now(UTC)
    if not now < cutoff <= now + dt.timedelta(days=14):
        raise ValueError("Cutoff must be in the next 14 days")
    history_bytes = Path(history_csv).read_bytes()
    card_bytes = Path(card_csv).read_bytes()
    history = pd.read_csv(io.BytesIO(history_bytes), low_memory=False)
    card = pd.read_csv(io.BytesIO(card_bytes))
    dates = pd.to_datetime(card.event_date, errors="coerce")
    past = pd.to_datetime(history.event_date, errors="coerce")
    if card.empty or dates.isna().any() or dates.dt.date.nunique() != 1:
        raise ValueError("Expected a nonempty single-date card")
    if dates.min().date() < cutoff.date() or past.isna().any() or (past.dt.date >= dates.min().date()).any():
        raise ValueError("Invalid card or historical dates")
    if (past.dt.date > now.date()).any():
        raise ValueError("History includes future dates")
    forecast = run_predictions(history, card, experimental=True)
    keys = [tuple(sorted((" ".join(a.casefold().split()), " ".join(b.casefold().split()))))
            for a, b in zip(forecast.fighter_1, forecast.fighter_2)]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate bouts")
    payload = forecast.to_csv(index=False, float_format="%.4f").encode("utf-8")
    generated = dt.datetime.now(UTC)
    if generated >= cutoff:
        raise ValueError("Cutoff passed during prediction")
    manifest = {
        "schema": "paired_age_retained_v1",
        "generated_utc": generated.isoformat(),
        "cutoff_utc": cutoff.isoformat(),
        "card_sha256": digest(card_bytes),
        "historical_data_sha256": digest(history_bytes),
        "predictions_sha256": digest(payload),
        "prediction_count": len(forecast),
        "git_commit": os.environ.get("GITHUB_SHA", "local_unverified"),
        "github_run_id": os.environ.get("GITHUB_RUN_ID", "local_unverified"),
        "limitation": "Local timestamps and hashes do not independently prove pre-event availability.",
    }
    # Exclusive directory creation prevents accidental replacement of any snapshot.
    # A failed write leaves a partial directory; never reuse it.
    output = Path(out_dir)
    output.mkdir(parents=True, exist_ok=False)
    with (output / "paired_predictions.csv").open("xb") as handle:
        handle.write(payload)
    with (output / "candidate_manifest.json").open("x", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--history", required=True)
    parser.add_argument("--card", required=True)
    parser.add_argument("--cutoff-utc", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    print(json.dumps(create_candidate_snapshot(args.history, args.card, args.out, args.cutoff_utc), indent=2))


if __name__ == "__main__":
    main()
