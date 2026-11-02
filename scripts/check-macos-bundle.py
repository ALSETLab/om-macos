"""Check the installed OMEdit bundle metadata and referenced files without launching it."""
import argparse
import json
import os
from pathlib import Path
import plistlib

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("bundle", type=Path)
parser.add_argument("--version", required=True)
args = parser.parse_args()
contents = args.bundle / "Contents"
info = plistlib.loads((contents / "Info.plist").read_bytes())
problems = []
expected = {
    "CFBundleExecutable": "OMEdit",
    "CFBundleIdentifier": "org.openmodelica.OMEdit",
    "CFBundleName": "OMEdit",
    "CFBundlePackageType": "APPL",
    "CFBundleVersion": args.version,
    "CFBundleShortVersionString": args.version,
    "CFBundleIconFile": "omedit.icns",
}
for key, value in expected.items():
    if info.get(key) != value:
        problems.append(f"{key}: expected {value!r}, got {info.get(key)!r}")
exe = contents / "MacOS" / "OMEdit"
icon = contents / "Resources" / "omedit.icns"
if not exe.is_file() or not os.access(exe, os.X_OK):
    problems.append("The declared OMEdit executable is missing or not executable")
if not icon.is_file() or icon.stat().st_size == 0:
    problems.append("The declared bundle icon is missing or empty")
if not any("mo" in item.get("CFBundleTypeExtensions", [])
           and item.get("CFBundleTypeRole") == "Editor"
           for item in info.get("CFBundleDocumentTypes", [])):
    problems.append("The Modelica editor document type is missing")
print(json.dumps({
    "status": "FAIL" if problems else "PASS",
    "scope": "Installed metadata and referenced files only; no launch or GUI validation",
    "bundle": str(args.bundle.resolve()),
    "metadata": info,
    "problems": problems,
}, indent=2))
raise SystemExit(bool(problems))
