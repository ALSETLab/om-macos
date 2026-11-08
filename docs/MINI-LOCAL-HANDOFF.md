# Continue locally on the clean-install Mac mini

Updated 2026-11-05. Use a local ChatGPT Work/Codex session on the Mini. SSH and remote pairing are no longer prerequisites. The laptop could not reach the supplied SSH target; no authentication occurred. Native remote setup twice reported “Couldn’t check security requirements.” No target dependency installation or runtime test has been performed.

## Transfer once

The laptop's external `mini-local-handoff-01/transfer` folder contains a ZIP of the notice-integrated ad-hoc preview and a text recipe snapshot, the verified corresponding source archive, an offline Git bundle, a manifest, SHA256SUMS, START-HERE.txt and MINI-PROMPT.txt. These large/local artifacts are intentionally outside Git. Copy the **whole transfer folder** by AirDrop, external disk or ordinary file transfer; do not rely on this chat to transfer files. Preserve its checksums. Until the copy is verified on the Mini, the laptop holds the artifact originals.

The source archive SHA256 is `0e6a124051cd96b0e8402fdf915cca30209341b172e52176c02743935cff0101`. It is the assembled source-kit-06, not complete distribution/legal clearance. The ZIP is a developer test candidate, not a notarized release. The older DMG predates notice integration and is not the candidate for this run.

## Local session instructions

1. Verify the tools operate on the Mini, then read AGENTS.md, README.md, REBUILD.md, this file, PROJECT-NEXT-STEPS.md, NATIVE-PACKAGE.md and the dated fresh-user/mini results. Use the ZIP's text recipe snapshot before Git is available. Run `scripts/inventory-package-host.sh` with a new report path **before** installing anything. Preserve raw inventory locally and publish sanitized observations separately. Distinguish screenshot observations from direct verification and establish whether this is a fresh installation of the original M2 Pro or different hardware where possible without publishing identifiers.
2. Verify SHA256SUMS in the transferred folder and extract the ZIP with macOS ditto into new unsynced storage under ~/Developer. Verify the app using `codesign --verify --deep --strict`. Do not clear quarantine or bypass Gatekeeper silently; record any owner-approved launch action separately. Preserve failed runs.
3. The validated profile uses full Xcode27.2/build27B52 and SDK27.2. Inventory first, then install/select prerequisites as needed. The owner accepts Apple agreements/authentication directly. The app carries Make/CMake/Ninja/Qt/runtime libraries; keep the initial native acceptance free of Homebrew. CLT-only or other toolchain versions are separate profiles requiring explicit evidence, not assumed equivalents. `/usr/bin/python3` and Git shims may require Xcode; the inventory script intentionally does not execute them.
4. Once Git is functional, clone the transferred bundle into a fresh ~/Developer repository and check out the branch named in the transfer manifest. Set origin to the private ALSETLab/om-macos repository and fetch without overwriting local work. Verify provenance/SHA256SUMS. Make a new Mini-specific branch; do not modify original M2 Pro or M2 Max evidence. GitHub authentication, if needed, is handled locally by the owner. The bundle and recipe snapshot permit offline reading without GitHub authentication.
5. Run the existing native isolation harness first, using new roots outside the repo/app/old-base. `check-package-isolation.py --app APP --old-base UNUSED_OLD_BUILD_ROOT --root NEW_RESULT_ROOT` checks version, four OpenIPSL3.1 cases, fresh ME export/native reference, five ME imports/OMSimulator, fresh CS controls/repeats and signature. Use the actual transferred app path. The old-base is an absent reserved path, never an existing source/result directory. A fresh readable result-local control proves denial without requiring or creating a Homebrew installation. The error must name that file, so sandbox setup failure is not mistaken for file denial. This harness alone does not cover GUI, independent FMPy, genuine CS-only or coupled cases.
6. Run the full numerical regression, including Modelica-FMI from the Modelica organization, in a separate fresh root after preparing a fresh native ARM64 Python3.15/FMPy environment with `scripts/fmi-requirements.txt` and hash checking. Record validator dependencies separately and never copy the laptop virtualenv. Install no Homebrew before initial native acceptance; if later used for external FMPy, record the change. Keep the original equations, tolerances, repeat counts, communication steps and accepted Nordic44 settings. Preserve the supplied package signature.

```bash
python3 scripts/run-regression.py --base NEW_RESERVED_BASE --root NEW_RESULT_ROOT \
  --libraries "APP/Contents/Resources/libraries" --openipsl-version 3.1.0 --suite all \
  --python FRESH_FMPY_VENV/bin/python --install "APP/Contents/Resources/omc" \
  --me-install "APP/Contents/Resources/omc" \
  --modelica-fmi "APP/Contents/Resources/libraries/FMI" --app "APP" --packaged-toolchain
```

`APP`, `NEW_RESERVED_BASE`, `NEW_RESULT_ROOT` and `FRESH_FMPY_VENV` are placeholders. Supply absolute paths; the base needs no copied old build because every required install/library override is explicit. Preserve the venv executable path (do not resolve its symlink). The bundled profile is pinned OpenIPSL3.1.0; the separately documented 3.2.0-dev source profile can be recovered later from documented sources if needed. Regenerate all FMUs/imported wrappers on this host.

7. Validate visible OMEdit launch, Documentation/catalog, package-manager install **and load** distinction, OpenIPSL library tree, fresh simulation and voltage/coupled plots, then quit/relaunch and reverify signature. If computer use is unavailable, ask only for the direct GUI actions needed; numerical checks are not GUI acceptance. A package install notification alone does not load it in the Libraries tree.
8. Commit sanitized Mini-specific reports/log summaries on its new branch, run repository/static/checksum checks, review the diff, then publish via PR and merge within the existing authorization. Continue source/notice/terms review and signing preparation afterwards. The owner has no Apple Developer membership; no enrollment/payment or certificate creation has happened. No Apple upload/notarization/Gatekeeper acceptance exists.

Existing laptop numerical/GUI work is complete and preserved. The laptop omtest account exists but its login/test remains unrun; the clean-install Mini run is the selected next validation route and does not require returning to that account. Do not remove laptop installations. New scientific stress research stays paused. Do not contact the OpenModelica team, change repository visibility/access, or claim supported macOS distribution until the remaining preparation is complete and outreach is authorized.

If a failure needs substantial new diagnosis, preserve its logs and flag that High effort may help, as requested. A failed remote setup is not a reason to restart the SSH/pairing work.

## Recorded Mini continuation, 2026-11-05

The [local Mini report](../results/mini-relocated-20261105/README.md) records numerical acceptance under CLT/SDK 27.2, starting with CLT/Homebrew already installed. This profile is separate from the full-Xcode baseline and is not a source rebuild. After the owner switched to approval-based mode, direct GUI checks exercised Documentation, edit/save, catalog install/load, OpenIPSL browsing, fresh CS/coupled simulation/plots and normal cold relaunch. A confirmed Qt Cocoa accessibility exception during result-tree expansion blocks full GUI acceptance; preserve its sample and diagnose in a separate candidate.

The isolation and regression runners accept `--developer-dir /Library/Developer/CommandLineTools` for this explicit profile. Their default remains `/Applications/Xcode.app/Contents/Developer`. The coupled runner resolves CMake from its selected validation PATH, so `--packaged-toolchain` uses the bundled tool without requiring Homebrew CMake. Preserve both initial launch/portability failures and fresh successful reruns.

## Separate Cocoa repair candidate, 2026-11-06

The [dated repair report](../results/qt-a11y-destroy-event-20261106/README.md) supersedes the GUI blocker for its separate candidate and documented scope. A controlled stale-cell fixture reproduces the original exception in the control plugin; the narrow destruction-event guard and active-accessibility checks pass. Fresh native isolation, full numerical regression and visible OMEdit simulations/plots/result-tree changes/normal cold relaunch pass. The original preview and prior failure remain preserved. Follow the [new recipe](QT-COCOA-DESTROY-EVENT.md) for an explicit two-patch Cocoa build; no wildcard patches or original-install replacement. Table-cache warnings, full accessibility coverage, corresponding-source/distribution review and signing remain open.

## Source-paired Mini preview r1, 2026-11-06

The [r1 preparation report](../results/mini-preview-r1-20261106/README.md) records a versioned notice/source copy, paired verified source archive and successful mounted CLI/decay/signature checks. This adds no runtime code change or compiler rebuild. The checked fresh-account kit is `/Users/Shared/om-macos-mini-r1-20261106`; follow [its owner-login instructions](MINI-PREVIEW-R1.md). No new-account result is claimed yet. Distribution/component/terms review and signing remain open.

## Standard-account failure and r2 retry, 2026-11-07

The owner completed a real Mini Standard-account r1 login/run, which failed during resource copying before model compilation. The historical r1 preflight did not audit nested mode metadata. Preserve its partial copy/logs; use the new `/Users/Shared/om-macos-mini-r2-reviewed-20261107` kit and [r2 instructions](MINI-PREVIEW-R2.md). [New evidence](../results/mini-preview-r2-20261107/README.md) records the permissions-only correction and successful preparation-account native/mounted checks. Actual r2 account/GUI results remain pending; no compiler rebuild or clean-machine claim is added.

## Real Standard-account acceptance, 2026-11-08

The [account report](../results/mini-standard-account-20261108/README.md) now records UID502 native isolation and baseline GUI acceptance after a separate B retry. A new Work session in the target login supplied the GUI observations; the preparation Work session could not retarget itself to UID502. The first B agent error installed AES; its failed report and side effect remain, while the explicit Cancel retry verifies unchanged installed inventory and zero new available-log install calls. No further account creation or native rerun is needed for this completed profile. Complete source/component/terms review and signing remain open.
