#!/usr/bin/env python3
"""Copy an ARM64 macOS FMU with the platform directory required by fmi-rs 0.2."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile


def prepare(source, destination):
    report = {"source": str(source), "destination": str(destination),
              "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest()}
    with zipfile.ZipFile(source) as src:
        entries = src.infolist()
        binaries = [i for i in entries if i.filename.startswith("binaries/darwin64/")
                    and i.filename.endswith(".dylib")]
        if not binaries or any(i.filename.startswith("binaries/aarch64-darwin/") for i in entries):
            raise ValueError("Expected darwin64 dylibs and no pre-existing aarch64-darwin folder")
        with tempfile.TemporaryDirectory() as directory:
            for entry in binaries:
                binary = Path(directory) / Path(entry.filename).name
                binary.write_bytes(src.read(entry))
                architecture = subprocess.check_output(["lipo", "-archs", str(binary)], text=True).strip()
                if architecture != "arm64":
                    raise ValueError(f"Expected ARM64-only input, got {architecture}")
        with zipfile.ZipFile(destination, "x") as dst:
            for entry in entries:
                data = src.read(entry)
                dst.writestr(copy.copy(entry), data)
                if entry.filename.startswith("binaries/darwin64/"):
                    alias = copy.copy(entry)
                    alias.filename = entry.filename.replace("binaries/darwin64/", "binaries/aarch64-darwin/", 1)
                    dst.writestr(alias, data)
    report["destination_sha256"] = hashlib.sha256(destination.read_bytes()).hexdigest()
    report["platform_note"] = "Both directories contain the same ARM64 binary; no x86_64 support is implied."
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report = prepare(args.source, args.destination)
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
