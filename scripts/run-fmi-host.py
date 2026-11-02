#!/usr/bin/env python3
"""Run the SMIB ME FMU with an explicitly selected OMSimulator installation.

The original profile04 host selects linux32 and aborts on this Mac. The isolated
fmi-repair installation fixes platform detection and the Python getTime ABI.
Use check-fmi-repairs.py to include the numerical comparison in acceptance.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import platform
import sys
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--install", type=Path, required=True)
    parser.add_argument("--fmu", type=Path, required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    parser.add_argument("--tolerance", type=float, default=1e-8)
    parser.add_argument("--stop", type=float, default=10)
    parser.add_argument("--step", type=float, default=0.001)
    args = parser.parse_args()
    directory = args.output_directory.resolve()
    directory.mkdir(parents=True, exist_ok=False)
    temporary = directory/"temporary"
    temporary.mkdir()
    sys.path.insert(0, str(args.install.resolve()/"lib/omc"))
    from OMSimulator import OMSimulator
    oms = OMSimulator()
    calls = []

    def check(name, status):
        if status != oms.status_ok:
            raise RuntimeError(f"{name} returned FMI host status {status}")

    def call(name, *values):
        status = getattr(oms, name)(*values)
        calls.append({"operation": name, "arguments": values, "status": status})
        check(name, status)

    report = {"status": "RUNNING", "host": oms.getVersion(),
              "host_library": str(args.install/"lib/omc/libOMSimulator.dylib"),
              "python": sys.version, "architecture": platform.machine(),
              "fmu": str(args.fmu.resolve()),
              "fmu_sha256": hashlib.sha256(args.fmu.read_bytes()).hexdigest(),
              "solver": "CVODE", "relative_tolerance": args.tolerance,
              "absolute_tolerance": args.tolerance/100,
              "output_step": args.step, "stop_time": args.stop, "calls": calls}
    start = time.monotonic()
    try:
        call("setTempDirectory", str(temporary))
        call("newModel", "smib")
        call("addSystem", "smib.root", oms.system_sc)
        call("setSolver", "smib.root", oms.solver_sc_cvode)
        call("addSubModel", "smib.root.plant", str(args.fmu.resolve()))
        call("setStartTime", "smib", 0)
        call("setStopTime", "smib", args.stop)
        call("setTolerance", "smib.root", args.tolerance/100, args.tolerance)
        call("setVariableStepSize", "smib.root", 1e-6, 1e-12, args.step)
        call("setResultFile", "smib", "")
        call("export", "smib", str(directory/"SMIB_FMI.ssp"))
        call("instantiate", "smib")
        call("initialize", "smib")
        signals = ["voltage", "rotorAngle", "speed"]
        count = round(args.stop/args.step)
        with (directory/"result.csv").open("w", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(["time"]+signals)
            for index in range(count+1):
                requested_time = index*args.step
                if index:
                    check("stepUntil", oms.stepUntil("smib", requested_time))
                actual_time, status = oms.getTime("smib")
                check("getTime", status)
                if abs(actual_time-requested_time) > 1e-9:
                    raise RuntimeError(f"Time mismatch {actual_time} != {requested_time}")
                values = []
                for signal in signals:
                    value, status = oms.getReal("smib.root.plant."+signal)
                    check("getReal "+signal, status)
                    if not math.isfinite(value):
                        raise RuntimeError("Non-finite "+signal)
                    values.append(value)
                writer.writerow([actual_time]+values)
        report.update(status="PASS", rows=count+1, all_values_finite=True,
                      final_values=dict(zip(["time"]+signals, [actual_time]+values)))
        call("terminate", "smib")
        call("delete", "smib")
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        report["seconds"] = round(time.monotonic()-start, 3)
        (directory/"summary.json").write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps({k:v for k,v in report.items() if k != "calls"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
