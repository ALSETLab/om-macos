"""Synthetic evidence integration tests; no native builds or downloads."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("collector", ROOT / "scripts/collect-clean-mac-evidence.py")
collector = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(collector)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="om-evidence-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.setup = self.root / "setup"
        self.build = self.root / "build"
        for p in (self.repo, self.setup, self.build):
            p.mkdir()
        self.args = argparse.Namespace(repo=self.repo, setup_run=self.setup, build_root=self.build,
            expected_commit=collector.EXPECTED, output=self.root / "output", gui_report=None, gui_csv=None)
        self.log = self.build / "logs" / collector.PROFILE
        self.write(self.setup / "recipe-commit.txt", collector.EXPECTED + "\n")
        self.write(self.setup / "exit-status.txt", "0\n")
        self.write(self.setup / "check-gui.log", "Dependency checks passed for gui. No build implied.\n")
        self.write(self.setup / "setup.log", "Checked 19 formula versions/bottle records before installation.\n")
        self.write(self.setup / "macos.txt", "ProductVersion: 27.2\nBuildVersion: 26B123\n")
        self.write(self.setup / "xcode.txt", "Xcode 27.2\nBuild version 27B52\n")
        self.write(self.setup / "java.txt", "Corretto-11.0.22.7.1\n")
        self.write(self.setup / "formulas-after.txt", "cmake 4.4.5\nqtbase 6.12.0_2\n")
        self.write_json(self.setup / "formulas-before.json", {"formulae": [{}] * 19})
        for stage in ("source", "configure", "build", "install", "smoke", "msl"):
            self.write(self.log / f"stage-{stage}.exit", "0\n")
        self.write(self.log / "build.log", "[1/5837] compiling\n[5837/5837] linked\n")
        self.write(self.log / "omc-version.txt", "v1.27.2-cmake\n")
        pins = json.loads((ROOT / "research/SOURCE-PINS-v1.27.2.json").read_text())
        self.write_json(self.repo / "research/SOURCE-PINS-v1.27.2.json", pins)
        self.write(self.log / "submodules.txt", "".join(f" {e['commit']} {e['path']}\n" for e in pins["submodules"]))
        self.write(self.log / "source-patches-before-configure.patch", "synthetic recorded diff\n")
        self.write(self.log / "msl-revision.txt", collector.MSL_COMMIT + "\n")
        self.decay = '"time","x"\n0,1\n1,' + repr(math.exp(-1)) + '\n'
        self.msl = '"time","C1.v","C2.v","L.i"\n0,0,1,2\n100,1,2,3\n'
        for model, folder, name, data in (
            ("decay", f"test-{collector.PROFILE}", "Decay_res.csv", self.decay),
            ("msl", f"test-msl-{collector.PROFILE}", "Chua_res.csv", self.msl)):
            self.write(self.build / folder / name, data)
            self.write_json(self.log / f"{model}-numerical.json", collector.numeric_csv(data.encode(), model))
        self.plugin = bytes.fromhex("cffaedfe0c000001") + b"synthetic Mach-O bytes"
        q = self.build / "qt-cocoa-6.12.0-fix01"
        self.write(q / "build03/plugins/platforms/libqcocoa.dylib", self.plugin)
        self.write_json(q / "manifest.json", {"qt_formula": "6.12.0_2", "plugin_sha256": collector.sha(self.plugin)})
        app = self.build / f"install-{collector.PROFILE}/Applications/OMEdit-QtFix.app"
        self.write(app / "Contents/PlugIns/platforms/libqcocoa.dylib", self.plugin)
        self.write(app / "Contents/MacOS/OMEdit", self.plugin)
        self.write(self.build / f"install-{collector.PROFILE}/bin/omc", self.plugin)
        self.write(app / "Contents/Resources/qt.conf", '[Paths]\nPlugins = "' + str(app / "Contents/PlugIns") + '","/opt/homebrew/share/qt/plugins"\n')
        self.write(self.build / "gui-acceptance/GuiDecay_res.csv", self.decay)
        self.write_json(self.build / "gui-acceptance/observations.json", {
            "documentation": True, "edit_save": "PASS", "simulation": {"status": "PASS"}, "plotting": True})
        def git_read(path, *args):
            if args[0] == "status":
                return ""
            return collector.OM_COMMIT if path.name == "source-gui-v1.27.2" else collector.EXPECTED
        self.git_patch = patch.object(collector, "git_read", side_effect=git_read)
        self.git_patch.start()
        self.addCleanup(self.git_patch.stop)

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode())

    def write_json(self, path, data):
        self.write(path, json.dumps(data))

    def run_collect(self):
        return collector.Collector(self.args).collect()

    def test_complete_bundle_hashes_and_numeric_recomputation(self):
        result = self.run_collect()
        self.assertEqual(result["status"], "COLLECTED", result["issues"])
        self.assertEqual(result["build"]["last_ninja_progress"], [5837, 5837])
        self.assertEqual(result["numerical"]["decay"]["recomputed_csv"]["absolute_error"], 0)
        self.assertEqual(set(p.name for p in self.args.output.iterdir()), {"evidence.json", "SUMMARY.md", "SHA256SUMS.txt"})
        for line in (self.args.output / "SHA256SUMS.txt").read_text().splitlines():
            digest, name = line.split("  ")
            self.assertEqual(digest, collector.sha((self.args.output / name).read_bytes()))

    def test_failed_stage_cannot_be_reported_complete(self):
        self.write(self.log / "stage-build.exit", "7\n")
        result = self.run_collect()
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertFalse(result["checks"]["stage/build"])

    def test_missing_records_still_produce_useful_incomplete_package(self):
        (self.setup / "check-gui.log").unlink()
        result = self.run_collect()
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertTrue((self.args.output / "evidence.json").exists())

    def test_corrupted_numeric_data_overrules_old_pass_record(self):
        self.write(self.build / f"test-{collector.PROFILE}/Decay_res.csv", 'time,x\n0,1\n1,0.9\n')
        result = self.run_collect()
        self.assertEqual(result["numerical"]["decay"]["recomputed_csv"]["status"], "FAIL")
        self.assertFalse(result["checks"]["numerical/decay-record_matches_csv"])

    def test_nonfinite_and_incomplete_intervals_are_rejected(self):
        for data in ('time,x\n0,1\n1,nan\n', 'time,x\n0,1\n0.5,0.6\n',
                     'time,x\n0,1\n0.8,0.4\n0.7,0.5\n1,0.36\n'):
            with self.subTest(csv=data):
                with self.assertRaises(ValueError):
                    collector.numeric_csv(data.encode(), "decay")

    def test_arbitrary_log_and_report_text_are_not_exported(self):
        secret = "do-not-copy-secret-123"
        private_path = "/" + "Users/" + "private-person/work"
        self.write(self.setup / "setup.log", "Checked 19 formula versions/bottle records before installation.\n" + secret + private_path)
        self.write_json(self.build / "gui-acceptance/extra.json", {"status": "PASS", "token": secret, "path": private_path,
            "images": {private_path: {"secret": secret}}, "problems": [secret]})
        result = self.run_collect()
        payload = (self.args.output / "evidence.json").read_text()
        self.assertNotIn(secret, payload)
        self.assertNotIn(private_path, payload)
        self.assertNotIn(str(self.root), payload)
        self.assertEqual(result["gui"]["projected_reports"][0]["problem_count"], 1)

    def test_unknown_gui_report_is_not_visible_acceptance(self):
        self.write_json(self.build / "gui-acceptance/observations.json", {"status": "PASS"})
        result = self.run_collect()
        self.assertFalse(result["checks"]["gui/observation_record_complete"])

    def test_contradictory_gui_records_do_not_turn_fail_into_pass(self):
        self.write_json(self.build / "gui-acceptance/earlier.json", {"documentation": False})
        result = self.run_collect()
        self.assertFalse(result["checks"]["gui/observation_record_complete"])
        self.assertIn({"evidence": "gui/documentation", "reason": "contradictory_observation_records_select_explicit_report"}, result["issues"])

    def test_macho_audit_counts_are_projected_without_paths(self):
        self.write_json(self.build / "gui-acceptance/audit.json", {"status": "PASS",
            "images": {"private-path": {}}, "dependency_edges": [{"resolved": "private-path"}],
            "problems": [], "forbidden_prefixes": ["private-path"]})
        result = self.run_collect()
        self.assertEqual(result["status"], "COLLECTED", result["issues"])
        audit = next(x for x in result["gui"]["projected_reports"] if "image_count" in x)
        self.assertEqual(audit["dependency_edge_count"], 1)
        self.assertIn(audit["input_id"], result["inputs"])
        self.assertNotIn("private-path", json.dumps(result))

    def test_explicit_observations_preserve_old_failures_and_audit(self):
        self.write_json(self.build / "gui-acceptance/old-observation.json", {"documentation": False})
        self.write_json(self.build / "gui-acceptance/audit.json", {"status": "PASS", "images": {},
            "dependency_edges": [], "problems": []})
        self.args.gui_report = self.build / "gui-acceptance/observations.json"
        result = self.run_collect()
        self.assertEqual(result["status"], "COLLECTED", result["issues"])
        self.assertEqual(result["gui"]["observation_selection"], "explicit_existing_report")
        self.assertTrue(any("image_count" in r for r in result["gui"]["projected_reports"]))
        self.assertTrue(any(r.get("reported_observations", {}).get("documentation") == "NOT_PASS"
                            for r in result["gui"]["projected_reports"]))

    def test_ambiguous_gui_csv_requires_explicit_selection(self):
        self.write(self.build / "gui-acceptance/GuiDecay_old.csv", self.decay)
        result = self.run_collect()
        self.assertIn({"evidence": "gui/decay-csv", "reason": "missing_or_ambiguous_use_gui_csv"}, result["issues"])

    def test_external_gui_file_cannot_be_read(self):
        outside = self.root / "other.json"
        self.write_json(outside, {"documentation": True})
        self.args.gui_report = outside
        result = self.run_collect()
        rejected = next(x["evidence"] for x in result["issues"] if x["reason"] == "outside_build_root")
        self.assertNotIn(rejected, result["inputs"])

    def test_output_guard_refuses_existing_nested_parent_and_sync_paths(self):
        for path in (self.root, self.build / "collected", self.build.parent,
                     self.root / "Dropbox" / "collected"):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    collector.output_guard(path, (self.repo, self.setup, self.build))

    def test_safe_input_rejects_escape_and_symlink(self):
        with self.assertRaises(ValueError):
            collector.safe_input(self.root / "outside", self.build)
        target = self.setup / "exit-status.txt"
        original = Path.is_symlink
        with patch.object(Path, "is_symlink", lambda p: p == target or original(p)):
            with self.assertRaises(ValueError):
                collector.safe_input(target, self.setup)

    def test_wrong_recipe_or_worktree_is_incomplete(self):
        with patch.object(collector, "git_read", return_value="unexpected"):
            result = self.run_collect()
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertIsNone(result["recipe"]["current_commit"])
        self.assertFalse(result["checks"]["recipe/current_worktree_clean"])

    def test_mismatched_packaged_plugin_is_incomplete(self):
        app = self.build / f"install-{collector.PROFILE}/Applications/OMEdit-QtFix.app"
        self.write(app / "Contents/PlugIns/platforms/libqcocoa.dylib", self.plugin + b"different")
        result = self.run_collect()
        self.assertFalse(result["checks"]["qt/plugin_bytes_match"])


if __name__ == "__main__":
    unittest.main()
