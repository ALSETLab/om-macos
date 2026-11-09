# Two-FMU regression after the input guard correction

The established FMPy and generated Modelica-FMI route passes with the [corrected unsigned input guard](INPUT-LIFECYCLE.md). The [2026-11-09 results](../results/coupled-guard-20261109/README.md) cover the existing two linear FMUs, both direct-feedthrough gains, four communication steps, finest-step repeats and reversed FMPy slave order. No runtime, model equation or acceptance threshold changed in this continuation.

## Fresh reproduction

Use the preserved app, native FMPy environment, base build root and a new unsynchronized absolute `RUN` path. `BASE` supplies optional prior-example integrity checks; FMUs and wrappers are generated in `RUN`.

```bash
mkdir "$RUN"
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
export PYTHONDONTWRITEBYTECODE=1
export CMAKE_GENERATOR=Ninja
export OPENMODELICALIBRARY="$APP/Contents/Resources/libraries"
export OM_VALIDATION_PATH="$APP/Contents/Resources/omc/bin:/usr/bin:/bin:/usr/sbin:/sbin"

"$FMPY_PYTHON" - "$APP" "$PWD" "$RUN/preflight.json" <<'PY'
import hashlib, json, platform, subprocess, sys
from pathlib import Path
import fmpy
app, repo, output = map(Path, sys.argv[1:])
prefix = app/'Contents/Resources/omc'
fmi = app/'Contents/Resources/libraries/FMI/Resources/Library/darwin64'
protected = [prefix/'bin/omc', prefix/'lib/omc/libOpenModelicaFMIRuntimeC.a',
    app/'Contents/MacOS/OMEdit', app/'Contents/MacOS/OMEdit.bin',
    fmi/'modelica-fmi', fmi/'libModelicaFMI.dylib']
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
with output.open('x') as stream:
    json.dump(dict(base_commit=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip(),
        runner_sha256=sha(repo/'scripts/run-coupled-cs.py'),
        model_sha256=sha(repo/'models/CoupledCSReference.mo'),
        fmpy_environment=dict(fmpy=fmpy.__version__, python=sys.version, machine=platform.machine()),
        protected_before={str(p):sha(p) for p in protected}), stream, indent=2)
    stream.write('\n')
PY

"$FMPY_PYTHON" scripts/run-coupled-cs.py \
  --base "$BASE" --root "$RUN/coupled" \
  --install "$APP/Contents/Resources/omc" --app "$APP" \
  --modelica-fmi "$APP/Contents/Resources/libraries/FMI" \
  --restart-input-solver

mkdir "$RUN/coupled/loader-check"
(cd "$RUN/coupled/import" && DYLD_PRINT_LIBRARIES=1 ./CoupledFMU \
  -override=communicationStep=0.0125,directGain=0.25 \
  -stepSize=0.0125 -stopTime=5.00625 \
  -r="$RUN/coupled/loader-check/modelica-fmi.csv" \
  > "$RUN/coupled/loader-check/worker.log" 2>&1)

python3 scripts/verify-coupled-guard.py \
  --root "$RUN/coupled" --preflight "$RUN/preflight.json" \
  --loader-log "$RUN/coupled/loader-check/worker.log" \
  --output "$RUN/independent-verification.json"
```

The extra loader repeat checks actual library resolution and must match the finest d=0.25 Modelica-FMI CSV exactly. This app resolves `libModelicaFMI.dylib` through `omc/lib/omc`; that copy is byte-identical to the protected library under `libraries/FMI`. The verifier checks the actual loader trace, rpaths and hashes, rather than requiring a package-resource rpath. Both loaded FMU binaries must match the rebuilt archives and fresh imported resources.

## Fixed numerical scope

StageA has `der(x)=-x+u`, `y=x+d*u`; StageB has `der(z)=-2*z+u`. Inputs are frozen together before each communication step. The tests use d=0/0.25 and h=0.1/0.05/0.025/0.0125. The independent held-input reference advances both scalar exact solutions with their previous communication-point inputs. A separate 50-digit eigenvalue solution checks the continuous monolithic model.

Acceptance remains sampled-recurrence and cross-host error≤2e-7, native error≤1e-7, convergence ratios 1.7–2.3, finest continuous error≤0.005, and byte-identical repeats. The comparison ends at t=5. Modelica-FMI runs to 5.00625 so its accumulated sample clock includes the final point; the small tail is not part of the comparison. Duplicate Modelica event rows use the last value at each regular point.

The executed run's largest host difference is 2.56e-14; largest sampled-recurrence error is 3.79e-10. Continuous-reference error halves as h halves, with ratios 1.9944–2.0073 and worst finest error 0.002744. This expected communication-step error is distinct from the much smaller embedded-solver error against held inputs.

The verifier checks all 7,026 main grid points (three signals per point), eight repeat identities, two reversed FMPy runs, source changes limited to one FMI interface file per export, corrected wrapper initialization, GUID/resource binding and six protected installation hashes. All 269 files in each imported FMU match its archive, and both platform directories contain identical ARM64 binaries. Generated wrappers in the results are reference evidence; regenerate them for new GUIDs/resources.

This is numerical acceptance on the original M2 Pro with the preserved Nov8 preview compiler, not a compiler rebuild, GUI test, new-machine result or installed-runtime promotion. An initial verifier layout assumption failed and is preserved separately; correcting it changed no simulation or numerical criterion. The next scientific step is a small analytically checkable single-FMU model with a scheduled internal event, first at and then between communication points, before larger coupling experiments.
