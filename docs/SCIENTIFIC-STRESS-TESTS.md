# Resumed single-FMU tests

The user resumed this work on 2026-11-08. The [first evidence](../results/science-inputs-20261108/README.md) is separate from the accepted package and historical coupled results.

`InputDiscontinuityCS` obeys `der(x) = -x + u` and `y = x + 0.25*u`. For each held-input interval of duration h, the independent reference is `x_next = u + (x-u)*exp(-h)`. Output comparisons occur after `doStep`; the harness does not demand an immediate Step Mode output update after a setter. FMI2 disallows that set/get sequence without an intervening step ([specification §4.2.3](https://fmi-standard.org/assets/releases/FMI_for_ModelExchange_and_CoSimulation_v2.0.pdf)).

The expanded matrix covers three initial states (0, 1, -2), input assignment before/during initialization or at the first Step Mode communication point, two step sizes (0.1, 0.025), and six schedules: constant, aligned jumps, off-grid jumps held until the next communication point, event-aligned variable steps, alternating input and sampled sine. Off-grid tests compare the actual held signal; they do not pretend the FMU received information between communication points. No input derivatives/interpolation are requested.

Each exported variant runs 108 cases. The control keeps the exported runtime unchanged; the comparison applies only the existing changed-input CVODE restart experiment to a newly unpacked FMU. Neither compiler nor installed runtime is modified. The exporter sets tolerance 1e-12 in the model, retaining the earlier documented initialization timing constraint.

```bash
"$FMPY_PYTHON" scripts/run-input-discontinuity.py \
  --install "$APP/Contents/Resources/omc" \
  --libraries "$APP/Contents/Resources/libraries" \
  --root "$RELEASE/science-inputs-NEW"
```

All 216 expanded cases pass, with worst absolute error below 2.34e-10 against the unchanged 2e-7 criterion; initialized output error is zero. The initial 144-case subset is preserved. Since the control also passes, this fixture does **not** demonstrate that the restart patch is needed or unnecessary in general. Next reduce the earlier coupled failing sequence to a discriminating single-FMU case, then compare generated Modelica-FMI wrapper behavior. Broad FMI compliance, reset/state rollback, discontinuous internal events and nonlinear/algebraic-loop coupling remain untested by this suite.

## Single-FMU reduction, 2026-11-09

The earlier coupled control fails again at h=0.05. A [one-FMU replay](HELD-INPUT-REPRODUCER.md) now preserves that failure with 99 held inputs: unmodified indexed-clock error 4.33e-7; repaired error below 4.39e-11. Accumulated-clock controls pass, and Modelica-FMI agrees with FMPy when the clock arithmetic is matched. The original cross-host expectation failure is preserved. This supersedes the reduction as an unexecuted next step above; inspect the runtime's sensitivity to tiny communication-time differences next, before expanding coupling complexity.

The subsequent [CVODE diagnosis](CVODE-CLOCK-DIAGNOSIS.md) isolates the final input boundary: old multistep history allows an inaccurate fifth-order step, while the passing clock falls to first order after more rejections. A restart only at that boundary fixes the final error without changing earlier outputs. Next run a bounded changed-input/unchanged-input, clock and step/tolerance regression matrix; the diagnostic time-window intervention is not a deployable repair.

## General restart-policy matrix, 2026-11-09

The [bounded matrix](INPUT-RESTART-MATRIX.md) now covers720 runs with both clock methods, three exported tolerances/steps, initialization phases, duplicate/unchanged/temporarily restored inputs and a direct-feedthrough probe. All 360 repaired runs pass;354/360 controls pass, with six replay cases retaining the frozen failure. All 324 trajectory-identity comparisons pass, and an independent 50-digit reference confirms all 72,000 points. [Results](../results/input-restart-matrix-20261109/README.md) preserve the first harness failure separately. The policy remains experimental and FMU-local. Multiple inputs, real-parameter setters and reset/state transitions are the next source/coverage review; broader coupling remains deferred.

## Multiple inputs and lifecycle scope, 2026-11-09

The [input/lifecycle review](INPUT-LIFECYCLE.md) corrected the experiment's unsigned input-map sentinel test. Its 384 focused main trajectories pass, with 216 setter-order, 96 legacy/corrected and 48 reset/fresh byte identities. All 720 prior numerical CSVs remain unchanged after rebuilding with the correction. The [evidence](../results/input-lifecycle-20261109/README.md) tests fixed parameters only during initialization, including after reset; it does not test live tunable parameters or establish leak freedom. Existing two-FMU/cross-host regression is next, with broader coupling and installed-runtime promotion still separate.

## Corrected-guard coupled rerun, 2026-11-09

The [existing two-FMU/cross-host regression](COUPLED-GUARD-REGRESSION.md) passes with fresh FMUs and Modelica-FMI wrappers: all eight gain/step cases, eight repeat identities, native references and the additional loader repeat. Largest host difference is 2.56e-14; step refinement remains first order. [Evidence](../results/coupled-guard-20261109/README.md) includes independent 50-digit checks and exact imported/loaded binary binding. The next bounded extension is a single scalar model with a scheduled internal event, before larger coupling or runtime promotion.

## Scheduled-event investigation, 2026-11-09

The [scalar sample/reset matrix](SCHEDULED-EVENT.md) does not pass: 55/64 main cases and 13/16 repeats complete, with 12 total fatal calls at nearly coincident host/sample boundaries. All 2,250 available observations satisfy the fixed limits; 230 planned observations are missing. Independent source/50-digit checks and observational traces identify CV_TOO_CLOSE after a restart over one floating-point increment, before or after the event. The input-restart experiment adds a failing pre-event case, so no promotion is justified. [Evidence](../results/scheduled-event-20261109/README.md) preserves all partial trajectories and the separate discrete-real-output export workaround. Next test narrow tiny-substep handling before wider event coupling.

## Explicit tiny startup hint, 2026-11-10

The [candidate investigation](TINY-STEP-CANDIDATE.md) passes all 160 candidate event/neighbor runs and confirms the failure under exactly contiguous host clocks. All 36 logged tiny first steps integrate nonzero derivatives accurately, but the full focused gate fails: the combined candidate has eight numerical failures in the large-time/large-derivative linear probe. Historical input/lifecycle/coupled outcomes and CSVs remain unchanged under a separately documented compatibility follow-up. [Evidence](../results/tiny-step-20261110/README.md) retains all failed and partial trajectories. Next isolate the new accuracy case; no broad acceptance or runtime promotion.

## Absolute-time scalar diagnosis, 2026-11-10

The [matched-origin investigation](TIME-ORIGIN-DIAGNOSIS.md) reproduces the remaining accuracy failure with constant input in a single standalone CVODE call. All 36 origin0 main controls pass; origin1024 retains 20 numerical failures and eight fatal controls among its 36 main cases. Eight repeats and all 12 traced CSVs preserve their original bytes; native/FMU agreement is exact at origin1024. The unchanged 2e-7 bound and an independent 50-digit analysis identify a discrepancy between integrated h and rounded absolute-time advance, propagated through dense output. [Evidence](../results/time-origin-20261110/README.md) preserves every failure and pins the source/libraries. Next test a solver-local elapsed clock while preserving physical-time and event semantics; no candidate or installed-runtime promotion.

## Local elapsed-clock compatibility, 2026-11-12

The [per-instance epoch experiment](ELAPSED-CLOCK-CANDIDATE.md) passes174/174 FMI candidate trajectories, including time-dependent equations and sample/reset behavior. Independent checks preserve160 previous control identities and44 repeats. The native root-enabled origin1024 case stops with CVODE -22; callback traces show two local times mapping to the same physical root value. This full gate remains failed. The explicit addendum continues720-input,384-lifecycle and both-host coupled compatibility only for the pinned FMI configuration with roots disabled; all candidate numerical and required identity checks pass. [Evidence](../results/elapsed-clock-20261112/README.md) records numerical byte changes instead of mislabeling them as identities. No installed-runtime or general root/event promotion.

## Root/clock-resolution boundary, 2026-11-12

The [new matrix](CLOCK-RESOLUTION-BOUNDARY.md) reuses unchanged compiled FMUs for74 aging runs; all pass the fixed state bound, including continuation after elapsed 2^20 seconds. Independent checking covers 5,418 observations and 2,672 unchanged-epoch records. Fifty standalone native root probes give 40 passes, six fatal stops and four completed root-time misses. Absolute-time root tolerance and translated physical-time plateaus are distinct limits; the existing failed root gate is preserved. [Evidence](../results/clock-resolution-20261112/README.md) includes every CSV/log and distinguishes two one-ULP zero state increments from sub-ULP rounding. Next isolate the separate CS discrete-output export failure before wider event coupling.

## Discrete-output exporter isolation, 2026-11-12

The [minimal reduction](DISCRETE-OUTPUT-EXPORT.md) reproduces CS state-selection failure with a reinitialized continuous output state and a sampled discrete Real output. Native/ME and three single-edit controls pass. Simple discrete-output fixtures pass and remain counterexamples to a blanket failure claim. Across71 compiler cases, 62 artifacts are created and nine diagnostic failures retained. All 18 runnable FMI workers pass; three are skipped for absent FMUs. Independent checks cover 445 native/FMI observations. [Evidence](../results/discrete-output-20261112/README.md) separates this pre-runtime exporter defect from CVODE clock behavior. Next test a separate compiler candidate spanning derivative introduction and codegen mapping before broader event coupling.

## Discrete-output compiler repair gate, 2026-11-14

The [paired compiler candidate](DISCRETE-OUTPUT-CANDIDATE.md) passes 58/58 candidate artifacts and all 20 candidate CS workers, including the two formerly failing models and a minimal repeat. The control retains three export failures and 17 successful workers. Independent checks cover 863 state/output observations and 70 continuous-output derivative values; all 39 candidate FMU derivative maps exclude discrete outputs. All 19 native and 17 shared FMI CSV pairs remain byte-identical. [Results](../results/discrete-output-fix-20261114/README.md) distinguish this incremental compiler-module validation from a fresh full build, general compliance and the unchanged earlier CVODE clock/root limitations.

## Fresh compiler regression, 2026-11-15

The [complete CLI compiler rebuild](DISCRETE-OUTPUT-FULL-BUILD.md) with the discrete-output eligibility repair passes58 focused artifacts and the established broader numerical scope. All39 focused native/CS CSVs match PR22; the full build does not change their trajectories. Four-model tolerance screens, SMIB ME/FMPy, decay/dual-CS and CS-only repeat/derivative checks pass. Independent coupled verification covers7,026 points; only that established case uses its FMU-local input-restart helper. [Results](../results/discrete-output-full-build-20261115/README.md) retain the two dependency setup failures and completed-stage continuation. No root/clock failure is cleared, runtime experiment promoted or wider event coupling added. Next GUI/package integration is separate from those scientific limitations.

## Rebuilt GUI exporter regression, 2026-11-15–16

The [complete GUI candidate](DISCRETE-OUTPUT-GUI.md) repeats the58-case exporter matrix with packaged build tools and reproduces every PR22/23 native/CS CSV exactly. The existing coupled50-digit/load checks pass, and GUI-native/GUI-exported ResetOutputStamp trajectories match the focused CLI artifacts. [Evidence](../results/discrete-output-gui-20261115/README.md) keeps this compiler repair separate from the still-unaccepted clock/root experiments. No new event-rich coupling or generic runtime promotion is implied.
