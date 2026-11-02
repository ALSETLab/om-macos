"""Check numerical output from the two authorized CLI acceptance models."""
import argparse
import csv
import json
import math
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("model", choices=("decay", "msl"))
parser.add_argument("result", type=Path)
args = parser.parse_args()
with args.result.open(newline="") as stream:
    rows = list(csv.DictReader(stream))
if len(rows) < 2:
    raise SystemExit("FAIL: fewer than two result rows")
keys = ("time", "x") if args.model == "decay" else ("time", "C1.v", "C2.v", "L.i")
for row in rows:
    if not all(math.isfinite(float(row[key])) for key in keys):
        raise SystemExit("FAIL: non-finite state or time")
final_time = float(rows[-1]["time"])
stop_time = 1.0 if args.model == "decay" else 100.0
times = [float(row["time"]) for row in rows]
if abs(times[0]) > 1e-8 or any(b < a for a, b in zip(times, times[1:])):
    raise SystemExit("FAIL: time must start at zero and be nondecreasing")
if abs(final_time - stop_time) > 1e-8:
    raise SystemExit(f"FAIL: final time {final_time}, expected {stop_time}")
record = {"model": args.model, "rows": len(rows), "final_time": final_time}
if args.model == "decay":
    final_value = float(rows[-1]["x"])
    expected_value = math.exp(-1.0)
    error = abs(final_value - expected_value)
    maximum_error = max(abs(float(row["x"]) - math.exp(-float(row["time"]))) for row in rows)
    if maximum_error >= 1e-4:
        raise SystemExit(f"FAIL: Decay maximum absolute error {maximum_error}")
    record.update(final_value=final_value, expected_value=expected_value, absolute_error=error,
                  maximum_trajectory_error=maximum_error, acceptance_absolute_tolerance=1e-4)
else:
    record["scope"] = "MSL functionality/finite-trajectory check, not a reference solution for chaotic dynamics"
record["status"] = "PASS"
print(json.dumps(record, indent=2))
