#!/usr/bin/env python3
"""Validate and run the exported SMIB FMU, then compare with native output."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import platform
import sys
import time

SIGNALS = ["voltage", "rotorAngle", "speed"]


def read_csv(path):
    with path.open() as source:
        rows = [{key: float(value) for key, value in row.items()}
                for row in csv.DictReader(source)]
    if not rows or not all(math.isfinite(row[key]) for row in rows for key in ["time"]+SIGNALS):
        raise ValueError("Empty or non-finite output")
    if abs(rows[0]["time"]) > 1e-9 or abs(rows[-1]["time"]-10) > 1e-9:
        raise ValueError("Incomplete simulation interval")
    if any(b["time"] < a["time"] for a,b in zip(rows,rows[1:])):
        raise ValueError("Output time decreases")
    return rows


def compare(reference, actual):
    step = 0.001
    # Regular points only; no interpolation over fault discontinuities.
    def grid(rows):
        result = {}
        for row in rows:
            i = round(row["time"]/step)
            if abs(row["time"]-i*step) < 1e-9:
                result[i] = row
        if len(result) != 10001:
            raise ValueError(f"Expected 10001 regular samples, got {len(result)}")
        return result
    a, b = grid(reference), grid(actual)
    events = sorted(set(row["time"] for rows in (reference,actual)
                        for prev,row in zip(rows,rows[1:])
                        if abs(row["time"]-prev["time"]) < 1e-9
                        and 1e-8 < row["time"] < 10-1e-8))
    indices = [i for i in range(10001)
               if not any(abs(i*step-e) <= step+1e-8 for e in events)]
    if len(indices) < 9900:
        raise ValueError("Too many excluded points")
    metrics = {}
    for signal in SIGNALS:
        errors = [abs(a[i][signal]-b[i][signal]) for i in indices]
        peak = max(abs(a[i][signal]) for i in indices)
        limit = 1e-6 + 1e-4*peak
        metrics[signal] = {"max_abs_error": max(errors),
                           "rms_error": math.sqrt(sum(e*e for e in errors)/len(errors)),
                           "reference_peak": peak, "absolute_limit": limit,
                           "pass": max(errors) <= limit}
    return {"pass": all(v["pass"] for v in metrics.values()),
            "criterion": "max error <= 1e-6 + 1e-4 * peak absolute native value",
            "compared_points": len(indices), "regular_points": 10001,
            "events_excluded_with_0.001s_margin": events, "signals": metrics}


def main():
    # CSV comparison helpers also serve native/OMSimulator/CS checks. They do
    # not require the independent FMPy runtime or its Python dependencies.
    import fmpy
    from fmpy.validation import validate_fmu

    p = argparse.ArgumentParser()
    p.add_argument("--fmu", type=Path, required=True)
    p.add_argument("--native", type=Path, required=True)
    p.add_argument("--output-directory", type=Path, required=True)
    args = p.parse_args()
    args.output_directory.mkdir(parents=True, exist_ok=False)
    report = {"status": "RUNNING", "fmpy_version": fmpy.__version__,
              "fmpy_platform": fmpy.platform_tuple, "python": sys.version,
              "architecture": platform.machine(),
              "fmu_sha256": hashlib.sha256(args.fmu.read_bytes()).hexdigest(),
              "native_sha256": hashlib.sha256(args.native.read_bytes()).hexdigest(),
              "solver": "CVode", "relative_tolerance": 1e-8,
              "output_interval": 0.001, "stop_time": 10}
    start = time.monotonic()
    try:
        issues = validate_fmu(str(args.fmu))
        report["validation_issues"] = issues
        if issues:
            raise ValueError("FMU validation failed")
        result = fmpy.simulate_fmu(str(args.fmu), fmi_type="ModelExchange",
                                  solver="CVode", relative_tolerance=1e-8,
                                  start_time=0, stop_time=10,
                                  output_interval=0.001, step_size=0.001,
                                  output=SIGNALS, record_events=True,
                                  validate=True, timeout=90)
        result_path = args.output_directory/"result.csv"
        with result_path.open("w", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(["time"]+SIGNALS)
            for row in result:
                writer.writerow([float(row[name]) for name in ["time"]+SIGNALS])
        rows = read_csv(result_path)
        report["comparison"] = compare(read_csv(args.native), rows)
        report.update(rows=len(rows), all_values_finite=True, final_values=rows[-1])
        if not report["comparison"]["pass"]:
            raise ValueError("Numerical comparison exceeded screening limit")
        report["status"] = "PASS"
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        report["seconds"] = round(time.monotonic()-start, 3)
        (args.output_directory/"summary.json").write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report,indent=2),flush=True)


if __name__ == "__main__":
    main()
