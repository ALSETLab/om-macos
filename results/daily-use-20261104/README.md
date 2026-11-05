# Daily use and relocated preview, 2026-11-04

**Documented numerical and same-host GUI acceptance pass; release requirements remain.** These results supplement the validated laptop baseline without modifying its compiler/app prefixes or replacing earlier evidence. [Structured status](summary.json).

The default branch was brought up to date through [PR1](https://github.com/ALSETLab/om-macos/pull/1), merge `c23fed32c136e642f6a34a398d4e56c39c15aac9`. Daily-use and packaging changes are separate from that completed laptop/handoff merge.

## Executed numerical acceptance

| Configuration | Models | ME/FMPy/reimport/OMSimulator | CS/CS-only/derivatives | Coupled linear |
| --- | --- | --- | --- | --- |
| Accepted prefix, OpenIPSL 3.1.0 | PASS | PASS | PASS | PASS |
| Accepted prefix, OpenIPSL 3.2.0-dev | PASS | PASS | PASS | PASS |
| Moved developer-preview app, OpenIPSL 3.1.0 | PASS | PASS | PASS | PASS |

Each model column includes SMIB, IEEE9, IEEE14 and a freshly built Nordic44 with its accepted DAE/minimal-tearing settings. Each FMI route regenerates its native reference, FMUs and imported wrappers. Repetition counts, communication steps, event exclusions and numerical limits are unchanged. The Rust library is the existing accepted repaired build; its owner-lifetime tests were not rerun. New scientific stress research remains paused.

Full commands and stage results: [3.1.0](installed-3.1.0/regression-summary.json), [3.2.0-dev](installed-3.2.0-dev/regression-summary.json), [moved preview](relocated-preview/regression-summary.json). The adjacent per-stage reports retain numerical comparisons and output hashes. The initial installed-prefix runs preceded the package-toolchain overrides; the moved-preview run exercises the latest runner with the explicit packaged-prefix/runtime arguments.

[Criteria preservation](criteria-preservation.json) confirms 21 numerical functions/files remain unchanged and eight rendered fixture copies match the original 3.2.0-dev or previously accepted 3.1.0 bytes. [Negative controls](negative-controls.json) confirm an incorrect source revision is rejected before creating output and an existing result directory is refused without modification. This preserves the earlier acceptance boundary: tolerance consistency and fresh native/FMI comparisons do not establish independent physical-model validation or broad FMI conformance.

## Launcher and app relocation

The named launcher was created at `~/Applications/OpenModelica 1.27.2 M2 Max.app`. Its [configuration record](launcher-created-final.json) includes protected compiler/app/plugin/Qt hashes. It refuses a different running OMEdit installation, opens the selected app by full path and retains the user-library directory for the package catalog. Shell syntax and plist checks pass. Cold launch and catalog acceptance now pass. Review found that the process guard also needed to recognize the preview executable `OMEdit.bin`; the final launcher refuses that different running app and opens the exact accepted target after normal shutdown. The prior launchers remain preserved locally. The transient launcher has no persistent window, so Computer Use times out waiting for it; the resulting executable path, OMEdit window and populated catalog were verified directly. [GUI observations](gui-acceptance.json), [final launcher configuration](launcher-created-guarded.json) and [handoff log](launcher-handoff.log).

The separate developer preview was staged from accepted laptop components, then copied outside the original build root into a path containing spaces. The [build record](preview-build.json) identifies candidate `package-preview-08` and its selected runtime copies, tools and dependency inventory. Original compiler/OMEdit/Qt/Modelica-FMI code sections are preserved; [code comparison](package-code-preservation.json) checks seven `__TEXT,__text` sections, both repaired ME archives and the identical CS resource/runtime copies. This is not a whole-binary equivalence claim: install names and signatures intentionally change.

The moved app and ten newly generated executables pass the [Mach-O audit](preview-macho-summary.json): **110 roots, 110 images, 1,375 edges, zero problems**, with both the original build root and `/opt/homebrew` forbidden as dependency sources. Numerical tests use only bundled Make/CMake/Ninja and system tools on `PATH`; FMPy/Python are external validation tools. Xcode/CLT remains a runtime compilation prerequisite. The [ad-hoc signature still verifies after all numerical tests](package-post-test-signature.json), with no Python cache written inside the signed app.

The [private-profile helper check](profile-helper-check.json) verifies path refresh and working-directory creation without changing original OMEdit preferences. [Analytical decay](packaged-decay-spaced-working-directory.json) also passes through the app's native CLI wrapper from a working directory with spaces. Actual preview GUI acceptance now passes after app access became available: Documentation rendered, package names/versions populated, a fresh GuiDecay simulation completed, and the selected x curve was visibly plotted. A normal quit/cold relaunch loaded the pinned MSL. The executable, Qt Core/Gui and patched Cocoa plugin were loaded from the moved app. [Independent CSV check](preview-gui-decay.json) finds maximum trajectory error 2.7321e-8 across 102 rows; [CSV](GuiDecay_preview_gui_res.csv). The app plus fresh GUI executable passes a [new dependency audit](preview-gui-macho-summary.json), and the ad-hoc signature still verifies after GUI use. [GUI import provenance](GUI-IMPORTED-FILES.json). This adds same-host GUI decay acceptance to the previously completed numerical FMI routes; mounted-image GUI was not run.

## Preserved packaging failures

- The first shell-wrapper bundle failed signing of its unsigned CLI script. Native wrappers replaced those scripts; this did not change OpenModelica equations/runtime algorithms. [Stage02](failures/stage-02.json).
- An initially signed app retained installed-layout relative RPATHs. Its relocation audit found unresolved runtime/OSG dependencies. The final candidate replaces non-system load paths relative to the copied images and removes old-layout RPATHs. [Initial audit](failures/initial-relocation-audit.json).
- A helper needed link-header padding for later load-command edits. [Stage04](failures/stage-04.json).
- Copying CMake into the compiler's existing `share/cmake` collided with that directory. CMake now has its own nested tool prefix. [Stage05](failures/stage-05.json).
- Resolving the virtualenv interpreter symlink bypassed `pyvenv.cfg` and lost FMPy. The runner now preserves that executable path. [Failure](failures/venv-resolution.log).
- The Unix Makefiles compiler probe used an unquoted recursive Make path containing spaces. The package selects bundled Ninja for CMake exports. [Failure](failures/cmake-make-space-path.log).
- A generated CS executable lacked an external-resource RPATH. The identical repaired Modelica-FMI dylib is now also in the copied compiler runtime directory, which generated simulations already search. [Failure](failures/cs-runtime-search.log).
- A CMake version probe blocked in path normalization from the Codex Documents working directory. Unchanged Homebrew CMake also timed out there, while both staged/moved copies completed from `Developer`. [Controls](cmake-startup-controls.json). No CMake logic/source patch was introduced; the precise filesystem cause was not established. The raw process sample remains local.

All failed roots/logs remain outside Git. The compact reports and selected failed logs are archived here. All **337** result/log files present at `1eaabc2` remain unchanged. [Import provenance](IMPORTED-FILES.json) records original and normalized hashes; path normalization and diagnostic trailing-space cleanup are explicit. No compiled binaries, screenshots or complete user preferences are committed.

## Remaining release requirements

Same-host GUI checks are complete. App access succeeded after the user selected Ask for approval; this is a successful retry, not evidence of a general Full Access defect. No valid Developer ID signing identity is installed. Notarization, complete transitive notice/source review and a fresh-user/second-host package test remain pending. This is an ad-hoc developer preview and a same-host relocation result, not a supported or notarized distribution and not a clean-machine test. See [daily use](../../docs/DAILY-USE.md) and [packaging](../../docs/NATIVE-PACKAGE.md).

## Read-only DMG check

The local developer-preview DMG was created from clean source snapshot `248c439a986a3983f19c3325348988ca4b906cc1`. It is **236,649,861 bytes**, SHA256 `6c8d6b1e93332071e5533b33e56026c19441a17a41cf84709260ae0e0dccb0ca`. The binary remains outside Git; [creation metadata](dmg-summary.json) and [checksum](dmg-checksum.txt) are recorded here.

The image was verified, mounted read-only without browsing, and tested from that mounted app. Signature, CLI version and a fresh analytical decay pass; maximum trajectory error is 2.7321e-8. The app plus generated decay executable passes a [separate dependency audit](dmg-mounted-macho-summary.json): 101 roots/images, 1,237 edges, zero problems, with the old build root, Homebrew and the earlier moved app directory forbidden. [Mounted acceptance](dmg-mounted-acceptance.json). The image was detached normally. GUI execution from the image was not run, and the preview/release limitations above remain.

[PR2](https://github.com/ALSETLab/om-macos/pull/2) tracks delivery of this feature work; GUI and numerical acceptance are complete. PR1 already delivered the laptop baseline and maintainer handoff to the default branch. GitHub records the current review/merge state.
