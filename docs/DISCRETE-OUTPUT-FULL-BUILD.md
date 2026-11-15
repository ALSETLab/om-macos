# Fresh full compiler build of the discrete-output candidate

This continuation validates the experimental two-guard exporter repair through the normal full CLI compiler/runtime build, followed by the focused exporter matrix and established native/FMI regressions. The [scope](../research/DISCRETE-OUTPUT-FULL-BUILD.json) was committed at `2d22323` before execution. The earlier [paired module result](DISCRETE-OUTPUT-CANDIDATE.md) remains a separate checkpoint.

## Reproduction

Use a new root outside synchronized storage and the exact source/submodule pins in [REBUILD.md](../REBUILD.md). The run uses existing Xcode/Homebrew/Corretto dependencies. Source recovery may use the normal network checkout stage, or the local object-store helper below; the latter creates independent clean Git checkouts and copies no prior working/generated files or compiled objects.

```bash
export OM_BUILD_ROOT="/absolute/path/to/new-build-root"
export CCACHE_DISABLE=1
bash scripts/run-cli-trial.sh inventory
python3 scripts/prepare-full-compiler-source.py \
  --root "$OM_BUILD_ROOT" --seed "$PRESERVED_PINNED_SOURCE"
bash scripts/run-cli-trial.sh verify
bash scripts/run-cli-trial.sh patch
git -C "$OM_BUILD_ROOT/source-v1.27.2" apply --check "$PWD/research/discrete-output-candidate.patch"
git -C "$OM_BUILD_ROOT/source-v1.27.2" apply "$PWD/research/discrete-output-candidate.patch"
bash scripts/run-cli-trial.sh configure
# Inspect configuration before compilation.
bash scripts/run-cli-trial.sh build
bash scripts/run-cli-trial.sh install
bash scripts/run-cli-trial.sh smoke
bash scripts/run-cli-trial.sh msl
```

The three accepted CLI patches are unchanged. The candidate patch is applied explicitly and remains outside the accepted patch lists. The fresh cache is isolated and compiler caching is disabled. The normal build compiles the bootstrap compiler from pinned bootstrap sources, regenerates templates/compiler C, compiles all CLI targets and installs into the new prefix.

The focused runner and verifier use the existing 58-case specification and 50-digit analytic references:

```bash
"$FMPY_PYTHON" scripts/run-full-compiler-focused.py \
  --root "$OM_BUILD_ROOT/focused" --install "$NEW_PREFIX" --libraries "$LIBRARIES"
python3 scripts/verify-full-compiler-focused.py \
  --root "$OM_BUILD_ROOT/focused" --output "$OM_BUILD_ROOT/focused-independent.json"
"$FMPY_PYTHON" scripts/run-full-compiler-regression.py \
  --root "$OM_BUILD_ROOT/regression" --install "$NEW_PREFIX" \
  --libraries "$LIBRARIES" --modelica-fmi "$MODEL_CSFMI_PACKAGE" \
  --app "$PRESERVED_APP" --base "$PRESERVED_REBUILD_ROOT"
```

The broader driver rebuilds native models, exports FMUs and regenerates imported wrappers. It reuses the pinned Modelica/OpenIPSL libraries, FMPy environment and repaired Modelica-FMI importer/runtime. The coupled case retains its existing FMU-local changed-input repair; it does not apply the elapsed-clock or tiny-step experiments. ME execution here is independent FMPy export acceptance, not generic OpenModelica re-import acceptance.

## Results, 2026-11-15

**PASS for the declared full CLI build and regression scope.** [The dated evidence](../results/discrete-output-full-build-20261115/README.md) records 4,861 normal build steps in 292.47 seconds, a fresh bootstrap compiler, regenerated compiler sources, 611 installed files and an empty disabled cache. All eight staged recipe exits are zero. Decay, pinned vanilla MSL Chua, installed Mach-O dependency checks and independent loading of all four FFI libraries pass. No load-command dependency resolves into the previous compiler builds or packaged app. The host is macOS27.2.1; existing Xcode27.2/SDK27.2 and Homebrew/Java dependencies were reused.

All 58 focused artifacts pass:19 native trajectories,19 ME exports and20 CS exports/workers including the minimal repeat. Independent 50-digit checking covers339 native plus100 FMI observations and45 continuous-output derivative values. Maximum state/output error is1.73e-11 and maximum derivative error is3.01e-11 under the unchanged2e-7 bound. All19 native and20 CS CSVs are byte-identical to PR22's incremental candidate. All39 candidate maps preserve continuous outputs and exclude discrete outputs. Their audited solver/interface source policy also matches PR22.

The broader suite passes all six stages:four freshly compiled OpenIPSL models at two tolerances each; SMIB ME export/native reference/FMPy; fresh decay/dual-interface CS controls; five repeated runs of each control; genuine CS-only SMIB on both hosts with five repeats each; and the established coupled sweep. The CS-only derivative check passes21 values at seven smooth times. The four-model result is tolerance-consistency screening, while ME/CS compare against a fresh native reference using the existing acceptance criteria.

Independent coupled verification covers7,026 grid points, eight repeat identities and two reversed FMPy orders. The largest sampled recurrence error is3.79e-10 and cross-host difference2.56e-14. Actual loader evidence binds27 Modelica-FMI runtime loads and24 coupled FMU loads. The only coupled source change remains the explicitly scoped input-restart helper; the installed runtime contains none of the clock experiments.

Two setup failures are preserved. The first selected the packaged OpenIPSL3.1.0 directory for a runner requiring pinned3.2.0-dev and stopped at library preflight. The second completed models/ME, then rejected the app-relocated Modelica-FMI library because the fresh CLI prefix has no app-specific runtime alias. The successful continuation uses the preserved standalone repaired Modelica-FMI package. It binds and reuses completed model/ME stages rather than rerunning them; all remaining CS outputs are fresh. For this continuation the broad driver's optional `--continue-after-me` argument identifies the previous bound result directory. The original failed driver snapshot, invocation reports and logs remain archived.

All seven originally protected app files remain unchanged; the standalone importer/runtime are also unchanged. This validates a fresh complete CLI compiler/runtime build with existing dependencies. It does not rebuild OMEdit/Qt or establish a pristine-machine result, full upstream testsuite/FMI compliance, release signing or deployment acceptance. Earlier CVODE root/clock failures remain open.

Next integrate the compiler patch into a separate full GUI preview build, then rerun visible GUI and package relocation acceptance before considering replacement of the working app. Keep the source patch experimental until those integration gates pass. No upstream contact or repository access change has occurred.
