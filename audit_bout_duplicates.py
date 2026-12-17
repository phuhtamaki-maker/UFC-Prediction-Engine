"""Read-only audit of duplicate bout identities before feature construction."""
import argparse
import csv
import json
from collections import Counter

MISSING = {"", "nan", "none", "null", "<na>"}

def audit(rows):
    ids, pairs = Counter(), Counter()
    total = missing_ids = missing_pairs = 0
    for row in rows:
        total += 1
        fid = str(row.get("fight_id") or "").strip()
        if fid.casefold() in MISSING:
            missing_ids += 1
        else:
            ids[fid] += 1
        day = str(row.get("event_date") or "").strip()
        # Names are a secondary diagnostic, not a deletion key.
        names = sorted(" ".join(str(row.get(k) or "").casefold().split())
                       for k in ("f1_name", "f2_name"))
        if day.casefold() in MISSING or any(n in MISSING for n in names):
            missing_pairs += 1
        else:
            pairs[(day, *names)] += 1
    def counts(counter):
        return {"repeated_keys": sum(n > 1 for n in counter.values()),
                "excess_rows": sum(n - 1 for n in counter.values() if n > 1)}
    return {"rows": total, "missing_fight_ids": missing_ids,
            "missing_date_or_names": missing_pairs,
            "fight_id": counts(ids), "date_and_unordered_names": counts(pairs)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    args = parser.parse_args()
    with open(args.csv_path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        required = {"event_date", "f1_name", "f2_name"}
        if not required <= set(reader.fieldnames or []):
            parser.error("CSV lacks required date/name columns")
        print(json.dumps(audit(reader), indent=2))

if __name__ == "__main__":
    main()
