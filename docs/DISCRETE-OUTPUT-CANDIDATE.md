# Discrete-output compiler repair candidate

The isolated compiler candidate passes the predeclared repair gate. It restores CS export for the two-variable ResetOutputStamp reproducer and the original ScheduledResetCS model, while preserving continuous-output derivative support. All 58 candidate compiler cases produce artifacts; the matched control retains its three expected export failures. The accepted installation is unchanged.

The [portable experimental patch](../research/discrete-output-candidate.patch) changes two eligibility checks:

- `BackendDAEUtil.introduceOutputRealDerivatives` now requires a Real output that is not discrete according to `BackendVariable.isVarDiscrete`.
- `CodegenFMU.mapRealOutputDerivatives` now matches only Real output `SIMVAR` records with `isDiscrete=false`.

The pinned `SimCodeUtil` constructors populate `isDiscrete` using the same backend predicate, including the constant/parameter/general variable paths reviewed. The template's generated `.mo` is regenerated during the build; after normalizing diagnostic source filenames, its only semantic change is the matching eligibility condition. No output-alias, state-selection or FMI runtime policy change was needed for this bounded gate. This does not make the patch a general FMI or upstream regression clearance.

## Build scope

Two modules, BackendDAEUtil and CodegenFMU, and their record units were regenerated and compiled separately for both control and candidate. Each shared compiler library was relinked from the original build command, replacing those four objects. Of 946 original link inputs, 942 are reused unchanged; the inventory additionally protects the prior link output, giving 947 original build files. Module headers match each other and the original build exactly.

The experiment uses the preserved v1.27.2 bootstrap compiler, interface metadata, compiler flags and runtime dependencies. It creates separate copied CLI prefixes, with the original Frameworks directory referenced read-only. The rebuilt library in each copy has package-relative load paths and a local ad-hoc signature needed for execution. Actual loader records confirm the intended compiler in every case. No accepted app/prefix, original source or original build is modified. No Developer ID signing, notarization or enrollment is performed.

This is an incremental compiler-module rebuild, not a clean whole-compiler or application rebuild. The first control attempt failed because a normal include-directory fallback let a C++ `Util.h` shadow the generated compiler header. The corrected recipe uses `-iquote` to restore the quoted-header search precedence of the original generated-source directory. Attempt01 and its exact script/log remain preserved; attempt02 builds both variants successfully.

## Frozen comparison and results

The [specification](../research/DISCRETE-OUTPUT-REPAIR.json), committed at `ee8fe79` before execution, covers 19 existing fixtures through native simulation, FMI2 ME export and FMI2 CS export for each compiler. An additional minimal CS repeat gives 58 cases per variant. It includes explicit/implicit discrete reals, sampled input/parameter capture, Integer and continuous outputs, local/output continuous states, reset controls and the original mixed model.

| Check | Control | Candidate |
| --- | ---: | ---: |
| Compiler artifacts created | 55/58 | 58/58 |
| Known CS failures | Original + minimal + minimal repeat | 0 |
| Native trajectories | 19 pass | 19 pass |
| Runnable CS workers | 17 pass | 20 pass |
| Missing-FMU workers | 3 explicitly skipped | 0 |

Independent 50-digit references verify 678 native and 185 FMI observations, plus 70 continuous-output derivative values. The maximum state/output error is 1.73e-11; the maximum derivative error is 3.01e-11, both below the frozen 2e-7 bound. The candidate minimal repeat CSV is identical. All 19 paired native CSVs and all 17 runnable shared CS control/candidate CSVs are also byte-identical; newly repaired models have no successful control FMU to compare against.

All 39 candidate FMUs have generated derivative-reference maps containing exactly their continuous Real outputs and no discrete Real outputs. For CS, mapped references resolve to Real variables. Runtime API checks read the first derivative of every continuous Real output at all five communication points, including x/y in the historical model. The sampled outputs retain their discrete causality/variability and required initialized/event values.

The same existing event-neighborhood convention permits native pre/post-event rows within 1e-10; no new root-time accuracy claim follows. ME evidence is export and metadata coverage, not a new ME runtime test. CS workers use held inputs and binary-exact communication endpoints away from sample boundaries; they do not cover the earlier near-coincident-clock failures.

The three exported runtime source/header files audited across all 75 FMUs retain identical policy bytes. The two CVODE files match exactly; `fmu2_model_interface.c` differs only in the expected model-specific header include. Raw hashes are preserved and that one substitution is normalized for comparison. No input-restart, elapsed-clock or tiny-step patch is added to these FMUs. Earlier clock/root failure gates therefore remain separate.

## Evidence and reproduction

[The results](../results/discrete-output-fix-20261114/README.md) contain exact numerical CSVs, all model/script sets, compiler/worker logs, generated FMU source/metadata, independent reports and source/build binding. Seven original installed files are protected, adding `libOpenModelicaCompiler.dylib` to the existing six. All remain unchanged.

`research/discrete-output-candidate.patch` applies to the two unchanged pinned source files. It is an experimental compiler patch and is not added to an accepted build patch list. The build recipe applies those exact checks in fresh copies and regenerates the template; the archived combined generated diff includes diagnostic source-path differences, while the separate semantic diff removes only those path differences.

With the preserved bootstrap/source/build inputs and the tested app available, use fresh output roots outside synchronized storage:

```bash
python3 scripts/build-discrete-output-candidate.py \
  --root "$NEW_ROOT/compiler" --source "$PINNED_SOURCE" \
  --build "$PRESERVED_BUILD" --app "$APP"
"$FMPY_PYTHON" scripts/run-discrete-output-repair.py \
  --root "$NEW_ROOT/tests" --compiler "$NEW_ROOT/compiler" --app "$APP"
python3 scripts/verify-discrete-output-repair.py \
  --root "$NEW_ROOT" --output "$NEW_ROOT/independent.json"
```

The build recipe requires the original pinned build/interface/object inputs; it is not a replacement for [REBUILD.md](../REBUILD.md). Do not point it at accepted output directories. The verifier checks the frozen matrix, command exits, actual compiler/FMU loads, numerical values, derivative mappings/API values, metadata, repeat identity and protected hashes. It does not turn this incremental build into a clean rebuild claim.

Next validate the patch through the normal fresh source/CMake compiler build and broaden compiler/FMI regression coverage before considering installation or release integration. Preserve the candidate and negative control, earlier numerical/GUI acceptance and all clock findings. Upstream contact, access changes and release signing remain separate decisions.
