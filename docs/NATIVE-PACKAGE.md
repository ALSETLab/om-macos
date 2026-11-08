# Native developer-preview package

This work stages a separate Apple Silicon developer-preview app from the accepted v1.27.2 components. It does not modify the validated installation. The candidate is ad-hoc signed; Developer ID signing, notarization, complete transitive notice/source review and fresh-user/second-host package acceptance remain release requirements. No valid Developer ID signing identity was found on this laptop.

## Build a fresh candidate

Set `RELEASE` to a fresh, unsynced output parent. The builder now requires a verified Cocoa build manifest containing both accepted fixes and installs that plugin after macdeployqt, before relocation/signing.

```bash
python3 scripts/build-cocoa-plugin.py --root "$RELEASE/qt" \
  --downloads "$BASE/qt-cocoa-6.12.0-fix01/downloads"
python3 scripts/build-native-package.py --base "$BASE" \
  --cocoa-manifest "$RELEASE/qt/summary.json" \
  --libraries /absolute/path/to/verified-library-directory \
  --openipsl-version 3.1.0 --root "$RELEASE/package-NEW"
```

The builder copies the accepted compiler/app and app-local Cocoa fix. In the copied compiler prefix only, it selects the already validated isolated ME Boolean/FMIL-zlib/OMSimulator repairs. It includes the repaired Modelica-FMI package, selected pinned Modelica source libraries, GNU Make, CMake and Ninja. Xcode/CLT and an SDK are still required to compile generated simulations. Source and dependency pins retain the same tested macOS/SDK profile; this is not an older-macOS or universal-binary claim.

The package wrapper selects Ninja through the process-local [CMAKE_GENERATOR environment variable](https://cmake.org/cmake/help/latest/envvar/CMAKE_GENERATOR.html), unless the user supplied a generator. The package regression selects Ninja explicitly. The Unix Makefiles generator failed a compiler probe when its recursive Make command used an absolute bundled Make path containing spaces; that failed attempt is retained. Native simulation builds still use the bundled GNU Make. No compiler/runtime equation changes are involved in this generator selection.

The repaired Modelica-FMI dylib is present in both its Modelica resource directory and the copied compiler's `lib/omc` runtime directory. Generated simulations already search that runtime directory; OpenModelica did not emit a separate RPATH for the external resource directory in this test. The CS build check requires the runtime copy to match the resource copy before accepting that binding route. This is bundle layout integration, not a new owner-lifetime or FMI algorithm change.

Qt deployment follows the [official deployment tool](https://doc.qt.io/qt-6/macos-deployment.html). The builder then converts non-system dependency references to paths relative to the copied images and removes RPATHs belonging to the old layout. A relative [qt.conf](https://doc.qt.io/qt-6/qt-conf.html) selects the bundle's frameworks, plugins, QML and translations. The Cocoa source fix is retained; Homebrew Qt is not overwritten and renderer isolation is not disabled.

Small native wrappers locate the compiler/libraries relative to the app. The GUI uses a private configuration root under `~/Library/Application Support/ALSETLab/OpenModelica-1.27.2-preview/config` and a corresponding `work` directory. The Qt settings helper updates the managed library and working-directory values when the app moves, while preserving other settings in that private profile. It loads pinned Modelica 4.0.0 and retains the default user-library path for package discovery. Original OMEdit preferences are not copied or modified. The CLI entry is `App.app/Contents/MacOS/omc`.

The native wrappers, copied binaries, helper apps/frameworks and outer app are ad-hoc signed in dependency order, then checked with `codesign --verify --deep --strict`. A successful staging summary is deliberately `STAGED; VALIDATION_PENDING`, not a release/acceptance claim.

## Validate after moving the app

Copy the candidate to a new location outside the original build root, including a path with spaces. Verify its signature, CLI version and private Qt configuration path before any GUI use. Audit the complete app against both the old build root and Homebrew:

```bash
python3 scripts/audit-macho.py "$APP" \
  --main "$APP/Contents/MacOS/OMEdit.bin" \
  --forbid-prefix "$BASE" --forbid-prefix /opt/homebrew
```

The metadata audit covers all bundled Mach-O images; it does not establish dlopen-only behavior or exclude every embedded data/source path. Actual GUI and numerical acceptance are required too.

The numerical runner can select the moved package's components explicitly:

```bash
PREFIX="$APP/Contents/Resources/omc"
LIBRARIES="$APP/Contents/Resources/libraries"
python3 scripts/run-regression.py --base "$BASE" \
  --install "$PREFIX" --me-install "$PREFIX" \
  --modelica-fmi "$LIBRARIES/FMI" --app "$APP" \
  --libraries "$LIBRARIES" --openipsl-version 3.1.0 \
  --packaged-toolchain --root "$BASE/package-regression-NEW"
```

`--packaged-toolchain` passes `OM_VALIDATION_PATH` to the child runners, selecting only the packaged tool directory and system tools. FMPy/Python remain external validation tools. Audit the newly generated executables against the old prefix/Homebrew as well. A same-host move with those exclusions is a relocation test; it is not a clean-user or second-machine package test.

The runner disables Python bytecode writes so importing the packaged OMSimulator bindings cannot modify the signed app. External Python clients should likewise use `python -B` or `PYTHONDONTWRITEBYTECODE=1` when importing those bindings.

The GUI check must confirm the moved executable and Cocoa plugin are loaded from the app, Documentation renders, package names/versions are available, and a fresh simulation/plot completes. Existing account preferences and cached generated wrappers are not validation inputs.

## Evidence and distribution boundary

Every candidate uses a fresh root and records commands, selected library metadata, relocation edits and protected input hashes. Failed staging/audits remain preserved. An early shell-wrapper candidate failed outer-bundle signing; the native-wrapper candidate exposed old relative RPATHs during relocation. These are packaging findings, not new compiler or numerical-model repairs.

The bundle contains original [BSD-3-Clause material](../LICENSE-SCOPE.md), existing upstream notices, the installed Homebrew inventory, a formula list inferred from deployment paths and available Homebrew SBOMs. That inventory is a review aid, not a completed transitive-license/source compliance determination. Complete that review before external binary distribution. A source/evidence repository handoff remains separate from shipping a binary package.

After the candidate checks, create a separate read-only developer-preview image:

```bash
python3 scripts/create-preview-dmg.py --app "$APP" --root "$BASE/preview-dmg-NEW"
```

The creator verifies the source signature, copies the app with `ditto`, writes the preview scope notice, creates/verifies a compressed image and records its SHA256. It records the source commit and whether the source tree was dirty. It does not upload the artifact, notarize it or turn pending GUI/release requirements into a pass. Mount read-only without browsing, repeat signature/CLI/decay checks from the mounted app, and detach it normally before treating the image as a tested local artifact.

The moved candidate `package-preview-08` now passes same-host GUI acceptance: bundled executable/Qt/Cocoa loading, Documentation, populated package catalog, fresh decay simulation, visible x plot and normal cold relaunch. Its post-GUI signature and fresh GUI executable dependency audit pass. See [dated results](../results/daily-use-20261104/README.md). The DMG was tested through mounted CLI/decay only; fresh-user/second-host acceptance, Developer ID/notarization and complete transitive notice/source review remain release requirements.

The [2026-11-05 preparation](../results/release-readiness-20261105/README.md) adds a separate notice-integrated copy and local source kit. [Source/notice review](PACKAGE-LICENSE-REVIEW.md), [non-destructive new-account tests](FRESH-USER-TEST.md) and [Developer ID setup](SIGNING-AND-NOTARIZATION.md) describe the remaining work. The existing DMG is preserved and has not been relabeled as this new candidate.

## Paired Mini r1 artifact, 2026-11-06

The [r1 preparation](../results/mini-preview-r1-20261106/README.md) creates a versioned notice/source copy of the accepted repaired app. `create-preview-dmg.py --source-kit ARCHIVE --artifact-name LABEL` verifies every source checksum and app-payload binding before including the archive/checksum in the image. Prior calls without these options retain their behavior. Read-only mounted source/app/signature/CLI/decay checks pass; full prior numerical/GUI acceptance is recorded separately. The fresh-account and release gates stay explicit.

## Cross-account metadata gate, 2026-11-07

The real Mini account test exposed 317 owner-only entries despite matching payload hashes and valid signatures. The builder now normalizes only its fresh staged app before signing; source-kit, DMG and Shared-kit preparation audit non-owner modes/ACLs. Shared launchers verify copied payload/mode manifests and signatures before native tests. The [r2 evidence](../results/mini-preview-r2-20261107/README.md) preserves the actual failed r1 run and records a metadata-only r2 correction plus owner-account native/mounted passes. The updated builder itself was statically reviewed, not rebuilt in this phase. Actual r2 account/GUI results remain pending.

## Mini Standard-account acceptance, 2026-11-08

The same r2 app now passes actual Standard-account native isolation and the named baseline GUI checks, with B accepted from a distinct targeted retry. The original failed GUI attempt and installed AES remain documented. [Evidence and limits](../results/mini-standard-account-20261108/README.md) distinguish target-account GUI observation, independent collector verification and earlier broader numerical acceptance. No packaging/runtime code changed. This closes this profile’s account test; complete distribution/terms review, future hardened signing/notarization and current-package host/release tests remain separate.

## Recipe reconstruction, 2026-11-08

The current builder and permission gates now ran on the original M2 Pro using preserved Nov2 compiler inputs, with a fresh two-patch Cocoa build and OpenIPSL 3.1.0 source profile. Native isolation, independent FMI routes, five accessibility probes and all-framework replacement tests pass. The notice-integrated copy preserves existing runtime bytes except enclosing signature metadata; access checks cover20,987 entries with zero ACL entries. See [execution evidence](../results/reproducible-preview-20261108/README.md) and [Qt replacement procedure](QT-REPLACEMENT.md). This is package reconstruction, not another compiler rebuild, new-account GUI result or notarized release.
