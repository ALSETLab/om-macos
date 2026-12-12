# Contributing

This repository records native Apple Silicon build recipes and scoped validation
for OpenModelica v1.27.2. It is an independent ALSETLab project. Start with the
[README](README.md), [rebuild guide](REBUILD.md), and
[patch review index](docs/PATCH-REVIEW-INDEX.md).

## Report a reproducible problem

Use this repository's GitHub issues for these recipes and patches. Include the
repository commit, exact patch group, Mac chip, macOS/SDK/compiler versions,
dependency versions, command, exit status, and a minimal failing model or log.
Distinguish configuration, compilation, loading, simulation, and visible GUI
failures. Remove credentials, personal paths, and proprietary model data before
posting. Do not post sensitive security findings in public issues.

An upstream issue or pull request is a separate contribution: provide a minimal
reproducer and check the target project's contribution requirements. This
repository does not imply upstream acceptance of its patches.

## Submit a change

1. Use a branch and a focused pull request. State the problem, changed behavior,
   exact source/toolchain context, validation, and remaining limitations.
2. Preserve existing `results/` and `logs/` bytes, failed experiments, and source
   notices. Add dated evidence instead of overwriting prior results.
3. Keep accepted build recipes and opt-in experiments separate. Name each patch
   explicitly; do not apply every file under `patches/`.
4. Keep source checkouts, builds, caches, installed apps, generated FMUs, and
   archives outside this repository and outside synced build locations.
5. Run the [static checks](docs/PUBLIC-RELEASE.md#local-checks). For a functional
   change, also run the relevant native macOS tests and record the exact tested
   artifact. Static checks cannot establish GUI or numerical acceptance.
6. Refresh `provenance/SHA256SUMS.txt` for the complete tracked file set, excluding
   that manifest itself. Preserve the historical extensionless manifest.
   Hash the staged Git blob bytes: a Windows working copy with `core.autocrlf`
   enabled can have different line endings from the committed files.

Original contributions use [BSD-3-Clause](LICENSE), subject to the
[license scope](LICENSE-SCOPE.md). Keep third-party authorship and applicable
upstream terms; do not relicense patch context or generated runtime material.
