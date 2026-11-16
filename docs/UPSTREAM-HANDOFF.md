# Developer handoff: native macOS v1.27.2

For a current overview and review order, start with the [OpenModelica team review guide](OM-TEAM-REVIEW.md) and [patch review index](PATCH-REVIEW-INDEX.md). The failure table below preserves the original technical context; the second-machine result is now complete.

The original host was an M2 Pro, macOS27.2, Xcode/SDK27.2, AppleClang21. Root source is `4f2b2b1d9475214ff7fdcf234133226e426c3fb9`; [recursive pins](../research/SOURCE-PINS-v1.27.2.json) and [GUI toolchain manifest](../results/GUI-BUILD-MANIFEST.json) fix the context. No upstream issue or PR was submitted by this work.

| Failure or limitation | Scoped change | Local evidence |
| --- | --- | --- |
| OMSICpp built despite C++ runtime OFF | `v1.27.2-guard-omsicpp.patch` | CLI configuration/build |
| Explicit arm64 rejected by target detection | `v1.27.2-arm64-target-detection.patch` | CLI profile02/03 |
| Installed FFI dylibs cannot resolve sibling libraries | `v1.27.2-macos-ffi-rpath.patch` | [FFI probe](../results/CLI-FFI-PROBE.json), [Mach-O audit](../results/CLI-MACHO-AUDIT.json) |
| CMake app bundle has empty QMake placeholders | `v1.27.2-omedit-cmake-bundle.patch` | [Bundle audit](../results/GUI-BUNDLE-METADATA.json) |
| Qt Quick and QOpenGLWidget graphics API mismatch | `v1.27.2-omedit-macos-rhi.patch` | Visible Documentation and simulation/plotting |
| Selected-row accessibility traversal crashes in Cocoa | Merged Qt fix `b74d6cb...`, app-local plugin | [Crash excerpt](../results/GUI-QT-ACCESSIBILITY-CRASH.txt), [GUI acceptance](../results/GUI-INTERACTIVE.txt) |
| OMSimulator chooses wrong platform on Apple ARM64 | `oms-fmi4c-apple-arm64.patch` | Rebuilt OMSimulator executes SMIB ME |
| Python `oms_getTime` lacks output pointer | `oms-python-gettime-signature.patch` | Same accepted OMSimulator runner |
| FMI2 external-C Boolean arrays use incompatible storage | `v1.27.2-fmi2-boolean-abi.patch` | Five clean ME imports, GUI and native comparison; [ME evidence](../results/FMI-IMPORT-REPAIR.json) |
| FMIL static archive lacks zlib at final link | Merge existing static zlib into isolated FMIL archive | [ME recipe](../plans/FMI-REPAIR-RECIPE.txt); no extra `-lz` or event-limit override |
| Modelica-FMI 0.0.11 failed-load/owner lifetime and cleanup | `modelica-fmi-0.0.11-owner-lifetime.patch` | Three Rust tests, 25 recovery cycles, repeated decay/SMIB, GUI |
| fmi-rs expects `aarch64-darwin`, export contains `darwin64` | Compatibility copy retains both directories with identical ARM64 binaries | [Packaging helper](../scripts/prepare-arm64-fmu.py) |
| SMIB CS-only export introduces failing dynamic state selection | Explicitly retain three physical machine states in wrapper | [CS-only source](../models/OpenIPSL_SMIB_CS_FMU.mo), five runs/host and derivatives; model-specific workaround |
| Coupled changed real inputs leave CVODE history stale | FMU-local `fmi2SetReal` changed-input restart patches | [Coupled evidence](../results/FMI-COUPLED.json), sampled recurrence and host agreement |
| Generated coupled wrappers set inputs at t=0 Step Mode | Set `u_start` during initialization, skip t=0 setter | Source/protocol finding; corrected wrappers validated in coupled runs |

The coupled exporter needs explicit tolerance1e-12 because CVODE is constructed before the host's setupExperiment tolerance is available. These fixes are scoped to the newly generated FMUs and wrappers; they were not installed as a compiler-wide repair. `run-coupled-cs.py --restart-input-solver` regenerates the patches against fresh exported source.

The two `v1.27.2-fmi2-*-event-*` experiments must not be included in an accepted patch set. Exact excluded names are [listed here](../patches/FMI-PATCH-STATUS.txt). They did not solve the failure; the accepted ME archive retains original FMI2ModelExchange.c.

## Reproduce before proposing upstream changes

Follow [REBUILD.md](../REBUILD.md), then the relevant feature recipe. Preserve the version context, minimal fixture, original failure and repaired result together. General FMU import in the accepted OMEdit app is not globally fixed: ME wrappers explicitly select the isolated repaired archives. Modelica-FMI is a separate CS route.

Pending work: single-FMU discontinuous input and initialization cases; broader event-rich/nonlinear coupling; full regression/FMI compliance; portable distribution. The user paused new stress testing while this checkpoint was prepared. No result here establishes those capabilities.

## Fresh repository rebuild

The 2026-11-02 same-host rebuild reproduced the documented CLI/GUI, OpenIPSL and FMI acceptance routes from fresh source and generated inputs. See [the dated report](../results/FRESH-REBUILD-2026-11-02.txt) for recipe corrections and exact scope. Existing Xcode/Homebrew dependencies were reused.

The [M2 Max second-machine rebuild](../results/M2MAX-LAPTOP-2026-11-03.txt) subsequently passed the documented build/numerical/interactive scope on 2026-11-03–04, including dependency restoration and fresh generated inputs. A separate [OpenIPSL 3.1.0 follow-up](../results/openipsl-3.1.0-20261104/README.md) passed the four cases, numerical FMI routes and Nordic44/CS-only GUI checks. Neither result establishes a pristine machine, portable distribution or full upstream regression/FMI compliance. Original evidence remains unchanged.

## Scoped runtime diagnosis, 2026-11-09

The [one-FMU history diagnosis](CVODE-CLOCK-DIAGNOSIS.md) now adds direct solver traces and a final-boundary-only intervention to the earlier coupled input-restart evidence. It supports stale multistep history at a changed input as the failure mechanism for this fixture and explains the clock-dependent adaptive path. The intervention is diagnostic only; the general restart policy still needs bounded regression coverage. Scientific tests have resumed, superseding the historical pause above. No upstream submission or contact has occurred.

The subsequent [bounded input-restart matrix](INPUT-RESTART-MATRIX.md) adds720 runs with both clocks, nearby exported steps/tolerances and initialization/unchanged-input checks. All 360 repaired cases pass; six unmodified replay failures remain. The general policy is still confined to freshly built FMUs. Multiple-input/parameter and lifecycle coverage, general FMI compliance and installed-runtime promotion remain open; no upstream submission or contact has occurred.

The [input/lifecycle review](INPUT-LIFECYCLE.md) subsequently corrected the generated restart helper's unsigned input-map predicate. Native probing separates the two tested inputs from ten non-input references. All 384 focused trajectories pass and all 720 prior matrix CSVs remain byte-identical. Historical StageA/B patches contain the old predicate and should be treated as evidence; regenerate with the current helper. Fixed-parameter initialization and functional reset are covered, while live tuning, leaks, rollback and general compliance remain unclaimed.

The [corrected-guard coupled rerun](COUPLED-GUARD-REGRESSION.md) then passes the established FMPy/Modelica-FMI route with fresh exports and wrappers, all step/gain checks and repeat/order identities. Independent analytical and actual-loader checks confirm the result; [dated evidence](../results/coupled-guard-20261109/README.md) preserves the corrected verifier-layout assumption. Installed runtimes are unchanged. Internal events, wider coupling and general compliance remain separate from this numerical regression.

## Scheduled-event failure checkpoint, 2026-11-09

[The scalar event reproducer](SCHEDULED-EVENT.md) isolates a new export-runtime boundary: CVODE returns CV_TOO_CLOSE (-27) after restarting over 1.11e-16 or 2.22e-16 intervals around a sample/reset event. Of 80 main/repeat runs, 68 complete and 12 stop fatally. Four observational trace runs preserve their original complete/partial CSV bytes; all 2,250 returned observations meet fixed limits, while 230 planned points are absent. The changed-input restart adds a pre-event failure; the unmodified runtime already fails after the event. No corrective runtime policy is implemented or promoted here.

A separate CS exporter trace differentiates discrete real output when-equations and fails dynamic state selection; making only those diagnostic variables local permits export. [Dated evidence](../results/scheduled-event-20261109/README.md) retains those failures and the exact declaration change. This private checkpoint is ready for later maintainer review but does not authorize upstream contact.

## Experimental tiny-step candidate, 2026-11-10

[The opt-in candidate](TINY-STEP-CANDIDATE.md) supplies a CVODE initial-step hint only for positive restart intervals below automatic estimation's roundoff threshold, then restores the configured setting. All 160 event/neighbor candidate cases pass, including contiguous-clock controls, and historical input/lifecycle/coupled numerical bytes remain unchanged. The full gate still fails on large-time/large-derivative probes;36 inactive-branch comparisons retain baseline errors. [Dated evidence](../results/tiny-step-20261110/README.md) is suitable for later private review of the narrow repair and remaining limitation, not accepted-runtime or broad FMI clearance. Upstream contact remains on hold.

## Standalone absolute-time reproducer, 2026-11-10

The [remaining large-time diagnosis](TIME-ORIGIN-DIAGNOSIS.md) now includes a standalone constant-derivative C program linked only to packaged SUNDIALS static libraries and libSystem. A single call reproduces the failure without an FMI host or input change. Matched elapsed-time controls at zero pass; traces quantitatively associate the error with h versus rounded absolute-time advance and stop-time/dense-output fuzz in the pinned CVODE5.4.0 implementation. [Evidence](../results/time-origin-20261110/README.md) binds the original source Git objects, installed archives, build object members and all numerical outputs. This is suitable for later maintainer review; current upstream behavior is not assessed. No runtime repair or upstream submission/contact occurred.

## Elapsed-clock candidate and root limitation, 2026-11-12

The [candidate and controlled root diagnosis](ELAPSED-CLOCK-CANDIDATE.md) add a scoped solver-clock repair to the preceding standalone accuracy reproducer. All174 focused FMI trials and planned historical/coupled compatibility pass under the existing roots-disabled FMI configuration. A separate root-enabled native probe fails because translated binary64 physical time creates a flat zero interval; an absolute-clock control and a fixture-specific local-root control distinguish the mechanism. The original full gate remains failed. [Archived evidence](../results/elapsed-clock-20261112/README.md) includes source/loader binding and all focused trajectories. This is a private experimental checkpoint, with no installed-runtime promotion or upstream submission/contact.

## Root precision and aging follow-up, 2026-11-12

The [boundary investigation](CLOCK-RESOLUTION-BOUNDARY.md) adds 50 standalone root probes and 74 unchanged-input aging trajectories. All aging runs pass through elapsed 2^20 seconds. Six translated time-root trials stop fatally (including two repeats); four absolute-clock state/mixed-root trials complete but miss the predeclared root-time bound by 50 physical-time ULPs. Pinned source/trace evidence separates physical-time plateaus from absolute-time-scaled root tolerance. [Full evidence](../results/clock-resolution-20261112/README.md) preserves both limits, unchanged compiled FMU binding and six protected hashes. This is a private diagnostic checkpoint with no generic root repair, installed-runtime promotion or upstream submission/contact. The separate minimal CS discrete-output exporter reduction is next.

## Two-variable discrete-output CS reproducer, 2026-11-12

The [minimal exporter report](DISCRETE-OUTPUT-EXPORT.md) supplies a library-free, two-variable model and exact executed script. CS export fails dynamic state selection when a continuous output state is reset and a discrete Real output records sample time. Native simulation, ME export and three single-change CS controls succeed. Pinned source/BLT evidence links derivative introduction, output aliases and derivative-reference mapping; disabling the pass globally instead breaks template generation. [Evidence](../results/discrete-output-20261112/README.md) preserves 71 compiler classifications,18 passing FMI workers and three skips. This narrows the earlier broad discrete-output finding without claiming a repair. No upstream submission/contact or installed-runtime change occurred.

## Isolated discrete-output compiler candidate, 2026-11-14

The [repair candidate](DISCRETE-OUTPUT-CANDIDATE.md) aligns the Real-output derivative predicate with generated derivative-reference eligibility. The pinned SimCode constructors use the same discreteness predicate. A paired regeneration/compilation/relink of the two modules restores all 58 candidate exports/simulations, preserves all negative controls and passes37 runnable FMI workers plus 70 continuous derivative checks. [Source/build/numerical evidence](../results/discrete-output-fix-20261114/README.md) includes the portable two-file patch and exact build scope. Accepted installations remain unchanged; a fresh normal compiler build and wider regression are still required before promotion. No upstream submission/contact occurred.

## Fresh complete compiler validation, 2026-11-15

The [full build and regression report](DISCRETE-OUTPUT-FULL-BUILD.md) now verifies the two-line exporter repair through the normal fresh bootstrap/compiler/runtime build, not reused module objects. All58 focused artifacts and broader native/FMI acceptance pass, with independent numerical and actual-loader evidence. [The archive](../results/discrete-output-full-build-20261115/README.md) binds source pins, build stages,97 exact CSVs and preserved setup failures. This provides a reproducible CLI candidate for later review; GUI preview integration and release gates remain. No upstream contact or submission occurred.

## Complete GUI candidate and GUI FMU export, 2026-11-15–16

The [fresh GUI preview report](DISCRETE-OUTPUT-GUI.md) adds normal full GUI/compiler and Cocoa builds to the preceding CLI evidence. All58 focused artifacts and broad packaged FMI acceptance pass; direct OMEdit export of ResetOutputStamp produces a valid CS-only FMU with independently verified values, derivative mapping and actual binary loading. Original app/configuration remains unchanged. [Archive](../results/discrete-output-gui-20261115/README.md) binds exact sources/builds,134 CSVs and GUI observations; warnings and scope limits remain explicit. This is a private review checkpoint, not a default patch promotion or upstream submission.
