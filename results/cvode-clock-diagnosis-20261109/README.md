# CVODE history diagnosis, 2026-11-09

The 99-input [StageB reproducer](../../docs/HELD-INPUT-REPRODUCER.md) isolates the failing interval to a changed input at t=4.9 while CVODE retains its earlier multistep history. The evidence supports missing history invalidation at that input change as the cause of this case. It does not identify a skipped communication interval or a gross end-time calculation error.

The [diagnostic runner](../../scripts/trace-held-input-runtime.py) uses fresh copies of the same unmodified StageB export on the original Apple M2 Pro/macOS27.2. It builds three variants: read-only public-getter boundary tracing, internal-step tracing in the last two intervals, and a diagnostic restart only at the final input-change boundary. The last intervention is deliberately fixture-specific; **do not install it or treat its time-window condition as a production patch**.

## Observed behavior

Both observational variants produce byte-identical CSVs to their uninstrumented controls under both clock methods. All 99 communication intervals call and return from the integrator once. Internal tracing switches to `CV_ONE_STEP` while retaining the same stop time; exact output equality is checked, not assumed. Public getters record the accepted step size/order, cumulative RHS/error-test counters and error estimates.

At the first accepted internal step after the t=4.9 input change:

| Observation | Indexed clock | Accumulated clock |
| --- | ---: | ---: |
| Accepted time | 4.9002976814068395 | 4.900000000675159 |
| Accepted step size | 2.976814068395508e-4 | 6.75168597513552e-10 |
| BDF order | 5 | 1 |
| Error-test rejections before acceptance | 1 | 7 |
| Magnitude of estimated local error | 8.374626470921151e-13 | 9.64545602657324e-13 |
| Weighted estimate (passes at ≤1) | 0.7654488414190056 | 0.8816038740514016 |
| Actual local error from exact scalar evolution | 4.77881941005065e-7 | -1.3877787807814457e-17 |

The actual local error uses the exact held-input solution starting from that run's numerical boundary state. It therefore excludes error inherited from earlier intervals. The accumulated-clock near-zero residual is at floating-point roundoff scale, not an exact-real arithmetic assertion. This distinction also separates CVODE's estimated *local* error from the earlier test's whole-trajectory acceptance limit of 2e-7.

The failing run accepts a fifth-order step whose error estimate fails to capture the effect of the input discontinuity. The alternative clock changes the adaptive path: more rejected trials drive it to first order and a much smaller step. Earlier input history and rounding have already perturbed the adaptive step state before this boundary; the experiment does not claim that changing only the final timestamp reproduces the entire difference.

## Controlled intervention

A single forced `CVodeReInit` at the final boundary preserves **all 99 earlier grid values through t=4.9 bit-for-bit**. It changes only the final output in the 100-point comparison:

- Indexed clock: final absolute error falls from 4.3278496081322615e-7 to **1.1825544710131197e-10**.
- Accumulated clock: final absolute error is **1.1837705815587185e-10**.
- Whole-trajectory maximum errors after that one restart remain about **2.30e-9**, because earlier errors are preserved. Both pass the unchanged 2e-7 criterion.

The earlier all-changed-input repair's maximum error below4.39e-11 belongs to the [previous full-repair experiment](../gui-science-20261109/README.md), not to this one-boundary intervention. The accepted app is still unchanged.

## Source reasoning and limits

The exported OpenModelica v1.27.2 `fmi2DoStep` computes each target and calls `cvode_solver_fmi_step`. That function reinitializes CVODE only when `didEventStep` is set or the solver is not initialized. Ordinary changed real inputs in the unmodified `fmi2SetReal` path do not set that restart condition. Here no model event requests a restart, so the discontinuity reaches an integrator carrying the previous smooth-input history.

The preserved SUNDIALS5.4.0 source (`cvDoErrorTest`) accepts when its weighted estimate is at most1 and forces order reduction after repeated error-test failures. This agrees with the observed branch outcomes. The [official SUNDIALS usage notes](https://computing.llnl.gov/projects/sundials/usage-notes) explain the history assumptions and the stop/change/reinitialize treatment of RHS discontinuities. They also describe normal versus one-step return modes. This external guidance supports the mechanism; the local trace and intervention establish the result for this fixture.

No SUNDIALS internals were patched, no claim of a general CVODE defect is made, and no Modelica-FMI wrapper code was changed in this investigation. This work does not establish the most minimal input sequence, tolerance/step robustness, nonlinear/event-rich behavior or a production-ready input invalidation policy. Next validate that policy with a bounded regression matrix: both clocks, nearby steps/tolerances, unchanged versus changed inputs and initialization controls, while retaining the frozen failing trace. Seek a shorter synthetic case separately; do not expand coupling complexity yet.

## Evidence and checks

[Summary](summary.json) records all eight diagnostic runs, analytical errors, byte-equality checks, build/worker commands and protected-file hashes. The baseline and both trace variants retain explicit indexed-clock numerical FAIL results; overall PASS means the diagnostic hypotheses and intervention checks passed. The original FMU, compiler executable, OMEdit binary and Cocoa plugin hashes remain unchanged. This is a selective protected-file check, not a newly repeated full app/source-kit audit.

Raw builds and logs are preserved outside synchronized storage under `om-macos-cvode-clock-build-20261109-01`. [Imported-file hashes](IMPORTED-FILES.json) track normalization of the home path only. [Source review](source-review.json) identifies inspected local source hashes and the external documentation. Earlier exploratory trace copies are retained outside Git; the final runner independently rebuilds and verifies the diagnostic variants recorded here. No upstream contact, repository access change or release-signing work was performed.
