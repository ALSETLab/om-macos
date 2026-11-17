# Snapshot provenance

`IMPORTED-FILES.json` identifies each imported file by a project-relative or build-root-relative origin, the original SHA256, and its SHA256 immediately after privacy normalization. `SHA256SUMS.txt` is the active manifest of the current tracked repository bytes, excluding itself and `.git`. The older extensionless `SHA256SUMS` is retained as historical evidence and is not the current verification command. Neither file claims that an edited script is byte-identical to the originally executed script.

Normalization replaces the original local home directory with `/Users/USER`, the project directory with `/path/to/om-macos`, and per-user macOS temporary directories with `/private/tmp/REDACTED`. Numeric CSV values and upstream commits are preserved. The original unredacted project and build evidence remain on the originating Mac.

Repository-specific changes after import:

1. Added this repository README, rebuild/developer guides, agent instructions, notices and static verifier. Replaced stale folder README placeholders.
2. CLI/GUI runners discover the project relative to their own path and accept `OM_BUILD_ROOT`. GUI `source` now creates a fresh checkout/log directory; the historical `prepare-rhi` verification names exactly the five GUI patches.
3. Qt preparation/packaging accept `OM_BUILD_ROOT`. The historical crash reproducer uses `Path.home()` instead of a personal username; it still requires the old diagnostic artifact layout.
4. Coupled acceptance protects prior SMIB GUI files when present, without requiring those unrelated snapshots on a new machine. Numerical code and criteria are unchanged.
5. Added DecayCS/TestDecay sources, ME wrapper snapshot, selected CSV evidence, Cargo lock, pinned installed-library metadata and original upstream notices from the build workspace.
6. Evidence/CSV Git attributes preserve exact line endings; extra trailing blank lines in the historical checkpoint and preflight script were removed.
7. Added the official Modelica-FMI release asset URL and a fresh decay reconstruction route. Shell project assignments in plans now assume commands start at the repository root.

Excluded from import: screenshots, Python bytecode, the Windows launcher, scratch directories and the original session-specific AGENTS.md. Historical reports may refer to those omitted files or to full logs retained outside this repository. References to such local artifacts are not claims that they are archived here.

Historical validation records describe the original trial; `results/REPOSITORY-VALIDATION.json` remains the original packaging check. The dated `results/FRESH-REBUILD-2026-11-02.*` and `results/fresh-rebuild-20261102/` describe the actual fresh same-host rebuild and recipe repairs. Its `IMPORTED-FILES.json` separately records original and normalized hashes for newly imported evidence. Full local logs remain outside the repository. Existing Xcode/Homebrew were reused, so a clean dependency-installation test on the separate M2 laptop remains pending.

## M2 Max laptop continuation, 2026-11-03

The new `validation/m2max-laptop-2026-11-03` branch preserves both M2 Pro evidence sets. `results/M2MAX-LAPTOP-2026-11-03.txt` records current status; its dated directory contains separately sanitized laptop evidence. Build helpers now accept `OM_JAVA_HOME` to use a separately recovered Corretto11 without changing existing system JDKs. The default path and build configuration are unchanged. The starting checkpoint's 254 checksums were verified before edits; the branch checksum manifest is refreshed for its tracked bytes.

The laptop's actual GUI acceptance completed2026-11-04. `results/m2max-laptop-20261104/` separately archives sanitized GUI observations, numerical CSVs, linkage/process evidence and original/normalized import hashes. Both the historical permission blocker and its resolution remain documented. No screenshots or complete preference files were imported.

`results/openipsl-3.1.0-20261104/` adds the user's installed release acceptance separately: four cases, ME and Modelica-FMI CS routes, fresh FMU/wrapper generation and GUI numerical checks. Its own import manifest records normalization hashes, and its artifact manifest identifies local FMUs/CSVs. Original 3.2.0-dev and M2 Pro evidence remains unchanged.

## OpenModelica team review preparation, 2026-11-04

`docs/OM-TEAM-REVIEW.md` and `docs/PATCH-REVIEW-INDEX.md` describe reuse of the validated laptop baseline `060d919`, with no claim of current upstream compatibility. `results/maintainer-review-20261104/` records ten source-patch applicability checks against pristine pinned Git objects or hash-verified source archives, in fresh local fixture directories. Its import manifest records original and sanitized report/helper hashes. These are source checks only; no compiler, numerical or GUI acceptance was rerun for this documentation change. The draft cover note has not been sent, repository access/visibility is unchanged, and the distribution license for original ALSETLab material remains undecided.

The owner subsequently selected BSD-3-Clause on 2026-11-04 for original ALSETLab material. `LICENSE` and `LICENSE-SCOPE.md` record that selection; third-party terms and all earlier numerical/build evidence remain unchanged. The preceding paragraph preserves the initial handoff-preparation state. The current review guide, cover-note draft and readiness record now reflect the selected license.

## Daily-use and developer-preview work, 2026-11-04

`results/daily-use-20261104/` separately records the two pinned-version numerical runs and the moved developer-preview numerical/dependency checks. Its import manifest identifies source files and normalization/compaction. The archive preserves packaging failures and keeps GUI/tool-approval and release gaps explicit. Native helper source is original ALSETLab BSD-3-Clause material; copied runtime/Qt/tool components retain upstream terms. Compiled apps, DMGs and complete local logs remain outside Git. All 337 earlier result/log files at `1eaabc2` are preserved.

## Mini relocated-app continuation, 2026-11-05

`results/mini-relocated-20261105/` contains separately sanitized initial inventory, failed and successful native/FMI reports, external-validator metadata and signing/static-audit summaries. Its import manifest records raw and normalized hashes; source/build/app/cache/full-log trees remain outside Git. Earlier dated evidence is unchanged. Toolchain selection and coupled CMake resolution changed only driver plumbing; numerical functions and criteria remain unchanged. GUI and complete distribution review remain open.

## Mini Cocoa destruction-event candidate, 2026-11-06

`results/qt-a11y-destroy-event-20261106/` separately records the exact-source Cocoa-only control/repaired builds, final portable native probe, full numerical/isolation reruns, visible GUI acceptance and final linkage/signature checks. Raw/sanitized report hashes and a surviving-log receipt are included. Some early scratch probe names were reused; that limitation and excluded development runs are explicit. Final acceptance roots are fresh and preserved. The original preview payload and all earlier dated evidence are unchanged. No compiled artifact or screenshot was added.

## Mini preview r1 source pairing, 2026-11-06

`results/mini-preview-r1-20261106/` adds separately sanitized source/metadata, r1 payload, artifact, mounted, fresh-user-preflight and signing reports. The import manifest preserves original/normalized hashes. The raw archive matches every nonmetadata historical source entry; the sole differing AppleDouble metadata record is classified and preserved separately in the new kit. Source-kit attempt01 was stopped for random-gzip-read cost; attempt02 streams once and passes. Original archives/apps/dated evidence remain unchanged. Binary/source artifacts remain outside Git.

## Mini permissions correction, 2026-11-07

`results/mini-preview-r2-20261107/` separately preserves sanitized real Standard-account r1 failure logs, permission inventory, metadata-only r2 staging, source/archive binding, owner-account native/mounted tests and preparation gates. Its import manifest records raw/normalized hashes and the explicitly compacted duplicate staging lists; raw logs/artifacts remain outside Git. Old dated reports/logs are unchanged. Runtime payload bytes, symlinks and quarantine were retained; no source rebuild or r2 Standard-account/GUI acceptance is claimed.

## Mini Standard-account evidence, 2026-11-08

`results/mini-standard-account-20261108/` separately imports sanitized actual UID502 native reports and target-Work-agent GUI observations, the original B failure, its distinct successful retry, analytical GUI CSV and independent collector checks. Before/after inventories and exact log-prefix/delta checks complement the recorded explicit Cancel. Raw/normalized import hashes and surviving local-file receipts are included. The first failed GUI report remains FAIL, AES remains installed, and all earlier dated results/logs are unchanged. No binaries, private screenshots, credentials or account settings were imported.

## Bounded restart regression, 2026-11-09

`results/input-restart-matrix-20261109/` preserves the pre-simulation harness type-check failure, a fresh 720-run completed matrix, all case metadata/CSV hashes, 20 selected CSVs, the local generated patch, independent 50-digit verification and 36 surviving-log hashes. Personal home paths are normalized; the import manifest binds original/imported bytes. The fixed specification was committed before execution and remains unchanged. Eight worker processes use fresh FMU instances per case. Source/build trees, binaries and complete logs/CSV collections remain outside Git. Earlier evidence and installed runtimes are preserved; no broader coupling, cross-host/GUI rerun or repair promotion is claimed.

## Input scope and lifecycle continuation, 2026-11-09

`results/input-lifecycle-20261109/` records the unsigned mapper predicate probe, pinned source excerpts, corrected generated patch, all 384 focused case records, a fresh 720-case rerun, independent verification and 21 selected CSVs. The import manifest binds 31 original/imported artifacts; 64 command-log hashes retain raw-run provenance. Personal home paths are normalized. The new specification was committed before execution. All prior result/patch artifacts are unchanged, including the legacy unsigned predicate; new patch generation uses the corrected helper. Raw sources/builds/binaries and full CSV/log collections remain outside Git.

## Corrected-guard coupled regression, 2026-11-09

`results/coupled-guard-20261109/` imports 43 hash-bound artifacts: preflight/profile, coupled and independent summaries, actual loader evidence, the preserved verifier-layout failure/correction, 26 main CSVs plus one loader repeat, generated patches and wrapper snapshots. All CSV bytes/line endings are preserved. The raw-log receipt covers 34 main commands; full builds, binaries and logs remain outside Git. Historical evidence and runtime patches are unchanged. The existing runner/model/criteria were not modified for this acceptance; only the independent verifier and documentation were added.

## Scheduled-event failure evidence, 2026-11-09

`results/scheduled-event-20261109/` preserves the predeclared 80-case matrix, all 80 full/partial CSVs, independent 50-digit verification, observational-only traces and source excerpts. The 12 fatal workers and 230 missing observations remain failures; VERIFIED_FINDINGS describes the evidence audit only. Initial model/export/explicit-state-selection and trace-harness failures are retained. Import hashes bind raw/normalized bytes, with CSVs unchanged and source/build/binary trees external. The specification is unchanged from its pre-run commit, all earlier result/patch files remain intact, and six selected accepted-installation hashes are unchanged.

## Tiny-step candidate evidence, 2026-11-10

`results/tiny-step-20261110/` preserves the frozen 464-trial focused matrix, all 464 full/partial CSVs, independent 50-digit checks, branch-attribution logs and historical compatibility receipts. The full focused gate remains failed. Text paths are normalized, CSV bytes unchanged, and executed sources before CLI/reporting edits are retained. The top-level exit-only correction and wrong-directory loader failure are explicit. Prior result/patch artifacts and accepted installation hashes remain unchanged; source/build/binary trees are external.

## Time-origin diagnosis, 2026-11-10

`results/time-origin-20261110/` adds 210 raw/import-hash-bound artifacts, including all 98 CSVs and 104 command logs. Paths are normalized and CSV bytes preserved. The fixed pre-run specification, source-bound tracing, 50-digit audit, original/repeat identities and standalone CVODE comparisons retain negative classifications. Source-audit corrections preserve the failed parent-repository lookup and whole-build-archive assumption; the successful checks use the pinned submodule Git object and exact installed-archive/build-member identities. No numerical rerun was needed for those audit corrections. Earlier result/patch files and six protected installation hashes remain unchanged; source/build/binary trees stay external.

## Elapsed-clock experiment, 2026-11-12

`results/elapsed-clock-20261112/` adds527 imported artifacts, including443 CSVs and461 main-command raw-log receipts. Complete focused/native/coupled CSVs and selected historical-regression trajectories are included; all case metadata/hashes and full local roots remain preserved. Text paths are normalized; CSV bytes are exact. Earlier result/patch artifacts and six selected installation hashes remain unchanged. The original root-enabled gate stays failed despite passing roots-disabled FMI compatibility. Initial anchor/Make failures, differing executed sources, the original verifier and explicit continuation addendum are retained. No build/binary/cache tree is imported.

## Clock-resolution boundary, 2026-11-12

`results/clock-resolution-20261112/` archives 381 imported artifacts, including all 124 exact native/aging CSVs and 124 normalized worker logs. The frozen specification precedes execution. Reports bind 126 command exits/raw log hashes, the exact two prior FMUs and 74 worker binary extractions, five packaged archives with earlier pinned source/object provenance, independent 50-digit checks and six unchanged protected hashes. All fatal and completed-inaccurate native cases remain failures. The source/binary collector's initial .so suffix assumption and corrected .dylib audit are separately preserved; numerical evidence was not rerun or altered. No prior result/patch bytes, installed runtimes or access settings changed. Raw binary/source/build/cache trees remain outside Git.

## Discrete-output reduction, 2026-11-12

`results/discrete-output-20261112/` imports 374 artifacts, including all 38 exact native/FMI CSVs,71 compiler input/script/log sets,42 FMU XMLs and selected generated C/header evidence. Each of three adaptive specifications was committed before execution. Reports bind phase-specific executed runners, all command/artifact/generated-file hashes, five compiler repeats, eight pinned source files, worker binary aliases and six protected installed hashes. The original and minimal state-selection failures, diagnostic template/native failures and first verifier's fixed-parameter CSV assumption are preserved separately. Raw/normalized import hashes are recorded; binaries/build/extraction/cache trees remain external. Earlier results and patches are unchanged.

## Discrete-output compiler candidate, 2026-11-14

`results/discrete-output-fix-20261114/` imports 847 artifacts, including 75 exact native/FMI CSVs, all 116 compiler model/script/log sets,75 generated FMU XML/C/header/event-source sets, paired module-rebuild receipts and independent numerical/source audits. General logs omit unrelated dyld noise, retaining actual compiler/FMU loads and all other output; complete raw hashes and full critical CS logs remain available. The source specification predates execution. Module headers match the original build;947 bound original build files and seven installed files are unchanged. Raw runtime hashes are retained, with only the exporter-specific model-header include normalized to compare policy. Initial header-search and source-audit assumptions are separately preserved. All earlier result/patch bytes remain unchanged; binaries, rebuilt prefixes and full compiler-generated source/object trees remain external.

## Fresh full compiler build, 2026-11-15

`results/discrete-output-full-build-20261115/` imports717 hash-bound artifacts, including97 unchanged numerical CSVs, from the new external build root. Its manifest records home-path normalization and removal of unrelated dyld lines; all relevant loader and non-dyld output is retained. Full raw logs, fresh source/build/install trees, binaries and FMUs remain external. The normal build regenerated bootstrap/compiler/template/runtime targets with an empty disabled cache. Source pins, all stages and611 installed-file hashes are bound. The paired PR22 source patch and all prior results remain unchanged. Both dependency setup failures and the successful continuation are preserved; no accepted installation, GUI/release or upstream state changed.

## Fresh GUI/compiler preview, 2026-11-15–16

`results/discrete-output-gui-20261115/` imports960 hash-bound text artifacts, including134 unchanged numerical CSVs. Complete fresh source/build receipts, the explicit experimental patch list, raw/relocated code identity, exact GUI process loads and all original/candidate payload/config checks are recorded. Text home/temp/upstream-CI paths are normalized; unrelated dyld/open-file noise is omitted with raw hashes retained. Both the initial passing local-path GUI verifier and portable passing rerun are preserved. Documentation/plot/export observations are direct computer-use evidence; screenshots and compiled binaries/FMUs remain external. All prior result/patch bytes and default accepted lists remain unchanged.

## Maintainer snapshot, 2026-11-16–17

[The handoff audit](../results/maintainer-handoff-20261116/README.md) records reachable-history scanning, exact pinned SUNDIALS notices and preservation of prior dated artifacts. The current manifest is `SHA256SUMS.txt`; the older extensionless manifest is retained unchanged. The final annotated tag, commit/tree, tracked-tree archive and checksums are bound by an external receipt generated with `scripts/freeze-review-snapshot.py`. No binary, screenshot, Git bundle, contact or access change is part of this preparation.
