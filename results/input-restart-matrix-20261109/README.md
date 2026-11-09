# Changed-input restart matrix, 2026-11-09

The general changed-real-input restart experiment passes all **360 repaired cases** in the predeclared 720-run matrix. The unmodified variants pass 354/360; six replay cases reproduce the frozen indexed-clock failure. All 720 initialization observations pass with zero error. This supports the local policy within the two scalar model families; it does not promote the repair into the accepted app or establish general FMI compliance.

The [specification](../../research/INPUT-RESTART-MATRIX.json) was committed at `5be6330` before execution, with SHA256 `f9d163f5a98806536553dbdea18f6638d5539ee560d1c89e6583c01ad1e1312e`. Its criteria and inputs stayed unchanged. See [the reproduction recipe](../../docs/INPUT-RESTART-MATRIX.md), [runner](../../scripts/run-input-restart-matrix.py), [all case records](cases.json) and [summary](summary.json).

## Outcomes

Every row includes both clock methods, input assignment before/during initialization or at the first Step Mode point, and fresh FMU instances. StageB includes h=0.025/0.05/0.1 and six schedules; the direct-feedthrough probe includes three initial states, h=0.05 and two schedules. Each trajectory has 100 points for 99 intervals. Acceptance remains maximum absolute state/output error ≤2e-7.

| Model / exported tolerance | Unmodified passed | Repaired passed | Unmodified maximum error | Repaired maximum error |
| --- | ---: | ---: | ---: | ---: |
| StageB / 1e-10 | 108/108 | 108/108 | 1.8830221768e-7 | 5.6668333914e-9 |
| StageB / 1e-11 | 108/108 | 108/108 | 3.7824299248e-10 | 4.3661574356e-10 |
| StageB / 1e-12 | 102/108 | 108/108 | 4.3278496081e-7 | 9.0501606209e-11 |
| Initialization/feedthrough probe / 1e-12 | 36/36 | 36/36 | 7.1552208603e-11 | 6.4364291674e-11 |

The six control failures share tolerance 1e-12, h=0.05 and indexed clock. They span all three initialization phases and replay with/without duplicate setters. The original during-initialization control's `time,z` columns remain byte-identical to the [frozen earlier CSV](../gui-science-20261109/control-fmpy-indexed.csv). This shows the reproducer survives a fresh export and paired rebuild. Different tolerances change adaptive histories; these results do not imply a monotonic relationship between requested tolerance and observed discontinuity error.

All **324 byte-identity comparisons** pass: constant input set once versus repeatedly, replay versus duplicated setters, and constant-input control versus repair. Temporary changes restored before `doStep` also pass numerically. They intentionally retain the conservative restart request, even though the final held input is unchanged; their trajectories are not required to match no-change histories. The largest repaired error belongs to that restore-before-step schedule at tolerance 1e-10/h=0.025.

The [independent verifier](../../scripts/verify-input-restart-matrix.py) recomputed all 72,000 points using 50-digit Decimal scalar solutions, checked the input schedule, output grid, setter counts, CSV hashes and exact byte identities. Every classification agrees. Its largest difference from the runner's double-precision error report is 3.15e-16. See [verification](independent-verification.json). Twenty selected CSVs include the frozen failing/repaired pair, each model/tolerance/variant's worst case, unchanged/duplicate/restore schedules and a negative-initial-state probe; all 720 raw CSVs remain in the external run directory and their hashes are in `cases.json`.

## Build and runtime scope

Four fresh CS-only exports are each rebuilt as unmodified and repaired pairs using identical CMake/Ninja/AppleClang arm64 settings and deployment target 27.2. Each pair compares 264 source files; only `fmi-export/fmu2_model_interface.c` differs. The [generated repair](input-restart.patch) is the existing general input-change experiment, with no diagnostic time window. It remains outside accepted patch lists.

Eight worker processes use one extraction per variant/export and a new FMU instance per case. XML experiment tolerance and 720 actual CVODE tolerance reports agree with the requested exported tolerances. Host `setupExperiment` tolerance alone would not prove this variation. All 28 export/build/worker commands succeed. Worker logs contain no warning/error/fatal/failure lines apart from ordinary relative-error-tolerance messages. [Excerpts](worker-log-excerpts.txt) and [full-log hashes](raw-log-receipt.json) preserve that evidence.

Execution used the preserved Nov8 preview compiler on the original M2 Pro/macOS 27.2 with Xcode 27.2 and native FMPy 0.3.32/Python 3.15.2. Compiler and FMI runtime archive hashes are unchanged. This selective two-file check is not a full app payload audit; no command modifies the installed runtime. Full app/GUI, other-host, Modelica-FMI and packaging acceptance were not rerun here.

## Preserved harness failure and provenance

Attempt01 stopped before any simulated cases: FMPy exposes its parsed XML tolerance as text, and the first harness compared it directly with a float. The XML and generated runtime already contained the correct 1e-10 tolerance. [Failed summary](attempt01-summary.json) and [worker log](attempt01-worker.log) remain intact. The correction converts that value to float; it changes no model, input, solver setting, threshold or expected result. The successful matrix ran from a new `matrix-02` directory. The original runner remains in commit `5be6330`; the successful runner hash is recorded in `summary.json`.

Raw outputs reside under `/Users/USER/Developer/om-macos-input-matrix-build-20261109-01/`, with original and successful attempts separate. [Import provenance](import-manifest.json) records original/imported hashes and personal-home normalization. No binaries, build caches, screenshots or account settings are included. Earlier evidence and accepted apps are preserved.

Next review the general policy's behavior across multiple real inputs, non-input real parameters, reset/reinitialization and other state transitions before widening coupling or promoting runtime code. This matrix does not cover those behaviors, internal model events, nonlinear systems, interpolation, rollback, invalid calls, performance or general FMI compliance. Upstream contact, access changes and signing remain separate.
