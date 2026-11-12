# Solver-local elapsed-clock experiment, 2026-11-12

**All tested FMI candidate cases pass; the full experiment remains unaccepted.** A per-instance elapsed clock fixes the large-absolute-time errors and tiny event-boundary failures while preserving physical model time. All 174 focused candidate trials and the planned input/lifecycle/coupled compatibility checks pass. A separate native root-enabled test fails when physical-time rounding creates a flat zero region in the root function. The candidate stays confined to freshly rebuilt FMUs; no installed runtime was changed.

[Results and artifact map](../results/elapsed-clock-20261112/README.md) preserve the failure alongside passing tests. The [original specification](../research/ELAPSED-CLOCK-EXPERIMENT.json) was committed before execution (`018aebe`). The [explicit addendum](../research/ELAPSED-CLOCK-REGRESSION-ADDENDUM.md), committed before further tests (`0ac3f7f`), explains why compatibility testing continued for the existing FMI configuration with CVODE roots disabled, without clearing the failed overall gate.

## Candidate policy

The corrected changed-real-input restart guard is retained. [The opt-in helper](../scripts/patch-elapsed-clock.py) changes only `cvode_solver.c` and `cvode_solver.h` within each FMU:

1. Store a physical time origin in the instance's CVODE structure. Initialize CVODE at local time zero.
2. At an existing restart, set the origin to current physical time and reinitialize at zero. Keep both origin and multistep history between restarts.
3. Translate solver callback time to physical time before model/context evaluation. Translate FMI stop targets to local time and returned times back to physical time.
4. Keep ordinary CVODE integration, error tests and return-status handling. Keep the FMI event scheduler unchanged.

This candidate does not apply the earlier tiny initial-step hint. The previous combined input/hint candidate is retained as a byte-bound control. Native/non-FMI compilation is protected by `OMC_FMI_RUNTIME`; accepted installed source and libraries remain untouched. The helper rejects applying both clock experiments together.

The source also translates the root callback, but that path is inactive in these FMUs: the pinned `cvodeGetConfig` explicitly sets `solverRootFinding=FALSE` whenever `isFMI` is true. The new native root failure means the mapping must not be generalized to root-enabled solvers on the basis of this work.

## Focused numerical evidence

| Scope, per variant | Previous combined policy | Elapsed-clock candidate |
| --- | ---: | ---: |
| PR17 scheduled/neighbor/linear cases | 108/116 pass | **116/116 pass** |
| PR18 matched-origin constant/replay cases | 24/44 pass | **44/44 pass** |
| New physical-time/sample-reset cases | 14/14 pass | **14/14 pass** |

All 348 FMU trials complete. The previous policy retains 28 numerical failures; the elapsed candidate has none. An independent 50-digit verifier checks all 4,836 observations, frozen case coverage, exact call endpoints and event snapshots. The largest candidate error is 4.55e-11 against the unchanged 2e-7 bound. All 160 original control CSV identities and all 44 within-variant repeat identities pass. Event timestamps retain the 1e-14 bound.

The new [physical-time fixture](../models/PhysicalClockCS.mo) has `der(x)=-2*x+u+(time-origin)`, direct feedthrough and a sample reset at physical `origin+.0625`. Tests start at origins 0 and 1024, use communication steps .01/.03125, change inputs before or after the sample, and continue to physical `origin+.125`. They independently verify physical time, state/output values, event count, exact held-input snapshot and event timestamp. Thus the passing result is not limited to translating a time-invariant model.

## Native root failure and controlled diagnosis

[The original native probe](../research/cvode-elapsed-root.c) tests physical-time RHS/root evaluation and continuation across a later restart. Three of four cases complete. At origin1024 with root finding enabled, CVODE reports the root and then returns -22 (`CV_ILL_INPUT`) on continuation: “Root found at and very near” the preceding root. Its partial trajectory is preserved; two planned observations are missing. All returned values satisfy the original numerical bound, but a partial run fails the gate.

[Six follow-up controls](../scripts/run-root-clock-controls.py) use origins 0/1024 with the original absolute clock, translated time with physical root evaluation, and translated time with the fixture's root expression written directly in local coordinates. The same translated origin1024 case fails again; the other five complete. The translated controls reproduce both original root-enabled CSVs byte-for-byte. The local-coordinate expression is a diagnostic for this known root equation, not a generic repair for generated Modelica roots.

The failed callback trace records:

| Local solver time | Rounded physical time | Root value |
| --- | --- | --- |
| 0.031249999999949103 | 1024.03125 | 0 |
| 0.03124999999995081 | 1024.03125 | 0 |

These distinct local times differ by about 1.71e-15, but both round to the same physical timestamp. Pinned `cvRcheck2` probes just past a reported root using `100*uround*(abs(tn)+abs(h))` in solver time. After translation, that probe can remain inside the physical-time rounding plateau, so CVODE sees another exact zero. [Pinned source excerpts and binding](../results/elapsed-clock-20261112/compatibility-audit.json) support this mechanism. The earlier state-accuracy failure and this newly exposed root-resolution limitation remain distinct.

The original top-level status stays `CANDIDATE_FAILURE`; independent verification reports `fmu_candidate_pass:true` and `candidate_pass:false`. No criterion was relaxed to relabel the native failure.

## Compatibility with the existing FMI configuration

The documented addendum allows compatibility evidence for the already roots-disabled FMI path. It does not turn the full failed experiment into acceptance.

- **720 input trajectories:** all 360 candidate cases pass; the same six original controls fail. All 324 redundant/unchanged-input comparisons pass. All 360 control CSVs are unchanged. Of 360 candidate CSVs,126 retain prior bytes and 234 change; numerical classifications remain unchanged. Independent checks cover 72,000 points.
- **384 lifecycle trajectories:** all pass, including initialization/fixed parameters, multiple inputs and reset sequences. All 216 input-order and 48 reset/fresh identities pass. The128 original control and128 legacy-guard trajectories are unchanged. Eight of 128 elapsed-candidate trajectories retain prior bytes;120 change. Independent checks cover 38,400 points. Eight of 96 legacy/current multi-input comparisons remain byte-identical; the other 88 are recorded as different, with passing numerical checks.
- **Coupled FMPy/Modelica-FMI:** all eight gain/step cases, eight repeats (including two reversed FMPy orders), two native references and the extra loader repeat pass. Independent checks cover 7,026 main grid points. Largest host difference is 2.40e-13 and sampled-recurrence error 3.79e-10. The actual Modelica-FMI and FMU binaries match the protected/imported bytes.

The numerical workers, analytic reference functions and coupling semantics remain unchanged, verified by AST comparison with PR18. The CLI options and source-check expectations are explicit additions. Default test modes retain their original numerical/identity requirements. Under elapsed mode, candidate-versus-prior byte differences are recorded rather than falsely called identities; numerical bounds remain fixed.

All ten candidate FMUs contain identical solver C/header bytes and have264 source files bound to their built archives. All 1,526 logged FMI solver initializations, including the loader repeat, report internal roots disabled. Five packaged SUNDIALS archive hashes match the PR18 source/build-member audit. Six protected installed-file hashes remain unchanged. This is not a whole-app audit, compiler rebuild, GUI test or new-machine result.

## Reproduction

Use the pinned app/FMPy environment and preserved or reconstructed PR17/PR18 raw FMU roots. Choose fresh output roots outside synchronized storage. Set `FMPY_PYTHON`, `APP`, `PR17`, `PR18` and `RUN` to actual paths; run from this repository:

```bash
"$FMPY_PYTHON" scripts/run-elapsed-clock.py \
  --root "$RUN/focused" --prior "$PR17/focused" \
  --origins "$PR18/diagnosis" --install "$APP/Contents/Resources/omc"
# Expected exit1 for the recorded native root failure; preserve the report.
python3 scripts/verify-elapsed-clock.py \
  --root "$RUN/focused" --output "$RUN/independent.json"
python3 scripts/run-root-clock-controls.py \
  --root "$RUN/root-controls" --focused "$RUN/focused"
```

For the compatibility continuation, use the existing [input](INPUT-RESTART-MATRIX.md), [lifecycle](INPUT-LIFECYCLE.md) and [coupled](COUPLED-GUARD-REGRESSION.md) recipes with `--elapsed-clock` instead of `--tiny-initial-step`. Coupled execution also requires `--restart-input-solver`. Keep `CMAKE_GENERATOR=Ninja` for packaged export paths containing spaces. Capture the coupled preflight before execution and run the loader repeat from the generated `coupled/import` directory. Use the corresponding updated independent verifiers; only the elapsed-mode identity policy differs as predeclared in the addendum.

The first source-patch attempt stopped before compilation because an anchor matched two locations. The second attempt built the first two candidates but failed the physical fixture export when Make mishandled spaces in the packaged tool path. A narrowed RHS anchor and the established Ninja export setting produced the fresh third run. Both failures and exact differing executed source versions are archived. The first verifier stopped at the native failure; its preserved version/report precede the version that explicitly audits incomplete native results without accepting them.

## Remaining design work

Keep this as a roots-disabled FMI candidate. Before promotion, define precision behavior for root-enabled callbacks and for long uninterrupted integration whose local time grows large. Use separate predeclared negative controls and retain this frozen failure. A generic solution cannot assume that translating binary64 physical time preserves root resolution, nor can it silently discard a second zero or round across an event.

No general stiff/nonlinear/state-event localization, rollback, concurrent-instance, leak, performance or FMI-compliance claim follows. The separate discrete-real-output export defect remains open. Broader coupling, accepted-runtime promotion, release/signing and upstream contact remain separate.
