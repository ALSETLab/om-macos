#!/usr/bin/env python3
"""Check post-sample FMI Co-Simulation output against the existing references."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import runpy


def check(actual, reference=None):
    with actual.open() as source:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(source)]
    signals = ["voltage", "rotorAngle", "speed"] if reference else ["x"]
    stop = 10 if reference else 1
    if not rows or not all(math.isfinite(row[k]) for row in rows for k in ["time"] + signals):
        raise ValueError("Empty or non-finite output")
    if abs(rows[0]["time"]) > 1e-9 or abs(rows[-1]["time"] - stop) > 1e-9:
        raise ValueError("Incomplete interval")
    if any(b["time"] < a["time"] for a, b in zip(rows, rows[1:])):
        raise ValueError("Time decreases")
    # Modelica-FMI updates at sample events. Keep the final event iteration at
    # each regular time, including initialization. Intermediate holds/zero
    # pre-initialization rows are not output values after that sample event.
    grid = {round(row["time"] / .001): row for row in rows
            if abs(row["time"] - round(row["time"] / .001) * .001) < 1e-9}
    if set(grid) != set(range(stop * 1000 + 1)):
        raise ValueError("Incomplete regular sample grid")
    if reference:
        shared = runpy.run_path(str(Path(__file__).with_name("check-fmu-fmpy.py")))
        # Derive excluded fault windows from the native reference, not from
        # every periodic sample event in the discrete Modelica wrapper.
        report = shared["compare"](shared["read_csv"](reference), list(grid.values()))
    else:
        error = max(abs(row["x"] - math.exp(-row["time"])) for row in grid.values())
        report = {"pass": error <= 1e-6, "max_abs_error": error,
                  "criterion": "max error against exp(-t) <= 1e-6"}
    report.update(raw_rows=len(rows), post_sample_rows=len(grid),
                  result_sha256=hashlib.sha256(actual.read_bytes()).hexdigest())
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actual", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report = check(args.actual, args.reference)
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["pass"] else 1)
