"""Audit installed Mach-O images and recursively resolve non-system dependencies.

System shared-cache libraries are recorded but not traversed. Static archives,
object files, and runtime dlopen paths are outside this metadata audit.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("prefix", type=Path)
parser.add_argument("executables", nargs="*", type=Path)
parser.add_argument("--main", type=Path, help="Main compiler binary when prefix is an enclosing app bundle")
parser.add_argument("--forbid-prefix", action="append", type=Path, default=[],
                    help="Reject dependencies below this prior build/install root (repeatable)")
args = parser.parse_args()
prefix = args.prefix.resolve()
forbidden = [path.expanduser().resolve() for path in args.forbid_prefix]
main = (args.main or prefix / "bin/omc").resolve()
host = subprocess.check_output(["sw_vers", "-productVersion"], text=True).strip()
images = {}
edges = []
problems = set()
visited = set()


def run(*cmd):
    return subprocess.check_output(cmd, text=True).strip()


def version(text):
    parts = [int(x) for x in text.split(".")]
    return tuple((parts + [0, 0])[:3])


def system(path):
    return str(path).startswith(("/usr/lib/", "/System/Library/"))


def metadata(path):
    path = path.resolve()
    key = str(path)
    if key in images:
        return images[key]
    archs = run("lipo", "-archs", key).split()
    if "arm64" not in archs:
        problems.add(f"Missing arm64: {key}")
        raise ValueError(f"Missing arm64: {key}")
    commands = run("otool", "-arch", "arm64", "-l", key)
    info = {"architectures": archs, "rpaths": [], "dependencies": [], "minimum_os": []}
    for block in re.split(r"Load command \d+\n", commands)[1:]:
        match = re.search(r"^\s*cmd (LC_\w+)$", block, re.M)
        if not match:
            continue
        kind = match.group(1)
        if kind == "LC_RPATH":
            info["rpaths"].append(re.search(r"^\s*path (.*?) \(offset", block, re.M).group(1))
        elif kind in {"LC_LOAD_DYLIB", "LC_LOAD_WEAK_DYLIB", "LC_REEXPORT_DYLIB", "LC_LOAD_UPWARD_DYLIB", "LC_LAZY_LOAD_DYLIB"}:
            info["dependencies"].append({"name": re.search(r"^\s*name (.*?) \(offset", block, re.M).group(1), "command": kind})
        elif kind in {"LC_BUILD_VERSION", "LC_VERSION_MIN_MACOSX"}:
            field = "minos" if kind == "LC_BUILD_VERSION" else "version"
            minimum = re.search(rf"^\s*{field} ([\d.]+)", block, re.M).group(1)
            info["minimum_os"].append(minimum)
            if version(minimum) > version(host):
                problems.add(f"Minimum OS {minimum} exceeds host {host}: {key}")
    if not info["minimum_os"]:
        problems.add(f"Missing minimum OS metadata: {key}")
    images[key] = info
    return info


def expand(name, loader, executable):
    for token, base in (("@loader_path", loader.parent), ("@executable_path", executable.parent)):
        if name == token or name.startswith(token + "/"):
            return (base / name[len(token):].lstrip("/")).resolve()
    return Path(name)


def walk(path, executable, inherited=()):
    path = path.resolve()
    info = metadata(path)
    rpaths = tuple(dict.fromkeys([str(expand(r, path, executable)) for r in info["rpaths"]] + list(inherited)))
    state = (str(path), str(executable), rpaths)
    if state in visited:
        return
    visited.add(state)
    for dep in info["dependencies"]:
        name = dep["name"]
        if name.startswith("@rpath/"):
            candidates = [Path(r) / name[len("@rpath/"):] for r in rpaths]
        else:
            candidates = [expand(name, path, executable)]
        resolved = next((p for p in candidates if system(p) or p.is_file()), None)
        edge = {"image": str(path), "executable_context": str(executable), "dependency": name, "resolved": str(resolved) if resolved else None}
        edges.append(edge)
        if resolved is None:
            problems.add(f"Unresolved {name} from {path} (context {executable})")
            continue
        canonical = resolved.resolve()
        relative = canonical.relative_to(prefix.parent) if canonical.is_relative_to(prefix.parent) else None
        if relative and relative.parts and relative.parts[0].startswith(("build-", "source-")):
            problems.add(f"Dependency outside installed runtime: {resolved}")
        if any(canonical.is_relative_to(path) for path in forbidden):
            problems.add(f"Dependency below forbidden prior root: {resolved}")
        if not system(resolved):
            walk(resolved, executable, rpaths)


magic = {bytes.fromhex(x) for x in ("cffaedfe", "feedfacf", "cefaedfe", "feedface", "cafebabe", "bebafeca", "cafebabf", "bfbafeca")}
roots = set(args.executables + [main])
for path in prefix.rglob("*"):
    if not path.is_file() or path.is_symlink():
        continue
    with path.open("rb") as stream:
        if stream.read(4) not in magic:
            continue
    kind = run("file", "-b", str(path))
    if "Mach-O" in kind and "object" not in kind:
        roots.add(path)
main_rpaths = tuple(str(expand(r, main, main)) for r in metadata(main)["rpaths"])
for root in sorted(roots):
    kind = run("file", "-b", str(root))
    executable = root if "executable" in kind else main
    walk(root, executable, () if executable == root else main_rpaths)
record = {
    "status": "FAIL" if problems else "PASS", "host_os": host,
    "scope": "Installed Mach-O images and supplied simulators; recursive non-system load commands. Excludes static archives, system shared-cache internals, and dlopen-only dependencies.",
    "forbidden_prefixes": [str(p) for p in forbidden],
    "roots": [str(p) for p in sorted(roots)], "images": images,
    "dependency_edges": edges, "problems": sorted(problems),
}
print(json.dumps(record, indent=2))
raise SystemExit(bool(problems))
