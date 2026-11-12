# Root resolution and uninterrupted-clock boundaries

The elapsed-clock candidate passes the new bounded, unchanged-input aging tests through an elapsed span of 2^20 seconds. General root-enabled support remains unaccepted: translated time-only roots can stop fatally, while absolute-clock state/mixed roots can complete outside the fixed root-time bound. These are separate numerical limits; switching back to an absolute clock is not a general repair.

This investigation reuses the exact PR19 FMUs and the packaged SUNDIALS 5.4.0 archives. It adds a standalone native fixture and observation/verification scripts, with no runtime repair or installed-runtime promotion. The [specification](../research/CLOCK-RESOLUTION-MATRIX.json) was committed at `a2717c334afd589055f6cb32b92cc40e3d173ae8` before execution and remains unchanged. [All results](../results/clock-resolution-20261112/README.md) preserve failures and partial trajectories.

## Native root matrix

For x'=1, x(start)=0.5, test absolute and elapsed solver clocks at physical origins 0, 1, 1024 and 1048576, with offsets 0.03125 and 0.0375. Let R be the represented binary64 value of origin+offset. The three root functions are physicalTime-R, x-(0.5+(R-origin)), and their sum. In elapsed mode, physicalTime is origin+solverTime. Roots remain active after the first root return; a passing case must return exactly one root and then reach origin+0.125.

The predeclared state bound is 2e-7; the physical root-time bound is 1e-10 relative to represented R. The 48 main cases give:

| Clock | Root function | Pass | Fatal | Completed outside root-time bound |
| --- | --- | ---: | ---: | ---: |
| Absolute | Time | 8 | 0 | 0 |
| Absolute | State | 6 | 0 | 2 |
| Absolute | Mixed | 6 | 0 | 2 |
| Elapsed | Time | 4 | 4 | 0 |
| Elapsed | State | 8 | 0 | 0 |
| Elapsed | Mixed | 8 | 0 | 0 |

Two additional elapsed/time repeats at origin 1024 reproduce their failed CSVs exactly. Across all 50 runs there are40 passes, six fatal stops and four completed root-accuracy failures. All 94 successful-return state observations satisfy the state bound; the worst error is 4.28e-11. Six failed-call CSV rows are retained for diagnosis and excluded from numerical acceptance; their final-stop observations are missing.

At origins 1024 and 1048576, both translated time-only roots fail with CVODE -22 after first returning the root. Consecutive distinct local solver times map to the same physical time and zero root value. The existing post-root check probes inside that flat interval and diagnoses roots too close together. For example, at origin 1024, local times 0.031249999999927267 and 0.03124999999992917 both map to 1024.03125. This extends the [earlier plateau diagnosis](ELAPSED-CLOCK-CANDIDATE.md); it does not clear the original failed gate.

At origin 1048576, absolute-clock state and mixed roots complete but miss R by 1.1641532182693481e-8 for both offsets, exactly 50 physical-time ULPs. The callback trace has a small negative residual at R, followed by a shrinking positive bracket. The pinned source sets `cv_ttol = (abs(cv_tn) + abs(cv_h)) * cv_uround * 100`, accepts a sufficiently narrow bracket and returns its upper endpoint. This source/trace evidence explains why a successful solver return need not meet the independently specified root-time bound. The internal `cv_ttol` was not instrumented; the recorded last accepted step is not labeled as a direct measurement of that internal tolerance.

State/mixed roots pass all 16 translated-clock main cases here. That is bounded evidence for these linear functions, not nonlinear/state-event clearance. At origin 2^20, one physical-time ULP is 2.3283064365386963e-10. The tests deliberately compare with represented R and separately record requested-offset rounding. Accuracy relative to an arbitrary unrounded physical event time would require its own representability contract.

## Aging without a restart intervention

The two unchanged TinyIntervalCS FMUs are the earlier combined input+tiny-step control and the elapsed-clock candidate. Origins 0/1024, elapsed spans 1/1024/1048576, slopes 1/+1e-6/-1e-6, and one/128 warmup calls give 72 main runs. Two selected repeats add 74 total. Inputs and fixed parameters are set only before/during initialization. There are no later setters, resets, state restores or deliberate reinitialization interventions. Every communication endpoint is exactly contiguous.

After the warmup, each run continues at one, two, four, eight and 32 endpoint ULPs, then at warmup-end+0.125. All 74 trajectories pass the unchanged 2e-7 state bound. Independent 50-digit checks cover5,418 observations with maximum error 2.2737367544323206e-13. Both repeat CSV identities pass. All 2,672 elapsed step records retain the initial epoch and expected target/return mapping; all 74 initialization logs report CVODE roots disabled.

The output is not claimed to resolve every tiny state increment. In 160 tail intervals, the exact increment is below one ULP of the previous state and the observed increment is zero. Two more zero increments are exactly one state ULP: slope 1, origin 0, span 1024, one warmup call, in both variants. The warm value 1024.5 is exact; the next representable expected state is one ULP larger, but the output remains 1024.5. That is a one-ULP numerical error, not an unavoidable sub-ULP rounding floor. It is preserved and remains far below the original bound.

These tests advance simulation time through 2^20 seconds; they are not a wall-clock soak or an arbitrary-duration guarantee. Both variants pass this particular constant-derivative matrix, so it does not establish that the elapsed candidate improves long-horizon behavior. Nonlinear dynamics, longer ages, different derivative/state scales and event-rich coupling remain separate.

## Precision policy and next work

Keep the candidate opt-in and confined to the currently tested FMI configuration, where CVODE root finding is disabled. Preserve the failed root-enabled gate. Do not suppress repeated zeros, round timestamps, disable roots after a return, silently relax accuracy limits or introduce an untested periodic rebase.

Any root-enabled design needs an explicit contract covering physical-time representability, root bracketing/stopping tolerance and continuation after a root. The native matrix must remain a regression gate for that design. This report establishes the boundary; it does not provide a generic repair.

The next bounded science task is to reduce the separate discrete-real-output CS exporter failure to a minimal source fixture, separating export/state-selection behavior from these solver-clock findings. Then define any event-coupling experiment against the documented FMI capability limits. Existing release provenance/signing requirements and upstream contact remain separate; no accepted app or runtime is changed by this checkpoint.

## Reproduction and evidence binding

First reproduce or locate the exact FMUs from the [elapsed-clock investigation](ELAPSED-CLOCK-CANDIDATE.md), including its prior control. `--prior` names that run's `focused` directory; its summary carries external FMU/library paths. Use the same FMPy environment and a fresh output root outside synchronized storage:

```bash
"$FMPY_PYTHON" scripts/run-clock-resolution.py \
  --prior "$PR19_ROOT/focused" --root "$NEW_ROOT/matrix"
"$FMPY_PYTHON" scripts/verify-clock-resolution.py \
  --root "$NEW_ROOT/matrix" --output "$NEW_ROOT/independent.json"
```

`COLLECTED_BOUNDARIES` means execution was collected, and `VERIFIED_BOUNDARIES` means the independent classifications and evidence checks agree. Neither status means all native cases pass. The native executable links only the five pinned static archives and libSystem. The source audit binds those archives to the previous source/object audit, verifies both FMU hashes and both binary aliases in all 74 worker extractions, and records pinned CVODE source excerpts. All six protected installation hashes remain unchanged. Current upstream behavior is not assessed.
