# Tiny startup intervals: scoped fix and an open accuracy limit

The opt-in candidate removes the observed scheduled-event `CV_TOO_CLOSE` failures: **all 160 candidate scheduled/neighbor cases pass**, including exactly contiguous host clocks. Historical input, lifecycle and two-host coupled results remain byte-identical. **The full predeclared acceptance gate still fails** because the large-derivative linear probe has unresolved accuracy/fatal outcomes. Nothing is installed or promoted. [Evidence](../results/tiny-step-20261110/README.md), [frozen specification](../research/TINY-STEP-MATRIX.json).

## Candidate rule

The pinned CVODE implementation uses an automatic initial-step estimate after initialization/restart. Its estimate rejects a target closer than twice the roundoff scale. The observed event failures request exactly such a positive interval before or after a scheduled reset.

The candidate changes only `cvode_solver_fmi_step` in fresh exported FMUs. Immediately after restart, with automatic initial-step configuration and finite positive `dt < 2*UNIT_ROUNDOFF*max(abs(start),abs(target))`, it calls `CVodeSetInitStep(dt)`. CVODE still performs the integration and its ordinary numerical/error checks. Immediately after `CVode` returns, the configured initial-step choice is restored, including when the numerical call returns a failure. Ordinary success/fatal checks remain unchanged. It neither rounds host/event times nor skips state evolution.

The [official CVODE API](https://sundials.readthedocs.io/en/v7.2.1/cvode/Usage/index.html) documents setting an initial-step hint and using zero for automatic selection. Actual behavior was reviewed against the project's pinned vendored SUNDIALS 5.4.0 implementation, including preservation of optional inputs across `CVodeReInit`; [source excerpts](../results/tiny-step-20261110/source-review.json) bind those files to the OpenModelica source pin. The documentation link is API context, not evidence of using that newer runtime version.

The default helper behavior is unchanged. The existing unsigned real-input guard remains separate; regression CLIs require explicit `--tiny-initial-step`. Coupled runs additionally require `--restart-input-solver`. Historical event-runtime patches remain excluded.

## Focused results

Four source-paired variants distinguish the original runtime (`control`), changed-input restart (`input`), tiny startup hint alone (`tiny`), and both (`combined`). One model has a scheduled sample/reset; the other has `der(x)=slope*u` with slopes 1 and ±1e12.

| Test | Control | Input restart | Tiny hint | Combined |
| --- | --- | --- | --- | --- |
| Scheduled cases including repeats | 50/60 | 46/60 | **60/60** | **60/60** |
| Exactly contiguous endpoint-neighbor cases | 16/20 | 14/20 | **20/20** | **20/20** |
| Linear probe | 6/36 | 14/36 | 12/36 | 28/36 |

Each entry counts completed runs meeting the unchanged 2e-7 numerical bound, not merely successful return codes. Event timestamps retain the 1e-14 bound; event counts/input snapshots must match. All80 original baseline scheduled CSVs, including partial failures, match PR16. All48 full/partial repeat pairs match. The contiguous cases have exactly zero adjacent-call gap/overlap, so the original failure does not require the historical clock's tiny gaps.

Independent 50-digit analysis covers all 7,862 returned observations across 464 trials. Maximum error in the candidate scheduled/neighbor cases is 4.071e-11. The two candidate variants pass 200/232 full trials, so this is not a blanket acceptance result.

For all 36 logged tiny first-step overrides in the linear probe, the first observed state matches the exact nonzero evolution within 4.45e-16, including derivatives ±1e12. Every logged override has a corresponding restoration. This directly checks that the interval is integrated rather than silently ignored.

The combined variant completes all 36 linear trajectories, but eight violate the accuracy bound at startTime 1024 and slope ±1e12. The one/two-increment override steps themselves are accurate; errors arise on subsequent larger intervals with the original automatic estimate. At offsets 4 and 8, the override is inactive and the input-restart baseline and combined CSVs match exactly, including their errors. Across both variant pairs, all 36 inactive-branch probe CSV comparisons match. The worst combined probe error is 0.163781. The hint-only variant also retains changed-input-history failures; it is not a replacement for the input restart.

These outcomes are retained under `CANDIDATE_FAILURE`; no bound or threshold was widened after seeing them. They do not establish a complete diagnosis of the high-derivative/large-absolute-time error. The first focused CLI returned zero despite its negative JSON status; its final reporting path now returns nonzero for a failed gate. [The exact executed source and exit-only correction](../results/tiny-step-20261110/README.md) are preserved; no simulation was repeated or reclassified for that correction.

## Historical compatibility checks

The [regression addendum](../research/TINY-STEP-REGRESSION-ADDENDUM.md) explicitly records proceeding with compatibility checks despite the failed full focused gate. Those checks do not clear the gate.

- All 720 input-matrix CSVs match the previous evidence. The 360 candidate cases pass; six original unmodified controls still fail as before.
- All 384 lifecycle/multiple-input trajectories pass and their CSV hashes match the prior run, including 48 reset/fresh identities.
- All 26 established coupled/native/repeat CSVs match PR15. Both FMPy and regenerated Modelica-FMI wrappers pass; the extra loader repeat is also identical. Largest host difference is 2.56e-14.
- Independent 50-digit checks cover 72,000 input points, 38,400 lifecycle points and 7,026 main coupled grid points. Actual loaded libraries/FMUs match their archived/imported binaries.
- Seven candidate FMUs used by those regressions contain exactly the same solver source as the focused candidate. Paired-source comparisons allow only the input-guard and optional solver files. Six protected installation hashes remain unchanged.

## Reproduce

Use the native FMPy interpreter and preserved preview app. Set APP, FMPY_PYTHON, NEW and PR16_MATRIX to real absolute paths; NEW must be fresh and outside the repository/synchronized storage, and PR16_MATRIX is the preserved PR16 raw matrix directory. The compact repository evidence is not a replacement for that directory's FMU/source artifacts.

```bash
"$FMPY_PYTHON" scripts/run-tiny-step.py \
  --root "$NEW/focused" --app "$APP" \
  --install "$APP/Contents/Resources/omc" \
  --libraries "$APP/Contents/Resources/libraries" --baseline "$PR16_MATRIX"
python3 scripts/verify-tiny-step.py \
  --root "$NEW/focused" --baseline "$PR16_MATRIX" \
  --output "$NEW/focused-independent.json"
```

The first command is expected to exit 1 on the recorded full matrix. The verifier's `VERIFIED` status means the observations and classifications were independently checked; inspect `candidate_pass:false`. To reproduce the original baseline on another machine, first use [the scheduled-event recipe](SCHEDULED-EVENT.md); cross-machine byte identity is not promised.

Use the existing [input matrix](INPUT-RESTART-MATRIX.md), [lifecycle](INPUT-LIFECYCLE.md), and [coupled](COUPLED-GUARD-REGRESSION.md) commands with an added `--tiny-initial-step`. Each gets a new output root; numerical limits and case specifications stay unchanged. Run their corresponding independent verifiers. The coupled loader repeat must run with the generated `import/` directory as its working directory, beside `CoupledFMU_init.xml`. The preserved first loader attempt failed before simulation because it used the repository directory; the fresh correctly located repeat passes.

## Remaining work

Reduce the large-absolute-time/large-derivative probe independently of the scheduled event. Inspect automatic startup, represented solver time and dense output on those longer intervals, using constant-input and shifted-time controls before considering another policy. Preserve this candidate and all baseline failures. Do not widen the tiny threshold merely to absorb the new cases.

There is no general stiff/nonlinear/state-event, rollback, concurrent-instance, allocation/performance or FMI compliance result. The discrete-real-output exporter limitation is still separate. Installed-runtime promotion, upstream contact, release/access changes and signing remain outside this checkpoint.
