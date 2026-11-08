# Mini preview r2 Standard-account retry

Updated 2026-11-07. The actual r1 Standard-account run failed on owner-only OpenIPSL/OMSimulator access. Preserve that app, output root and Shared kit. The [r2 report](../results/mini-preview-r2-20261107/README.md) records the separate metadata-only repair, unchanged signed payload/quarantine, new copy integrity/access gates and successful owner-account native/mounted checks. This is not a compiler rebuild.

The ready kit is `/Users/Shared/om-macos-mini-r2-reviewed-20261107`. The existing Standard account `omtest` can be reused; no password needs to be shared with Codex. Save current work, log out normally and log into that account. Open Terminal and run:

```bash
bash /Users/Shared/om-macos-mini-r2-reviewed-20261107/run-fresh-user.sh
```

It creates `~/Applications/OpenModelica 1.27.2 Mini Preview r2.app` and fresh `~/Developer/om-package-mini-r2-fresh-user-20261107` outputs. It refuses existing target/output paths and the preparation UID, captures copy failures, checks every payload file/symlink plus Unix modes/ACLs and verifies the copied signature before numerical testing. It uses the existing `/Library/Developer/CommandLineTools` profile and installs no dependencies. Gatekeeper remains enabled; record any security prompt and owner approval directly.

Reports, including early copy failures, are automatically saved under `/Users/Shared/om-macos-mini-r2-reviewed-20261107/results/502`. Native-stage logs are copied there too; full generated models/FMUs/CSVs stay in the test account's Developer root. Nothing needs to be carried on USB or copied by hand. Preserve failed outputs and report the final `Native test exit` line.

After native success, follow `/Users/Shared/om-macos-mini-r2-reviewed-20261107/GUI-CHECKLIST.txt` in the same login: visible launch, populated libraries/catalog, Documentation, writable decay edit/simulate/plot, explicit OpenIPSL load/tree, then normal quit/relaunch. These direct observations cannot be inferred from numerical logs. Report PASS/FAIL or exact errors; do not count a library install notification as a loaded library tree.

Then log out of the test account, return to the usual account and this chat. Codex can read the shared reports here. This is a real Standard-account run on an existing OS with a previously used account, not a pristine-machine test. Developer ID/notarization and complete distribution review remain open. No upstream contact or new stress research is authorized by this retry.

## Reproduce preparation

Use `stage-readable-preview.py --app ORIGINAL_R1_APP --root FRESH_EXTERNAL_ROOT` only on a fresh copy. It retains bytes, symlinks and xattrs; audits non-owner modes/ACLs and verifies deep strict signature without re-signing. `package_access.py` never modifies original inputs or symlink targets. The native package builder normalizes only its new staged app before signing and audits access after final signing/verification. Shared preparation preserves safe app modes for source-kit binding and records the actual copied app audit. The integrity comparison remains active under optimized Python. DMG/source-kit/shared-kit preparation reject unreadable inputs.

Use the existing source-kit recipe with `--artifact-name OpenModelica-1.27.2-Mini-r2-SourceKit`, then pair the new archive through `create-preview-dmg.py --source-kit ARCHIVE --artifact-name OpenModelica-1.27.2-Mini-Preview-r2-20261107`. Prepare the shared kit with the existing helper, `--developer-dir /Library/Developer/CommandLineTools --run-name om-package-mini-r2-fresh-user-20261107 --output /Users/Shared/om-macos-mini-r2-reviewed-20261107`. Use fresh paths for future attempts. The dated artifact receipt identifies this run's exact archives and SHA256 values.

## Completed Standard-account run, 2026-11-08

The existing r2 launcher run is complete; do not rerun it against its preserved outputs. Real UID502 native isolation passes. The baseline GUI checks pass after a separate B-only retry: the first agent installed AES instead of canceling, retained that failure, then a targeted retry observed explicit Cancel with unchanged installed inventory and zero new available-log install calls. AES remains documented in the test account. [Dated evidence](../results/mini-standard-account-20261108/README.md), [Work-session procedure](MINI-STANDARD-ACCOUNT.md). GUI checks belong to the agent; only account login and genuinely necessary approval actions belong to the owner.
