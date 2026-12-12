"""Guard/control-flow tests. No macOS commands, downloads or installs run here."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASH = os.environ.get("OM_TEST_BASH") or shutil.which("bash")
if os.name == "nt" and not os.environ.get("OM_TEST_BASH"):
    BASH = str(Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe")

# Simulate a successful official installer, then stop at the first pin fetch.
# This exercises the real install/receipt sequence without touching Homebrew.
BOOTSTRAP = '''
setup_profile=gui
setup_download() { :; }
uuidgen() { printf '00000000-0000-4000-8000-000000000001\\n'; }
setup_clean_env() {
  test ! -e "$setup_root/managed-prefix.txt" || return 8
  echo INSTALLER_CALLED
  mkdir -p "$setup_prefix/bin" "$setup_prefix/.git" "$setup_prefix/Cellar"
  printf '#!/bin/sh\\n' > "$setup_prefix/bin/brew"
  chmod +x "$setup_prefix/bin/brew"
}
git() {
  case "$3" in
    diff) return 0 ;;
    fetch) echo PIN_FETCH_FAILED >&2; return 9 ;;
    *) echo UNEXPECTED_GIT >&2; return 8 ;;
  esac
}
'''


class SetupTests(unittest.TestCase):
    def run_shell(self, body):
        with tempfile.TemporaryDirectory(prefix="om-setup-test-") as directory:
            return subprocess.run(
                [BASH, "--noprofile", "--norc", "-c",
                 'source "$1"\nsetup_test_root="$(cd "$2" && pwd -P)"\n'
                 'setup_root="$setup_test_root/state"\nsetup_prefix="$setup_test_root/prefix"\n'
                 'setup_core="$setup_prefix/core"\nsetup_run="$setup_test_root/run"\n'
                 'mkdir -p "$setup_root/downloads" "$setup_run"\n'
                 # Git Bash lacks macOS shasum; use its real SHA256 implementation.
                 'if ! command -v shasum >/dev/null; then\n'
                 '  shasum() { shift 2; command sha256sum "$@"; }\nfi\n' + body,
                 "test", str(ROOT / "scripts/setup-macos.sh"), directory],
                text=True, capture_output=True, timeout=30,
                env={k: v for k, v in os.environ.items() if k not in ("BASH_ENV", "ENV")},
            )

    def assert_failed(self, result, message):
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(message, result.stdout + result.stderr)

    def test_wrong_host_stops_before_installation(self):
        result = self.run_shell('''
uname() { printf 'Linux\\n'; }
setup_install() { printf 'INSTALL_CALLED\\n'; }
setup_main install gui
''')
        self.assert_failed(result, "Run on the target Mac")
        self.assertNotIn("INSTALL_CALLED", result.stdout)

    def test_invalid_mode_and_profile(self):
        for arguments in ("erase gui", "install unknown", "install gui extra"):
            with self.subTest(arguments=arguments):
                result = self.run_shell("setup_main " + arguments)
                self.assertNotEqual(result.returncode, 0)

    def test_host_version_gates(self):
        template = '''
uname() { case "$1" in -s) echo Darwin ;; -m) echo ARCH ;; esac; }
id() { echo 501; }
sw_vers() { echo MACOS; }
test() {
  if builtin test "$1" = -d && builtin test "$2" = /Applications/Xcode.app/Contents/Developer; then return 0; fi
  builtin test "$@"
}
xcodebuild() { case "$1" in -version) echo 'Xcode XCODE' ;; -checkFirstLaunchStatus) return FIRSTLAUNCH ;; esac; }
xcrun() { echo SDK; }
setup_host_check
'''
        values = {"ARCH": "arm64", "MACOS": "27.2", "XCODE": "27.2", "SDK": "27.2", "FIRSTLAUNCH": "0"}
        cases = [(None, None, None), ("ARCH", "x86_64", "native arm64"),
                 ("MACOS", "27.1", "requires macOS"), ("XCODE", "27.1", "Wrong Xcode"),
                 ("SDK", "27.1", "Wrong macOS SDK"), ("FIRSTLAUNCH", "1", "finish its license")]
        for key, value, message in cases:
            with self.subTest(gate=key):
                selected = dict(values)
                if key:
                    selected[key] = value
                body = template
                for placeholder, replacement in selected.items():
                    body = body.replace(placeholder, replacement)
                result = self.run_shell(body)
                if message:
                    self.assert_failed(result, message)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_check_does_not_install(self):
        result = self.run_shell('''
setup_host_check() { :; }
setup_ready_check() { printf 'CHECK_CALLED\\n'; }
setup_install() { printf 'INSTALL_CALLED\\n'; }
setup_main check gui
''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CHECK_CALLED", result.stdout)
        self.assertNotIn("INSTALL_CALLED", result.stdout)

    def test_unmanaged_prefix_is_refused_and_preserved(self):
        result = self.run_shell('''
mkdir -p "$setup_prefix"
printf 'existing' > "$setup_prefix/sentinel"
trap 'test "$(cat "$setup_prefix/sentinel")" = existing && echo PRESERVED' EXIT
setup_claim_prefix
''')
        self.assert_failed(result, "Existing Homebrew detected")
        self.assertIn("PRESERVED", result.stdout)

    def test_absent_prefix_preflight_does_not_claim_ownership(self):
        result = self.run_shell('''
setup_claim_prefix
test ! -e "$setup_root/managed-prefix.txt"
''')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_completed_install_receipts_allow_pin_failure_resume(self):
        result = self.run_shell(BOOTSTRAP + '''
set +e
(set -e; setup_install)
first=$?
set -e
test "$first" = 9
cmp "$setup_root/managed-prefix.txt" "$setup_prefix/.git/om-macos-setup-owner"
setup_install
''')
        self.assert_failed(result, "PIN_FETCH_FAILED")
        self.assertEqual(result.stdout.count("INSTALLER_CALLED"), 1)
        self.assertEqual(result.stderr.count("PIN_FETCH_FAILED"), 2)

    def test_download_failure_then_external_install_is_refused(self):
        result = self.run_shell(BOOTSTRAP + '''
setup_download() { echo DOWNLOAD_FAILED >&2; return 7; }
set +e
(set -e; setup_install)
first=$?
set -e
test "$first" = 7
test ! -e "$setup_root/managed-prefix.txt"
mkdir -p "$setup_prefix/bin" "$setup_prefix/.git" "$setup_prefix/Cellar"
printf existing > "$setup_prefix/sentinel"
printf '#!/bin/sh\\n' > "$setup_prefix/bin/brew"
chmod +x "$setup_prefix/bin/brew"
trap 'test "$(cat "$setup_prefix/sentinel")" = existing && echo PRESERVED' EXIT
setup_install
''')
        self.assert_failed(result, "Existing Homebrew detected")
        self.assertIn("PRESERVED", result.stdout)
        self.assertNotIn("INSTALLER_CALLED", result.stdout)
        self.assertNotIn("PIN_FETCH_FAILED", result.stderr)

    def test_failed_installer_partial_prefix_is_not_owned(self):
        result = self.run_shell(BOOTSTRAP + '''
setup_clean_env() {
  echo INSTALLER_CALLED
  mkdir -p "$setup_prefix"
  printf partial > "$setup_prefix/sentinel"
  return 7
}
set +e
(set -e; setup_install)
first=$?
set -e
test "$first" = 1
test ! -e "$setup_root/managed-prefix.txt"
trap 'test "$(cat "$setup_prefix/sentinel")" = partial && echo PRESERVED' EXIT
setup_install
''')
        self.assert_failed(result, "Existing Homebrew detected")
        self.assertIn("Homebrew installer did not complete", result.stderr)
        self.assertIn("PRESERVED", result.stdout)
        self.assertEqual(result.stdout.count("INSTALLER_CALLED"), 1)
        self.assertNotIn("PIN_FETCH_FAILED", result.stderr)

    def test_legacy_intent_marker_does_not_adopt_external_prefix(self):
        result = self.run_shell(BOOTSTRAP + '''
fingerprint="$(cat "$setup_project/locks/macos-setup.env" "$setup_project/locks/macos-setup-formulas.txt" | shasum -a 256 | cut -d ' ' -f 1)"
printf '%s %s\\n' "$setup_prefix" "$fingerprint" > "$setup_root/managed-prefix.txt"
mkdir -p "$setup_prefix/bin" "$setup_prefix/.git" "$setup_prefix/Cellar"
printf existing > "$setup_prefix/sentinel"
printf '#!/bin/sh\\n' > "$setup_prefix/bin/brew"
chmod +x "$setup_prefix/bin/brew"
trap 'test "$(cat "$setup_prefix/sentinel")" = existing && echo PRESERVED' EXIT
setup_install
''')
        self.assert_failed(result, "Completed-install ownership receipt is missing or differs")
        self.assertIn("PRESERVED", result.stdout)
        self.assertNotIn("INSTALLER_CALLED", result.stdout)
        self.assertNotIn("PIN_FETCH_FAILED", result.stderr)

    def test_replaced_owned_prefix_is_not_adopted(self):
        result = self.run_shell(BOOTSTRAP + '''
set +e
(set -e; setup_install)
first=$?
set -e
test "$first" = 9
mv "$setup_prefix" "$setup_prefix.previous"
mkdir -p "$setup_prefix/.git" "$setup_prefix/bin"
printf replacement > "$setup_prefix/sentinel"
trap 'test "$(cat "$setup_prefix/sentinel")" = replacement && echo PRESERVED' EXIT
setup_install
''')
        self.assert_failed(result, "Completed-install ownership receipt is missing or differs")
        self.assertIn("PRESERVED", result.stdout)
        self.assertEqual(result.stdout.count("INSTALLER_CALLED"), 1)
        self.assertEqual(result.stderr.count("PIN_FETCH_FAILED"), 1)

    def test_prefix_appearing_during_download_is_not_adopted(self):
        result = self.run_shell(BOOTSTRAP + '''
setup_download() { mkdir -p "$setup_prefix"; }
setup_install
''')
        self.assert_failed(result, "Existing Homebrew detected")
        self.assertNotIn("INSTALLER_CALLED", result.stdout)
        self.assertNotIn("PIN_FETCH_FAILED", result.stderr)

    def test_changed_lock_claim_is_refused(self):
        result = self.run_shell('''
printf 'obsolete-lock' > "$setup_root/managed-prefix.txt"
setup_claim_prefix
''')
        self.assert_failed(result, "Setup lock changed")

    def test_verified_download_is_reused(self):
        digest = hashlib.sha256(b"approved").hexdigest()
        result = self.run_shell('''
curl() { for last; do :; done; printf approved > "$last"; echo DOWNLOAD; }
setup_download https://example.invalid/input DIGEST "$setup_root/downloads/input"
setup_download https://example.invalid/input DIGEST "$setup_root/downloads/input"
'''.replace("DIGEST", digest))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("DOWNLOAD"), 1)

    def test_bad_download_never_becomes_verified_cache(self):
        result = self.run_shell('''
curl() { for last; do :; done; printf corrupt > "$last"; }
trap 'test ! -f "$setup_root/downloads/input" && echo NOT_PROMOTED' EXIT
setup_download https://example.invalid/input invalid "$setup_root/downloads/input"
''')
        self.assert_failed(result, "Download checksum mismatch")
        self.assertIn("NOT_PROMOTED", result.stdout)

    def test_corrupt_cached_download_stops(self):
        result = self.run_shell('''
printf corrupt > "$setup_root/downloads/input"
curl() { echo UNEXPECTED_DOWNLOAD; }
setup_download https://example.invalid/input invalid "$setup_root/downloads/input"
''')
        self.assert_failed(result, "Cached checksum mismatch")
        self.assertNotIn("UNEXPECTED_DOWNLOAD", result.stdout)

    def test_active_qt_mismatch_is_refused(self):
        result = self.run_shell('''
setup_profile=gui
readlink() {
  name="${1##*/}"
  if test "$name" = qtbase; then printf '../Cellar/qtbase/6.12.1\\n'; return; fi
  awk -v n="$name" '$2==n {print "../Cellar/" n "/" $3}' "$setup_project/locks/macos-setup-formulas.txt"
}
setup_formula_check
''')
        self.assert_failed(result, "Expected active qtbase 6.12.0_2; found 6.12.1")

    def test_cli_check_does_not_require_qt(self):
        result = self.run_shell('''
setup_profile=cli
readlink() {
  name="${1##*/}"
  awk -v n="$name" '$1=="common" && $2==n {print "../Cellar/" n "/" $3}' "$setup_project/locks/macos-setup-formulas.txt"
}
setup_formula_check
''')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_metadata_or_fetch_failure_prevents_formula_install(self):
        for failing in ("ruby", "fetch"):
            with self.subTest(failing=failing):
                result = self.run_shell('''
setup_profile=gui
setup_claim_prefix() { :; }
setup_download() { :; }
setup_git_check() { :; }
mkdir -p "$setup_prefix/bin"
printf '#!/bin/sh\\n' > "$setup_prefix/bin/brew"
chmod +x "$setup_prefix/bin/brew"
touch "$setup_root/pinned-homebrew.txt"
setup_brew() {
  case "$1" in
    FAILING) printf 'SIMULATED_FAILURE\\n' >&2; return 9 ;;
    install) printf 'INSTALL_CALLED\\n' >&2 ;;
    deps) printf 'test-dependency\\n' ;;
    info) printf '{}\\n' ;;
  esac
}
setup_install
'''.replace("FAILING", failing))
                self.assert_failed(result, "SIMULATED_FAILURE")
                self.assertNotIn("INSTALL_CALLED", result.stderr)


if __name__ == "__main__":
    unittest.main()
