# Test isolation without uninstalling the working installation

Updated 2026-11-05. Removing Homebrew/OpenModelica from the working account is unnecessary for the next package test and would still leave OS-wide state. Preserve the accepted prefixes, original Mac mini/laptop evidence and local source kits. No packages, user libraries, accounts or existing applications were removed by this work.

| Test | What it isolates | What it does not establish |
| --- | --- | --- |
| Fresh HOME plus enforced denied dependency paths | Old Homebrew/build/user-library paths cannot be read or written by the tested process tree; fresh outputs/settings | Different macOS user, pristine OS, second host or Gatekeeper download acceptance |
| New standard macOS account plus the same dependency denial | Different UID/login/profile, no copied user libraries/preferences, fresh package copy and outputs | Pristine OS; existing Xcode/SDK and system configuration are shared |
| Clean-install Mac mini (owner corrects to M2 Pro) with recorded starting inventory | Additional physical hardware/host; repeat final package and download/signing checks | A clean machine unless its starting state actually supports that claim |
| Optional separate fresh OS volume/VM | Separately installed OS and toolchain prerequisites | Physical-host equivalence for a VM; requires separate setup/storage/reboot planning |

Do not erase a disk or remove the working toolchain to approximate a clean OS. A separate OS installation is the stronger route if the clean-install Mac mini is unavailable and clean-OS evidence becomes necessary; it is not required to complete the immediate fresh-account test. Record the clean-install Mac mini's supported OS/SDK before assuming the current macOS27.2 deployment target will run there.

## Process-isolation result

`scripts/check-package-isolation.py` uses a new HOME/TMPDIR and packaged/system tools. A local sandbox profile denies Homebrew, the prior build root and existing OpenModelica library/profile paths to all tested descendants. A readable Homebrew canary first has to fail with Operation not permitted. No directory is renamed or uninstalled. `sandbox-exec` availability/behavior is tested locally; this harness is a diagnostic for this macOS profile, not a supported cross-platform sandbox API.

The existing four OpenIPSL cases and acceptance criteria are reused. The harness freshly exports SMIB ME and its native reference, performs five ME imports/runs and OMSimulator, regenerates decay/dual-SMIB CS controls and executes five runs each, then verifies the app signature. Apple's system Python is an external test driver. FMPy, genuine CS-only/coupled cases and GUI are explicitly outside this process-isolation run; their earlier numerical/GUI results remain separate. A separate external FMPy run on the newly exported FMU is also recorded, with its validation Python clearly outside the denial sandbox.

```bash
python3 scripts/check-package-isolation.py --app "$APP" --old-base "$BASE" \
  --root "$RELEASE/isolation-NEW"
```

The CSV comparison helpers no longer import FMPy until its independent host is actually invoked. Their numerical functions are unchanged; this allows the native/OMSimulator/CS routes to use Apple's Python without installing Homebrew Python or FMPy for the app itself.

## New-account run

The local kit is staged at `/Users/Shared/om-macos-fresh-user-20261105`. It contains a signature-verified app copy, source fixtures/scripts and a GUI checklist. Its launcher refuses the preparation account's numeric UID, existing target apps and previous output roots. It installs no dependencies and changes no global settings. Reports go to its separate `results/<numeric-user-id>` directory; generated outputs remain in the test account's Developer directory.

The owner creates a **Standard**, local-only account named `omtest` in System Settings > Users & Groups > Add User and chooses its password directly. Administrator authentication, new login credentials and switching into that account require the owner's participation. Do not reuse someone else's existing account or copy the working user's preferences/libraries. Apple's [user account guide](https://support.apple.com/guide/mac-help/add-a-user-or-group-mchl3e281fc9/mac) describes the account flow.

After work is saved and the owner switches to `omtest`, run in that account's Terminal:

```bash
bash /Users/Shared/om-macos-fresh-user-20261105/run-fresh-user.sh
```

Then follow `GUI-CHECKLIST.txt`: launch the copied app under ~/Applications, check pinned MSL and populated Install Library names/versions, render GuiDecay Documentation, simulate and plot x, explicitly load packaged OpenIPSL's package.mo, and quit/reopen normally. Record exact errors. An ad-hoc app test does not establish notarized Gatekeeper behavior; repeat download/quarantine assessment on the final signed artifact later.

After switching back, the agent can inspect the shared numerical logs and recorded user observations, sanitize paths and update the separate dated evidence. Keep the test account and output for review; no automatic account deletion is part of this procedure.

## Mini r1 kit, 2026-11-06

The laptop kit above is preserved. On this Mini the checked kit is `/Users/Shared/om-macos-mini-r1-20261106`, using the Cocoa-repaired r1 app and paired source archive. Read [the current instructions](MINI-PREVIEW-R1.md). The launcher now accepts explicit `--developer-dir` and `--run-name`; this kit selects CLT27.2 and `om-package-mini-r1-fresh-user-20261106`, retaining older defaults for existing recipes. It creates writable GUI fixtures after native success. Preflight proves preparation-account refusal; owner creation/login and actual new-account execution remain pending.

## Mini r2 retry, 2026-11-07

The real Mini Standard-account r1 run failed on nested owner-only bundle resources. Its app/output/logs remain preserved. The replacement Shared kit is `/Users/Shared/om-macos-mini-r2-reviewed-20261107`, with a new r2 app/output name and copy payload/mode/ACL/signature gates. Use [the current r2 instructions](MINI-PREVIEW-R2.md). Owner-account native/mounted tests pass; actual Standard-account and visible GUI retry remain pending. The existing test account has already been used, so do not call this a pristine account.

## Mini Standard-account result, 2026-11-08

The actual r2 Standard-account native run and baseline GUI acceptance are complete for this profile, with a separately recorded B retry and unchanged failed first report. Read [the result](../results/mini-standard-account-20261108/README.md) and [target-account Work procedure](MINI-STANDARD-ACCOUNT.md). The account had already been used; the accidental AES install remains preserved. Independent FMPy/CS-only/coupled acceptance in this account and a pristine OS/account are not claimed. Other-host/current-release and signing tests remain separate.
