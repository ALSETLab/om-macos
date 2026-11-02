#!/usr/bin/env python3
"""Build the scoped FMI fixes in a new local prefix using the existing v1.27.2 tree.

Requires the already configured profile04 source/build and Mac toolchain.
Does not install dependencies or change the accepted prefix. See the recipe
for source pins and the deliberately limited acceptance scope.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    args = parser.parse_args()
    base = args.base.resolve()
    source = base / "source-gui-v1.27.2"
    accepted = base / "install-gui-v1.27.2-apple-04"
    oldbuild = base / "build-gui-v1.27.2-apple-04"
    patches = Path(__file__).resolve().parents[1] / "patches"
    root = args.output_directory.resolve()
    if not (oldbuild / "OMCompiler/3rdParty/zlib/libzlib.a").is_file():
        parser.error("the completed profile04 build, including static zlib, is required")
    root.mkdir(parents=True, exist_ok=False)
    report = {"status": "RUNNING", "commands": [], "base": str(base),
              "source_commit": subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()}
    if report["source_commit"] != "4f2b2b1d9475214ff7fdcf234133226e426c3fb9":
        raise RuntimeError("unexpected OpenModelica source pin")
    env = dict(os.environ, PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin")

    def run(name, command, cwd=root, timeout=240):
        start = time.monotonic()
        with (root / (name + ".log")).open("w") as log:
            result = subprocess.run([str(x) for x in command], cwd=cwd, env=env,
                                    stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
        report["commands"].append({"name": name, "command": [str(x) for x in command],
                                   "cwd": str(cwd), "exit_code": result.returncode,
                                   "seconds": round(time.monotonic()-start, 3)})
        if result.returncode:
            raise RuntimeError(f"{name} failed; see {name}.log")

    try:
        prefix = root / "install-test"
        shutil.copytree(accepted, prefix, symlinks=True)
        oms = root / "source-oms"
        shutil.copytree(source / "OMSimulator", oms, symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "__pycache__"))
        run("patch-loader", ["/usr/bin/patch", "-p1", "-i", patches / "oms-fmi4c-apple-arm64.patch"], oms)
        (oms / "version.txt").write_text("v2.1.3.post17-g81bd489-arm64fix1\n")
        run("oms-configure", ["/opt/homebrew/bin/cmake", "-S", oms, "-B", root / "build-oms", "-G", "Ninja",
            "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_OSX_ARCHITECTURES=arm64",
            "-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2", "-DCMAKE_POLICY_VERSION_MINIMUM=3.5",
            "-DCMAKE_INSTALL_PREFIX=" + str(root / "install-oms"),
            "-DCMAKE_C_COMPILER=/usr/bin/clang", "-DCMAKE_CXX_COMPILER=/usr/bin/clang++",
            "-DOM_OMS_ENABLE_TESTSUITE=OFF", "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON",
            "-DCMAKE_C_COMPILER_LAUNCHER=", "-DCMAKE_CXX_COMPILER_LAUNCHER="])
        run("oms-build", ["/opt/homebrew/bin/cmake", "--build", root / "build-oms", "--target", "OMSimulatorLib", "-j4"])
        shutil.copy2(root / "build-oms/src/OMSimulatorLib/libOMSimulator.dylib", prefix / "lib/omc/libOMSimulator.dylib")
        run("patch-python", ["/usr/bin/patch", "-p1", "-i", patches / "oms-python-gettime-signature.patch"], prefix / "lib/omc/OMSimulator")
        runtime = root / "source-fmi-runtime"
        shutil.copytree(source / "OMCompiler/SimulationRuntime/c/fmi", runtime)
        shutil.copy2(source / "OMCompiler/SimulationRuntime/c/ModelicaUtilities.h", root / "ModelicaUtilities.h")
        run("patch-boolean", ["/usr/bin/patch", "-p5", "-i", patches / "v1.27.2-fmi2-boolean-abi.patch"], runtime)
        sdk = subprocess.check_output(["/usr/bin/xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
        obj = root / "FMI2Common.c.o"
        run("fmi-build", ["/usr/bin/clang", "-I" + str(source / "OMCompiler/3rdParty/FMIL/include"),
            "-O3", "-arch", "arm64", "-isysroot", sdk, "-mmacosx-version-min=27.2", "-fPIC",
            "-Werror=implicit-function-declaration", "-Werror=incompatible-pointer-types",
            "-Werror=vla", "-Wpedantic", "-pedantic-errors", "-Werror=c++20-extensions",
            "-Werror=c23-extensions", "-Werror=c++23-extensions", "-c", runtime / "FMI2Common.c", "-o", obj])
        archive = prefix / "lib/omc/libOpenModelicaFMIRuntimeC.a"
        run("fmi-archive", ["/usr/bin/ar", "-r", archive, obj])
        run("fmi-index", ["/usr/bin/ranlib", archive])
        combined = root / "libfmilib-with-zlib.a"
        run("fmil-zlib", ["/usr/bin/libtool", "-static", "-o", combined,
            accepted / "lib/omc/libfmilib.a", oldbuild / "OMCompiler/3rdParty/zlib/libzlib.a"])
        shutil.copy2(combined, prefix / "lib/omc/libfmilib.a")
        report["artifacts"] = {name: hashlib.sha256((prefix / name).read_bytes()).hexdigest() for name in (
            "lib/omc/libOMSimulator.dylib", "lib/omc/OMSimulator/capi.py",
            "lib/omc/libOpenModelicaFMIRuntimeC.a", "lib/omc/libfmilib.a")}
        report.update(status="BUILT_NOT_YET_VALIDATED", install=str(prefix),
                      event_runtime_changes=False, packages_installed=[])
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        (root / "prepare-summary.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps({"status": report["status"], "directory": str(root)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
