#!/usr/bin/env python3
"""Collect bounded, projected evidence from an existing build; never build/install.

Optional --gui-report is an existing JSON observation record, not a request to
invent observations. Accepted schema: {"documentation": true, "edit_save": true,
"simulation": true, "plotting": true}; each value may instead be {"status":"PASS"}
or "PASS". Without this schema, candidate records are bound by hash and safely
projected, but GUI observation coverage remains incomplete. --gui-csv can select
the existing GuiDecay CSV if automatic discovery is ambiguous.
"""
import argparse
import csv
import datetime
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

EXPECTED = "a730697ae6ebade4ff980a30eb4c6e977a9144f0"
PROFILE = "gui-v1.27.2-apple-04"
OM_COMMIT = "4f2b2b1d9475214ff7fdcf234133226e426c3fb9"
MSL_COMMIT = "6626538a236a34a390655b55d5e8c906bfe31772"
MAX_TEXT = 8 * 1024 * 1024
MAX_LOG = 128 * 1024 * 1024
SAFE_NAME = re.compile(r"[a-z0-9][a-z0-9+@._-]{0,79}\Z")
SAFE_VERSION = re.compile(r"[0-9][a-zA-Z0-9.+_-]{0,79}\Z")
SHA = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
SYNC_PARTS = {"dropbox", "onedrive", "cloudstorage", "mobile documents"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def native_arm64_macho(data):
    return bool(data and len(data) >= 8 and data[:4] == bytes.fromhex("cffaedfe")
                and int.from_bytes(data[4:8], "little") == 0x0100000C)


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def inside(path, root):
    return path == root or root in path.parents


def safe_input(path, root):
    """Reject escapes and symlinks before opening any supplied evidence path."""
    path = Path(os.path.abspath(path))
    root = Path(os.path.abspath(root))
    if not inside(path, root):
        raise ValueError("input_outside_declared_root")
    for candidate in [path, *path.parents]:
        if candidate.is_symlink():
            raise ValueError("input_symlink")
        if candidate == root:
            break
    if not inside(path.resolve(), root.resolve()):
        raise ValueError("input_resolved_outside_root")
    return path


def output_guard(output, roots):
    lexical = Path(os.path.abspath(output))
    if lexical.exists() or lexical.is_symlink():
        raise ValueError("output_must_be_new")
    if any(p.casefold() in SYNC_PARTS or p.casefold().startswith("onedrive -")
           for p in lexical.parts):
        raise ValueError("output_must_be_unsynced")
    if any(p.is_symlink() for p in lexical.parents):
        raise ValueError("output_parent_symlink")
    resolved = lexical.resolve()
    for root in roots:
        root = root.resolve()
        if inside(resolved, root) or inside(root, resolved):
            raise ValueError("output_overlaps_input")
    return resolved


def git_read(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_OPTIONAL_LOCKS"] = "0"
    try:
        result = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", str(repo),
                                 *args], env=env, capture_output=True, timeout=60)
        if result.returncode or len(result.stdout) > MAX_TEXT:
            return None
        return result.stdout.decode("utf-8").strip()
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return None


def numeric_csv(data, model):
    """Recompute the repository's existing smoke criteria, not a new simulation."""
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    if len(rows) < 2 or len(rows) > 100000:
        raise ValueError("csv_row_count")
    keys = ("time", "x") if model == "decay" else ("time", "C1.v", "C2.v", "L.i")
    values = [{k: float(row[k]) for k in keys} for row in rows]
    if any(not math.isfinite(v) for row in values for v in row.values()):
        raise ValueError("csv_nonfinite")
    times = [row["time"] for row in values]
    stop = 1.0 if model == "decay" else 100.0
    if abs(times[0]) > 1e-8 or abs(times[-1] - stop) > 1e-8:
        raise ValueError("csv_interval")
    if any(b < a for a, b in zip(times, times[1:])):
        raise ValueError("csv_time_order")
    result = {"model": model, "rows": len(rows), "final_time": times[-1],
              "method": "collector_recomputed_existing_csv", "status": "PASS"}
    if model == "decay":
        maximum = max(abs(row["x"] - math.exp(-row["time"])) for row in values)
        result.update(final_value=values[-1]["x"], expected_value=math.exp(-1),
                      absolute_error=abs(values[-1]["x"] - math.exp(-1)),
                      maximum_trajectory_error=maximum, acceptance_absolute_tolerance=1e-4)
        if maximum >= 1e-4:
            result["status"] = "FAIL"
    else:
        result["scope"] = "finite trajectory only; not a chaotic reference solution"
    return result


def project_record(record):
    """Only known numeric/status fields leave the machine, never arbitrary text."""
    if not isinstance(record, dict):
        return {}
    projected = {}
    for key in ("rows", "final_time", "final_value", "expected_value", "absolute_error",
                "maximum_trajectory_error", "acceptance_absolute_tolerance"):
        value = record.get(key)
        if type(value) in (int, float) and math.isfinite(value):
            projected[key] = value
    if record.get("status") in ("PASS", "FAIL", "PENDING", "INCOMPLETE"):
        projected["reported_status"] = record["status"]
    if isinstance(record.get("images"), dict):
        projected["image_count"] = len(record["images"])
    if isinstance(record.get("dependency_edges"), list):
        projected["dependency_edge_count"] = len(record["dependency_edges"])
    if isinstance(record.get("problems"), list):
        projected["problem_count"] = len(record["problems"])
    return projected


class Collector:
    def __init__(self, args):
        self.args = args
        self.repo = args.repo.expanduser().absolute()
        self.setup = args.setup_run.expanduser().absolute()
        self.build = args.build_root.expanduser().absolute()
        for root in (self.repo, self.setup, self.build):
            if not root.is_dir() or root.is_symlink():
                raise ValueError("input_root_missing_or_symlink")
        self.output = output_guard(args.output.expanduser(), (self.repo, self.setup, self.build))
        self.records = {}
        self.issues = []
        self.checks = {}

    def issue(self, label, reason):
        self.issues.append({"evidence": label, "reason": reason})

    def read(self, root, relative, label, required=True, limit=MAX_TEXT):
        try:
            path = safe_input(root / relative, root)
            if not path.is_file():
                if required:
                    self.issue(label, "missing")
                return None
            size = path.stat().st_size
            if size > limit:
                self.issue(label, "input_size_limit")
                return None
            data = path.read_bytes()
            if len(data) > limit or len(data) != size:
                self.issue(label, "input_changed_or_oversized")
                return None
            self.records[label] = {"sha256": sha(data), "bytes": size}
            return data
        except (OSError, ValueError):
            self.issue(label, "unreadable_or_unsafe_path")
            return None

    def text(self, root, relative, label, required=True, limit=MAX_TEXT):
        data = self.read(root, relative, label, required, limit)
        if data is None:
            return None
        try:
            return data.decode("utf-8")
        except UnicodeError:
            self.issue(label, "not_utf8")
            return None

    def binary_hash(self, root, relative, label):
        """Bind large selected artifacts without retaining or copying their bytes."""
        try:
            path = safe_input(root / relative, root)
            before = path.stat()
            if not path.is_file() or before.st_size > 2 * 1024 * 1024 * 1024:
                raise ValueError("artifact_size")
            digest = hashlib.sha256()
            header = b""
            count = 0
            with path.open("rb") as stream:
                while chunk := stream.read(1024 * 1024):
                    if not header:
                        header = chunk[:64]
                    count += len(chunk)
                    digest.update(chunk)
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or count != before.st_size:
                raise ValueError("artifact_changed")
            self.records[label] = {"sha256": digest.hexdigest(), "bytes": count}
            return digest.hexdigest(), header
        except (OSError, ValueError):
            self.issue(label, "artifact_missing_unsafe_or_changed")
            return None, None

    def json(self, root, relative, label, required=True):
        text = self.text(root, relative, label, required)
        if text is None:
            return None
        try:
            return json.loads(text, parse_constant=lambda value: (_ for _ in ()).throw(ValueError()))
        except (ValueError, TypeError):
            self.issue(label, "invalid_json")
            return None

    def check(self, label, condition):
        self.checks[label] = bool(condition)
        if not condition:
            self.issue(label, "check_not_passed")

    def numeric(self, relative, label, model):
        data = self.read(self.build, relative, label)
        if data is None:
            return None
        try:
            result = numeric_csv(data, model)
            self.check(label, result["status"] == "PASS")
            return result
        except (ValueError, KeyError, UnicodeError, csv.Error, OverflowError):
            self.issue(label, "numerical_check_failed")
            return {"status": "FAIL", "method": "collector_recomputed_existing_csv"}

    def inventory(self):
        result = {}
        for filename, pattern, key in (
            ("macos.txt", r"ProductVersion:\s*([0-9.]+)", "macos_version"),
            ("macos.txt", r"BuildVersion:\s*([0-9A-Za-z]+)", "macos_build"),
            ("xcode.txt", r"Xcode\s+([0-9.]+)", "xcode_version"),
            ("xcode.txt", r"Build version\s+([0-9A-Za-z]+)", "xcode_build"),
            ("java.txt", r"Corretto-([0-9.]+)", "corretto_version"),
        ):
            text = self.text(self.setup, filename, "setup/" + filename)
            match = re.search(pattern, text or "")
            if match:
                result[key] = match[1]
            else:
                self.issue(key, "version_not_found")
        formulas = self.text(self.setup, "formulas-after.txt", "setup/formulas-after")
        result["formula_versions"] = []
        for line in (formulas or "").splitlines():
            fields = line.split()
            if len(fields) >= 2 and SAFE_NAME.fullmatch(fields[0]) and all(SAFE_VERSION.fullmatch(v) for v in fields[1:]):
                result["formula_versions"].append({"name": fields[0], "installed_versions": fields[1:]})
            else:
                self.issue("setup/formulas-after", "unexpected_formula_line")
        self.check("setup/formula_inventory_present", bool(result["formula_versions"]))
        self.check("setup/recorded_host_versions", result.get("macos_version") == "27.2" and
                   result.get("xcode_version") == "27.2" and result.get("corretto_version") == "11.0.22.7.1")
        return result

    def gui_candidates(self):
        """Small report directory only: never scan source/build/install/cache trees."""
        directory = self.build / "gui-acceptance"
        if not directory.exists():
            return [], []
        safe_input(directory, self.build)
        reports, csvs = [], []
        visited = 0
        for current, dirs, files in os.walk(directory, followlinks=False):
            current = Path(current)
            depth = len(current.relative_to(directory).parts)
            dirs[:] = sorted(d for d in dirs if not (current / d).is_symlink()) if depth < 3 else []
            for name in sorted(files):
                visited += 1
                if visited > 200:
                    self.issue("gui/discovery", "file_count_limit")
                    return reports, csvs
                path = current / name
                if path.suffix.lower() == ".json":
                    reports.append(path)
                elif path.suffix.lower() == ".csv" and "decay" in name.casefold():
                    csvs.append(path)
        return reports, csvs

    def gui(self):
        candidates, csvs = self.gui_candidates()
        authority = None
        if self.args.gui_report:
            authority = self.args.gui_report.expanduser().absolute()
            if authority not in candidates:
                candidates.append(authority)
        reports = []
        observed = {k: set() for k in ("documentation", "edit_save", "simulation", "plotting")}
        for index, path in enumerate(candidates):
            label = f"gui/report-{index + 1:03d}"
            try:
                relative = path.relative_to(self.build)
            except ValueError:
                self.issue(label, "outside_build_root")
                continue
            record = self.json(self.build, relative, label)
            if not isinstance(record, dict):
                continue
            projected = project_record(record)
            projected["input_id"] = label
            reports.append(projected)
            if "image_count" in projected and "dependency_edge_count" in projected:
                self.check(label + "/audit_report_pass", projected.get("reported_status") == "PASS" and
                           projected.get("problem_count") == 0)
            source = record.get("observations", record)
            report_observations = {}
            if isinstance(source, dict):
                for name in observed:
                    value = source.get(name)
                    if isinstance(value, dict):
                        value = value.get("status")
                    if value is True or value == "PASS":
                        report_observations[name] = "PASS"
                    elif value is False or value in ("FAIL", "PENDING", "INCOMPLETE"):
                        report_observations[name] = "NOT_PASS"
            if report_observations:
                projected["reported_observations"] = report_observations
            if authority is None or path == authority:
                for name, value in report_observations.items():
                    observed[name].add(value)
                if authority is not None:
                    projected["selected_observation_authority"] = True
        observations = {name: states == {"PASS"} for name, states in observed.items()}
        for name, states in observed.items():
            if len(states) > 1:
                self.issue("gui/" + name, "contradictory_observation_records_select_explicit_report")
        if self.args.gui_csv:
            csvs = [self.args.gui_csv.expanduser().absolute()]
        metric = None
        if len(csvs) == 1:
            try:
                metric = self.numeric(csvs[0].relative_to(self.build), "gui/decay-csv", "decay")
            except ValueError:
                self.issue("gui/decay-csv", "outside_build_root")
        else:
            self.issue("gui/decay-csv", "missing_or_ambiguous_use_gui_csv")
        self.check("gui/observation_record_complete", all(observations.values()))
        return {"reported_observations": observations,
                "observation_selection": "explicit_existing_report" if authority else "all_discovered_records_without_conflicts",
                "scope": "records only; no GUI actions performed by collector",
                "projected_reports": reports, "recomputed_csv": metric}

    def collect(self):
        result = {"schema": 1, "collected_utc": utc(), "tested_recipe_commit": self.args.expected_commit,
                  "scope": "Read-only evidence collection; no install, build, simulation or GUI rerun",
                  "collector_sha256": sha(Path(__file__).read_bytes())}
        current = git_read(self.repo, "rev-parse", "HEAD")
        state = git_read(self.repo, "status", "--porcelain=v1", "--untracked-files=normal")
        result["recipe"] = {"current_commit": current if current and SHA.fullmatch(current) else None,
                            "current_worktree_clean": state == "" if state is not None else None}
        self.check("recipe/current_commit", current == self.args.expected_commit)
        self.check("recipe/current_worktree_clean", state == "")
        recorded = self.text(self.setup, "recipe-commit.txt", "setup/recipe-commit")
        self.check("recipe/setup_recorded_commit", (recorded or "").strip() == self.args.expected_commit)
        code = self.text(self.setup, "exit-status.txt", "setup/exit-status")
        self.check("setup/exit_zero", (code or "").strip() == "0")
        check = self.text(self.setup, "check-gui.log", "setup/check-gui")
        self.check("setup/separate_gui_check", "Dependency checks passed for gui." in (check or ""))
        setup_log = self.text(self.setup, "setup.log", "setup/log", limit=MAX_LOG)
        counts = re.findall(r"Checked (\d+) formula versions/bottle records before installation\.", setup_log or "")
        result["setup"] = {"historical_inventory": self.inventory(),
                           "closure_records_checked": int(counts[-1]) if counts else None}
        self.check("setup/bottle_gate_record", bool(counts) and int(counts[-1]) >= 19)
        before = self.json(self.setup, "formulas-before.json", "setup/formulas-before")
        self.check("setup/closure_record_count", isinstance(before, dict) and isinstance(before.get("formulae"), list)
                   and bool(counts) and len(before["formulae"]) == int(counts[-1]))
        stages = {}
        logdir = Path("logs") / PROFILE
        for stage in ("source", "configure", "build", "install", "smoke", "msl"):
            text = self.text(self.build, logdir / f"stage-{stage}.exit", "stage/" + stage)
            stages[stage] = int(text.strip()) if text and re.fullmatch(r"\d+\s*", text) else None
            self.check("stage/" + stage, stages[stage] == 0)
        buildlog = self.text(self.build, logdir / "build.log", "build/ninja-log", limit=MAX_LOG)
        steps = [(int(a), int(b)) for a, b in re.findall(r"\[(\d+)/(\d+)\]", buildlog or "")]
        result["build"] = {"historical_stage_exit_codes": stages,
                           "last_ninja_progress": list(steps[-1]) if steps else None}
        guide = self.text(self.build, "guide-build.log", "build/guide-log", required=False, limit=MAX_LOG)
        if guide is not None:
            result["build"]["guide_completed_ninja_totals"] = sorted({int(b) for a, b in
                re.findall(r"\[(\d+)/(\d+)\]", guide) if a == b})
        self.check("build/ninja_complete", bool(steps) and steps[-1][0] == steps[-1][1])
        version = self.text(self.build, logdir / "omc-version.txt", "build/omc-version")
        self.check("build/compiler_version", (version or "").strip() == "v1.27.2-cmake")
        pins = self.json(self.repo, "research/SOURCE-PINS-v1.27.2.json", "recipe/source-pins")
        modules = self.text(self.build, logdir / "submodules.txt", "build/submodules")
        actual = {}
        for line in (modules or "").splitlines():
            match = re.match(r"^ ([0-9a-f]{40}) ([A-Za-z0-9/._-]+)(?:\s|$)", line)
            if match:
                actual[match[2]] = match[1]
            else:
                self.issue("build/submodules", "unexpected_submodule_status")
        expected = {}
        if isinstance(pins, dict) and isinstance(pins.get("submodules"), list):
            for item in pins["submodules"]:
                if isinstance(item, dict) and isinstance(item.get("path"), str) and isinstance(item.get("commit"), str):
                    expected[item["path"]] = item["commit"]
                else:
                    self.issue("recipe/source-pins", "invalid_submodule_entry")
        self.check("build/eight_submodule_pins", len(actual) == 8 and actual == expected)
        source_head = git_read(self.build / "source-gui-v1.27.2", "rev-parse", "HEAD")
        self.check("build/source_commit", source_head == OM_COMMIT)
        result["build"]["source_commit_matches"] = source_head == OM_COMMIT
        result["build"]["submodule_pins_match"] = len(actual) == 8 and actual == expected
        self.read(self.build, logdir / "source-patches-before-configure.patch", "build/applied-source-patch-record")
        msl = self.text(self.build, logdir / "msl-revision.txt", "build/msl-revision")
        self.check("build/msl_revision", (msl or "").strip() == MSL_COMMIT)
        result["numerical"] = {}
        for model, folder, filename in (("decay", f"test-{PROFILE}", "Decay_res.csv"),
                                       ("msl", f"test-msl-{PROFILE}", "Chua_res.csv")):
            prior = self.json(self.build, logdir / f"{model}-numerical.json", "numerical/" + model + "-record")
            recomputed = self.numeric(Path(folder) / filename, "numerical/" + model + "-csv", model)
            result["numerical"][model] = {"historical_record": project_record(prior),
                "recomputed_csv": recomputed}
            self.check("numerical/" + model + "-historical_pass", isinstance(prior, dict) and prior.get("status") == "PASS")
            metrics = ("rows", "final_time", "final_value", "absolute_error", "maximum_trajectory_error") if model == "decay" else ("rows", "final_time")
            same = isinstance(prior, dict) and isinstance(recomputed, dict)
            for key in metrics:
                a = prior.get(key) if isinstance(prior, dict) else None
                b = recomputed.get(key) if isinstance(recomputed, dict) else None
                same = same and type(a) in (int, float) and type(b) in (int, float) and math.isfinite(a) and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
            self.check("numerical/" + model + "-record_matches_csv", same)
        qt = Path("qt-cocoa-6.12.0-fix01")
        manifest = self.json(self.build, qt / "manifest.json", "qt/manifest")
        result["qt"] = {}
        if isinstance(manifest, dict):
            for key in ("plugin_sha256", "source_archive_sha256", "upstream_fix_patch_sha256", "upstream_fix_commit"):
                if isinstance(manifest.get(key), str) and SHA.fullmatch(manifest[key]):
                    result["qt"][key] = manifest[key]
            self.check("qt/private_abi", manifest.get("qt_formula") == "6.12.0_2")
        app = Path(f"install-{PROFILE}/Applications/OMEdit-QtFix.app")
        plugin, _ = self.binary_hash(self.build, qt / "build03/plugins/platforms/libqcocoa.dylib", "qt/built-plugin")
        packaged, plugin_header = self.binary_hash(self.build, app / "Contents/PlugIns/platforms/libqcocoa.dylib", "qt/packaged-plugin")
        self.check("qt/plugin_bytes_match", plugin is not None and packaged is not None and plugin == packaged
                   and plugin == result["qt"].get("plugin_sha256"))
        _, executable_header = self.binary_hash(self.build, app / "Contents/MacOS/OMEdit", "artifacts/omedit")
        self.binary_hash(self.build, Path(f"install-{PROFILE}/bin/omc"), "artifacts/omc")
        self.check("qt/plugin_native_arm64", native_arm64_macho(plugin_header))
        self.check("build/omedit_native_arm64", native_arm64_macho(executable_header))
        conf = self.text(self.build, app / "Contents/Resources/qt.conf", "qt/config")
        first_plugin = re.search(r'^Plugins\s*=\s*"([^"]+)"', conf or "", re.M)
        self.check("qt/local_plugin_first", bool(first_plugin) and
                   Path(first_plugin[1]).resolve() == (self.build / app / "Contents/PlugIns").resolve())
        result["gui"] = self.gui()
        result["checks"] = self.checks
        result["issues"] = self.issues
        result["inputs"] = self.records
        result["status"] = "COLLECTED" if not self.issues else "INCOMPLETE"
        result["limitations"] = ["No independent observation of historical GUI actions",
            "No full MSL, FMI/OpenIPSL, CLI-only profile, other-host or distribution coverage",
            "Hashes bind received files; they are not signatures or proof of historical execution"]
        self.output.mkdir(parents=True)
        payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
        if len(payload.encode()) > 5 * 1024 * 1024:
            raise ValueError("output_size_limit")
        (self.output / "evidence.json").write_text(payload, encoding="utf-8", newline="\n")
        summary = ("# Clean Mac evidence collection\n\n"
                   f"1. Collection status: **{result['status']}**. Recipe: `{self.args.expected_commit}`.\n\n"
                   "2. Collection reads existing records and recomputes existing CSV checks; it does not rebuild or rerun GUI actions.\n\n"
                   f"3. {len(self.records)} input files bound by SHA256; {sum(self.checks.values())}/{len(self.checks)} checks passed.\n\n"
                   "4. Missing or failed checks remain explicit in evidence.json; do not convert an incomplete package into a PASS.\n\n"
                   "5. Raw logs, binaries, screenshots and account paths are not included. No full MSL/FMI/OpenIPSL or binary distribution claim.\n")
        (self.output / "SUMMARY.md").write_text(summary, encoding="utf-8", newline="\n")
        (self.output / "SHA256SUMS.txt").write_text("".join(
            sha((self.output / name).read_bytes()) + "  " + name + "\n"
            for name in ("SUMMARY.md", "evidence.json")), encoding="utf-8", newline="\n")
        return result


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path.home() / "Developer/om-macos")
    p.add_argument("--setup-run", type=Path, default=Path.home() / "Developer/om-macos-setup/runs/run.zRmkAd")
    p.add_argument("--build-root", type=Path, default=Path.home() / "Developer/om-macos-build-20261211-175925")
    p.add_argument("--expected-commit", default=EXPECTED)
    p.add_argument("--gui-report", type=Path)
    p.add_argument("--gui-csv", type=Path)
    p.add_argument("--output", type=Path, required=True)
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    if not re.fullmatch(r"[0-9a-f]{40}", args.expected_commit):
        raise SystemExit("Invalid expected commit")
    try:
        record = Collector(args).collect()
    except (ValueError, OSError) as error:
        # Do not print exception strings containing local paths or arbitrary input.
        print(json.dumps({"status": "ERROR", "error_type": type(error).__name__}), file=sys.stderr)
        return 1
    print(json.dumps({"status": record["status"], "input_files": len(record["inputs"]),
                      "issues": record["issues"]}, indent=2))
    return 0 if record["status"] == "COLLECTED" else 2


if __name__ == "__main__":
    sys.exit(main())
