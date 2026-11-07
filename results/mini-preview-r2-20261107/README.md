# Mini preview r2 permissions correction, 2026-11-07

The real Standard-account r1 run failed. The owner returned from the `omtest` console session (UID502), and its persisted logs confirm that the CLI version passed but OpenIPSL staging failed before model compilation. `ditto` printed permission errors for OpenIPSL and OMSimulatorPython3; the old launcher continued. Its exact copy exit was not captured. This is a packaging/access failure, not numerical acceptance or a compiler diagnosis. [Native failure](r1-failed-native.json), [run log](r1-failed-run.log), [models traceback](r1-failed-models.log).

The source app contained 317 restrictive entries: 316 OpenIPSL directories and the OMSimulator Python launcher were mode0700. Owner-account checks could read them and missed the cross-account gap. The r1 app, failed partial copy/output, Shared kit and original transferred archives remain untouched. [Inventory](r1-permission-inventory.json), [preservation check](original-preservation-check.json).

A fresh r2 copy changes those modes to0755 without changing payload bytes, symlinks, quarantine or signatures. Deep strict verification passes without re-signing. The audit checks all 20,984 entries, rejects external/broken symlinks and unsafe write/special bits, and finds zero ACL entries. The mode manifest is now part of source/app binding. [Staging](r2-staging.json), [artifacts](artifacts.json).

The new launcher captures copy errors and validates all payload hashes/symlinks, mode metadata/access and deep strict signature before starting native tests. It publishes early-failure logs and native-stage logs with readable report modes. The fresh recipe/source metadata is normalized before creating the separate sticky results directory; safe app modes are preserved for source-kit binding. The original r1 partial copy is rejected by the new gate (missing payload and inaccessible metadata); this is an actual failed-copy negative, not a simulated success. [Negative check](r1-partial-copy-negative.json), [reviewed r2 preflight](reviewed-r2-kit-preflight.json), [reviewed copy check](reviewed-r2-shared-copy-check.json).

## Executed checks and limits

- Fourteen meaningful unit regressions pass under both Python3.15 and system Python3.9: eight archive/verifier tests and six permissions/copy regressions. [3.15 log](reviewed-unit-tests-python315.log), [system log](reviewed-unit-tests-system-python39.log).
- Native isolation reran under preparation UID501 with fresh HOME/output and denied Homebrew/old dependencies: version, four OpenIPSL cases, fresh ME export/native reference, five ME imports/OMSimulator, fresh Modelica-FMI CS controls/repeats and signature pass. [Report](r2-owner-isolation.json). This does not test a new login, GUI, independent FMPy, genuine CS-only or coupled routes; prior full numerical/GUI evidence remains scoped to the earlier byte-identical runtime candidate.
- The r2 paired source archive verifies 14,430 files and app payload/mode binding. It retains the classified historical AppleDouble exception and exact Cocoa source/patch notices; complete component/terms review remains open. All ten changed recipe/test inputs equal their copied source-kit snapshot. [Source summary](source-kit-summary.json).
- The fresh DMG verifies and mounts read-only; mounted source/app/mode binding, deep strict signatures before/after, CLI version and analytical decay pass, then detach succeeds. Maximum trajectory error 2.7320617101977973e-8, tolerance 1e-4. [Reviewed mounted report](reviewed-r2-mounted.json), [build receipt](dmg-build.json).
- Shared recipe/metadata modes, full app copy/signature, Bash syntax and preparation-UID refusal pass. No r2 test-account outputs have been created. This static preflight is not another-account runtime acceptance. [Kit](fresh-user-kit.json).

## Next owner action

Follow [the r2 account instructions](../../docs/MINI-PREVIEW-R2.md). Use the existing Standard account with a new r2 app/output root; this is no longer a pristine account. Actual UID502 native and visible GUI results are pending. No extra dependency install or account is needed. Password entry and account login remain owner actions.

This is a permissions-only packaging revision of the relocated preview, not an OpenModelica source rebuild. No full GUI/new-account acceptance or supported release is claimed. Developer ID/notarization, full Qt replacement/hardened signing, and complete source/component/terms review remain open. New stress research and OM team contact remain paused. Earlier results/logs are preserved byte-for-byte. Raw local logs and compiled artifacts remain outside Git; [import hashes](IMPORTED-FILES.json) and [log receipt](local-log-receipt.json) identify the retained evidence.

## PR review corrections

Automated review of the first commit identified three helper edge cases. The final builder access audit now runs after all signing and final signature verification, so newly created signature metadata cannot escape the gate. Shared preparation preserves safe app modes, normalizes the recipe/source metadata separately, and binds the actual copied app audit. Staging now performs an unconditional payload comparison that remains active under `python -O`.

Two added regressions exercise a safe read-only source whose copy has different canonical modes and a mismatched payload under optimized Python. All 14 tests pass under both interpreters. Fresh optimized-Python staging verifies payload and access equivalence to the earlier r2 app; its native isolation result is reused for that identical runtime, not rerun or mislabeled. The reviewed helper source archive, DMG and Shared kit were generated in new roots; initial r2 preparation artifacts remain preserved. `initial-*` receipts identify those superseded preparation artifacts. The builder itself has not been rebuilt in this phase.

Reviewed staging/equivalence: [staging](reviewed-r2-staging.json), [runtime equivalence](reviewed-app-equivalence.json). The current account command and artifact receipt refer to `/Users/Shared/om-macos-mini-r2-reviewed-20261107`; the first unrun r2 kit remains preserved.
