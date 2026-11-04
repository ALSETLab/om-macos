# OpenIPSL 3.1.0 laptop follow-up, 2026-11-04

The same four OpenIPSL cases used on the M2 Pro Mac mini pass on the M2 Max laptop with the user's newly installed **OpenIPSL 3.1.0**, revision `0ee96c3bcf71330916fbaba60a82eeaac5e1ffb5`. The documented FMI routes also pass. This evidence supplements the earlier pinned 3.2.0-dev acceptance; it does not replace it. [Structured summary](summary.json).

| Case | Duration | Largest normalized tolerance difference | Result |
| --- | --- | --- | --- |
| Kundur SMIB | 10 s | 1.1964e-5 | PASS |
| IEEE 9 | 20 s | 2.1296e-5 | PASS |
| IEEE 14 | 10 s | 1.0568e-6 | PASS |
| Nordic44 | 10 s | 2.4536e-7 | PASS |

The unchanged criterion is at most 1e-3, excluding the recorded event windows. These checks establish same-compiler tolerance consistency, not agreement with an independent physical reference. The Kundur SMIB case is intentionally unstable. Full commands, tolerances, finite-value checks and comparisons are in [cases.json](cases.json).

## FMU validation

- FMI 2.0 Model Exchange: fresh SMIB export, ARM64 binary/dependency audit and independent FMPy execution pass. [Export report](fmi-me-export.json).
- ME reimport: five OpenModelica runs and OMSimulator pass against the fresh native reference. [Import report](fmi-me-import.json).
- Modelica-FMI co-simulation: fresh decay CS and dual-mode SMIB exports/imports, five runs each, pass. Decay error against `exp(-t)` is 1.958e-8. [Repeated CS report](fmi-cs-repeated.json).
- Genuine CS-only SMIB: five FMPy runs and five Modelica-FMI runs pass, with identical CSVs within each host. The FMU has no ModelExchange element. First output derivatives pass at seven smooth times. [CS-only report](fmi-cs-only.json).

The importer is the Modelica organization's [Modelica-FMI](https://github.com/modelica/Modelica-FMI), version 0.0.11 at commit `b6965107aabe4e9218c2c9bb661478e151746296`, with the already accepted owner-lifetime repair. The existing laptop build of `libModelicaFMI.dylib` is reused unchanged; its SHA256 is `46e5295a43b00a9915c2a8229e367960d9ad8ca59361a3111f323a49118409e4`. Both CLI and GUI generated simulators link to that repaired library. This follow-up regenerates the FMUs, wrappers and executables; it does not claim another Rust library build.

The OpenIPSL-independent coupled linear FMU and Rust owner-lifetime tests already passed on this laptop in the [original laptop acceptance](../M2MAX-LAPTOP-2026-11-03.txt). They were not rerun or relabeled as 3.1.0 tests. New input-discontinuity and initialization stress research remains paused.

## OMEdit checks

Nordic44 compiled and completed through 10 s in the accepted OMEdit-QtFix app; `bus_7020.v` was visibly plotted. The model-local settings were IDA, interval 0.02, tolerance 1e-6, four build jobs, and explicit `--daeMode --tearingMethod=minimalTearing` translation flags. The GUI CSV has 504 finite rows and is byte-identical to a fresh CLI run on the same output grid. See the [numerical check](gui-nordic-numerical.json), [selected CSV](Nordic44_310_gui.csv), and [wrapper source](Nordic44_310_Mac.mo). The wrapper changes the class name and OpenIPSL version only; equations are inherited unchanged.

The freshly imported CS-only SMIB also compiled and completed through 10 s in OMEdit: DASSL, interval 0.001, tolerance 1e-8, four build jobs. Its 28,932 raw CSV rows yield 10,001 regular samples; 9,995 points away from fault events were compared. Maximum absolute errors against native are 1.4702e-7 (voltage), 5.1104e-7 (rotor angle), and 1.1078e-8 (speed), all within the existing criterion. See the [numerical check](gui-cs-only-numerical.json) and [linkage](gui-cs-only-linkage.txt). The final CS-only voltage trajectory was visibly plotted over 0–10 s, including the fault voltage dip and recovery. See the [plot observation](gui-plot-observation.json). Computer use initially reported a locked Mac and failed automatic unlock; a later retry succeeded without a permission change, completing the visual check.

## Reproduction and evidence boundary

All new outputs live under `$BASE/openipsl-3.1.0-acceptance-20261104`, where `$BASE` is the existing laptop build root. `libraries/` contains symlinks to the verified installed 3.1.0 source and the previously pinned Modelica/ModelicaServices/Complex 4.0.0 source packages. The accepted laptop compiler/runtime, repaired Modelica-FMI library and validated FMPy environment are reused; all model translations, native references, FMUs and imported wrappers were generated in new directories. No compiled artifacts were copied from the M2 Pro. This is an additional package-version acceptance on an existing laptop installation, not a clean-machine test or another compiler rebuild.

[source-adaptation.patch](source-adaptation.patch) records every change in the copied repository scripts/models: only the requested OpenIPSL version and revision pins changed. Numerical criteria and accepted workaround settings are unchanged. [Executed helpers](executed-helpers/run-acceptance.py.txt), the [FMI initial helper](executed-helpers/run-fmi-acceptance.py.txt), [resume helper](executed-helpers/run-fmi-resume.py.txt), and [CS build helper](executed-helpers/build-cs-controls.py.txt) record orchestration. Sanitized helpers are execution records; expand their paths and create fresh roots before use. Imported FMU wrappers must always be regenerated.

The initial CS orchestration failed before import because its fresh layout lacked the existing FMPy venv symlink. [Initial traceback](logs/cs-controls.log) and [stage records](fmi-stages-initial.json) are retained. Adding that read-only environment symlink and resolving the existing library's canonical path for its absolute install-ID check allowed the [resumed stages](fmi-stages-resume.json) to pass. No compiler/runtime repair or new scientific diagnosis was required.

[Artifact hashes](artifact-hashes.json) identify local CSVs and FMUs without committing binaries or large generated outputs. [Import provenance](IMPORTED-FILES.json) records original and normalized hashes for archived files. Home paths and temporary locations are sanitized, and trailing spaces/tabs are removed from diagnostic log lines; numeric CSV bytes are unchanged. Full local artifacts remain on the laptop. Original M2 Pro evidence and the earlier laptop 3.2.0-dev evidence remain unchanged.
