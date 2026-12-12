# Native macOS: review guide for the OpenModelica team

Checkpoint note, 2026-12-11: the named handoff and privacy statements below
describe the 2026-11-16 review checkpoint. For current source-publication scope
and the final release procedure, see [the public release guide](PUBLIC-RELEASE.md).

This repository is ready for technical review of a native Apple Silicon OpenModelica v1.27.2 build and a small compiler repair. It contains pinned recipes, patches, minimal models, failed attempts and numerical evidence. The named source/evidence handoff is `om-team-review-2026-11-16`; [the handoff record](OM-TEAM-HANDOFF-20261116.md) identifies its audit and verification procedure. It is not an official OpenModelica distribution or a binary release.

## Start here

1. Review the [patch index](PATCH-REVIEW-INDEX.md), especially the separate experimental discrete-output compiler repair. Read [REBUILD.md](../REBUILD.md) for the baseline recipe and [GUI candidate reproduction](DISCRETE-OUTPUT-GUI.md) for the latest explicit candidate build.
2. Read the [latest full GUI build and acceptance report](../results/discrete-output-gui-20261115/README.md). Use the table below to distinguish it from the earlier cross-Mac results and solver experiments.
3. Verify the checkout before executing recipes:

   ```bash
   python3 scripts/verify-repository.py
   shasum -a 256 -c provenance/SHA256SUMS.txt
   ```

4. Rebuild in a new, unsynced directory. Record the machine/toolchain and regenerate FMUs and imported wrappers. Archived wrapper snapshots are evidence, not portable installed inputs.

The [source pins](../research/SOURCE-PINS-v1.27.2.json) identify OpenModelica `4f2b2b1d9475214ff7fdcf234133226e426c3fb9` and all eight gitlinks. Homebrew versions are recorded, but historical bottles are not reproducibly locked. A different SDK, Qt or package set is a new profile requiring validation. The active checksum manifest is `provenance/SHA256SUMS.txt`; the older extensionless file is retained as historical evidence.

## Which result establishes what

| Checkpoint | Evidence | Boundary |
| --- | --- | --- |
| Original M2 Pro fresh rebuild, Nov2 | [Full recorded CLI/GUI/OpenIPSL/FMI chain](../results/FRESH-REBUILD-2026-11-02.txt); tag `rebuild-same-host-2026-11-02` | Fresh sources/build/cache; existing toolchain reused |
| M2 Max laptop, Nov3–4 | [Rebuild and acceptance](../results/M2MAX-LAPTOP-2026-11-03.txt), [OpenIPSL 3.1.0 follow-up](../results/openipsl-3.1.0-20261104/README.md); commit `060d919c23b9b07a29e17f6bdddfc231fa7de508`, tag `validated-m2max-2026-11-04` | Earlier baseline reproduced on another Mac; dependencies restored on a previously used system |
| Separate Mini preview/account checks, Nov5–8 | [Relocated numerical routes](../results/mini-relocated-20261105/README.md), [Cocoa repair](../results/qt-a11y-destroy-event-20261106/README.md), [Standard-account native/GUI acceptance](../results/mini-standard-account-20261108/README.md) | Older preview; first GUI failure and B retry preserved; toolchain already present |
| Experimental compiler repair, Nov14 | [Paired control/candidate](../results/discrete-output-fix-20261114/README.md): control 55/58, candidate 58/58 artifacts | Incremental module build; separate compiler prefixes |
| Fresh full CLI candidate, Nov15 | [Normal 4,861-step build and regressions](../results/discrete-output-full-build-20261115/README.md); commit `0f26973020385ca73d0fbc1b3e1f03f108a0b8ab` | Existing dependencies reused; no GUI build in this checkpoint |
| Fresh full GUI candidate, Nov15–16 | [Normal 5,837-step build, relocated app and visible GUI acceptance](../results/discrete-output-gui-20261115/README.md); PR24, commit `b64cba74cdd824a91b0c4f3dd5901c8ef253520a` | Original M2 Pro owner account, macOS 27.2.1/SDK 27.2; existing Qt frameworks/toolchain reused; separate app profile |

The latest GUI candidate rebuilt the compiler/runtime, OMEdit, two-patch Cocoa plugin and existing ME/OMSimulator repair inputs. The repaired Modelica-FMI package was copied with verified hashes, not rebuilt in Rust. Relocation, deep ad-hoc signature, dependency/access audits and five Cocoa probes pass. Fresh-HOME process tests deny Homebrew and previous build roots; native four-model OpenIPSL 3.1.0 and the packaged FMI routes pass.

The focused compiler matrix passes 58 artifacts, 20 CS workers, 39 derivative-map checks and 45 continuous-output derivative values. Its 19 native and 20 CS CSVs match the earlier paired candidate and full CLI build exactly. Independent coupled verification covers 7,026 points. Visible OMEdit checks include Documentation, edit/save, repeated decay simulations/plots, result-tree operations, cold launch, and native simulation plus GUI FMI2 CS export of the unmodified `ResetOutputStamp` reproducer.

This candidate has a separate bundle ID/profile and does not replace the working app. Original app/configuration and candidate payloads remain unchanged after acceptance. Qt table-cache warnings remain. The latest candidate has not been retested on another Mac or in a new account; the earlier cross-Mac/account evidence cannot establish that result. Neither rebuild is a pristine-machine claim. Full upstream/Qt tests, Intel/universal binaries and broad macOS support remain untested.

## Suggested review order

Begin with the three CLI build/loading patches: OMSICpp configuration guard, ARM64 detection and installed FFI RPATH. Review CMake app metadata and macOS graphics selection separately. Reproduce each defect on the team's chosen target revision before porting: applicability to current upstream branches is untested.

Review the **two-guard discrete-output compiler repair** as a separate compiler change. The minimal trigger combines a reinitialized continuous output state and a sampled discrete Real output. Native/ME worked while CS export failed state selection. The candidate excludes discrete outputs from derivative introduction and generated derivative-reference mapping, while preserving continuous-output derivatives. See the [patch index](PATCH-REVIEW-INDEX.md) for the fixture, tests and exact patch. It remains outside the default accepted patch lists despite the successful full builds.

Then review the FMI Boolean ABI and static FMIL/zlib integration with the minimal import fixtures. The accepted ME implementation remains an isolated repaired prefix, not a generic importer fix. Modelica-FMI ownership belongs to `modelica/Modelica-FMI`. The Qt lifetime backport retains upstream authorship; the additional destruction-event guard is local. ARM64 FMU directory aliases, Nordic44 tearing, CS-only state selection and coupled-export edits remain scoped workarounds.

The [Nov4 applicability report](../results/maintainer-review-20261104/patch-applicability.json) covers ten then-accepted source patches at their pins only. The later Qt guard and compiler repair have their own source/build evidence. Never apply all patch files as one batch.

## Unresolved research and release work

Scientific stress testing resumed on Nov8. [Its guide](SCIENTIFIC-STRESS-TESTS.md) and dated reports preserve failures as well as passes. In particular, the [tiny-step candidate](TINY-STEP-CANDIDATE.md) and [elapsed-clock root-enabled gate](ELAPSED-CLOCK-CANDIDATE.md) remain failed. [Clock-resolution probes](CLOCK-RESOLUTION-BOUNDARY.md) document further root/physical-time limitations. Those solver experiments were not promoted into the new compiler/app candidate. The two earlier event-runtime patches are also excluded.

Technical review can begin with these explicit boundaries. Work toward a supported release remains separate:

- Choose the upstream target, maintained macOS/SDK/Qt/architecture profile and native CI; integrate minimal regressions and run the appropriate upstream suites.
- Replace isolated dependency/importer repairs with maintained build/install integration. FMI3, generic FMI compliance, broad nonlinear/event coupling, input interpolation, algebraic loops and 3D animation are not established.
- Validate the current candidate on additional hosts/accounts before promotion. Earlier relocated preview/account passes are not current-candidate acceptance.
- Complete binary dependency/notice/source obligations and the Developer ID/notarization/distribution plan. The existing ad-hoc relocated preview is not a signed, supported installer.

## Sharing and reuse

The repository remains private. The [cover note](OM-TEAM-COVER-NOTE.md) is an unsent draft; no maintainers were contacted and no access or visibility was changed for this handoff. The preferred first artifact is a commit-pinned tracked-tree archive plus its SHA256, without Git metadata or external build products.

[The handoff audit](../results/maintainer-handoff-20261116/README.md) records the targeted reachable-history scan, snapshot checks and attribution inventory. No matching secret/private-path/binary findings were detected in the audited history. Git author metadata and upstream patch authorship are retained; scanners cannot guarantee the absence of all private information. Remote server-internal objects, GitHub conversations/attachments and external logs/apps are outside that audit.

Original ALSETLab contributions are [BSD-3-Clause](../LICENSE); [license scope](../LICENSE-SCOPE.md) and [third-party notices](../THIRD_PARTY_NOTICES.md) define the boundary. This does not relicense upstream code, patch context or generated material. Retain Qt authorship and the pinned SUNDIALS notices accompanying diagnostic excerpts. See [project next steps](PROJECT-NEXT-STEPS.md) for the continuing backlog.
