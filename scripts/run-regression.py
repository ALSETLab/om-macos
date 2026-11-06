#!/usr/bin/env python3
"""Run the documented model/FMI acceptance with a selected pinned OpenIPSL version."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from modelica_profiles import OPENIPSL_PINS, validate_libraries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True, help="Accepted compiler and repaired runtime build root")
    parser.add_argument("--root", type=Path, required=True, help="New result directory")
    parser.add_argument("--libraries", type=Path, required=True)
    parser.add_argument("--openipsl-version", choices=OPENIPSL_PINS, default="3.2.0-dev")
    parser.add_argument("--suite", choices=["models", "fmi", "all"], default="all")
    parser.add_argument("--python", type=Path, help="Validated native FMPy Python; defaults to the recorded BASE layout")
    parser.add_argument("--install", type=Path)
    parser.add_argument("--me-install", type=Path)
    parser.add_argument("--modelica-fmi", type=Path)
    parser.add_argument("--app", type=Path)
    parser.add_argument("--packaged-toolchain", action="store_true", help="Use only INSTALL/bin and system tools, excluding Homebrew from PATH")
    parser.add_argument("--developer-dir", type=Path, default=Path("/Applications/Xcode.app/Contents/Developer"),
                        help="Explicit developer toolchain profile; default retains validated full Xcode")
    args = parser.parse_args()
    if not args.developer_dir.is_dir():
        parser.error("--developer-dir must identify an installed developer directory")
    base, root, libraries = args.base.resolve(), args.root.resolve(), args.libraries.resolve()
    if root.exists() or "Dropbox" in root.parts:
        parser.error("--root must be new and outside Dropbox")
    pins = validate_libraries(libraries, args.openipsl_version)
    prefix = (args.install or base/"install-gui-v1.27.2-apple-04").resolve()
    repaired = (args.me_install or base/"fmi-repair-rebuild-01/install-test").resolve()
    package = (args.modelica_fmi or base/"cs-repair-20261101-01/install-modelica-fmi/FMI").resolve()
    # Preserve the venv executable path: resolving its symlink bypasses pyvenv.cfg.
    python = (args.python or base/"fmi-acceptance-20261101-01/fmpy-venv/bin/python").expanduser().absolute()
    project = Path(__file__).resolve().parents[1]
    scripts = project/"scripts"
    env = dict(os.environ, OPENMODELICALIBRARY=str(libraries), DEVELOPER_DIR=str(args.developer_dir.resolve()))
    env["PYTHONDONTWRITEBYTECODE"] = "1"  # Keep signed packaged Python bindings immutable.
    env["PATH"] = "/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
    if args.packaged_toolchain:
        env["OM_VALIDATION_PATH"] = str(prefix/"bin")+":/usr/bin:/bin:/usr/sbin:/sbin"
        env["PATH"] = env["OM_VALIDATION_PATH"]
        env["CMAKE_GENERATOR"] = "Ninja"
    common = ["--libraries", libraries, "--openipsl-version", args.openipsl_version]
    root.mkdir(parents=True)
    report = {"status": "RUNNING", "suite": args.suite, "library_metadata": pins, "stages": [],
              "python": str(python), "validation_environment": {key: env.get(key) for key in ["PATH", "DEVELOPER_DIR", "CMAKE_GENERATOR", "PYTHONDONTWRITEBYTECODE"]},
              "scope": "Existing documented numerical acceptance only; no compiler rebuild, GUI check or new stress research"}

    def run(name, command, summary):
        command = list(map(str, command))
        start = time.monotonic()
        stage = {"name": name, "command": command, "summary": str(summary)}
        report["stages"].append(stage)
        try:
            with (root/(name+".log")).open("w") as log:
                result = subprocess.run(command, cwd=project, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=900)
            stage["exit"] = result.returncode
            if result.returncode:
                raise RuntimeError(f"{name} failed; inspect {root/(name+'.log')}")
            status = json.loads(summary.read_text())["status"]
            stage["status"] = status
            if status != "PASS":
                raise ValueError(f"{name}: {status}")
            print(name+": PASS", flush=True)
        finally:
            stage["seconds"] = round(time.monotonic()-start, 3)
            (root/"summary.json").write_text(json.dumps(report, indent=2)+"\n")

    try:
        if args.suite in ("models", "all"):
            run("models", [sys.executable, scripts/"check-openipsl.py", "--root", root/"models", "--install", prefix, *common], root/"models/summary.json")
        if args.suite in ("fmi", "all"):
            export = root/"me-export"
            reference = export/"native/result.csv"
            run("me-export", [python, scripts/"run-fmi-validation.py", "--root", export, "--install", prefix, *common], export/"summary.json")
            run("me-import", [python, scripts/"check-fmi-repairs.py", "--install", repaired, "--fmu", export/"export/OpenIPSL_SMIB_FMU.fmu", "--native", reference, "--output-directory", root/"me-import"], root/"me-import/summary.json")
            run("cs-build", [python, scripts/"build-cs-controls.py", "--root", root/"cs-controls", "--install", prefix, "--modelica-fmi", package, *common], root/"cs-controls/summary.json")
            run("cs-repeat", [python, scripts/"check-cs-repairs.py", "--root", root/"cs-controls", "--reference", reference, "--output", root/"cs-repeat"], root/"cs-repeat/summary.json")
            run("cs-only", [python, scripts/"run-cs-only-acceptance.py", "--base", base, "--install", prefix, "--modelica-fmi", package, "--root", root/"cs-only", "--reference", reference, *common], root/"cs-only/summary.json")
            app_args = ["--app", args.app.resolve()] if args.app else []
            run("coupled", [python, scripts/"run-coupled-cs.py", "--base", base, "--install", prefix, "--modelica-fmi", package, *app_args, "--root", root/"coupled", "--restart-input-solver"], root/"coupled/summary.json")
        report["status"] = "PASS"
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        (root/"summary.json").write_text(json.dumps(report, indent=2)+"\n")
        print(report["status"]+": "+str(root/"summary.json"), flush=True)


if __name__ == "__main__":
    main()
