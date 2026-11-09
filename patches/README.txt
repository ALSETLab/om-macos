Reviewed patch set for the pinned local trials. Never apply this directory
with a wildcard: accepted, scoped generated-FMU and excluded patches coexist.

CLI: guard-omsicpp, arm64-target-detection, macos-ffi-rpath (v1.27.2).
GUI additionally: omedit-cmake-bundle, omedit-macos-rhi (v1.27.2).
Qt: full merged accessibility lifetime backport against Qt6.12.0.
ME: fmi4c Apple ARM64, Python getTime, FMI2 Boolean ABI; see FMI-PATCH-STATUS.txt.
CS library: Modelica-FMI0.0.11 owner lifetime fix with three Rust tests.
Coupled: generated StageA/B initialization and changed-input CVODE restart;
the runner regenerates these against each new export. Do not apply globally.

EXCLUDED: v1.27.2-fmi2-defined-event-time.patch and
v1.27.2-fmi2-event-lifecycle.patch. They did not solve the observed failure.

Full context, upstream pins and local test evidence: docs/UPSTREAM-HANDOFF.md.

2026-11-09 input-guard correction: the historical coupled-StageA/B-input-restart
patches retain an unsigned >=0 predicate that also matches the non-input
sentinel. Preserve them as evidence, but regenerate new FMU patches with the
current scripts/run-coupled-cs.py helper, which compares against
(fmi2ValueReference)-1. See docs/INPUT-LIFECYCLE.md. No global runtime promotion.
