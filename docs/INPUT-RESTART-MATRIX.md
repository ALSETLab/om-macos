# Bounded changed-input restart regression

The [fixed matrix](../research/INPUT-RESTART-MATRIX.json) tests the general changed-real-input restart policy after the [one-boundary CVODE diagnosis](CVODE-CLOCK-DIAGNOSIS.md). It uses fresh exports and paired source rebuilds; only `fmi-export/fmu2_model_interface.c` differs within each pair. The policy marks solver history invalid when a real input changes in Co-Simulation Step Mode. The diagnostic time-window condition is absent.

## Reproduce

Use the preserved native FMPy environment, packaged v1.27.2 compiler/toolchain and a new unsynchronized output directory:

```bash
export PYTHONDONTWRITEBYTECODE=1
"$FMPY_PYTHON" scripts/run-input-restart-matrix.py \
  --install "$APP/Contents/Resources/omc" \
  --libraries "$APP/Contents/Resources/libraries" \
  --root "$RUN/input-restart-matrix-NEW"
```

The runner rejects an existing destination and output under the repository, installation or Dropbox. Its eight workers use one process/extraction per variant/export and a fresh FMU instance per case. Every run records 100 output points for 99 intervals. Compiled FMUs and full logs stay outside Git.

The 648 StageB runs cross three exported tolerances (1e-10, 1e-11, 1e-12), three fixed communication steps (0.025, 0.05, 0.1), two clocks, three input-initialization phases, six schedules and two runtime variants. StageB obeys `der(z)=-2*z+u`, with `z(0)=0.5`. The clock is either indexed `n*h` or accumulated `event_time-h` after incrementing `event_time` by h. Changing h retains the same ordered inputs at different intervals; it does not resample an identical continuous-time signal.

The six schedules are the frozen 99-input replay, the same replay with each setter duplicated, a constant set once, a constant set every interval, three constant segments, and a temporary input change restored before each step. The last schedule leaves the held input unchanged but deliberately exercises the policy's conservative sticky restart flag. Numerical accuracy is required there; bit-identical history and optimal performance are not claimed.

Another 72 runs use `InputDiscontinuityCS`: `der(x)=-x+u`, `y=x+0.25*u`. They cover initial states 0, 1 and -2, both clocks, the three initialization phases, constant/repeated and stepped inputs, and both variants at h=0.05 and tolerance 1e-12. Nearby step/tolerance coverage belongs to StageB; this is a bounded matrix, not the full cross-product of every dimension.

## Fixed acceptance and observations

The maximum absolute error limit is **2e-7**, unchanged from the frozen reproducer. The independent reference advances the exact scalar held-input solution over each interval. Both the state and direct-feedthrough output, where present, must remain finite and pass, including initialization observations. Initial input assignment occurs before initialization, during initialization, or at the first Step Mode communication point. In the last case, the initialized output is observed with the model's default input, before the first Step Mode setter. All subsequent output reads follow `doStep`.

Tolerance is varied in the exported Modelica annotations because this runtime constructs CVODE before host `setupExperiment` settings arrive. The runner checks both XML experiment tolerance and actual CVODE log messages, with one matching tolerance report per instance. Host-only tolerance changes would not establish this coverage.

A completed matrix must preserve the frozen indexed-clock control failure byte-for-byte after selecting its `time,z` columns, pass every repaired case, and retain all control failures. Constant-once/repeated trajectories must be byte-identical within and across variants; replay/duplicate-setter trajectories must be byte-identical within each variant. These checks use numerical CSVs without setter-count metadata.

The compiler and FMI runtime archive hashes are checked before and after. This is a selective two-file integrity check, not a complete app audit. No installed-runtime mutation or compiler-wide promotion occurs. This matrix does not rerun Modelica-FMI, GUI or package acceptance, or cover reset/rollback, internal events, nonlinear systems, input interpolation, invalid calls, performance, or general FMI compliance.

## Executed result

The [2026-11-09 evidence](../results/input-restart-matrix-20261109/README.md) records360/360 repaired passes,354/360 unmodified passes and six preserved replay failures. All 720 initialization observations and 324 byte-identity comparisons pass. The frozen indexed-clock control matches the earlier CSV exactly. Worst repaired error is 5.67e-9 against the fixed 2e-7 limit.

For an independent high-precision check of a completed raw run:

```bash
python3 scripts/verify-input-restart-matrix.py \
  --root "$RUN/input-restart-matrix-NEW" \
  --output "$RUN/input-restart-verification-NEW.json"
```

The verifier rejects an existing report filename. The saved result checks all 72,000 output points with 50-digit Decimal scalar evolution. Next review multiple inputs, non-input parameters and reset/state-transition scope before wider coupling or any runtime promotion.

## Subsequent guard correction

The [input/lifecycle review](INPUT-LIFECYCLE.md) found that the original input-map `>= 0` predicate also accepted the unsigned non-input sentinel. The current helper rejects that sentinel explicitly. Rerunning this unchanged 720-case specification produces byte-identical CSVs for every case; the earlier legal-input numerical evidence remains valid. Historical evidence/patches retain the old predicate. See [the correction and parameter/reset limits](../results/input-lifecycle-20261109/README.md).
