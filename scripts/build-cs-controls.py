#!/usr/bin/env python3
"""Regenerate the accepted decay/dual-SMIB CS controls without rebuilding the importer."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from modelica_profiles import OPENIPSL_PINS, render_fixture, validate_libraries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--install", type=Path, required=True)
    parser.add_argument("--modelica-fmi", type=Path, required=True)
    parser.add_argument("--libraries", type=Path, required=True)
    parser.add_argument("--openipsl-version", choices=OPENIPSL_PINS, default="3.2.0-dev")
    args = parser.parse_args()
    root, prefix, package = args.root.resolve(), args.install.resolve(), args.modelica_fmi.resolve()
    libraries = args.libraries.resolve()
    pins = validate_libraries(libraries, args.openipsl_version)
    project = Path(__file__).resolve().parents[1]
    root.mkdir(parents=True, exist_ok=False)
    report = {"status": "RUNNING", "library_metadata": pins, "commands": [], "fixtures": {}}
    env = dict(os.environ, OPENMODELICAHOME=str(prefix), OPENMODELICALIBRARY=str(libraries))
    env["PATH"] = os.environ.get("OM_VALIDATION_PATH", "/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:"+env["PATH"])

    def run(command, cwd, label):
        command = list(map(str, command))
        with (cwd/(label+".log")).open("w") as log:
            result = subprocess.run(command, cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=180)
        report["commands"].append({"argv": command, "cwd": str(cwd), "exit": result.returncode})
        if result.returncode:
            raise RuntimeError(f"{label} failed; see {cwd}")

    try:
        for case, model, interface, fmu_name, imported, test, stop, intervals, outputs in [
            ("decay", "DecayCS", "cs", "DecayCS", "ImportedDecay", "TestDecay", 1, 1000, "x"),
            ("smibcs", "OpenIPSL_SMIB_FMU", "me_cs", "SMIB_DUAL", "ImportedSMIBCS", "TestSMIBCS", 10, 10000, "voltage|rotorAngle|speed"),
        ]:
            export = root/(case+"-export")
            export.mkdir()
            report["fixtures"][model] = render_fixture(project/"models"/(model+".mo"), export/(model+".mo"), args.openipsl_version)
            load_ipsl = f'loadModel(OpenIPSL,{{"{args.openipsl_version}"}}); getErrorString();\n' if case == "smibcs" else ""
            (export/"export.mos").write_text('loadModel(Modelica,{"4.0.0"}); getErrorString();\n'+load_ipsl+f'''loadFile("{model}.mo"); getErrorString();
setCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();
buildModelFMU({model},version="2.0",fmuType="{interface}",fileNamePrefix="{fmu_name}",platforms={{"static"}}); getErrorString();
''')
            run([prefix/"bin/omc", "export.mos"], export, "export")
            fmu, compatible = export/(fmu_name+".fmu"), root/(fmu_name+"_ARM64.fmu")
            run([sys.executable, project/"scripts/prepare-arm64-fmu.py", fmu, compatible, "--report", root/(case+"-packaging.json")], export, "packaging")
            work = root/("accepted-"+case)
            work.mkdir()
            run([package/"Resources/Library/darwin64/modelica-fmi", compatible, work/(imported+".mo")], work, "import")
            if case == "decay":
                render_fixture(project/"models/TestDecay.mo", work/(test+".mo"), args.openipsl_version)
            else:
                (work/(test+".mo")).write_text(f'''within ;
model {test}
  extends {imported}(communicationStepSize=0.001,tolerance=1e-8);
  annotation(experiment(StartTime=0,StopTime=10,Interval=0.001,Tolerance=1e-8));
end {test};
''')
            (work/"build.mos").write_text(f'''loadModel(Modelica,{{"4.0.0"}}); getErrorString();
loadFile("{package}/package.mo"); getErrorString();
setCommandLineOptions("--numProcs=4");
loadFile("{imported}.mo"); loadFile("{test}.mo"); getErrorString();
buildModel({test},startTime=0,stopTime={stop},numberOfIntervals={intervals},tolerance=1e-8,method="dassl",outputFormat="csv",variableFilter="{outputs}"); getErrorString();
''')
            run([prefix/"bin/omc", "build.mos"], work, "build")
            links = subprocess.check_output(["/usr/bin/otool", "-L", str(work/test)], text=True)
            (work/"linkage.txt").write_text(links)
            if str(package/"Resources/Library/darwin64/libModelicaFMI.dylib") not in links:
                load = subprocess.check_output(["/usr/bin/otool", "-l", str(work/test)], text=True)
                runtime_alias = prefix/'lib/omc/libModelicaFMI.dylib'
                expected_library = package/'Resources/Library/darwin64/libModelicaFMI.dylib'
                alias_matches = runtime_alias.is_file() and runtime_alias.read_bytes() == expected_library.read_bytes()
                selected_path = str(package/"Resources/Library/darwin64") in load or (alias_matches and str(prefix/'lib') in load)
                if "@rpath/libModelicaFMI.dylib" not in links or not selected_path:
                    raise ValueError("Simulator did not link to the selected repaired library")
        library = package/"Resources/Library/darwin64/libModelicaFMI.dylib"
        report.update(status="PASS", importer_library_sha256=hashlib.sha256(library.read_bytes()).hexdigest(),
                      scope="Fresh exports/imports/build/link checks; numerical repetition is a separate stage")
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        (root/"summary.json").write_text(json.dumps(report, indent=2)+"\n")
        print(report["status"], flush=True)


if __name__ == "__main__":
    main()
