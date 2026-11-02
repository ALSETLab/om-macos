#!/usr/bin/env python3
"""Export SMIB, run native and independent FMI simulations, and compare.

Run with the isolated FMPy Python; --root must be new and outside Dropbox.
No installation, global configuration changes, or GUI interaction.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import runpy
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--install", type=Path, required=True)
    parser.add_argument("--libraries", type=Path, default=Path.home()/".openmodelica/libraries",
                        help="Directory containing the pinned Modelica package installations")
    parser.add_argument("--check-omc-import", action="store_true",
                        help="Also run the known-unreliable OpenModelica re-import diagnostic")
    args = parser.parse_args()
    root, install = args.root.expanduser().resolve(), args.install.expanduser().resolve()
    project = Path(__file__).resolve().parents[1]
    import fmpy
    if platform.machine() != "arm64" or fmpy.__version__ != "0.3.32":
        parser.error("This recipe requires native ARM64 Python and FMPy 0.3.32")
    if root.exists() or "Dropbox" in root.parts:
        parser.error("--root must be a fresh directory outside Dropbox")
    omc = install/"bin/omc"
    if not omc.is_file():
        parser.error("--install must contain bin/omc")
    libraries = args.libraries.expanduser().resolve()
    expected = {
        "OpenIPSL 3.2.0-dev": "9a595ebfe42696650108dbaa47b112cf7afb24e1",
        "Modelica 4.0.0+maint.om": "bbdadca3e90d73e42b9c86e184e8a5fb2a8120a8",
    }
    pins = {}
    for name, sha in expected.items():
        pins[name] = json.loads((libraries/name/"openmodelica.metadata.json").read_text())
        if pins[name]["sha"] != sha:
            parser.error(f"Library revision changed: {name}; rebaseline explicitly")
    root.mkdir(parents=True)
    export, native = root/"export", root/"native"
    export.mkdir()
    native.mkdir()
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["PATH"] = "/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
    env["OPENMODELICAHOME"] = str(install)
    env["OPENMODELICALIBRARY"] = str(libraries)
    report = {"status": "RUNNING", "root": str(root), "install": str(install),
              "library_directory": str(libraries), "library_metadata": pins, "steps": [], "recipe_sha256": {}}

    def run(label, command, directory, timeout):
        command = [str(part) for part in command]
        begin = time.monotonic()
        step = {"label": label, "command": command, "cwd": str(directory)}
        report["steps"].append(step)
        with (root/(label+".log")).open("w") as log:
            try:
                result = subprocess.run(command, cwd=directory, env=env,
                                        stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
                step["exit_code"] = result.returncode
                if result.returncode:
                    raise RuntimeError(f"{label} exited {result.returncode}; see {label}.log")
            finally:
                step["seconds"] = round(time.monotonic()-begin, 3)
        print(f"{label}: PASS ({step['seconds']} s)", flush=True)

    try:
        for name in ("OpenIPSL_SMIB_FMU.mo", "fmi-export.mos"):
            shutil.copy2(project/"models"/name, export/name)
        for path in (project/"models/OpenIPSL_SMIB_FMU.mo", project/"models/fmi-export.mos",
                     Path(__file__).resolve(), project/"scripts/check-fmu-fmpy.py"):
            report["recipe_sha256"][str(path.relative_to(project))] = hashlib.sha256(path.read_bytes()).hexdigest()
        run("compiler-version", [omc, "--version"], export, 15)
        run("export", [omc, "fmi-export.mos"], export, 180)
        executable, fmu = export/"SMIB_native", export/"OpenIPSL_SMIB_FMU.fmu"
        if not executable.is_file() or not fmu.is_file():
            raise RuntimeError("OMC returned without creating both required artifacts")
        report["fmu_sha256"] = hashlib.sha256(fmu.read_bytes()).hexdigest()
        with zipfile.ZipFile(fmu) as archive:
            xml = ET.fromstring(archive.read("modelDescription.xml"))
            binary_path = "binaries/darwin64/OpenIPSL_SMIB_FMU.dylib"
            binary = root/"audit"/"OpenIPSL_SMIB_FMU.dylib"
            binary.parent.mkdir()
            binary.write_bytes(archive.read(binary_path))
            report["fmu"] = {"path": str(fmu), "bytes": fmu.stat().st_size,
                             "entries": len(archive.namelist()), "binary_path": binary_path,
                             "description": xml.attrib, "model_exchange": xml.find("ModelExchange").attrib,
                             "default_experiment": xml.find("DefaultExperiment").attrib,
                             "outputs": [v.attrib for v in xml.find("ModelVariables") if v.get("causality") == "output"]}
            if xml.get("fmiVersion") != "2.0" or xml.find("CoSimulation") is not None:
                raise RuntimeError("Unexpected FMI interface")
        for label, command in (
            ("architecture", ["/usr/bin/file", binary]),
            ("dependencies", ["/usr/bin/otool", "-L", binary]),
            ("deployment", ["/usr/bin/xcrun", "vtool", "-show-build", binary]),
        ):
            run(label, command, root, 30)
            report[label] = (root/(label+".log")).read_text()
        if "arm64" not in report["architecture"]:
            raise RuntimeError("FMU is not ARM64")
        run("native", [executable, f"-inputPath={export}", f"-outputPath={native}",
                       f"-r={native/'result.csv'}", "-lv=LOG_STATS,LOG_EVENTS"], native, 60)
        run("fmpy", [sys.executable, project/"scripts/check-fmu-fmpy.py",
                     "--fmu", fmu, "--native", native/"result.csv",
                     "--output-directory", root/"fmpy"], root, 120)
        report["independent_runtime"] = json.loads((root/"fmpy/summary.json").read_text())
        if report["independent_runtime"]["status"] != "PASS":
            raise RuntimeError("Independent-runtime check failed")
        report["acceptance_scope"] = "FMI 2.0 Model Exchange export and independent FMPy execution"
        report["roundtrip"] = {"status": "NOT_RUN", "note": "Known event-iteration failure; use --check-omc-import to diagnose"}
        if args.check_omc_import:
            report["roundtrip"] = {"status": "RUNNING"}
            imported = root/"omc-import"
            imported.mkdir()
            # Settings are local to this compiler process and simulation executable.
            import_script = '\n'.join([
                'loadModel(Modelica,{"4.0.0"}); getErrorString();',
                'setCommandLineOptions("--numProcs=4 --allowNonStandardModelica=reinitInAlgorithms"); getErrorString();',
                'setLinkerFlags(getLinkerFlags()+" -lz"); getLinkerFlags();',
                f'f := importFMU({json.dumps(str(fmu))},workdir={json.dumps(str(imported))},fullPath=true,modelName=ImportedSMIB); getErrorString();',
                'loadFile(f); getErrorString();',
                'buildModel(ImportedSMIB,startTime=0,stopTime=10,numberOfIntervals=10000,tolerance=1e-8,method="dassl",outputFormat="csv",fileNamePrefix="SMIB_imported",variableFilter="voltage|rotorAngle|speed"); getErrorString();',
            ])+'\n'
            (imported/"import.mos").write_text(import_script)
            run("import-build", [omc, "import.mos"], imported, 120)
            imported_executable = imported/"SMIB_imported"
            if not imported_executable.is_file():
                raise RuntimeError("OMC returned without building the imported model")
            run("import-runtime", [imported_executable, "-mei=100",
                                   f"-inputPath={imported}", f"-outputPath={imported}",
                                   f"-r={imported/'result.csv'}", "-lv=LOG_STATS,LOG_EVENTS"], imported, 60)
            comparison = runpy.run_path(str(project/"scripts/check-fmu-fmpy.py"))
            report["roundtrip"] = comparison["compare"](
                comparison["read_csv"](native/"result.csv"),
                comparison["read_csv"](imported/"result.csv"))
            report["roundtrip"].update(status="PASS" if report["roundtrip"]["pass"] else "FAIL",
                                        linker_addition="-lz", max_event_iterations=100,
                                        solver="dassl", tolerance=1e-8)
            if not report["roundtrip"]["pass"]:
                raise RuntimeError("Re-imported model comparison exceeded screening limit")
        report["status"] = "PASS"
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        if report.get("roundtrip", {}).get("status") == "RUNNING":
            report["roundtrip"].update(status="FAIL", error=str(error))
        raise
    finally:
        (root/"summary.json").write_text(json.dumps(report, indent=2)+'\n')
        print(f"{report['status']}: {root/'summary.json'}", flush=True)


if __name__ == "__main__":
    main()
