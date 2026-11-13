# Minimal CS discrete-output exporter failure

The original scheduled-event export failure reduces to two variables: a continuous output state reset with `reinit`, and a sampled discrete Real output. The unchanged pinned v1.27.2 compiler accepts the model, simulates it natively and exports Model Exchange, but fails CS-only export during dynamic state selection. The failure occurs before an FMU or solver run exists; it is separate from the CVODE clock investigations.

[ResetOutputStamp.mo](../models/discrete-output/ResetOutputStamp.mo) is the reduced reproducer:

```modelica
model ResetOutputStamp
  discrete output Real y(start=-1, fixed=true);
  output Real x(start=0.5, fixed=true);
equation
  der(x) = 1;
  when sample(0.5, 1) then
    reinit(x, -0.75);
    y = time;
  end when;
end ResetOutputStamp;
```

There are no inputs, libraries, coupled FMUs or nonlinear equations. The compiler reports two equations and two variables. Two fresh CS exports produce the same failure trace after normalizing their output-directory paths.

## Single-change controls

These comparisons are source-checked single edits, apart from the class name:

| Model | Change from failing model | Native simulation | FMI2 ME export | FMI2 CS export |
| --- | --- | --- | --- | --- |
| ResetOutputStamp | Baseline | Pass | Created | State-selection failure |
| OutputStateStamp | Remove `reinit` | Pass | Created | Created |
| ResetLocalStamp | Make discrete y local | Pass | Created | Created |
| ResetStateStamp | Make continuous x local | Pass | Created | Created |

The three successful CS controls also pass their sampled-y FMI trajectories. Native CSV checks include x and its derivative. These controls identify an interaction in this fixture; they do not imply that every discrete Real output fails, that all reset models fail, or that changing output causality is an equivalent public interface.

The initial timestamp-only, implicit-discrete, Integer, constant-output, input-capture and local-continuous-state fixtures all export successfully on their default routes. They are retained because they narrow the claim. The historical ScheduledResetCS model still fails CS export and passes native/ME controls.

## Compiler evidence

[The source audit](../results/discrete-output-20261112/source-review.json) verifies eight files against Git commit `4f2b2b1d9475214ff7fdcf234133226e426c3fb9` and records their exact excerpts/hashes.

1. `SimCodeMain.mo` inserts `introduceOutputRealDerivatives` specifically for FMI2 `fmuType="cs"`.
2. `BackendDAEUtil.mo` introduces an internal derivative variable for every Real output without excluding discrete variables. The output-alias pass also creates internal aliases and changes their variable kind.
3. The minimal CS trace differentiates the sampled assignment to `$outputAlias_y`, introducing `$y_der := 1.0` inside its when-equation. State-selection processing then tries to solve `1.0 = der($outputAlias_x)` for `$outputAlias_x` and reports `IndexReduction.dynamicStateSelectionWork failed`.
4. The independent output-derivative mapping in `CodegenFMU.tpl` also includes every Real output. For CS, `lookupVRForRealOutputDerivative` expects the generated internal derivative symbol to exist.

This source/trace evidence supports an interaction among derivative introduction, output aliases and state selection. It is not a tested line-level compiler repair.

Globally disabling the derivative-introduction pass does not produce a usable workaround: all four tested CS exports with that flag fail template generation. Explicitly forcing the pass during native simulation rejects the two discrete-output fixtures as non-differentiable, while the continuous-output control succeeds. These diagnostic failures remain failures. The two combined ME+CS probes run successfully for simple discrete fixtures, but this does not establish that combined export preserves every CS capability.

The continuous-output control `y=time` returns derivative 1 at all five tested communication points. Preserve that feature when designing a repair: the [FMI2 specification, sections 4.1 and 4.2.1](https://fmi-standard.org/assets/releases/FMI_for_ModelExchange_and_CoSimulation_v2.0.pdf) distinguishes continuous-time output derivatives and describes their advertised maximum-order capability. A successful export alone does not verify that contract.

## Executed scope and limits

Three specifications were committed before their respective runs: the [initial matrix](../research/DISCRETE-OUTPUT-MATRIX.json) at `19faa8c`, the [input/state reduction](../research/DISCRETE-OUTPUT-REDUCTION-ADDENDUM.json) at `bcbc068`, and the [output-causality/reset reduction](../research/DISCRETE-OUTPUT-STATE-ADDENDUM.json) at `2c5ae53`. Earlier phases were preserved and not relabeled after the later reduction.

The 71 compiler calls produce 62 artifacts: 20 native CSVs and 42 FMUs. Nine calls produce no artifact: three state-selection failures (historical model plus the minimal model and its repeat), four diagnostic template failures and two forced-native derivative failures. Every compiler process exits 0, illustrating why artifact/error checks are required.

Independent 50-digit checks cover 355 native observations and 90 FMI observations. All 18 runnable FMI workers pass; three workers are explicitly skipped because no FMU exists. Maximum checked numerical error is 1.73e-11 against the unchanged 2e-7 limit. Five compiler repeats preserve classification and flattened models, and the minimal failing normalized trace is identical.

Native event-neighborhood rows allow either the analytic pre-event or post-event state within the predeclared 1e-10 neighborhood; this is not a root-time accuracy test. FMI workers check y at points away from the scheduled event; native checks additionally verify x and derivative columns where present. ME evidence here establishes export and metadata, not a new ME runtime acceptance. No full compliance or broader event-coupling claim is made.

The first verifier incorrectly expected a fixed parameter in the native CSV. Its failed report/source and the corrected column-coverage assumption are preserved. Numerical data and limits did not change. All six protected installation hashes remain unchanged; no compiler rebuild, installed patch or runtime promotion occurred. Current upstream behavior was not assessed or contacted.

## Reproduce and continue

Copy [ResetOutputStamp.mo](../models/discrete-output/ResetOutputStamp.mo) and the exact executed [reproduce-cs.mos](../models/discrete-output/reproduce-cs.mos) into a fresh directory outside synchronized storage. Use the recorded compiler/toolchain environment from [REBUILD.md](../REBUILD.md), including `CMAKE_GENERATOR=Ninja` for the packaged path containing spaces. Run `omc reproduce-cs.mos`; retain its trace and verify that no FMU is created even though omc exits 0.

For the full investigation, use a fresh root for each specification:

```bash
"$FMPY_PYTHON" scripts/run-discrete-output.py \
  --app "$APP" --root "$NEW_ROOT/matrix"
"$FMPY_PYTHON" scripts/run-discrete-output.py \
  --app "$APP" --root "$NEW_ROOT/reduction" \
  --spec research/DISCRETE-OUTPUT-REDUCTION-ADDENDUM.json
"$FMPY_PYTHON" scripts/run-discrete-output.py \
  --app "$APP" --root "$NEW_ROOT/state-reduction" \
  --spec research/DISCRETE-OUTPUT-STATE-ADDENDUM.json
```

The checked verifier binds this historical run to the exact phase-specific runner snapshots and the two separately recorded follow-up workers. A new run using the final runner throughout needs its own executed-source receipts; do not relabel it as byte-identical historical evidence. [The archived results](../results/discrete-output-20261112/README.md) identify the replay inputs and all partial/failed results.

Next prepare an isolated compiler candidate that consistently handles discrete output eligibility in both derivative introduction and generated reference mapping. Before any promotion, rebuild that candidate separately and rerun the minimal failure, all three single-edit controls, the historical model and continuous-output derivative checks. Review alias/state-selection behavior as needed; changing only a backend predicate is not yet a validated fix. Keep accepted applications, earlier clock failures, release/signing work and upstream-contact decisions separate.
