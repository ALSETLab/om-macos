# Mini preview r1 source and test preparation

This local 2026-11-06 preparation pairs the accepted Cocoa-repaired app with a versioned matching-source archive. OpenModelica and Qt runtime machine code are unchanged; r1 adds source/patch notices and a new enclosing ad-hoc signature. It remains a local developer preview with component/terms review, fresh-account acceptance and Developer ID/notarization open.

## Source-kit integrity

The transferred archive's outer SHA256 remains `0e6a124051cd96b0e8402fdf915cca30209341b172e52176c02743935cff0101`. All 14,192 nonmetadata entries match their historical hashes. The remaining `sources/repaired-OMSimulator/3rdParty/sundials-5.4.0/test/._testRunner` entry is AppleDouble metadata: its archived bytes differ from the old manifest and macOS tar consumes it. The old metadata bytes have not been recovered. The original archive and dated failed extracted-tree check are preserved.

The new kit retains verified source bytes and stores the archived metadata separately as evidence, with both hashes recorded. Its source manifest excludes that metadata path. Python's tar writer avoids creating new AppleDouble entries. The new kit includes the nine pinned Git snapshots, 29 Homebrew source archives/four associated patches, 195 locked crate sources, repaired FMI sources and collected notices. It adds both Cocoa patches, the actual CMake adapter/build records, the recorded MoltenVK1.4.2 and Vulkan-Headers1.4.363.0 source archives/headers/receipts, current recipe/test files, and every candidate app file/symlink hash.

The source kit preserves upstream precompiled test fixtures as evidence; they are never used as compiler rebuild inputs. An exact archive/app hash binding establishes integrity, not full static-link/Chromium source coverage or a legal-clearance result. Qt's [open-source guidance](https://www.qt.io/development/download-open-source) describes matching source and replacement/relink requirements; the full component/terms and signing-compatible replacement review remains open.

Use fresh roots and the preserved archive, accepted candidate and Cocoa build root:

```bash
python3 scripts/extend-package-source-kit.py --archive "$ORIGINAL_SOURCE_ARCHIVE" \
  --archive-sha256 0e6a124051cd96b0e8402fdf915cca30209341b172e52176c02743935cff0101 \
  --app "$R1_APP" --qt-root "$QT_BUILD_ROOT" --extra-sources "$EXTRA_SOURCE_RECOVERY" \
  --root "$RELEASE/source/candidate-source-kit-NEW"
python3 scripts/verify-package-source-kit.py --archive "$NEW_SOURCE_KIT" --app "$R1_APP"
python3 scripts/create-preview-dmg.py --app "$R1_APP" --source-kit "$NEW_SOURCE_KIT" \
  --artifact-name OpenModelica-1.27.2-Mini-Preview-r1-20261106 \
  --root "$RELEASE/install/preview-dmg-NEW"
```

Recover the two additional source inputs using `collect-package-sources.py` against copies of the exact installed build-dependency SBOMs. No package install, unpinned source substitution or recovered-code execution is required. Full Xcode/CLT/SDK are external prerequisites.

The DMG includes `SourceKit.tar.gz` and its checksum alongside the app. The creator validates every archive checksum and app-payload binding first. After creating/verifying the image, mount read-only without browsing, verify source/app hashes and signature, run fresh CLI/decay checks, then detach normally. These are packaging checks, not another full numerical or GUI run.

## Fresh Standard account

On this Mini, prepare a new shared kit with explicit CLT27.2 selection:

```bash
python3 scripts/prepare-fresh-user-kit.py --app "$R1_APP" --source-kit "$NEW_SOURCE_KIT" \
  --old-base "$PRIOR_ACCEPTANCE_ROOT" --developer-dir /Library/Developer/CommandLineTools \
  --run-name om-package-mini-r1-fresh-user-20261106 \
  --output /Users/Shared/om-macos-mini-r1-20261106
```

The owner creates/logs into a new Standard local `omtest` account on this Mini, keeping the password local. The laptop's earlier omtest account is a separate host. In the new account's Terminal run:

```bash
bash /Users/Shared/om-macos-mini-r1-20261106/run-fresh-user.sh
```

The launcher refuses the preparation UID and previous app/output roots, copies the app into that account's Applications folder, and runs native dependency isolation. Generated outputs and writable GUI fixtures stay under `~/Developer/om-package-mini-r1-fresh-user-20261106`. Follow the kit's GUI checklist for Documentation, a new decay simulation/plot, catalog, explicit OpenIPSL loading and cold relaunch. Shared reports go to the kit's separate results/numeric-UID directory. No password, account setting or screenshot belongs in Git. A different-UID login/GUI result cannot be inferred from current-account process isolation.

The older helper defaults retain full Xcode and its historical run name. Pass the two options above for this Mini profile. No existing app, user library, dependency or account is removed. New scientific stress research and OM team contact remain paused. Signing identity setup, agreements and any enrollment payment remain separate owner actions.

## Subsequent failed account run, 2026-11-07

The real Standard-account run failed on owner-only OpenIPSL/OMSimulator resources; the r1 preparation checks above missed nested mode metadata. Preserve its partial copy and outputs. Follow [r2 instructions](MINI-PREVIEW-R2.md) using a fresh app/output name; [the new report](../results/mini-preview-r2-20261107/README.md) records the failure and correction. No Standard-account acceptance is granted to r1.
