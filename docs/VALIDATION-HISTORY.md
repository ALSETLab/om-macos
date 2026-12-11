# Validation history through 2026-11-16

This preserves the former front page as a dated record. Statements about privacy,
pauses, and next steps describe their historical checkpoint. For the current
entry point use the [README](../README.md); for publication scope use the
[public source release guide](PUBLIC-RELEASE.md). Local links have been relocated;
recorded results and scientific conclusions are unchanged.

# OpenModelica on Apple Silicon macOS

Rebuild recipes, targeted patches, model fixtures, and validation evidence from an Apple M2 Pro Mac mini. Original-host rebuild: **2026-11-02** (original checkpoint: 2026-11-01), OpenModelica **v1.27.2**, macOS **27.2**, Xcode/SDK **27.2**.

Start with [REBUILD.md](../REBUILD.md) to recover the installation and [the developer handoff](../docs/UPSTREAM-HANDOFF.md) to review the defects and fixes. This repository is a private ALSETLab recovery and review checkpoint; it is not an official OpenModelica distribution.

The source/evidence handoff is tagged `om-team-review-2026-11-16`; see [the frozen handoff record](../docs/OM-TEAM-HANDOFF-20261116.md) and [audit](../results/maintainer-handoff-20261116/README.md). External contact and access changes remain on hold.

For the OpenModelica team, use the [maintainer review guide](../docs/OM-TEAM-REVIEW.md), [patch review index](../docs/PATCH-REVIEW-INDEX.md) and [project next steps](../docs/PROJECT-NEXT-STEPS.md). They identify the tested baseline, reusable inputs, external-project changes and remaining requirements for supported macOS releases.

For the named launcher and version-selectable acceptance command, see [daily use](../docs/DAILY-USE.md). The separate [developer-preview packaging work](../docs/NATIVE-PACKAGE.md) keeps relocation/signing requirements distinct from the validated installed-prefix baseline.

The [2026-11-05 release preparation](../results/release-readiness-20261105/README.md) adds verified source/notice recovery, a notice-integrated preview copy and successful native checks with Homebrew/old build paths denied. [Fresh-account testing](../docs/FRESH-USER-TEST.md), [license review](../docs/PACKAGE-LICENSE-REVIEW.md) and [signing setup](../docs/SIGNING-AND-NOTARIZATION.md) remain separate from a supported-release claim. Existing installations are preserved; OM team contact is on hold. Continue the clean-install Mini work with the [local transfer handoff](../docs/MINI-LOCAL-HANDOFF.md).

| Accepted local scope | Evidence |
| --- | --- |
| Native CLI, Decay analytical check, pinned MSL ChuaCircuit, Mach-O/FFI loading | [CLI results](../results/CLI-TRIAL.txt), [manifest](../results/CLI-BUILD-MANIFEST.json) |
| OMEdit open/edit/save, library browsing, Documentation, simulation, plotting, Finder relaunch | [GUI acceptance](../results/GUI-INTERACTIVE.txt), [manifest](../results/GUI-BUILD-MANIFEST.json) |
| OpenIPSL SMIB, IEEE9, IEEE14 and a model-specific Nordic44 workaround | [OpenIPSL results](../results/OPENIPSL-ACCEPTANCE.txt) |
| FMI2 ME export and isolated OMSimulator/OpenModelica import repairs | [ME results](../results/FMI-IMPORT-REPAIR.txt) |
| Modelica-FMI v0.0.11 ownership repair and native ARM64 CS import | [CS results](../results/FMI-CS-REPAIR.txt) |
| Genuine CS-only SMIB with explicit physical-state selection | [CS-only results](../results/FMI-CS-ONLY.txt) |
| Two coupled linear CS-only FMUs in FMPy, Modelica-FMI and OMEdit | [Coupled results](../results/FMI-COUPLED.txt) |

The coupled case covers two real-input dependency cases, four communication steps, repeated runs and an analytical reference. Maximum cross-host difference is 2.56e-14; continuous-time error converges at first order. These results do not establish general FMI compliance, nonlinear/event-rich coupling, FMI3, input interpolation, or algebraic-loop support. Nordic44 at tolerance 1e-8 still times out after its t=2 event. The full upstream regression suite and 3D animation were not validated.

## M2 Max laptop continuation, 2026-11-03

The second-machine rebuild passes CLI, compiler/FFI/link checks, OpenIPSL, all documented numerical FMI routes, and actual interactive OMEdit acceptance completed2026-11-04. The starting inventory supports fresh dependency restoration on an existing laptop, not a pristine-machine claim. See [laptop results](../results/M2MAX-LAPTOP-2026-11-03.txt) and [structured evidence](../results/M2MAX-LAPTOP-2026-11-03.json). The original M2 Pro evidence is preserved.

The user's package-manager OpenIPSL 3.1.0 also passes the four Mac mini cases and the ME/Modelica-FMI CS/CS-only numerical routes, with separate [2026-11-04 evidence](../results/openipsl-3.1.0-20261104/README.md). The earlier pinned 3.2.0-dev result is preserved.

## Mini relocated-app continuation, 2026-11-05

The transferred notice-integrated preview now passes every documented numerical route under an explicit CLT/SDK 27.2 profile, including a fresh coupled rerun after correcting the runner’s CMake lookup. This is relocated-app acceptance, not a compiler rebuild. Starting inventory already contains CLT/Homebrew. Direct GUI functional checks were exercised, but a confirmed Qt Cocoa result-tree accessibility failure blocks full GUI acceptance; release review remains open. See [Mini evidence](../results/mini-relocated-20261105/README.md).

## Mini Cocoa repair, 2026-11-06

A separate candidate with a newly compiled Cocoa accessibility plugin now passes the documented GUI and full numerical acceptance under CLT/SDK27.2. The original preview and earlier evidence are unchanged. See [the repair and limits](../results/qt-a11y-destroy-event-20261106/README.md) and [reproduction recipe](../docs/QT-COCOA-DESTROY-EVENT.md). This is a Cocoa-only rebuild and relocated-app result; distribution review/signing remain open.

## Mini source-paired preview r1, 2026-11-06

A versioned copy now carries source/patch notices and a paired checksum-verified source kit. Read-only mounted CLI/decay/signature and source binding pass. The checked Standard-account kit is ready; owner login and distribution/signing review remain open. See [r1 preparation](../results/mini-preview-r1-20261106/README.md).

## Repository contents

- `scripts/`, `models/`, `patches/`: build and validation inputs. Read [patch status](../patches/FMI-PATCH-STATUS.txt); two event-runtime patches are excluded experiments.
- `plans/`, `research/`: chronological recipes, source references and exact recursive source pins. Earlier limitations can be superseded by later results; this README and REBUILD.md are the entry points.
- `results/`, `logs/`: compact successful and failed evidence, plus selected numerical CSVs. They are intentionally tracked.
- `locks/`: the Modelica-FMI Cargo lock and recorded Modelica package metadata. Python wheel hashes are in `scripts/fmi-requirements.txt`; toolchain inventories are in the build manifests.
- `provenance/`: source-file hashes, privacy transformations and checksums for this snapshot.
- [BSD-3-Clause license](../LICENSE) and [scope](../LICENSE-SCOPE.md): original ALSETLab material; `LICENSES/` and [third-party notices](../THIRD_PARTY_NOTICES.md) preserve upstream terms.

The generated `models/*FMI_CS*.mo` and `models/SMIB_FMI_ME.mo` files are **reference snapshots**. Their resource paths have been normalized and their FMU GUIDs belong to the original exports. Regenerate them using the recipes before running on another installation. The source fixtures and validation runners are the reproducible inputs.

## Reproducibility boundary

A **fresh checkout/source/build/cache rebuild passed on the original M2 Pro on 2026-11-02**, including CLI, OMEdit/Qt, OpenIPSL and the documented FMI acceptance routes. See [the dated report](../results/FRESH-REBUILD-2026-11-02.txt) and [machine-readable results](../results/FRESH-REBUILD-2026-11-02.json). The subsequent M2 Max laptop result is recorded above; [the handoff](../docs/M2-LAPTOP-HANDOFF.md) records the required starting-state checks.

The fresh rebuild used existing macOS/Xcode/Homebrew dependencies and GUI preferences. Modelica libraries, Python/Rust environments and generated inputs were recovered separately. **A pristine clean-machine test remains unclaimed.** The M2 Max laptop CLI/numerical continuation is recorded separately above; its interactive GUI checks passed on 2026-11-04. This is a tested recipe/evidence checkpoint, not a bit-for-bit or offline build guarantee.

Homebrew binaries, Xcode, upstream source checkouts, compiled applications, FMUs, Cargo caches and Python environments are not vendored. Exact observed versions and source pins are recorded. Historical Homebrew bottles may need separate recovery if the upstream package set changes. The Qt Cocoa override uses private ABI and must be rebuilt or removed before changing Qt.

The validated installed-prefix app depends on its local prefix and Homebrew libraries. That baseline app is not relocatable. A separate [developer-preview relocation result](../results/daily-use-20261104/README.md) passes numerical/dependency/signature and same-host GUI checks, with release requirements still pending. Historical machine paths are normalized to `/Users/USER` and `/path/to/om-macos`; they are evidence labels, not commands to paste unchanged.

Run `python3 scripts/verify-repository.py` for static checks and `shasum -a 256 -c provenance/SHA256SUMS.txt` to verify the checkpoint. See [provenance notes](../provenance/README.md).

## Mini permissions correction, 2026-11-07

The actual Standard-account r1 run failed on owner-only packaged resources. A separate r2 copy preserves runtime bytes/signatures/quarantine, passes access/integrity and owner-account native/mounted checks, and is ready for the account retry. [Failure and correction](../results/mini-preview-r2-20261107/README.md), [current instructions](../docs/MINI-PREVIEW-R2.md). Actual r2 account/GUI acceptance remains pending.

## Mini Standard-account acceptance, 2026-11-08

The r2 preview passes actual Standard-account native isolation and baseline GUI checks after a separate catalog/cancel B retry. The initial agent installation error and retained AES side effect remain documented. See [acceptance and limits](../results/mini-standard-account-20261108/README.md) and [account workflow](../docs/MINI-STANDARD-ACCOUNT.md). This adds account/GUI evidence, not a compiler rebuild or release clearance.

## Current recipe and resumed science, 2026-11-08

A fresh preview now reproduces both Cocoa repairs and the permission fix from current recipes, using preserved compiler inputs on the original M2 Pro. [Package/source evidence](../results/reproducible-preview-20261108/README.md) records numerical isolation, independent FMI routes, component mapping and the executed 24-framework replacement test. [Single-FMU stress testing](../docs/SCIENTIFIC-STRESS-TESTS.md) has resumed:216 expanded analytical cases pass in both control/repaired variants. No new compiler rebuild, pristine account, complete distribution clearance or notarization is claimed.

## Exact-preview GUI and reduced FMU case, 2026-11-09

The reconstructed preview passes owner-account Documentation/simulation/plotting/result-tree and cold-relaunch checks, with unchanged payload/signature. A one-FMU replay now reproduces the earlier coupled error and identifies sensitivity to communication-time arithmetic; the local restart experiment passes both tested clocks. See [GUI/science evidence](../results/gui-science-20261109/README.md) and the [portable reproducer](../docs/HELD-INPUT-REPRODUCER.md). Table-cache warnings, exact-new-artifact Standard-account coverage and the existing release gates remain open.

## CVODE history diagnosis, 2026-11-09

[Solver traces and a controlled restart](../docs/CVODE-CLOCK-DIAGNOSIS.md) now isolate the reduced FMU failure to retained multistep history at the final input change. Observational tracing leaves outputs byte-identical; restarting only at that boundary preserves earlier values and removes the failure. This adds diagnostic evidence and a reusable runner, without changing installed runtimes or promoting the experimental repair.

## Bounded input-restart regression, 2026-11-09

The [720-run matrix](../docs/INPUT-RESTART-MATRIX.md) passes all 360 repaired cases while preserving six unmodified replay failures. Both clocks, nearby exported tolerances/steps, initialization and unchanged-input behavior are covered;324 byte-identity checks and an independent 50-digit numerical verification pass. [Evidence and limits](../results/input-restart-matrix-20261109/README.md) keep the repair confined to fresh FMUs. Multiple-input/parameter and lifecycle behavior remain the next scope review before broader coupling or promotion.

## Input guard and lifecycle review, 2026-11-09

The [scope review](../docs/INPUT-LIFECYCLE.md) found an unsigned comparison that treated non-input references as inputs in the experimental restart guard. The generator now rejects the unsigned invalid sentinel. All 384 focused multiple-input/reset trajectories pass, and all 720 earlier numerical CSVs remain byte-identical after regeneration. [Evidence](../results/input-lifecycle-20261109/README.md) keeps fixed-parameter initialization distinct from untested live tuning and preserves the legacy patch artifacts. The repair remains FMU-local.

## Corrected-guard cross-host regression, 2026-11-09

The [established two-FMU route](../docs/COUPLED-GUARD-REGRESSION.md) now passes through FMPy and fresh Modelica-FMI wrappers with the corrected guard. All eight gain/step combinations and eight repeats pass; largest host difference is 2.56e-14. [Independent numerical/resource/loader evidence](../results/coupled-guard-20261109/README.md) preserves the verifier-layout correction and confirms unchanged installed files. This adds numerical regression coverage, not GUI or installed-runtime promotion.

## Scheduled internal-event boundary, 2026-11-09

The [next bounded matrix](../docs/SCHEDULED-EVENT.md) finds a new failure: 55/64 main cases and 13/16 repeats complete;12 total runs return FMI fatal when CVODE restarts across a one-increment interval near the sample event. All 2,250 returned observations meet the fixed limits, but 230 planned observations are missing. [Preserved evidence](../results/scheduled-event-20261109/README.md) includes exact interval traces, partial CSVs and a separate discrete-real-output export limitation. No runtime fix or promotion is claimed. Next validate narrowly scoped tiny-substep handling before broader coupling.

## Tiny event-boundary candidate, 2026-11-10

An [opt-in initial-step hint](../docs/TINY-STEP-CANDIDATE.md) removes the scheduled-event failures: all 160 candidate event/neighbor cases pass, including exactly contiguous clocks. Historical 720-input, 384-lifecycle and both-host coupled CSVs remain unchanged. The full focused gate still fails on large-derivative/large-absolute-time probes; [evidence](../results/tiny-step-20261110/README.md) preserves those outcomes. The candidate remains FMU-local and experimental. Next isolate the remaining accuracy case before promotion.

## Absolute-time accuracy diagnosis, 2026-11-10

The [remaining failure](../docs/TIME-ORIGIN-DIAGNOSIS.md) now reproduces in one constant-input step of standalone CVODE. A mismatch between integrated step length and rounded absolute-time advance quantitatively explains the returned state error. All 36 main controls starting at zero pass; the origin1024 failures remain preserved. [Evidence](../results/time-origin-20261110/README.md) includes 80 main/repeat runs, 12 byte-preserving traces and six native comparisons. This completes the diagnosis without changing installed runtimes; next test a solver-local elapsed clock with physical model time and event semantics preserved.

## Elapsed-clock candidate, 2026-11-12

The [solver-local clock experiment](../docs/ELAPSED-CLOCK-CANDIDATE.md) passes all174 focused FMI cases and the planned720-input,384-lifecycle and coupled/cross-host regressions while preserving physical model time. A native root-enabled test exposes a separate physical-time rounding plateau, so the original full gate remains failed. [Evidence](../results/elapsed-clock-20261112/README.md) retains that failure, controlled diagnosis and compatibility limited to the existing FMI configuration with CVODE roots disabled. No installed runtime was changed.

## Clock-resolution and aging boundaries, 2026-11-12

The [next bounded investigation](../docs/CLOCK-RESOLUTION-BOUNDARY.md) passes all 74 unchanged-input aging trajectories through elapsed 2^20 seconds, reusing the existing experimental FMUs. The native root matrix retains six fatal stops and finds four completed absolute-clock root-time misses; neither clock representation provides general root-enabled clearance. [Evidence](../results/clock-resolution-20261112/README.md) preserves all 124 CSVs/logs, independent checks and source/binary binding. Installed runtimes remain unchanged. The next bounded task is the separate minimal CS discrete-output exporter reproducer.

## Minimal discrete-output export failure, 2026-11-12

The [exporter reduction](../docs/DISCRETE-OUTPUT-EXPORT.md) isolates a two-variable failure involving a reinitialized continuous output state and a sampled discrete Real output. Native simulation and ME export succeed; CS-only export fails reproducibly. Three single-change controls pass, while simple discrete outputs alone export successfully. [Evidence](../results/discrete-output-20261112/README.md) records 71 compiler cases, all 18 runnable FMI checks passing and three missing-FMU skips. No installed compiler/runtime changed; a consistent backend/codegen repair remains next.

## Discrete-output compiler candidate, 2026-11-14

The [isolated repair](../docs/DISCRETE-OUTPUT-CANDIDATE.md) passes all 58 candidate compiler cases, restoring the minimal and original CS exports while preserving continuous-output derivatives. The matched control retains three expected failures. All 37 runnable FMI workers pass; three missing-control-FMU workers remain skipped. [Evidence](../results/discrete-output-fix-20261114/README.md) binds the paired module rebuild, numerical checks and unchanged installation. A fresh normal compiler build and wider regression remain before promotion.

## Fresh full compiler candidate, 2026-11-15

The [normal full CLI build](../docs/DISCRETE-OUTPUT-FULL-BUILD.md) now passes with the exporter repair, including fresh bootstrap/compiler generation and runtime compilation. All58 focused cases and the broader native/ME/CS/coupled regressions pass; focused CSVs match the incremental candidate exactly. [Evidence](../results/discrete-output-full-build-20261115/README.md) preserves both dependency-layout setup failures and the successful continuation. Existing dependencies and the working app remain unchanged. GUI preview integration and package acceptance are next before promotion.

## Fresh GUI/compiler candidate, 2026-11-15–16

The [separate rebuilt preview](../docs/DISCRETE-OUTPUT-GUI.md) now passes relocation, dependency isolation, all58 focused exporter artifacts, broader FMI regression and visible GUI acceptance, including actual ResetOutputStamp CS export. Its original/relocated machine code and loaded components are bound. [Evidence](../results/discrete-output-gui-20261115/README.md) preserves134 exact CSVs, source/build receipts and original app/config integrity. The existing working preview is unchanged; candidate promotion, other-account/host acceptance and release/upstream gates remain separate.
