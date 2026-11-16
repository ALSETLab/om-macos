# GUI preview integration of the discrete-output repair

This continuation builds a separate complete GUI/compiler preview from pinned v1.27.2 source plus the five accepted GUI patches and the two-line experimental exporter patch. The [predeclared scope](../research/DISCRETE-OUTPUT-GUI.json) was committed at `3413fdd` before execution. The preceding [fresh CLI build](DISCRETE-OUTPUT-FULL-BUILD.md) remains its own accepted experimental checkpoint.

The candidate uses the normal GUI CMake/Ninja recipe with a new source, build, installation and disabled empty compiler cache. The two-patch Cocoa plugin is rebuilt against the unchanged recorded Qt private ABI. Qt frameworks and toolchain packages are reused. The existing ME/OMSimulator repairs are rebuilt from the new source/build, and the already repaired standalone Modelica-FMI package is copied with hashes verified; this is not a new Rust runtime build.

## Reproduction sequence

Use a fresh unsynchronized build root. Recover pinned sources with `prepare-full-compiler-source.py`, then `stage-gui-candidate-source.py --root "$BASE"`; the latter verifies all nine commits and clean worktrees, renames only the fresh checkout to the GUI layout and applies the explicit six-patch list. Run the unchanged `run-gui-trial.sh` configure/build/install/smoke/msl stages with `OM_BUILD_ROOT="$BASE"` and `CCACHE_DISABLE=1`, inspecting each stage result.

Run `build-cocoa-plugin.py` into a fresh root using the hash-verified Qt downloads, then `stage-gui-preview-inputs.py` with the new base, Cocoa manifest and preserved standalone Modelica-FMI package. Run `prepare-fmi-repairs.py --base "$BASE" --output-directory "$BASE/fmi-repair-rebuild-01"` to generate the existing ME/OMSimulator repair inputs from this build. The experimental exporter patch does not introduce an FMI solver/runtime policy change.

The native package builder now accepts optional `--profile-name` and `--bundle-identifier` arguments. Defaults preserve the previous preview behavior. This candidate selects `OpenModelica-1.27.2-discrete-output-20261115` and `org.alsetlab.openmodelica.preview.discreteoutput20261115` so GUI testing has separate configuration/work directories and app identity. The original preview payload and existing configuration are recorded before work and rechecked afterward.

Package using the existing [native preview recipe](NATIVE-PACKAGE.md), a verified OpenIPSL 3.1.0 source profile and the new Cocoa manifest. Retain the prior notice/source coverage limitations. Move the new app to a separate location containing spaces before acceptance. `check-package-isolation.py` supports repeatable `--deny-prefix` arguments for additional previous build/dependency roots; its default behavior is unchanged.

## Acceptance scope

Run the strict signature, recursive dependency/access audits, five existing Cocoa probes, fresh-HOME denied-dependency native suite, independent packaged FMI suite, and all 58 focused exporter cases with actual binary binding. Earlier numerical bounds and frozen fixtures remain unchanged.

Visible checks cover Documentation, dedicated decay edit/save, three CSV simulation/plot/result-tree cycles, filtering, normal quit and a cold-launch repeat. The minimal `ResetOutputStamp` model is also simulated and exported as FMI2 CS from OMEdit, with the exported artifact checked independently. Record any incomplete or failed action as such; CLI success does not substitute for visible GUI acceptance.

The build and acceptance completed on 2026-11-16; the output directories retain the 20261115 start date. [Archived evidence](../results/discrete-output-gui-20261115/README.md) records PASS within this scope. Normal CMake/Ninja completed all 5,837 targets in 466.60 seconds, with six successful staged steps and an empty disabled cache. Full source, generated module interfaces, fresh bootstrap and installed-file hashes are bound by `audit-gui-candidate-build.py`. All 39 focused FMUs retain the prior CVODE/interface runtime policy. This work does not replace the working app or authorize upstream contact, external binary distribution, access changes or Developer ID/notarization. Earlier solver clock/root failures remain open. This is owner-account integration with existing Qt/toolchain dependencies, not a clean-machine or full Qt build.


## Executed result

The separate notice-integrated app was relocated to a path containing spaces. All 15,623 file/symlink entries and file modes match the staged copy; raw and relocated OMEdit, compiler, CLI and Cocoa `__TEXT,__text` digests match. Strict deep signatures, recursive Mach-O dependencies, package access and all five Cocoa probes pass. Existing Qt frameworks and build packages were reused; the Cocoa plugin alone was rebuilt. Modelica-FMI was copied with all file hashes checked; the existing ME/OMSimulator fixes were freshly rebuilt.

Fresh-HOME process isolation passes with Homebrew, the new build root, the Nov2 dependencies, Nov8 preview tree and preceding CLI build denied. The four OpenIPSL 3.1.0 models and native ME/CS routes pass. The separate packaged-toolchain FMI suite passes independent FMPy ME, ME re-import, CS, CS-only/repeats and coupling. The coupled 50-digit audit covers 7,026 points, eight repeat identities and actual Modelica-FMI/FMU loads; only that established coupled fixture receives the unchanged FMU-local input-restart helper.

The frozen exporter matrix passes all 58 artifacts,20 CS workers,39 mapping checks and45 continuous-output derivative values. Independent verification covers339 native and100 FMI points. All19 native and20 CS CSVs are identical to both PR22 and the preceding full CLI build. The optional `--packaged-toolchain` runner switch selects the chosen prefix and system tools; it does not change fixtures, solver flags or numerical limits.

Direct GUI checks rendered Documentation, saved an edit, simulated decay three times, plotted all three curves, filtered/cleared/collapsed/expanded result trees, quit normally and repeated simulation/plotting after a cold launch. All four decay CSVs are identical; each has102 rows and maximum error2.7321e-8 against exp(-t), below the unchanged1e-6 GUI bound. Qt table-cache warnings remain. AX clicks occasionally required screenshot-based control selection; initial blank Documentation painted correctly on the next observation. No app repair was needed.

The unmodified two-variable ResetOutputStamp model also simulated natively and exported through File → Export → FMU using explicit FMI2.0, CS-only, native platform and CVODE preferences. The exported artifact excludes discrete y from derivative mapping and preserves x's derivative. Independent FMPy execution at tolerance1e-12 verifies five points and five derivative values, with an actual loaded ARM64 binary hash. GUI/native and GUI/FMI trajectories match the focused CLI artifacts exactly. `verify-gui-preview.py` accepts an explicit session-log path; its initial local-path version and passing run remain preserved beside the portable rerun.

Full original-app payload/symlink hashes and its existing configuration file remain unchanged. The candidate's payload, symlinks, modes and final deep signature also remain unchanged after acceptance. GUI process identities changed from17420 to17575, both loading the candidate compiler and bundled Qt/Cocoa images. The working preview was not replaced.

## Repeating the acceptance

Use a new acceptance root outside all denied dependency roots, and a new profile/bundle ID when exercising another candidate. Run `audit-macho.py`, `audit-package-access.py` and `run-qt-accessibility-probe.py`, followed by `check-package-isolation.py` with each older root passed as `--deny-prefix`. Run `run-regression.py --suite fmi --packaged-toolchain --openipsl-version 3.1.0` with explicit app/prefix/library/FMPy paths. Run `run-full-compiler-focused.py --packaged-toolchain` with the FMPy virtualenv Python, then `verify-full-compiler-focused.py`. Retain the virtualenv executable path rather than resolving its symlink.

Manual GUI acceptance is required separately. Copy `models/PreviewDecay.mo` and `models/discrete-output/ResetOutputStamp.mo` into the fresh acceptance root; use CSV output explicitly and distinct result filenames. Verify the rendered plot and Documentation directly. Preserve session logs before each relaunch. The GUI verifier checks the saved fixtures, four decay CSVs, native reset CSV, GUI FMU, loader records and original/candidate manifests; it does not certify UI appearance. The recorded manifests and exact invocations in the archive supply the remaining arguments. No compiled app/FMUs or screenshots are stored in Git.

This candidate is ready for a separate promotion or transfer decision. Acceptance on another account/host does not automatically transfer from older app bytes. The two-line source patch remains experimental and excluded from default accepted patch lists. Earlier root/clock failures and release/signing/source-coverage gates remain open; no upstream contact occurred.
