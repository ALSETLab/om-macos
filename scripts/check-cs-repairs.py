#!/usr/bin/env python3
"""Repeat the accepted local Modelica-FMI simulations in a fresh result folder."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--runs", type=int, default=5)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    args.output.mkdir(parents=True, exist_ok=False)
    check = runpy.run_path(str(Path(__file__).with_name("check-cs-results.py")))["check"]
    report = {"status": "RUNNING", "root": str(args.root), "cases": {}}
    try:
        for case, model in [("decay", "TestDecay"), ("smibcs", "TestSMIBCS")]:
            work = args.root / ("accepted-" + case)
            checks = report["cases"][case] = []
            for n in range(1, args.runs + 1):
                result = args.output / f"{case}-{n}.csv"
                command = [str(work / model), "-r=" + str(result), "-lv=LOG_STATS"]
                with (args.output / f"{case}-{n}.log").open("w") as log:
                    process = subprocess.run(command, cwd=work, stdout=log,
                                             stderr=subprocess.STDOUT, timeout=60)
                if process.returncode:
                    raise RuntimeError(f"{model} exited {process.returncode}")
                comparison = check(result, args.reference if case == "smibcs" else None)
                comparison.update(command=command, exit=process.returncode)
                checks.append(comparison)
                if not comparison["pass"]:
                    raise RuntimeError(f"{model} exceeded the numerical limit")
        report["identical_within_each_case"] = {
            case: len({run["result_sha256"] for run in runs}) == 1
            for case, runs in report["cases"].items()}
        report["status"] = "PASS"
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps({k: v for k, v in report.items() if k != "cases"}, indent=2))


if __name__ == "__main__":
    main()
