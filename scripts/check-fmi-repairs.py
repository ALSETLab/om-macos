#!/usr/bin/env python3
"""Repeat the scoped FMI 2 ME importer/OMSimulator acceptance in a fresh folder.

Run with the existing FMPy venv Python. This does not install packages or modify
the selected prefix. It imports/builds SMIB, executes it repeatedly, and checks
three signals against the native result. Co-Simulation is a separate trial.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("install", "fmu", "native", "output-directory"):
        parser.add_argument("--" + flag, type=Path, required=True)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    if args.repeats < 2:
        parser.error("--repeats must be at least 2")
    scripts = Path(__file__).resolve().parent
    check = runpy.run_path(str(scripts / "check-fmu-fmpy.py"))
    reference = check["read_csv"](args.native)
    install, fmu = args.install.resolve(), args.fmu.resolve()
    directory = args.output_directory.resolve()
    directory.mkdir(parents=True, exist_ok=False)
    me = directory / "model-exchange"
    me.mkdir()
    env = dict(os.environ, OPENMODELICAHOME=str(install),
               PATH=os.environ.get("OM_VALIDATION_PATH", "/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"))
    report = {"status": "RUNNING", "install": str(install), "fmu": str(fmu),
              "fmu_sha256": hashlib.sha256(fmu.read_bytes()).hexdigest(),
              "native": str(args.native.resolve()), "commands": [], "results": []}

    def run(name, command, cwd, timeout):
        started = time.monotonic()
        with (directory / (name + ".log")).open("w") as log:
            try:
                result = subprocess.run(command, cwd=cwd, env=env, stdout=log,
                                        stderr=subprocess.STDOUT, timeout=timeout)
            except subprocess.TimeoutExpired:
                report["commands"].append({"name": name, "command": command,
                                           "timeout_seconds": timeout})
                raise
        report["commands"].append({"name": name, "command": command,
                                   "exit_code": result.returncode,
                                   "seconds": round(time.monotonic() - started, 3)})
        if result.returncode != 0:
            raise RuntimeError(f"{name} failed with exit {result.returncode}; see log")

    def compare(name, path):
        rows = check["read_csv"](path)
        result = check["compare"](reference, rows)
        report["results"].append({"name": name, "file": str(path), "rows": len(rows),
                                  "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                                  "comparison": result})
        if not result["pass"]:
            raise RuntimeError(f"{name} numerical comparison failed")

    try:
        # JSON escaping also produces valid Modelica string literals for these paths.
        quoted = lambda path: json.dumps(str(path))
        (me / "import.mos").write_text(
            'loadModel(Modelica,{"4.0.0"}); getErrorString();\n'
            'setCommandLineOptions("--numProcs=4 --allowNonStandardModelica=reinitInAlgorithms");\n'
            f'f := importFMU({quoted(fmu)},workdir={quoted(me)},fullPath=true,modelName=ImportedSMIB); getErrorString();\n'
            'loadFile(f); getErrorString();\n'
            'buildModel(ImportedSMIB,startTime=0,stopTime=10,numberOfIntervals=10000,'
            'tolerance=1e-8,method="dassl",outputFormat="csv",fileNamePrefix="SMIB_imported",'
            'variableFilter="voltage|rotorAngle|speed"); getErrorString();\n')
        run("build", [str(install / "bin/omc"), "import.mos"], me, 180)
        executable = me / "SMIB_imported"
        if not executable.is_file():
            raise RuntimeError("omc did not produce an executable; inspect build.log")
        for index in range(args.repeats):
            output = me / f"result{index}.csv"
            run(f"me-{index}", [str(executable), "-lv=LOG_STATS,LOG_EVENTS", "-r=" + str(output)], me, 90)
            compare(f"me-{index}", output)
        run("oms", [sys.executable, str(scripts / "run-fmi-host.py"),
                    "--install", str(install), "--fmu", str(fmu),
                    "--output-directory", str(directory / "oms")], directory, 90)
        compare("oms", directory / "oms/result.csv")
        report["status"] = "PASS"
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        (directory / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps({"status": report["status"], "directory": str(directory)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
