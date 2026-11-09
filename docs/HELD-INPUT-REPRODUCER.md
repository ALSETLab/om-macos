# Single-FMU held-input reproducer

The 2026-11-09 reduction reproduces the earlier coupled numerical error with one CS-only FMU, one state and 99 recorded held-input values. It is a reduced reproducer, not a claim that 99 steps is the smallest possible failing input sequence. See [dated evidence](../results/gui-science-20261109/README.md).

`CoupledCSReference.StageB` obeys `der(z)=-2*z+u`, with `z(0)=0.5`. Its fixed [input trace](../models/held-input-replay.json) comes from the fresh unmodified coupled run at direct gain 0 and communication step 0.05. Replaying it needs neither StageA nor a coupled master. For each held input, the independent reference is `z_next=exp(-2*h)*z+(1-exp(-2*h))*u/2`. The acceptance limit remains 2e-7; the FMU tolerance is 1e-12.

The runner compares two FMUs built from the same exported sources, with identical CMake/compiler settings. The only source difference is the existing local changed-input CVODE restart experiment. It applies inside these newly unpacked FMUs, never to the compiler, accepted app or installed runtime. The ARM64 platform-directory alias adds a byte-identical dylib for the importer. Generated Modelica-FMI wrappers are recreated for each new FMU, retaining the documented initialization-order correction from the coupled runner.

## Reproduction

Use the pinned native FMPy environment and the reconstructed app. Set `APP`, `FMPY_PYTHON` and a fresh unsynchronized output directory `RUN` for this machine. Select the already validated developer directory explicitly. None of these commands require modifying an installed runtime.

```bash
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
export OPENMODELICALIBRARY="$APP/Contents/Resources/libraries"
export OM_VALIDATION_PATH="$APP/Contents/Resources/omc/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export CMAKE_GENERATOR=Ninja
export PYTHONDONTWRITEBYTECODE=1
mkdir "$RUN"
mkdir "$RUN/export"
"$FMPY_PYTHON" - "$PWD" "$RUN/export" <<'PY'
from pathlib import Path
import shutil, sys
repo, output = map(Path, sys.argv[1:])
shutil.copy2(repo/'models/CoupledCSReference.mo', output/'CoupledCSReference.mo')
(output/'export.mos').write_text('''loadModel(Modelica,{"4.0.0"}); getErrorString();
loadFile("CoupledCSReference.mo"); getErrorString();
setCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();
buildModelFMU(CoupledCSReference.StageB,version="2.0",fmuType="cs",fileNamePrefix="StageB",platforms={"static"}); getErrorString();
''')
PY
(cd "$RUN/export" && "$APP/Contents/Resources/omc/bin/omc" export.mos > export.log 2>&1)
"$FMPY_PYTHON" scripts/run-held-input-replay.py \
  --root "$RUN/comparison" \
  --source-fmu "$RUN/export/StageB.fmu" \
  --install "$APP/Contents/Resources/omc" \
  --modelica-fmi "$APP/Contents/Resources/libraries/FMI"
```

The executed run used StageB from the fresh coupled export, which uses the same model and export flags. The standalone one-model export command above is the extracted recipe, not an additional independently executed export result. To reuse a preserved pair, substitute `--control CONTROL.fmu --repaired REPAIRED.fmu` for `--source-fmu`. Every invocation requires a new comparison root.

A summary `PASS` means the **differential reproduction** passed: indexed-clock unmodified controls fail numerical acceptance, accumulated-clock controls pass, and repaired variants pass under both clocks. Individual numerical outcomes remain explicit. The runner repeats each FMPy variant/clock three times in separate processes, compares all 100 grid points, checks determinism, and compares the generated Modelica-FMI host with matched clock arithmetic. It saves the actual FMPy input/time values, including hexadecimal floating-point representations.

## What changed the outcome

The unmodified FMU fails at t=4.95 when its communication point is computed as `n*h`. With otherwise identical input bits, accumulating event times and subtracting h before each call produces a passing control. The maximum communication-point difference is only 9.77e-15 seconds. This controlled change reproduces Modelica-FMI's result within 5.56e-17; its generated wrapper uses `time - communicationStepSize`, with an accumulated sample clock.

This establishes sensitivity to floating-point communication-time arithmetic for this fixture. It does not establish the exact internal CVODE mechanism or general correctness of the restart experiment. Direct simple-step, constant, alternating, exponential and ramp exploratory inputs passed; replacing recorded inputs with analytically computed coupled inputs also passed. Those exploratory runs are distinct from the repeatable differential acceptance matrix.

Next inspect the unmodified runtime at the first divergent interval, including its communication-time comparisons and CVODE history/restart paths. Preserve the frozen failing trace while seeking a shorter synthetic fixture and testing nearby step/tolerance choices. Keep the local repair experimental until that scope is understood. Broader nonlinear/event-rich coupling, reset/rollback and FMI3 remain separate work.

## Subsequent diagnosis

The [runtime trace and single-boundary intervention](CVODE-CLOCK-DIAGNOSIS.md) now support missing history invalidation at the changed input as this fixture's failure mechanism. Both observational traces preserve the baseline CSV bytes; restarting only at t=4.9 preserves earlier outputs and removes the threshold failure. The broader scope and production suitability of the general repair remain open.
