# Absolute-time accuracy diagnosis, 2026-11-10

The remaining PR17 accuracy failure reproduces in **one constant-input step in standalone CVODE**, without an FMU host or input discontinuity. For this pinned SUNDIALS 5.4.0 build, the integrated step length and the rounded absolute-time advance differ; dense output carries that discrepancy into the returned state. The same elapsed-time problems starting at zero pass. This is a completed diagnosis, not a repaired runtime or numerical acceptance.

[Evidence](../results/time-origin-20261110/README.md) retains all failures, independent 50-digit checks and source/binary binding. The [frozen specification](../research/TIME-ORIGIN-DIAGNOSIS.json) entered commit `7fbce7f` before execution; the runner, trace template and standalone source entered `8c75ebe`. The PR17 input-restart and combined input/tiny-hint FMUs are reused byte-for-byte. No candidate policy or installed application was changed.

## Matched controls

The time-invariant fixture is `der(x) = slope*u`, initially `x=.5`, with slope ±1e12 and tolerance 1e-12. Set `q=2^-42`, the spacing above 1024. Both origins use the **same exact elapsed durations**, rather than their respective floating-point spacings:

- Replay: endpoints `start + [N*q,32*q,.125]`, inputs `[1,-1,0]`.
- Constant split: endpoints `start + [N*q,32*q]`, inputs `[1,1]`.
- Constant single: one endpoint `start+32*q`, input 1.

The first two schedules use N=1,2,4,8. Each variant/origin/slope gets nine main cases: 72 total. Eight combined/origin1024 replay repeats bring the total to 80. Calls are exactly contiguous; fixed parameters are assigned before initialization. Setters are followed by doStep before observing outputs.

| Main cases | Pass | Accuracy failure | Fatal stop |
| --- | ---: | ---: | ---: |
| Origin 0, input restart | 18 | 0 | 0 |
| Origin 0, combined candidate | 18 | 0 | 0 |
| Origin 1024, input restart | 2 | 8 | 8 |
| Origin 1024, combined candidate | 6 | 12 | 0 |

The eight fatal controls retain CV_TOO_CLOSE (-27). The eight repeated combined replay cases remain numerical failures and are byte-identical to their main runs. All 16 original PR17 replay CSVs, including partial failures, are unchanged. All 252 available main/repeat observations are independently checked against exact double endpoints at 50-digit precision; missing observations remain failures. The accuracy bound stays 2e-7.

## Minimal reproducer and mechanism

For `start=1024`, `slope=1e12`, `u=1`, and one requested duration `32*q`:

| Quantity | Value |
| --- | --- |
| Reference final state (rounded) | 7.775957614183426 |
| Returned FMU and standalone CVODE state | 7.705329536923272 |
| Signed state error | -0.07062807726015397 |
| Accepted internal step h | 1.0662402999560064e-12 |
| Represented internal clock advance | 1.1368683772161603e-12 (5q) |
| Internal state after the one accepted step | 1.5662402999560063 |
| Weighted estimated local error | 3.3119145126232655e-5 |
| Requested target beyond internal time, divided by h | 5.757697619589662 |

The first-order predictor integrates with h, but the absolute timestamp rounds when `tn += h`. With constant derivative r, the returned state error is explained by

```text
local state error = r * (h - (tn - start)) + floating-point residual
```

Here `h-(tn-start) = -7.062807726015387e-14`; multiplying by 1e12 gives the observed -0.07062807726 error. The independently computed residual is about 9.94e-17. The internal state agrees with integration over h, and the returned state agrees with `internal_state + derivative*(target-tn)`. The small local error estimate therefore does not measure this state-versus-clock discrepancy.

The pinned `cvode.c` makes this path concrete: `cvPredict` rounds `tn += h` while advancing the Nordsieck state with h-scaled history. Stop-time proximity and `CVodeGetDky` both use a fuzz of `100*uround*(abs(tn)+abs(h or hu))`. At this large origin the target is admitted despite lying beyond the accepted step; CVODE evaluates the first-order polynomial and returns CV_TSTOP_RETURN at the requested target. The CSV's returned endpoint alone would conceal the earlier internal timestamp. [Source excerpts](../results/time-origin-20261110/source-review.json) identify exact pinned lines and hashes.

The public-getter trace and a separate CV_ONE_STEP trace each cover six selected cases. All 12 CSVs match their uninstrumented counterparts byte-for-byte. CV_ONE_STEP changes the calling mode, so observational equivalence is established only for these six selected trajectories. One-step identities explain all applicable traced calls, including the second restart in the N=4 replay; they are not asserted for multi-step histories. The tiny hint is inactive in the selected N=4, N=8 and constant-single cases.

## Standalone and source binding

[The C reproducer](../research/cvode-time-origin.c) calls CVODE directly with the same scalar equation, tolerances, BDF/dense solver and restart schedule. It links only the packaged SUNDIALS static archives and libSystem. All six selected runs complete. The three origin1024 outputs match the FMU numerical doubles exactly; across all six the largest difference is 4.44e-16. All three origin0 runs pass the unchanged accuracy bound, and all three origin1024 runs fail it.

OpenModelica is pinned at `4f2b2b1d9475214ff7fdcf234133226e426c3fb9`; its third-party submodule is `dfc66f9ee9ab081c79a33bcb208e3b307f48f16f`. Reviewed source files match their Git objects. All five static archives match the preserved Nov2 GUI installation byte-for-byte, and every object member matches the original build archives. Archive-container metadata/index bytes differ from some build archives; they are recorded rather than mistaken for changed solver code. This is not a new CVODE/compiler rebuild or a statement about current upstream releases.

Both diagnostic FMUs preserve all 264 source files except solver instrumentation; reverse-applying each trace patch restores the original solver source exactly. Archive/source checks and ARM64 alias identities pass. All 104 command logs are hash-bound. Six selected installed application/runtime/library hashes remain unchanged; this is not a whole-app audit.

## Reproduction

Use the same pinned app and FMPy environment, and the original or freshly reconstructed PR17 focused artifacts described in [the candidate guide](TINY-STEP-CANDIDATE.md). Choose a fresh root outside synchronized storage. From the repository:

```bash
FMPY_PYTHON=/absolute/path/to/fmpy-venv/bin/python
PREFIX='/absolute/path/to/OpenModelica 1.27.2 Preview.app/Contents/Resources/omc'
PR17=/absolute/path/to/tiny-step-run/focused
RUN=/absolute/path/to/new-time-origin-run
"$FMPY_PYTHON" scripts/run-time-origin.py \
  --root "$RUN/diagnosis" --baseline "$PR17" --install "$PREFIX"
python3 scripts/verify-time-origin.py \
  --root "$RUN/diagnosis" --baseline "$PR17" --output "$RUN/independent.json"
```

`DIAGNOSIS_COLLECTED` and `VERIFIED_DIAGNOSIS` mean the collection/audit completed; `numerical_suite_accepted` remains false. The individual worker exits and classifications preserve fatal and inaccurate cases. The native compile command is recorded in the summary; after compilation the smallest case is `native/probe 1024 1000000000000 constant_single 32`. It requires neither an FMU nor a Modelica-FMI wrapper.

## Next experiment and limits

Predeclare an isolated solver-local elapsed-clock experiment. Keep model callbacks in physical time, and explicitly check root/sample timing, restart boundaries, stop times, returned states and continuation across communication steps. Rebase or compensate only with a defined state/history policy; do not merely shift exported model time or widen the tiny-step hint. Compare against this frozen negative control, then require the prior event/input/lifecycle/coupled coverage before considering promotion.

Origin translation here is a diagnostic control for a time-invariant scalar equation. It is not a general workaround for time-dependent or eventful Modelica models. No current-upstream compatibility, general stiffness/rollback/FMI compliance, runtime promotion, GUI/release clearance or upstream contact is claimed. The separate discrete-real-output export defect remains open.
