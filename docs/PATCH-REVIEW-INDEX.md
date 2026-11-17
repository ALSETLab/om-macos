# Patch review index

This index describes the locally accepted v1.27.2 recipe. It does not claim that the changes apply to current upstream branches or have been accepted there. Read [REBUILD.md](../REBUILD.md) for the exact staged commands; never apply `patches/*.patch` as a batch.

The OpenModelica root is `4f2b2b1d9475214ff7fdcf234133226e426c3fb9`. OMSimulator is `81bd489c4cd190397182b8c4892cc3f02f9353d4`, and its 3rdParty gitlink is `d688271c317d4093620076e9d5a1a4030d036446`. [All recursive pins](../research/SOURCE-PINS-v1.27.2.json).

## OpenModelica source candidates

| Patch | Failure and smallest review check | Recipe and evidence |
| --- | --- | --- |
| [OMSICpp guard](../patches/v1.27.2-guard-omsicpp.patch) | C++ runtime OFF still enters OMSICpp. Compare configure/build with that option OFF; a maintained regression should also cover ON. | [CLI runner](../scripts/run-cli-trial.sh), [CLI recipe](../plans/CLI-BUILD-RECIPE.txt) |
| [ARM64 detection](../patches/v1.27.2-arm64-target-detection.patch) | Explicit `CMAKE_OSX_ARCHITECTURES=arm64` is rejected. Check target detection on native ARM64; other architecture combinations need upstream regression coverage. | Same CLI runner; [laptop CLI evidence](../results/m2max-laptop-20261103/stages.json) |
| [FFI install RPATH](../patches/v1.27.2-macos-ffi-rpath.patch) | Installed FFI dylibs cannot resolve siblings/parent runtime. Load from the installed prefix with no build-tree dependency. | [FFI probe](../scripts/probe-ffi.py), [Mach-O audit](../scripts/audit-macho.py), [original probe](../results/CLI-FFI-PROBE.json) |
| [CMake app bundle](../patches/v1.27.2-omedit-cmake-bundle.patch) | QMake placeholders remain empty in the CMake-built Info.plist. Inspect metadata and launch the installed app through Finder. | [Bundle checker](../scripts/check-macos-bundle.py), [GUI recipe](../plans/GUI-BUILD-RECIPE.txt) |
| [macOS RHI selection](../patches/v1.27.2-omedit-macos-rhi.patch) | Qt Quick/WebEngine composition disagrees with QOpenGLWidget. Render Documentation, simulate and plot with the recorded Qt profile. | [GUI runner](../scripts/run-gui-trial.sh), [interactive laptop evidence](../results/m2max-laptop-20261104/gui-interactive.json) |
| [FMI2 Boolean ABI](../patches/v1.27.2-fmi2-boolean-abi.patch) | Generated external-C Boolean arrays and the runtime use incompatible element storage. Review get/set round trips and the repaired ME runs; portable minimal upstream ABI regression remains to be added. | [ME preparation](../scripts/prepare-fmi-repairs.py), [ME checks](../scripts/check-fmi-repairs.py), [laptop ME evidence](../results/m2max-laptop-20261103/fmi-me.json) |

All six patches use paths relative to the OpenModelica root with `-p1`. The accepted ME helper applies the Boolean patch to a copied runtime directory with `-p5`; it replaces one archive member without applying the event experiments. That local archive repair is not a compiler-wide importer integration.

## Separate compiler candidate: discrete Real output derivatives

[The two-guard patch](../research/discrete-output-candidate.patch) targets the pinned OpenModelica root with `-p1`, changing derivative eligibility in `BackendDAEUtil.mo` and derivative-reference mapping in `CodegenFMU.tpl`. It is experimental and explicitly applied by the candidate recipe; it is **not** added to the default three CLI/five GUI patch lists.

The minimal `ResetOutputStamp` fixture combines a reinitialized continuous output state and a sampled discrete Real output. Native/ME succeed while the unpatched CS exporter fails state selection. See the [reduction](DISCRETE-OUTPUT-EXPORT.md), [paired candidate/control](DISCRETE-OUTPUT-CANDIDATE.md) and [minimal model](../results/discrete-output-gui-20261115/gui-verified/ResetOutputStamp.mo). Simple discrete outputs alone were not the failure trigger.

Review both guards together. Required checks preserve continuous-output derivatives while excluding discrete outputs, reproduce the original/minimal/repeat failures in the control, and cover the single-edit controls and historical fixtures. The [fresh CLI build](DISCRETE-OUTPUT-FULL-BUILD.md) and [fresh full GUI candidate](DISCRETE-OUTPUT-GUI.md) pass 58 focused artifacts, 20 CS workers, 39 maps and 45 derivative values with independent checks and unchanged trajectories. GUI native simulation and FMI2 CS export also pass. Current-upstream applicability, full compiler regression coverage and current-candidate second-host acceptance remain open. This patch does not change or promote the failed CVODE clock/root experiments.

## External projects and dependency integration

| Change | Review destination/context | Reproduction |
| --- | --- | --- |
| [fmi4c Apple ARM64](../patches/oms-fmi4c-apple-arm64.patch) | fmi4c platform detection, vendored by the pinned OMSimulator 3rdParty tree. The patch uses paths relative to OMSimulator, `-p1`; upstream submission would need rebasing to the owning source tree. | [ME preparation](../scripts/prepare-fmi-repairs.py), OMSimulator run in [ME checks](../scripts/check-fmi-repairs.py) |
| [Python getTime signature](../patches/oms-python-gettime-signature.patch) | OMSimulator Python binding. Recipe patch targets the installed `capi.py` directory with `-p1`; source lives at `src/OMSimulatorPython/capi.py` and a source PR must target that path. | Same ME preparation/checks |
| Static FMIL/zlib linkage | OpenModelica build/dependency integration; no standalone source patch in this checkpoint. The helper combines the isolated `libfmilib.a` with the profile04 static zlib archive. | [ME recipe](../plans/FMI-REPAIR-RECIPE.txt), command log from the fresh prefix |
| [Qt accessibility lifetime](../patches/qt-6.12.0-accessibility-lifetime.patch) | Backport of recorded Qt commit `b74d6cb3c5e8418602494ae549b60839d88ef858`, against Qt 6.12.0. Preserve upstream authorship; prefer a Qt release carrying the fix after revalidation. | [Qt recipe](../plans/QT-COCOA-FIX-RECIPE.txt), [adapter](../scripts/qt-cocoa-CMakeLists.txt), app-local plugin only |
| [Qt destruction-event guard](../patches/qt-6.12.0-accessibility-destroy-event.patch) | Avoid native peer creation for a dying cell after visible rows change. Local patch on top of the lifetime backport; upstream review pending. | [Controlled regression and local GUI/numerical acceptance](../results/qt-a11y-destroy-event-20261106/README.md), [recipe](QT-COCOA-DESTROY-EVENT.md); app-local plugin only |
| [Modelica-FMI ownership](../patches/modelica-fmi-0.0.11-owner-lifetime.patch) | `modelica/Modelica-FMI` 0.0.11, commit `b6965107aabe4e9218c2c9bb661478e151746296`; apply at that repository root with `-p1`. Includes three Rust tests. | [CS recipe](../plans/FMI-CS-REPAIR-RECIPE.txt), [laptop lifetime test log](../results/m2max-laptop-20261103/rust-owner-lifetime-tests.log) |

## Scoped model/export workarounds

| Workaround | Reusable input | Restriction |
| --- | --- | --- |
| ARM64 FMU directory names | [prepare-arm64-fmu.py](../scripts/prepare-arm64-fmu.py) | Copies identical ARM64 binaries under both expected directories; no Intel/universal support is implied |
| Nordic44 DAE/minimal tearing | [Nordic44 model](../models/Nordic44_Mac.mo), [recipe](../plans/NORDIC44-RECOVERY.txt) | Model-specific; tighter historical tolerance still has a timeout |
| SMIB CS-only state selection | [Export fixture](../models/OpenIPSL_SMIB_CS_FMU.mo), [CS-only runner](../scripts/run-cs-only-acceptance.py) | Retains three physical machine states; not a general dynamic-state-selection fix |
| Coupled changed-input restart | [Runner](../scripts/run-coupled-cs.py), historical [StageA](../patches/coupled-StageA-input-restart.patch) / [StageB](../patches/coupled-StageB-input-restart.patch) patches | Regenerate against each FMU export; apply to exported source only, never globally |
| Coupled initialization | Same runner, historical [StageA](../patches/coupled-StageA-initialization.patch) / [StageB](../patches/coupled-StageB-initialization.patch) patches | Initialize `u_start` and avoid a t=0 setter in Step Mode; generated wrapper snapshots are not portable inputs |

## Excluded experiments

[Defined event time](../patches/v1.27.2-fmi2-defined-event-time.patch) and [event lifecycle](../patches/v1.27.2-fmi2-event-lifecycle.patch) did not solve the observed failure. Keep them out of accepted patch sets and upstream proposals based on this result. The accepted ME archive retains the original `FMI2ModelExchange.c` object. [Recorded status](../patches/FMI-PATCH-STATUS.txt).

## Source applicability check

[The dated report](../results/maintainer-review-20261104/patch-applicability.json) records patch hashes and checks ten accepted source patches against pristine pinned source bytes in a fresh temporary directory. It covers the six OpenModelica patches, fmi4c, the Python binding, Qt and Modelica-FMI. It excludes the generated coupled snapshots and the rejected experiments. This check establishes source applicability at the recorded pins only; the dated machine reports establish the separate build/numerical results.

## Generated input guard correction, 2026-11-09

The historical `coupled-StageA-input-restart.patch` and `coupled-StageB-input-restart.patch` retain an unsigned `>= 0` input-map predicate that also accepts the non-input sentinel. Do not reuse those historical bytes for a new export. The [current runner](../scripts/run-coupled-cs.py) emits `!= (fmi2ValueReference)-1`; [source/probe/lifecycle evidence](../results/input-lifecycle-20261109/README.md) records the correction and unchanged earlier numerical outputs. The helper remains an FMU-local experiment; live tunable parameters and general runtime promotion are not covered.
