"""Verify each installed FFI library can load in an independent native process."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("prefix", type=Path)
args = parser.parse_args()
code = """
import ctypes
from pathlib import Path
import sys
root = Path(sys.argv[1]) / 'lib/omc'
handles = [ctypes.CDLL(str(root / name)) for name in
           ('libomcgc.dylib', 'libOpenModelicaRuntimeC.dylib')]
handles.append(ctypes.CDLL(str(root / 'ffi' / sys.argv[2])))
"""
env = dict(os.environ)
env.pop("DYLD_LIBRARY_PATH", None)
env.pop("DYLD_FALLBACK_LIBRARY_PATH", None)
results = []
for name in ("libModelicaExternalC.dylib", "libModelicaMatIO.dylib",
             "libModelicaIO.dylib", "libModelicaStandardTables.dylib"):
    result = subprocess.run([sys.executable, "-c", code, str(args.prefix), name],
                            env=env, text=True, capture_output=True)
    results.append({"library": name, "status": "PASS" if result.returncode == 0 else "FAIL",
                    "stderr": result.stderr.strip()})
passed = all(r["status"] == "PASS" for r in results)
print(json.dumps({"status": "PASS" if passed else "FAIL",
                  "scope": "Independent dlopen of each FFI library, with compiler runtime preloaded and no DYLD overrides",
                  "results": results}, indent=2))
raise SystemExit(not passed)
