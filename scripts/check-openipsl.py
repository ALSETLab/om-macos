#!/usr/bin/env python3
"""Local, bounded representative simulations and tolerance-consistency screening."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import time
from modelica_profiles import OPENIPSL_PINS, render_fixture, validate_libraries

CASES = [
    ("SMIB", "OpenIPSL.Examples.KundurSMIB.SMIB", 10, ["B1.v", "G1.machine.delta"]),
    ("IEEE9", "OpenIPSL.Examples.IEEE9.IEEE_9_Buses", 20, ["B7.v", "B8.v", "B9.v"]),
    ("IEEE14", "OpenIPSL.Examples.IEEE14.IEEE_14_Buses", 10, ["B1.v", "B2.v", "B3.v", "B6.v", "B8.v"]),
    ("Nordic44", "OpenIPSL.Examples.N44.Original.Nordic44_Original_Case", 10,
     ["bus_7020.v", "G1_bus6500.gENSAL.SPEED"]),
]

# Accepted pairs from the first screen and its targeted follow-ups.
# Nordic44 at 1e-8 times out after its t=2 event with this compiler/model.
TOLERANCES = {"SMIB": ("1e-8", "1e-10"), "Nordic44": ("1e-6", "1e-7")}


def run(command, directory, log, env, timeout):
    start = time.monotonic()
    with log.open("w") as output:
        process = subprocess.Popen(command, cwd=directory, env=env,
                                   stdout=output, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        try:
            code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            code = "TIMEOUT"
    return {"command": command, "exit_code": code,
            "seconds": round(time.monotonic()-start, 3), "log": str(log)}


def read_result(path, stop, signals):
    with path.open() as source:
        reader = csv.DictReader(source)
        if not set(["time"] + signals) <= set(reader.fieldnames or []):
            raise ValueError("Missing requested signals: " + str(reader.fieldnames))
        rows = [{k: float(v) for k, v in row.items()} for row in reader]
    if not rows or not all(math.isfinite(v) for row in rows for v in row.values()):
        raise ValueError("Empty or non-finite output")
    times = [row["time"] for row in rows]
    if abs(times[0]) > 1e-10 or abs(times[-1]-stop) > 1e-8:
        raise ValueError("Incomplete time interval")
    if any(b < a for a, b in zip(times, times[1:])):
        raise ValueError("Non-monotonic output times")
    return rows


def compare(base, tight, stop, signals):
    step = stop/1000
    # Compare actual common equidistant output points; never interpolate
    # across events. Exclude one output interval on either side of duplicate
    # time/event rows, and record that exclusion explicitly.
    events = sorted(set(row["time"] for rows in (base, tight)
                        for prev, row in zip(rows, rows[1:])
                        if abs(row["time"]-prev["time"]) < 1e-9
                        and 1e-8 < row["time"] < stop-1e-8))

    def grid(rows):
        result = {}
        for row in rows:
            i = round(row["time"]/step)
            if abs(row["time"]-i*step) < 1e-8:
                result[i] = row
        return result

    a, b = grid(base), grid(tight)
    if len(a) < 1001 or len(b) < 1001:
        raise ValueError("Missing regular output grid points")
    indices = [i for i in range(1001)
               if not any(abs(i*step-event) <= step+1e-8 for event in events)]
    if len(indices) < 900:
        raise ValueError("Too few comparison points away from events")
    metrics = {}
    for name in signals:
        differences = [abs(a[i][name]-b[i][name]) for i in indices]
        scale = max(1.0, max(abs(b[i][name]) for i in indices))
        error = max(differences)
        metrics[name] = {"max_abs_difference": error,
                         "rms_difference": math.sqrt(sum(v*v for v in differences)/len(differences)),
                         "normalizing_scale": scale,
                         "max_normalized_difference": error/scale,
                         "screening_limit": 1e-3,
                         "pass": error/scale <= 1e-3}
    return {"grid_points": 1001, "compared_points": len(indices),
            "event_times_excluded_with_one_interval_margin": events,
            "signals": metrics, "pass": all(m["pass"] for m in metrics.values())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--install", required=True, type=Path)
    parser.add_argument("--libraries", type=Path, default=Path.home()/".openmodelica/libraries")
    parser.add_argument("--openipsl-version", choices=OPENIPSL_PINS, default="3.2.0-dev")
    parser.add_argument("--nordic-exe", type=Path,
                        help="Optional previously verified executable; default builds Nordic44 fresh")
    parser.add_argument("--initial-screen", action="store_true",
                        help="Reproduce the original 1e-6/1e-8 screen, including its recorded limitations")
    args = parser.parse_args()
    args.root = args.root.expanduser().resolve()
    args.install = args.install.expanduser().resolve()
    libraries = args.libraries.expanduser().resolve()
    pins = validate_libraries(libraries, args.openipsl_version)
    args.root.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ)
    env["PATH"] = os.environ.get("OM_VALIDATION_PATH", "/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin")
    env["OPENMODELICAHOME"] = str(args.install)
    env["OPENMODELICALIBRARY"] = str(libraries)
    metadata = pins[f"OpenIPSL {args.openipsl_version}"]
    report = {"status": "RUNNING", "library": metadata,
              "compiler": str(args.install/"bin/omc"),
              "compiler_sha256": hashlib.sha256((args.install/"bin/omc").read_bytes()).hexdigest(),
              "initial_screen": args.initial_screen,
              "criterion": "max absolute difference / max(1, peak absolute tighter result) <= 1e-3, away from event windows",
              "scope": "Same-compiler tolerance consistency; not independent reference verification. SMIB is intentionally unstable.",
              "cases": []}
    for name, model, stop, signals in CASES:
        tolerances = ("1e-6", "1e-8") if args.initial_screen else TOLERANCES.get(name, ("1e-6", "1e-8"))
        case = {"name": name, "model": model, "stop_time": stop, "signals": signals,
                "tolerances": tolerances}
        report["cases"].append(case)
        directory = args.root/name
        directory.mkdir()
        try:
            if name == "Nordic44" and args.nordic_exe:
                exe = args.nordic_exe.expanduser().resolve()
                case["build"] = {"reused_previously_verified_executable": str(exe),
                                 "flags": "--daeMode --tearingMethod=minimalTearing",
                                 "sha256": hashlib.sha256(exe.read_bytes()).hexdigest()}
            elif name == "Nordic44":
                case["fixture"] = render_fixture(Path(__file__).resolve().parents[1]/"models/Nordic44-MinimalTearing.mos",
                                                 directory/"build.mos", args.openipsl_version)
                case["build"] = run([str(args.install/"bin/omc"), str(directory/"build.mos")],
                                    directory, directory/"build.log", env, 300)
                exe = directory/"Nordic44_MinimalTearing"
                if case["build"]["exit_code"] != 0 or not exe.exists():
                    raise ValueError("Build failed; inspect build.log")
            else:
                mos = '\n'.join([
                    'loadModel(Modelica,{"4.0.0"}); getErrorString();',
                    f'loadModel(OpenIPSL,{{"{args.openipsl_version}"}}); getErrorString();',
                    'setCommandLineOptions("--numProcs=4 -d=initialization"); getErrorString();',
                    f'buildModel({model},startTime=0,stopTime={stop},numberOfIntervals=1000,tolerance=1e-6,method="dassl",outputFormat="csv",fileNamePrefix="{name}",variableFilter="{"|".join(signals)}"); getErrorString();',
                ]) + '\n'
                (directory/"build.mos").write_text(mos)
                case["build"] = run([str(args.install/"bin/omc"), str(directory/"build.mos")],
                                    directory, directory/"build.log", env, 300)
                exe = directory/name
                if case["build"]["exit_code"] != 0 or not exe.exists():
                    raise ValueError("Build failed; inspect build.log")
            outputs = []
            case["runs"] = []
            for label, tolerance in zip(("base", "tight"), tolerances):
                out = directory/label
                out.mkdir()
                result = out/"result.csv"
                command = [str(exe), "-inputPath="+str(exe.parent), "-outputPath="+str(out),
                           "-r="+str(result), "-outputFormat=csv", "-startTime=0",
                           f"-stopTime={stop}", f"-stepSize={stop/1000}",
                           "-tolerance="+tolerance, "-lv=LOG_STATS"]
                run_result = run(command, out, out/"runtime.log", env, 90)
                case["runs"].append(run_result)
                if run_result["exit_code"] != 0 or "The simulation finished successfully" not in (out/"runtime.log").read_text():
                    raise ValueError("Simulation failed; inspect runtime.log")
                rows = read_result(result, stop, signals)
                run_result.update(rows=len(rows), all_values_finite=True,
                                  final_values={k: rows[-1][k] for k in ["time"]+signals})
                outputs.append(rows)
            case["comparison"] = compare(*outputs, stop, signals)
            case["status"] = "PASS" if case["comparison"]["pass"] else "CONSISTENCY_REVIEW_REQUIRED"
        except Exception as error:
            case["status"] = "FAIL"
            case["error"] = str(error)
        (args.root/"summary.json").write_text(json.dumps(report, indent=2)+'\n')
        print(name + ': ' + case["status"], flush=True)
    report["status"] = "PASS" if all(c["status"] == "PASS" for c in report["cases"]) else "REVIEW_REQUIRED"
    (args.root/"summary.json").write_text(json.dumps(report, indent=2)+'\n')
    print('Summary: '+str(args.root/"summary.json"), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
