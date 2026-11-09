# Corrected-guard coupled acceptance, 2026-11-09

The established two-FMU tests pass through **FMPy and freshly generated Modelica-FMI wrappers** using the corrected unsigned input guard. All eight gain/step combinations, eight finest-step repeats, two native references and a separate loader-traced repeat pass. The installed compiler/app/importer/library files remain unchanged under the recorded six-file integrity check.

The existing [runner](../../scripts/run-coupled-cs.py), model and numerical criteria were used unchanged from main `ec53574`. See [preflight](preflight.json), [execution profile](execution-profile.json), [full summary](summary.json) and [reproduction recipe](../../docs/COUPLED-GUARD-REGRESSION.md). This run adds cross-host regression evidence after PR14; it does not introduce new coupling equations or promote the local repair into an installed runtime.

## Results

| Check | Result | Fixed criterion |
| --- | ---: | ---: |
| Largest FMPy/Modelica-FMI difference | 2.5591e-14 | ≤2e-7 |
| Largest error against exact held-input recurrence | 3.7811e-10 | ≤2e-7 |
| Largest native continuous-reference error | 5.7306e-10 | ≤1e-7 |
| Communication-step convergence ratios | 1.9944–2.0073 | 1.7–2.3 |
| Worst finest-step continuous-reference error | 0.002744 | ≤0.005 |
| Finest-step repeat identities | 8/8 | Identical CSV bytes |
| Reversed FMPy slave execution order | 2/2 | Identical to normal-order CSV |

The two gains are d=0 and 0.25; communication steps are 0.1, 0.05, 0.025 and 0.0125. Sixteen primary host trajectories, eight host repeats and two native trajectories give **7,026 compared regular-grid points**, each with x,z,y. A separate finest d=0.25 Modelica-FMI loader repeat adds 401 points and is also byte-identical. The eight repeat comparisons already include the two reversed-order FMPy runs; these are not extra cases.

[Independent verification](independent-verification.json) recomputes sampled recurrence and a separate continuous eigenvalue solution at 50-digit precision. The largest difference from the runner's sampled-error report is 6.78e-16. All 26 main CSVs and the extra loader CSV are preserved without newline or numerical normalization. The Modelica-FMI tail to 5.00625 ensures its final sample is available; comparisons remain 0..5, using the last event row at each grid point.

## Fresh FMUs, wrappers and loader binding

Each newly exported CS-only FMU is rebuilt with the corrected `!= (fmi2ValueReference)-1` input guard. Comparing 264 original/exported source files per model finds only `fmi-export/fmu2_model_interface.c` changed. The generated patches are preserved as [StageA](StageA-input-restart.patch) and [StageB](StageB-input-restart.patch). They remain FMU-local experiments.

The importer regenerates both wrappers, and only the established initialization correction is applied: assign `u_start` in Initialization Mode, then set held inputs only in the branch that calls `doStep`. The verifier checks that transformation exactly, plus XML GUIDs and all 269 imported files per FMU against the corresponding archive. Both `darwin64` and `aarch64-darwin` binaries are byte-identical. Archived wrappers under `wrappers/` are evidence snapshots, not portable runtime inputs.

The [actual loader trace](loader-trace.log) confirms `libModelicaFMI.dylib` loads from the app's `omc/lib/omc` directory. Its bytes equal the preflight-protected package library under `libraries/FMI`. The loaded StageA/B dylibs also match the freshly rebuilt/imported FMUs. [Loader repeat](loader-check.json) confirms unchanged numerical output. Main host logs contain 48 matching CVODE tolerance 1e-12 reports; the loader repeat adds two. All 34 main commands and the separate loader repeat exit successfully.

Execution used the original M2 Pro, macOS 27.2/Xcode 27.2, native FMPy 0.3.32/Python 3.15.2 and preserved Nov8 preview. The six protected files are omc, the FMI runtime archive, OMEdit launcher/binary, the Modelica-FMI importer and package library. This is selective integrity evidence, not a full app payload or dependency-isolation audit. No GUI, package/signing or other-host acceptance ran.

## Preserved verification correction

The numerical runner passed immediately. The initial independent verifier then rejected the executable because it assumed a direct `libraries/FMI` rpath. The actual app layout uses the bundled `omc` runtime rpaths. The [failed check](verification-attempt01.log), [status/source hash](verification-attempt01-status.json) and [verifier correction](verifier-layout-correction.patch) preserve that finding. The corrected check resolves actual rpaths, observes the loader and compares library/FMUs by hash. No model, solver setting, acceptance threshold or simulation output was changed to obtain the pass.

Raw outputs are preserved under `/Users/USER/Developer/om-macos-coupled-guard-build-20261109-01/`. [Import provenance](import-manifest.json) binds 43 original/imported artifacts; [command-log hashes](raw-log-receipt.json) retain the full main-run logs outside Git. Personal home paths are normalized; raw CSV bytes remain unchanged. No binaries, caches, screenshots or account settings were imported.

Next: one small scalar model with a scheduled internal event, tested at and between communication points, before larger coupling. Live tunable parameters, rollback, allocation balance, general FMI compliance and installed-runtime promotion remain open. Existing release/signing and upstream-contact gates are unchanged.
