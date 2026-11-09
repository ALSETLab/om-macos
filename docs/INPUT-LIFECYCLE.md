# Input guard scope and lifecycle regression

The input-scope review found an unsigned-sentinel bug in the FMU-local restart experiment. `mapInputReference2InputNumber` returns `fmi2ValueReference`, an unsigned type; its non-input sentinel is `(fmi2ValueReference)-1`. Testing `>= 0` therefore accepts every return value. The [current helper](../scripts/run-coupled-cs.py) explicitly rejects that sentinel. It still applies only to generated FMU copies, in Co-Simulation Step Mode, when a real input value changes.

The [dated evidence](../results/input-lifecycle-20261109/README.md) includes a native compiled probe of the actual generated mapper/type header. The legacy predicate accepts all 12 tested real references, including ten non-inputs; the corrected predicate accepts only the two inputs. This is a predicate test, not a claim that invalid fixed-parameter/output setters are legal or were exercised. Historical generated patches retain their original bytes; regenerate new patches with the corrected helper.

## Reproduce

Use the packaged compiler and native FMPy environment with fresh unsynchronized roots:

```bash
export PYTHONDONTWRITEBYTECODE=1
"$FMPY_PYTHON" scripts/run-input-lifecycle.py \
  --install "$APP/Contents/Resources/omc" \
  --libraries "$APP/Contents/Resources/libraries" \
  --root "$RUN/lifecycle-NEW"

"$FMPY_PYTHON" scripts/run-input-restart-matrix.py \
  --install "$APP/Contents/Resources/omc" \
  --libraries "$APP/Contents/Resources/libraries" \
  --root "$RUN/guard-regression-NEW"

python3 scripts/verify-input-lifecycle.py \
  --root "$RUN/lifecycle-NEW" \
  --regression "$RUN/guard-regression-NEW" \
  --output "$RUN/lifecycle-verification-NEW.json"

python3 scripts/verify-input-restart-matrix.py \
  --root "$RUN/guard-regression-NEW" \
  --output "$RUN/guard-regression-verification-NEW.json"
```

The [fixed specification](../research/INPUT-LIFECYCLE-MATRIX.json) was committed before execution. The runner builds unmodified, legacy-guard and corrected-guard variants from the same fresh export. Across each of the three pairs, only `fmi-export/fmu2_model_interface.c` differs among 264 source files. The legacy variant is deliberately retained as an experimental comparator, not selected for new work.

## What the tests cover

[MultiInputLifecycleCS](../models/MultiInputLifecycleCS.mo) has `der(x)=-rate*x+u+2*v` and `y=x+gain*(u-v)`. Four schedules vary u alone, v alone, both, or compensating input changes. Four setter forms send the pair together or separately, in either order. Both clock methods and three parameter profiles are covered: untouched defaults, values set before initialization, and different values set during initialization. The 288 runs all pass the fixed 2e-7 analytical state/output criterion. All 216 setter-order comparisons and 96 legacy/corrected comparisons are byte-identical.

Twenty-four separate reset workers cover three variants, both clocks and four reset origins: instantiated, Initialization Mode, Step Complete and terminated. The Step Complete case includes an input change pending at reset. Each worker verifies default restoration, then resets again and changes fixed parameters and the start time to 1.25. Its two post-reset trajectories match two sequential fresh instances byte-for-byte: 48 reset/fresh comparisons across 96 main trajectories. Twelve six-point preparation trajectories establish the Step Complete/terminated origins; they are not counted as additional main cases.

The earlier 720-case matrix is rerun unchanged. Every CSV hash matches its PR13 counterpart, preserving all repaired passes and six expected unmodified replay failures. The guard correction therefore preserves the tested legal-input behavior; it does not claim a new numerical improvement in these cases. Independent 50-digit scalar evolution checks the 38,400 new main points and the 72,000 repeated points.

## Parameter and lifecycle boundaries

The pinned backend selects fixed variability for these Modelica parameters; the fresh XML independently confirms `x0`, `rate` and `gain` are fixed. FMI permits tunable parameters at Co-Simulation communication points, while fixed parameters are not Step Mode setters. Reset returns an instance to its initial state and requires experiment setup and initialization again. These call restrictions follow [FMI 2.0, sections 2.1.6, 2.2.7 and 4.2.4](https://fmi-standard.org/assets/releases/FMI_for_ModelExchange_and_CoSimulation_v2.0.pdf). This experiment does not edit XML to manufacture tunability or test live parameter changes.

The [hash-bound source review](../results/input-lifecycle-20261109/source-review.json) also identifies solver reconstruction in reset. Observed functional success does not establish allocation balance or memory-leak freedom, concurrent-instance safety, state rollback, internal events or general FMI compliance. Correct handling of future tunable-parameter changes needs its own policy and tests; the corrected guard is intentionally input-only.

The accepted compiler/runtime archive hashes remain unchanged. GUI, package and Modelica-FMI host acceptance were not rerun here. The next bounded step is to rerun the existing two-FMU acceptance through FMPy and freshly generated Modelica-FMI wrappers with the corrected helper, before designing larger or event-rich coupling experiments. Installed-runtime promotion remains separate.

The subsequent [established coupled-route rerun](COUPLED-GUARD-REGRESSION.md) now passes both hosts with regenerated FMUs/wrappers and actual loader/resource verification. The lifecycle results above remain unchanged; internal-event/input-change interaction is the next bounded scientific extension.
