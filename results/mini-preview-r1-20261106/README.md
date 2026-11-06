# Mini preview r1 preparation — 2026-11-06

**Local r1 artifacts, source integrity/app binding and mounted packaging checks PASS. Fresh Standard-account execution and release clearance remain open.** This extends the [accepted Cocoa-repaired candidate](../qt-a11y-destroy-event-20261106/README.md); it does not rebuild OpenModelica or repeat the full numerical/GUI acceptance. The versioned app adds three notice/patch files, updates the third-party notice index and changes the enclosing signing records. All runtime machine code and other existing payload bytes are unchanged. [Payload proof](versioned-preview.json).

The [source/archive receipt](artifacts.json) identifies the local 1.39GB source kit and 1.63GB DMG by SHA256. They remain outside Git and were not uploaded. The DMG includes both the r1 app and `SourceKit.tar.gz` with its checksum. The current compiler and Cocoa plugin hashes are recorded separately.

## Source and notice work

All **14,192 nonmetadata entries** of the original transferred kit match their historical hashes. The sole other record is a 163-byte AppleDouble sidecar for Sundials `testRunner`; its archived hash differs from the old manifest, and macOS tar consumes it rather than creating a file. Direct raw inspection and native extraction establish that classification. The original sidecar bytes have not been recovered; the original archive and prior failed extracted-tree report remain unchanged. [Verification and both hashes](source-archive-verification.json).

The new archive omits that metadata path from the source set, preserves its archived bytes separately as evidence, and writes a fresh checksum manifest without generated AppleDouble entries. It retains the nine pinned Git snapshots, 29 Homebrew source archives/four patches, 195 locked crate sources, repaired FMI sources and original notices. It adds both accepted Cocoa patches, the actual build adapter/logs/cache, current source recipes/tests, and the exact MoltenVK1.4.2 and Vulkan-Headers1.4.363.0 source/header/recipe inputs. Both added archives were recovered against their recorded SBOM SHA256 values. [Recovery](qt-build-source-recovery.json), [kit verification](source-kit-summary.json).

All **14,425 source-kit checksums** pass, and its declared payload binding matches **15,623 app files/symlinks**. The current packaging/verifier/Cocoa source inputs match their copies in the kit. This verifies the bytes and declared pairing; complete corresponding-source/terms certification remains open. The source kit preserves historical upstream precompiled test fixtures as evidence; they were not used as compiler rebuild inputs.

The app's **3,583 collected notices** were rechecked against their index. Three new notice/patch files describe the modified Cocoa plugin and the paired source delivery. A concrete inventory records **100 Mach-O images**, **54 installed static archives** and 29 recorded deployed Homebrew formulas/license expressions. [Coverage review](coverage-review.json) distinguishes these observations from unresolved static-link/compiled Chromium component coverage and applicable combined-payload terms. A full Qt-framework replacement under future hardened signing is also not yet validated. No license is changed or blanket BSD grant asserted.

## Executed package tests

The DMG was created/verified, mounted read-only without browsing, and checked against the full paired source/app binding. CLI version `v1.27.2-cmake`, fresh decay compilation in a path containing spaces, and deep strict signatures before/after all pass. Maximum decay trajectory error is `2.7320617101977973e-8` against `exp(-t)`. The image detached normally. [Build](dmg-build.json), [mounted checks](dmg-mounted.json).

Eight source-integrity controls pass under both system Python3.9 and external Python3.15: valid pairing, altered app, corrupted source, undeclared entry, path traversal, duplicate entry, symlink member and duplicate checksum. These tests execute no recovered source. The source assembler's first slow random-gzip-read attempt was stopped; its partial tree/log remain. The successful fresh attempt streams the archive once. Other metadata diagnostic iterations are [recorded](attempts.json).

## Prepared owner handoff

The checked kit is `/Users/Shared/om-macos-mini-r1-20261106`. It contains the r1 app, paired source archive, scripts, GUI checklist and separate shared results directory. It selects `/Library/Developer/CommandLineTools` explicitly, uses a new run name and copies a writable GUI fixture only after native acceptance. The preparation-UID guard exits2 before creating test outputs; app/source hashes, shell syntax, signature and shared permissions pass. [Kit receipt](fresh-user-kit.json), [preflight](fresh-user-preflight.json), [instructions](../../docs/MINI-PREVIEW-R1.md).

At preflight, `omtest` did not exist on this Mini. The owner was asked to create a new Standard local account and keep its password private. Creation/login and visible new-account checks remain owner steps; no different-UID or GUI result is claimed. The laptop's omtest account is separate. No installation or existing user data/account was removed.

Signing preflight finds **zero Developer ID Application identities**; notarytool is present. The 100 images remain ad-hoc signed, and no hardened-runtime/timestamp/notarization acceptance is claimed. No keychain change, Apple upload, agreement acceptance or enrollment purchase occurred. [Signing preflight](signing-preflight.json).

The initial follow-on inventory, raw logs, both source-kit attempts and all artifacts remain under the fresh unsynced `om-mini-release-20261106-01` root. Earlier M2 Pro/M2 Max/Mini evidence and the transferred archive/apps are preserved. Only sanitized reports/scripts/docs are committed. New scientific stress research and OM team contact remain paused.
