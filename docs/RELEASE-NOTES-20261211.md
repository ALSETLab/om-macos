# Draft: Apple Silicon source and validation checkpoint

Prepared 2026-12-11; not yet published. This is an independent ALSETLab
source/evidence checkpoint for **OpenModelica v1.27.2**, not a new OpenModelica
version or an installable macOS release.

## Included

- Pinned source/submodule references, staged native ARM64 CLI and OMEdit build
  recipes, and explicitly scoped patches for macOS build/loading, Qt Cocoa,
  OMSimulator, and FMI routes.
- M2 Pro fresh-build and M2 Max second-machine CLI/GUI/OpenIPSL/FMI evidence,
  plus dated relocated-app and Standard-account observations.
- Minimal compiler/runtime reproducers, numerical CSVs, failed controls, and an
  opt-in discrete-output compiler repair validated through full CLI and GUI
  builds on the original M2 Pro.
- Source provenance, checksums, review/export helpers, and third-party notices.

The [README](../README.md) is the entry point; [REBUILD](../REBUILD.md) describes
the accepted baseline and links the separate compiler candidate. The
[maintainer guide](OM-TEAM-REVIEW.md) and [patch index](PATCH-REVIEW-INDEX.md)
organize the technical evidence.

## Boundaries and known failures

- Builds depend on the recorded SDK/compiler/Homebrew/Java versions; current
  Homebrew formulas are not locked by a Brewfile. The repaired Cocoa plugin is
  tied to the recorded Qt private ABI.
- The latest GUI/compiler candidate was tested on the original M2 Pro owner
  account. Earlier M2 Max and Standard-account results concern earlier artifacts.
- Nordic44 at tolerance 1e-8 retains the recorded post-event timeout. The
  documented looser-tolerance route is model-specific.
- Tiny-step/elapsed-clock/root experiments retain failed full gates. FMU-local
  solver interventions and the compiler candidate are not default runtime or
  patch-set promotions.
- General FMI compliance, FMI3, broad nonlinear/event-rich coupling, 3D
  animation, the full upstream regression suite, and pristine-machine support
  are not established.
- Generated wrapper snapshots contain normalized resource paths and original
  FMU GUIDs. Regenerate runnable wrappers using the recipes.

Original ALSETLab contributions use [BSD-3-Clause](../LICENSE); upstream and
derived material retains its [own terms](../LICENSE-SCOPE.md). No binary app,
Developer ID signature, notarization, or upstream endorsement is included.
