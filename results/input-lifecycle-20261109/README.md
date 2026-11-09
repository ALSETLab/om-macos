# Input guard and lifecycle results, 2026-11-09

The source review found and corrected an **unsigned input-map guard** in the local CVODE restart experiment. All **384 focused main trajectories pass**, covering multiple inputs, fixed-parameter initialization and reset/reinitialization. The unchanged **720-case matrix** also passes its differential checks, with every numerical CSV byte-identical to PR13. The six original unmodified replay failures remain visible. Installed runtimes are unchanged.

The legacy test `mapInputReference2InputNumber(vr[i]) >= 0` always accepts an unsigned result, including the non-input sentinel. The helper now compares against `(fmi2ValueReference)-1`. [Native probe results](guard-probe-output.txt) show two real inputs accepted by both predicates and ten non-input references accepted only by the legacy predicate. [Compiler warnings](guard-probe-compile.log) independently diagnose the unsigned comparison. The probe uses the actual generated function and FMI header; it does not call invalid FMI setters. [Source review](source-review.json) and [corrected generated patch](corrected-input-restart.patch) retain the evidence.

## Executed coverage

| Scope | Cases / comparisons | Outcome |
| --- | ---: | --- |
| Two-input schedules, four setter forms, both clocks, three initialization profiles, three runtime variants | 288 trajectories | All pass; initial errors zero |
| Reset origins: instantiated, initialization, Step Complete with pending input change, terminated | 24 isolated worker sequences | All complete |
| Default restoration and changed parameters/start time after a second reset | 48 post-reset trajectories + 48 fresh references | All pass; all 48 reset/fresh CSV pairs identical |
| Batch/separate setters in both orders | 216 comparisons | Identical bytes |
| Legacy versus corrected guard on legal initialization/input sequences | 96 comparisons | Identical bytes |
| Prior matrix regenerated with corrected helper | 720 trajectories | All 720 CSV hashes match PR13; 360 repaired pass, 354 unmodified pass and six expected failures |

Each main trajectory has 100 points over 99 intervals. The new fixture is scalar and analytically checkable: `der(x)=-rate*x+u+2*v`, `y=x+gain*(u-v)`. The new multiple-input fixture also passes without the restart experiment; it is scope/regression coverage, not a new discriminating numerical failure. Worst new error is 9.06e-11 unmodified and 8.66e-11 in both restart variants, below the unchanged 2e-7 limit. Twelve short six-point preparation trajectories establish reset origins and are excluded from the 384 main-case count.

The [focused verifier](../../scripts/verify-input-lifecycle.py) checks all 38,400 new main points against 50-digit scalar evolution, all reported byte identities, all three paired source sets, native predicate results and effective solver tolerance logs. Its largest difference from the runner's reported error is 4.27e-16. [Verification report](independent-verification.json). The separate [rerun verifier](regression-verification.json) checks the 72,000 repeated points independently; maximum error-report difference remains 3.15e-16.

## Build and call scope

The [specification](../../research/INPUT-LIFECYCLE-MATRIX.json), model, runner and helper correction were committed at `90e62aa` before execution. The focused run builds one fresh CS-only export into control, legacy and corrected variants. The three pairwise source comparisons each cover 264 files and differ only in the FMI interface source. The regression rerun makes four additional export pairs. All 64 recorded export/build/probe/worker commands succeed; [log hashes](raw-log-receipt.json) preserve the raw evidence.

The focused run uses 27 worker processes: three workers with fresh instances for their 96 multiple-input cases, plus 24 isolated reset workers. Each reset worker constructs one primary instance and two sequential fresh references; its two resets reconstruct solver data. All 408 solver construction/reconstruction tolerance messages equal 1e-12. The earlier matrix adds eight workers and 720 matching tolerance reports. No overlapping instance-lifetime claim is made.

The fresh XML marks `x0`, `rate` and `gain` as fixed parameters, matching the pinned compiler backend. They are changed only before/during initialization, including after reset. Live tunable-parameter handling is not tested, and XML was not modified to pretend otherwise. The source review records the legal FMI call-scope references. Reset success does not prove leak freedom or general lifecycle compliance.

Execution used the original M2 Pro, macOS 27.2, Xcode 27.2 and preserved Nov8 preview compiler, with native FMPy 0.3.32/Python 3.15.2. Compiler and FMI runtime archive hashes remain unchanged. This is a selective integrity check, not a complete app audit. No GUI, Modelica-FMI, new coupled-model or package acceptance was performed in this continuation.

## Evidence and continuation

[Focused summary](lifecycle-summary.json) contains all 384 main case records, reset phase records, guard probe and source checks. [Regression summary](regression-summary.json) and [all 720 rerun cases](regression-cases.json) keep the original failing controls explicit. Twenty-one selected focused CSVs cover worst cases, setter ordering and reset/fresh counterparts. Full raw artifacts remain under `/Users/USER/Developer/om-macos-input-lifecycle-build-20261109-01/`; [import provenance](import-manifest.json) binds original and normalized bytes. No binaries, caches, screenshots or account settings were added.

Earlier results and historical StageA/B patch files remain unchanged; those historical patches contain the legacy unsigned predicate. New generated patches must use the corrected helper. See [reproduction and boundaries](../../docs/INPUT-LIFECYCLE.md). Next rerun the established two-FMU/FMPy/Modelica-FMI acceptance with that helper before wider coupling. Tunable parameters, rollback, internal events, allocation balance, concurrent instances and installed-runtime promotion remain open. Upstream contact, access changes and signing remain separate.
