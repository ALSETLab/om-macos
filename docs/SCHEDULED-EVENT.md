# Scheduled internal event: reproducible failure checkpoint

The bounded matrix **does not pass**. Of 64 main cases, 55 complete and 9 stop with an FMI fatal error; 13 of 16 repeats complete and 3 reproduce the fatal stop. All 2,250 returned observations satisfy the unchanged 2e-7 bound and exact event-count/input checks. The remaining 230 planned observations do not exist. See [evidence](../results/scheduled-event-20261109/README.md) and the [predeclared specification](../research/SCHEDULED-EVENT-MATRIX.json).

The experiment uses one scalar state: `der(x) = -2*x + u`, with `y = x + 0.25*u`. One `sample(eventTime,10)` event resets x to -0.75. An integer event count and discrete local real variables record the event time and the held input it saw. The locals remain readable through FMI. There is no second event before the t=2 test endpoint. Between events the reference is `x_next = u/2 + (x-u/2)*exp(-2*duration)`; after the reset it starts from -0.75.

The matrix uses event times 1 and 1.0375, communication steps 0.1 and 0.05, indexed and accumulated clocks, four input schedules, and source-paired control/corrected-input-guard FMUs. The input is initially 1, then stays constant or switches to -1.25 before the last nominal boundary before the event, the first nominal boundary at/after it, or the following boundary. All parameters are fixed and assigned before initialization; all Step Mode setters are followed by `doStep` before output reads. The exported CVODE tolerance is 1e-12. The predeclared event-stamp bound is 1e-14.

Actual double timestamps govern event ordering. At h=0.1 the accumulated clock reaches 0.9999999999999999 before the next step, so an input switch nominally at t=1 happens just before the internal event. At h=0.05 its event-containing step ends at 1.0000000000000002. The verifier checks these actual calls rather than rounding them to nominal grid labels. Adjacent-call gaps/overlaps are at most 2.22e-16 in this matrix.

## Findings

| Variant | Main cases complete | Repeats complete | Failure pattern |
| --- | --- | --- | --- |
| Unmodified control | 28/32 | 7/8 | h=0.05, accumulated clock, eventTime=1; all four schedules |
| Corrected input restart | 27/32 | 6/8 | Same four cases, plus h=0.1 accumulated, eventTime=1, input switch at nominal t=1 |

Every indexed-clock and between-grid-event case completes. These results establish a failure boundary, not general event acceptance. Independent 50-digit verification finds a maximum returned-point error of 4.0705944e-11. All 16 repeat CSVs are identical to their main counterparts, including the three partial failure trajectories. The runner correctly refuses full acceptance because partial identities do not replace completed trajectories.

Observational FMI logging and two freshly compiled trace FMUs preserve four selected full/partial CSVs byte-for-byte. Only two `fprintf` statements are added to `cvode_solver_fmi_step`; no numerical logic changes. Three trace failures return `CV_TOO_CLOSE` (-27):

| Case | Restarted interval | Result |
| --- | --- | --- |
| Both variants, h=0.05 accumulated | 1 → 1.0000000000000002, immediately after reset | -27, then FMI fatal |
| Corrected variant, h=0.1 accumulated with input switch | 0.9999999999999999 → 1, immediately before event | -27, then FMI fatal |
| Corresponding h=0.1 control | Same tiny pre-event interval, without input-triggered restart | Completes |

The pinned SUNDIALS `cvHin` source rejects a fresh initial interval smaller than twice its roundoff scale. The measured intervals are 2.22e-16 and 1.11e-16. OpenModelica splits at the sample time and requests another integration for any positive remainder; its FMI solver wrapper propagates the negative return as fatal. The input-restart policy exposes the same tiny-interval problem on the other side of the event. This is observed solver behavior in these cases, not an argument for removing the input restart that fixes the earlier held-input failure.

The compiler also exposes a separate export limitation: declaring the two real diagnostics as `discrete output Real` causes `IndexReduction.dynamicStateSelectionWork failed`. Native translation succeeds. The CS backend trace differentiates their when-equations; `introduceOutputRealDerivatives` checks Real/output causality without excluding discrete variables. Changing only those two declarations to local discrete reals permits export. Explicit state selection did not resolve it and is absent from the final fixture. These are source-supported findings, not a compiler fix or acceptance of discrete real outputs.

## Reproduce locally

Use a fresh worktree and external output roots, the preserved preview app, and the native FMPy environment. Set APP, FMPY_PYTHON and EVENT_BASE to actual paths outside synchronized storage. No installed library or runtime is patched.

```bash
"$FMPY_PYTHON" scripts/run-scheduled-event.py \
  --root "$EVENT_BASE/matrix-NEW" \
  --install "$APP/Contents/Resources/omc" \
  --libraries "$APP/Contents/Resources/libraries" --app "$APP"
```

On the recorded toolchain this exits 1 with `COMPLETED_WITH_FINDINGS`, after collecting all 80 isolated workers. Preserve that output. `omc` can exit zero after an export error, so the runner separately requires an FMU artifact. Workers have 30-second timeouts and flush each returned observation before the next step.

```bash
"$FMPY_PYTHON" scripts/trace-scheduled-event.py \
  --matrix "$EVENT_BASE/matrix-NEW" --root "$EVENT_BASE/trace-NEW" \
  --install "$APP/Contents/Resources/omc"
python3 scripts/verify-scheduled-event.py \
  --matrix "$EVENT_BASE/matrix-NEW" --trace "$EVENT_BASE/trace-NEW" \
  --output "$EVENT_BASE/verification-NEW.json"
```

`VERIFIED_FINDINGS` means the evidence, completed/partial observations, source/binary binding and trace attribution check out. It does not mean the numerical suite passed. The independent verifier imports no numerical routine from the runner. It recomputes the exact held-input/reset solution at 50 decimal digits and verifies each actual endpoint, event snapshot and fixed limit. It checks all 264 source files per variant, both platform aliases, every trace source, command logs and six selected installed files.

The historical `v1.27.2-fmi2-defined-event-time.patch` and `v1.27.2-fmi2-event-lifecycle.patch` remain excluded. Neither addresses these newly measured intervals by evidence in this experiment.

## Next bounded work

Design an FMU-local handling rule for representationally tiny intervals before and after scheduled events. Preserve event/input ordering and the post-reset state; do not mask arbitrary CVODE errors, loosen numerical limits or round every host time globally. Predeclare endpoint-neighbor tests, including genuinely short positive intervals and nontrivial state derivatives, before testing a candidate. Then rerun this matrix and the established held-input/lifecycle/coupled regressions. Keep the discrete-real-output exporter defect as a separate reduced compiler case.

No accepted-runtime promotion, larger coupling, Modelica-FMI event acceptance, state-event/root-finding, rollback, reset, tunable-parameter, allocation, performance, GUI or release/signing claim follows from this checkpoint. Private repository review/merge remains authorized; upstream contact remains on hold.

The [2026-11-10 follow-up](TINY-STEP-CANDIDATE.md) implements and tests an opt-in initial-step hint. Event/neighbor cases and historical compatibility pass, but the full focused gate retains large-time/large-derivative failures; no runtime promotion occurred.
