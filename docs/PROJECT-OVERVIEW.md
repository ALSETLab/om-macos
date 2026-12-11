# Validation scope and repository overview

Native ARM64 build recipes, targeted patches, model fixtures, and validation
records for **OpenModelica v1.27.2**, including **OMEdit**, on **Apple M2 Pro and
M2 Max**. This independent ALSETLab repository shares source and evidence;
it is not an official OpenModelica distribution and does not provide a Mac app
installer.

For the shortest build path, use [Build locally](BUILD-LOCALLY.md).

## Reference guides

| Purpose | Read |
| --- | --- |
| Rebuild the recorded CLI and OMEdit baseline | [REBUILD.md](../REBUILD.md) |
| Review fixes and their exact scope | [Maintainer guide](../docs/OM-TEAM-REVIEW.md), [patch index](../docs/PATCH-REVIEW-INDEX.md) |
| Try the separate discrete-output compiler candidate | [Full CLI recipe](../docs/DISCRETE-OUTPUT-FULL-BUILD.md), [full GUI recipe](../docs/DISCRETE-OUTPUT-GUI.md) |
| Understand validation and remaining failures | [Dated history](../docs/VALIDATION-HISTORY.md), [developer handoff](../docs/UPSTREAM-HANDOFF.md) |
| Contribute or verify this source checkpoint | [Contributing](../CONTRIBUTING.md), [static checks and release scope](../docs/PUBLIC-RELEASE.md) |

Clone the recipes into a local working folder:

```bash
git clone https://github.com/ALSETLab/om-macos.git
cd om-macos
```

Read the rebuild guide before installing dependencies or running stages. The
OpenModelica source tree is fetched separately at the recorded revision. Keep
source/build/install/cache directories outside this repository and outside
synced folders; use fresh destinations to preserve working installations.

## What was tested

| Artifact and host | Recorded result |
| --- | --- |
| Baseline, M2 Pro Mac mini | Fresh source/build/cache CLI and GUI rebuild, OpenIPSL and documented FMI routes, 2026-11-02: [report](../results/FRESH-REBUILD-2026-11-02.txt) |
| Baseline, M2 Max laptop | Second-machine rebuild, numerical routes and interactive OMEdit, 2026-11-03–04: [report](../results/M2MAX-LAPTOP-2026-11-03.txt) |
| Earlier relocated preview, separate-OS M2 Pro Mini | Baseline native/GUI Standard-account acceptance after the recorded B retry, 2026-11-08: [report](../results/mini-standard-account-20261108/README.md) |
| Isolated compiler/GUI candidate, original M2 Pro | Full build, 58 focused artifacts, broader numerical checks and actual GUI FMI2 CS export, 2026-11-15–16: [report](../results/discrete-output-gui-20261115/README.md) |

**OMEdit was built and exercised natively**, including editing/saving models,
Documentation, simulations, plots, result trees, and cold launches. These are
scoped results for the recorded artifacts and environments. The newest
compiler/GUI candidate remains opt-in; it has not been retested on the second
host or Standard account. Earlier acceptance does not transfer automatically.

## Requirements and limits

- The baseline records macOS/SDK 27.2, Xcode 27.2, Apple Clang 21, Homebrew at
  `/opt/homebrew`, and Corretto 11. Exact dependency inventories and source pins
  are linked from [REBUILD.md](../REBUILD.md). Current Homebrew formulas can differ;
  this is not a bit-for-bit, offline, or pristine-machine build guarantee.
- OMEdit needs Qt and OpenSceneGraph. The repaired Cocoa plugin is tied to the
  recorded Homebrew Qt 6.12.0_2 private ABI and must be reconsidered when Qt changes.
- Accepted patches, opt-in compiler work, and FMU-local solver experiments are
  separate. Never apply every patch in the directory. The tiny-step/clock/root
  experiments retain failed full gates; see the [patch index](../docs/PATCH-REVIEW-INDEX.md).
- Nordic44 at tolerance 1e-8 retains its post-event timeout. General FMI
  compliance, FMI3, broad nonlinear/event-rich coupling, 3D animation and the
  full upstream regression suite are not established.
- Generated wrapper snapshots have normalized resource paths and original FMU
  GUIDs; regenerate them before use. Do not treat historical snapshots as
  portable runnable inputs.

For daily use of an existing tested installation see [the usage guide](../docs/DAILY-USE.md).
A distributable app has separate [packaging](../docs/NATIVE-PACKAGE.md),
[dependency/license](../docs/PACKAGE-LICENSE-REVIEW.md), and
[signing/notarization](../docs/SIGNING-AND-NOTARIZATION.md) requirements.

## Repository map

| Location | Contents |
| --- | --- |
| `scripts/`, `models/`, `patches/`, `tests/` | Build/validation inputs, fixtures, scoped patches and helper tests |
| `docs/`, `plans/`, `research/` | Review guides, staged recipes, investigations and source pins |
| `results/`, `logs/` | Dated successful and failed evidence, including selected numerical CSVs |
| `locks/`, `provenance/` | Recorded dependency metadata, source provenance and snapshot checksums |

Historical records retain the decisions and limitations of their dates. The
[validation history](../docs/VALIDATION-HISTORY.md) provides the chronology; the
[draft source release notes](../docs/RELEASE-NOTES-20261211.md) summarize this checkpoint;
the dated draft remains a preparation record after publication.

## License

Original ALSETLab contributions use [BSD-3-Clause](../LICENSE). Third-party source,
patch context, generated runtime material and externally derived models retain
their upstream terms. Read [license scope](../LICENSE-SCOPE.md) and
[third-party notices](../THIRD_PARTY_NOTICES.md); this is not a blanket relicensing
of OpenModelica, Qt, Modelica libraries, or their dependencies.
