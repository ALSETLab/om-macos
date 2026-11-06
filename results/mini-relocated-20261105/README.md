# Mini relocated-app numerical acceptance, 2026-11-05

All documented numerical routes pass on this M2 Pro Mini under the explicitly selected **CLT/SDK 27.2** profile. This is acceptance of the transferred notice-integrated app, not an OpenModelica source rebuild. **Full GUI acceptance is not granted**: direct Computer Use completed the functional checks but exposed a Qt Cocoa accessibility failure during result-tree expansion. [GUI observations and CSV verification](gui-validation.json). The [manual checklist](GUI-CHECKLIST.txt) preserves the earlier prepared handoff, not the current execution status. [Structured status](status.json).

## Starting state and transfer

The [pre-change inventory](initial-host-inventory.txt) directly verifies Mac mini Mac14,12, Apple M2 Pro, 32 GiB RAM, macOS 27.2/build 26B123. CLT/SDK 27.2 and Homebrew with gh were already present. Full Xcode is absent. This differs from the earlier preserved screenshot baseline; do not claim a dependency-free or pristine-machine starting state. Physical identity relative to the original M2 Pro is unestablished.

All six transfer SHA256 entries pass after the source archive arrived. The offline bundle matches handoff commit `05c8c6a08d39ca52107b5923bd0ebf3828ff294b`, which fetched origin/main still names. Deep/strict signature and the initial static 100-image audit pass.

The first native isolation attempt failed at compiler version with signal 9 and empty output, alongside Gatekeeper rejection. [Failure](native-isolation-01.json). The owner reported approving this specific app via macOS; the fresh second attempt passes. Quarantine remains present (flags 0081 before, 00c1 after); the agent did not remove it or alter security policy. This is an owner-approved ad-hoc test, not notarized download acceptance.

## Executed numerical checks

| Route | Result and evidence |
| --- | --- |
| Native isolation with fresh HOME/TMP and denied Homebrew/old/user roots | [PASS](native-isolation-02.json); named readable control file is denied |
| OpenIPSL 3.1.0 SMIB, IEEE9, IEEE14, Nordic44 | [PASS](regression-models.json), original tolerances and Nordic44 settings |
| Fresh ME export, native reference, independent FMPy | [PASS](regression-me-export.json) |
| Five fresh ME reimports and OMSimulator | [PASS](regression-me-import.json) |
| Fresh Modelica-FMI decay/dual-SMIB CS and repeats | [Build PASS](regression-cs-build.json), [repeats PASS](regression-cs-repeat.json) |
| Genuine CS-only, five processes per host, output derivatives | [PASS](regression-cs-only.json); within-host repeated CSVs identical |
| Two coupled CS-only FMUs, both dependency cases, four steps, analytical/recurrence/convergence checks and repeats | [PASS on fresh scoped rerun](coupled-rerun-01.json); maximum cross-host difference 2.5591e-14 |
| Post-numerical generated simulator dependency audit and app signature | [PASS](post-numerical-audit.json); ten supplied simulators plus app, no forbidden Homebrew/old-root dependency |

The [primary full-suite driver retains FAIL](full-regression-01.json): its last stage encountered a hardcoded `/opt/homebrew/bin/cmake`. The earlier stages remain valid. [Failed coupled attempt](coupled-failed-01.json). CMake now resolves from the runner's selected validation PATH and records its path; the separately rerun coupled stage passes with the app's bundled CMake/Ninja. No numerical algorithm, model equation, tolerance, repeat count or FMI repair changed. The primary failure is not overwritten or relabeled.

Native isolation passed before installing validator dependencies. Only afterward, existing Homebrew installed Python 3.15.2 and its dependencies with auto-update disabled. A fresh ARM64 venv installed all 19 exact wheel versions with `--require-hashes`; no laptop venv was copied. [Validator environment](validator-environment.json), [post-install Homebrew inventory](post-validator-homebrew.txt). The package runners select packaged/system tools; external Python/FMPy dependencies are a separate validator profile. All FMUs and imported wrappers were regenerated here.

## Direct GUI checks and confirmed defect

The owner’s switch from Full Access to an approval-based mode was followed by successful Computer Use access; earlier denials without a dialog remain in the session history. The preview launches through macOS App Translocation and loads its bundled Cocoa/Qt/WebEngine components. [Process evidence](gui-process-evidence.json).

Rendered HTML Documentation, description edit/save/reopen, fresh decay CSV/plot, populated catalog, actual ModelicaReference 4.0.0 package installation and separate explicit load, and bundled OpenIPSL Examples browsing pass. OpenIPSL’s Install action correctly reported the bundled 3.1.0 as already installed; it was not a fresh download. Fresh CS-only simulation/voltage plotting passes the unchanged native comparison. Fresh coupled GUI simulation matches the CLI grid exactly for x/z/y; both curves were visibly plotted after recovery. A normal quit, cold relaunch, Documentation/catalog check and a fresh four-worker decay build also pass. [Full observations](gui-validation.json), [decay CSV](gui-decay-final.csv), [coupled CSV](gui-coupled.csv).

While switching result trees after multiple successful simulations, a Qt Cocoa accessibility exception left OMEdit in its crash handler waiting for a child process. [Sanitized stack sample](omedit-accessibility-sample.txt). The sample reaches `QMacAccessibilityElement initWithId:role:` and an NSArray index access through `QAccessibleTable::modelChange`. The existing lifetime patch does not change this initializer; pinned source contains assertion-only checks before row/column array indexing. Stale/out-of-range row handling after a model change is a candidate diagnosis, not a validated repair. A related zero-row warning appeared after cold launch.

The owner Force Quit the unresponsive app after evidence capture. Recovery and subsequent functional checks do not erase the defect. **High effort diagnosis would help** establish a minimal reproducer and an isolated ABI-matched fix in a separate candidate. The signed transferred app is unchanged and its final deep/strict signature passes. No blanket GUI or release pass is claimed.

## Source and release boundaries

The source archive's outer checksum passes. Internal manifest checks match 14,192 of 14,193 files; the remaining `._testRunner` AppleDouble member differs from the manifest and macOS tar consumes it as metadata. [Verification](source-kit-verification.json), exact hashes and classification in [status](status.json). Preserve this packaging exception; no complete internal-integrity or distribution-clearance claim is made.

The [signing preflight](signing-preflight.json) finds no valid Developer ID Application identity. The app remains ad-hoc signed; notarytool is available, but no keychain change, enrollment/payment or Apple upload occurred. Full source/notice/static-link/Chromium mapping and a signing-compatible replacement/rebuild route remain open.

Original M2 Pro/M2 Max evidence and installations are preserved. New stress research stays paused; no OM-team contact or repository visibility/access change occurred. Raw logs, screenshots, binaries, source trees and caches remain outside Git. [Import hashes and normalization](IMPORTED-FILES.json).
