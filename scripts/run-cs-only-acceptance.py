#!/usr/bin/env python3
"""Export and validate the SMIB CS-only state-selection workaround in a fresh root."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from modelica_profiles import OPENIPSL_PINS, render_fixture, validate_libraries

PROJECT = Path(__file__).resolve().parents[1]
SIGNALS = ["voltage", "rotorAngle", "speed"]


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def fmpy_worker(fmu, output):
    import fmpy
    from fmpy.validation import validate_fmu
    issues = validate_fmu(str(fmu))
    if issues:
        raise ValueError(issues)
    values = fmpy.simulate_fmu(str(fmu), fmi_type="CoSimulation", start_time=0,
                              stop_time=10, output_interval=.001, step_size=.001,
                              relative_tolerance=1e-8, output=SIGNALS, timeout=45)
    with output.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(values.dtype.names)
        writer.writerows(values)


def derivative_worker(fmu, output):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    description = fmpy.read_model_description(str(fmu))
    variables = {v.name: v.valueReference for v in description.modelVariables}
    references = [variables[name] for name in SIGNALS]
    observations = []
    with tempfile.TemporaryDirectory(prefix="smib-cs-derivatives-") as directory:
        fmpy.extract(str(fmu), unzipdir=directory)
        slave = FMU2Slave(guid=description.guid, unzipDirectory=directory,
                         modelIdentifier=description.coSimulation.modelIdentifier,
                         instanceName="derivative-check")
        slave.instantiate()
        try:
            slave.setupExperiment(startTime=0, stopTime=10, tolerance=1e-8)
            slave.enterInitializationMode()
            slave.exitInitializationMode()
            time = 0.0
            h = 1e-4
            for target in [.1, .25, .75, 1., 2., 5., 9.]:
                while target - h - time > 1e-12:
                    step = min(.001, target - h - time)
                    slave.doStep(currentCommunicationPoint=time, communicationStepSize=step)
                    time += step
                before = slave.getReal(references)
                slave.doStep(currentCommunicationPoint=time, communicationStepSize=h)
                time += h
                middle = slave.getReal(references)
                derivatives = slave.getRealOutputDerivatives(references, [1, 1, 1])
                w_b = 2*math.pi*slave.getReal([variables["G1.machine.fn"]])[0]
                slave.doStep(currentCommunicationPoint=time, communicationStepSize=h)
                time += h
                after = slave.getReal(references)
                finite_difference = [(b-a)/(2*h) for a, b in zip(before, after)]
                errors = [abs(a-b) for a, b in zip(derivatives, finite_difference)]
                limits = [1e-4 + 1e-3*abs(v) for v in finite_difference]
                angle_error = abs(derivatives[1] - w_b*(middle[2]-1))
                finite = all(math.isfinite(v) for v in before+middle+after+derivatives)
                observations.append({"time": target, "derivatives": dict(zip(SIGNALS, derivatives)),
                    "central_difference": dict(zip(SIGNALS, finite_difference)),
                    "absolute_errors": dict(zip(SIGNALS, errors)),
                    "absolute_limits": dict(zip(SIGNALS, limits)),
                    "rotor_angle_equation_error": angle_error,
                    "pass": finite and angle_error <= 1e-10 and all(e <= lim for e, lim in zip(errors, limits))})
            slave.terminate()
        finally:
            slave.freeInstance()
    report = {"pass": all(x["pass"] for x in observations), "points": observations,
              "h": h, "criterion": "central difference max error <= 1e-4 + 1e-3*abs(reference); rotor angle derivative identity error <= 1e-10",
              "scope": "First derivatives at seven smooth times; fault discontinuities and input interpolation are not tested."}
    save(output, report)
    if not report["pass"]:
        raise ValueError("Output derivative screening failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--base", type=Path, default=Path.home()/"Developer/om-macos-build")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--libraries", type=Path, help="Defaults to BASE/libraries")
    parser.add_argument("--openipsl-version", choices=OPENIPSL_PINS, default="3.2.0-dev")
    parser.add_argument("--install", type=Path)
    parser.add_argument("--modelica-fmi", type=Path)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    root, base = args.root.resolve(), args.base.resolve()
    prefix = (args.install or base/"install-gui-v1.27.2-apple-04").resolve()
    package = (args.modelica_fmi or base/"cs-repair-20261101-01/install-modelica-fmi/FMI").resolve()
    reference = (args.reference or base/"fmi-acceptance-20261101-01/final/native/result.csv").resolve()
    libraries = (args.libraries or base/"libraries").expanduser().resolve()
    pins = validate_libraries(libraries, args.openipsl_version)
    root.mkdir(parents=True, exist_ok=False)
    env = os.environ.copy()
    env["OPENMODELICAHOME"] = str(prefix)
    env["OPENMODELICALIBRARY"] = str(libraries)
    env["PATH"] = os.environ.get("OM_VALIDATION_PATH", "/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:" + env["PATH"])
    report = {"status": "RUNNING", "root": str(root), "commands": [], "runs": {}, "library_metadata": pins}

    def execute(command, cwd, log, timeout=180):
        with log.open("w") as f:
            result = subprocess.run(command, cwd=cwd, env=env, stdout=f,
                                    stderr=subprocess.STDOUT, timeout=timeout)
        report["commands"].append({"argv": command, "cwd": str(cwd), "log": str(log), "exit": result.returncode})
        if result.returncode:
            raise RuntimeError(f"Command failed ({result.returncode}); see {log}")

    try:
        export = root/"export"
        export.mkdir()
        source = PROJECT/"models/OpenIPSL_SMIB_CS_FMU.mo"
        report["fixture"] = render_fixture(source, export/source.name, args.openipsl_version)
        (export/"export.mos").write_text('''loadModel(Modelica,{"4.0.0"}); getErrorString();
loadModel(OpenIPSL,{"OPENIPSL_VERSION"}); getErrorString();
loadFile("OpenIPSL_SMIB_CS_FMU.mo"); getErrorString();
setCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();
buildModelFMU(OpenIPSL_SMIB_CS_FMU,version="2.0",fmuType="cs",fileNamePrefix="SMIB_CS_ONLY",platforms={"static"}); getErrorString();
'''.replace('OPENIPSL_VERSION', args.openipsl_version))
        execute([str(prefix/"bin/omc"), "export.mos"], export, export/"export.log")
        original, compatible = export/"SMIB_CS_ONLY.fmu", root/"SMIB_CS_ONLY_ARM64.fmu"
        with zipfile.ZipFile(original) as z:
            xml = ET.fromstring(z.read("modelDescription.xml"))
            variables = list(xml.find("ModelVariables"))
            states = [variables[int(variables[int(d.attrib["index"])-1].find("Real").attrib["derivative"])-1].attrib["name"]
                      for d in xml.find("ModelStructure/Derivatives")]
            if xml.find("ModelExchange") is not None or xml.find("CoSimulation") is None:
                raise ValueError("Expected CS-only FMU")
            if any("STATESET" in s for s in states):
                raise ValueError("Dynamic state set remains")
            report["fmu_structure"] = {"states": states, "co_simulation": xml.find("CoSimulation").attrib,
                                       "model_exchange_present": False, "guid": xml.attrib["guid"]}
        package_fmu = runpy.run_path(str(PROJECT/"scripts/prepare-arm64-fmu.py"))["prepare"]
        report["packaging"] = package_fmu(original, compatible)
        imported = root/"import"
        imported.mkdir()
        execute([str(package/"Resources/Library/darwin64/modelica-fmi"), str(compatible),
                 str(imported/"ImportedSMIBCSOnly.mo")], imported, imported/"import.log")
        (imported/"TestSMIBCSOnly.mo").write_text('''within ;
model TestSMIBCSOnly
  extends ImportedSMIBCSOnly(communicationStepSize=0.001,tolerance=1e-8);
  annotation(experiment(StartTime=0,StopTime=10,Interval=0.001,Tolerance=1e-8));
end TestSMIBCSOnly;
''')
        (imported/"build.mos").write_text(f'''loadModel(Modelica,{{"4.0.0"}}); getErrorString();
loadFile("{package}/package.mo"); getErrorString();
loadFile("ImportedSMIBCSOnly.mo"); loadFile("TestSMIBCSOnly.mo"); getErrorString();
setCommandLineOptions("--numProcs=4");
buildModel(TestSMIBCSOnly,startTime=0,stopTime=10,numberOfIntervals=10000,tolerance=1e-8,method="dassl",outputFormat="csv",variableFilter="voltage|rotorAngle|speed"); getErrorString();
''')
        execute([str(prefix/"bin/omc"), "build.mos"], imported, imported/"build.log")
        check = runpy.run_path(str(PROJECT/"scripts/check-cs-results.py"))["check"]
        for host in ["fmpy", "modelica-fmi"]:
            report["runs"][host] = []
            for n in range(1, args.runs+1):
                result = root/f"{host}-{n}.csv"
                command = ([sys.executable, str(Path(__file__).resolve()), "--worker-fmpy", str(compatible), str(result)]
                           if host == "fmpy" else [str(imported/"TestSMIBCSOnly"), "-r="+str(result), "-lv=LOG_STATS"])
                execute(command, imported, root/f"{host}-{n}.log", timeout=60)
                comparison = check(result, reference)
                report["runs"][host].append(comparison)
                if not comparison["pass"]:
                    raise ValueError(f"{host} numerical comparison failed")
        report["identical_within_each_host"] = {k: len({x["result_sha256"] for x in v}) == 1 for k, v in report["runs"].items()}
        execute([sys.executable, str(Path(__file__).resolve()), "--worker-derivatives", str(compatible),
                 str(root/"output-derivatives.json")], root, root/"output-derivatives.log", timeout=60)
        report["output_derivatives"] = json.loads((root/"output-derivatives.json").read_text())
        report["source_sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
        report["reference_sha256"] = hashlib.sha256(reference.read_bytes()).hexdigest()
        report["linked_libraries"] = subprocess.check_output(["otool", "-L", str(imported/"TestSMIBCSOnly")], text=True)
        report["status"] = "PASS"
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        save(root/"summary.json", report)
        print(json.dumps({k: v for k, v in report.items() if k in ["status", "error", "root", "identical_within_each_host"]}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--worker-fmpy":
        fmpy_worker(Path(sys.argv[2]), Path(sys.argv[3]))
    elif len(sys.argv) == 4 and sys.argv[1] == "--worker-derivatives":
        derivative_worker(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        main()
