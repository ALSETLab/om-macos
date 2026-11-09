# Diagnose the reduced CS failure

The [2026-11-09 trace and intervention](../results/cvode-clock-diagnosis-20261109/README.md) support missing CVODE history invalidation across the final changed input as the cause of the reduced StageB failure. Tiny clock differences affect adaptive stepping: the indexed-clock control accepts a fifth-order step with an underestimated error, whereas the accumulated-clock control rejects more trials and drops to first order. Restarting only at t=4.9 preserves every earlier output and removes the failing final error.

Use the unmodified `StageB.fmu` from the [held-input export recipe](HELD-INPUT-REPRODUCER.md), the pinned native FMPy environment and a new unsynchronized output directory. Run from this repository with the validated Xcode/CLT developer directory selected:

```bash
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
export PYTHONDONTWRITEBYTECODE=1
"$FMPY_PYTHON" scripts/trace-held-input-runtime.py \
  --root "$RUN/diagnosis-NEW" \
  --source-fmu "$RUN/export/StageB.fmu" \
  --install "$APP/Contents/Resources/omc"
```

The runner generates every diagnostic edit explicitly from fresh exported source. It uses [this getter template](../research/cvode-held-input-trace.c.inc), builds app-local-toolchain FMUs in the new root, runs both clocks, checks observational CSV byte equality, compares true scalar errors and verifies the final-boundary intervention. Existing output roots are rejected. The final time window is derived from the fixed99-step fixture; it is a diagnostic condition, **not a runtime repair to deploy**.

No Modelica-FMI comparison is rerun by this script: the preceding [cross-host result](../results/gui-science-20261109/README.md) remains its own evidence. The accepted runtime is untouched. The next scientific step is bounded regression coverage of the general changed-input invalidation experiment before any promotion or broader coupling tests.

The subsequent [bounded regression matrix](INPUT-RESTART-MATRIX.md) now passes all 360 general-repair cases and preserves six unmodified replay failures. It also confirms324 unchanged/duplicate-input trajectory identities. See [the separate evidence](../results/input-restart-matrix-20261109/README.md); the diagnostic intervention and its earlier results remain unchanged. Multiple-input/parameter and lifecycle scope still need review before broader coupling or promotion.
