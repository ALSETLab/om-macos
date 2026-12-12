# Dependency setup validation — 2026-12-11

**Historical Windows preparation record.** The later Mac session reports a
successful native GUI setup/build. See [the dated result](CLEAN-MAC-RESULT-20261211.md)
for its scope, interventions and verified compact evidence collection. The
statements below describe the earlier Windows session and are preserved.

The new [setup script](../scripts/setup-macos.sh) and
[clean-Mac instructions](CLEAN-MAC-SETUP.md) prepare a dependency installation
test. No Mac was reset, changed, or used to execute this script in this session.
Existing numerical/GUI results describe earlier artifacts only.

## Checks performed

- Compared the 19 direct formula selections against upstream Ruby recipes at
  core commit `7b287a32b04dc693d87e5b970cd0f1984b88ceb5`. The critical Qt, Boost,
  Python and build-tool selections agree with the recorded manifests. Libtool
  2.6.2 is a new explicit setup selection, as explained in the setup guide.
- HTTP availability checks succeeded for all 19 direct bottles (ARM64 macOS 27,
  or the universal Vulkan headers bottle) and the exact native Corretto archive.
  Verified the archive's top-level JDK directory from its initial tar records.
  Full bottle/JDK payload checksum validation will occur on the target Mac.
- Retrieved the pinned official Homebrew installer and computed its SHA256;
  the setup lock uses that value. The Corretto lock uses the checksum published
  in its exact upstream release. No unpinned Java download is used.
- `python -I -B tests/test_macos_setup.py -v`: **13 tests pass**, including
  host/version subcases, unmanaged-prefix preservation, resuming a managed
  prefix, changed-lock refusal, cache/download hash failures, wrong active Qt,
  CLI without Qt, check mode, and stopping before formula installation when
  metadata validation or fetching fails.
- The existing build-guide harness passes **four Bash syntax checks and nine
  simulated control-flow cases** after preserving setup's `OM_JAVA_HOME`.

The tests run functions in Git Bash with command doubles. Git Bash's SHA256 tool
stands in for macOS `shasum`; no live installation command runs. Initial harness
failures due to the missing Windows `shasum` and escaped Windows temporary paths
were corrected in the harness, then the complete suite passed.

## Required native checks

Homebrew Ruby execution of [the bottle metadata gate](../scripts/check-setup-bottles.rb),
the complete transitive bottle downloads, installation/post-install behavior,
Apple toolchain checks, Java execution and the resulting OpenModelica build
remain pending. Ruby is supplied by the pinned Homebrew; it was not executed on
this Windows host. The metadata gate requires a bottle for every formula in the
resolved dependency closure before formula installation starts.

Record the selected repository commit, setup logs/inventory, build stages and
interactive OMEdit acceptance on the fresh Mini. Preserve failed attempts. A
successful setup alone does not establish a clean compiler/GUI rebuild, exact
historical binary reproduction, or coverage of the later experimental repairs.

## Ownership correction — 2026-12-12

Cursor's focused review found that the original setup wrote its ownership marker
before invoking the Homebrew installer. After an early failure, a separate
Homebrew installation with an empty Cellar could therefore be mistaken for a
managed prefix on retry and have its Git pins changed.

The corrected script writes a unique, paired ownership receipt only after the
official installer returns success. Matching receipts must remain in the setup
state and Homebrew's `.git` directory before any resumed install proceeds. The
prefix is checked again after downloads, before the installer starts. A partial
installation, replaced prefix, missing receipt, or old intent marker stops the
attempt for investigation. Read-only `check` does not require these receipts.

`python -I -B tests/test_macos_setup.py -v` passes **19 tests** on Windows with
Git Bash, including the original download/cache, host, formula and metadata
guards. New cases verify absence of a pre-install ownership claim, successful
installer/pin-failure resumption without rerunning the installer, refusal and
preservation of an external installation after download failure, refusal of a
failed installer's partial prefix, legacy intent-marker refusal, replacement
prefix refusal, and a prefix appearing during downloads. Bash syntax also
passes. The installer, Git pin fetch and UUID generator use command doubles in
these tests; no native installer or dependency command ran.

The successful Mac build used recipe `a730697`, before this correction. Its
checkout, installation and evidence remain unchanged. These tests establish
the revised guard behavior, not a native Mac installation of the revised setup.
