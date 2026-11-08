# Fresh recipe reconstruction and source review, 2026-11-08

The current package recipe ran on the **original M2 Pro**, macOS/SDK27.2, using the preserved Nov2 compiler/runtime builds. It freshly compiled the Cocoa plugin with both accepted patches, restored pinned OpenIPSL 3.1.0, packaged the native tools and normalized permissions. This is package reconstruction, not a new OpenModelica compiler build or reproduction of the tested Mini's exact signed bytes.

| Check | Result and evidence |
| --- | --- |
| Both-patch Cocoa source build | PASS; archive/patch/private-ABI checks and build records in [qt.json](qt.json) |
| Current package builder | STAGED; signature/access and protected-input checks pass; [package](package.json), exact [executed builder](executed-builder.py.txt) |
| Native isolation | PASS: denied Homebrew/old build/user paths, fresh HOME; four OpenIPSL cases, ME/native/OMSimulator and repeated CS controls; [isolation](isolation.json) |
| Independent FMI routes | PASS: FMPy/ME, CS controls, CS-only and coupled two-host cases; [regression](regression.json) and stage summaries |
| Cocoa accessibility | All five cases PASS with one bundled Qt runtime; [retry](qt-probe-retry.json). Initial [helper failure](qt-probe.json) retained: copying an already-relocated plugin required rebasing its loader-relative framework references |
| All-framework replacement | All 24 Qt frameworks replaced in a disposable copy, original app/non-Qt code unchanged; [replacement](qt-replacement.json), [native suite](qt-replacement-isolation.json), [five accessibility probes](qt-replacement-probe.json) all pass |
| Component inventory | All 100 Mach-O images and 54 static archives matched; [summary](components-retry.json), [map](components.json), [112 compiler links](compiler-link-graph.json), [376 Qt provider packages](qt-provider-packages.json), ARM64 Rust normal/build trees |
| Source recovery | 35 verified archive/patch inputs including Cocoa build sources; [recovery](sources-with-build.json). 195 crate archives and 3,585 original notices retained outside Git |
| WebEngine extra patch | Recovered against cached API checksum; [exact provenance limitation](extra-source-review.json) retained |
| Final notice-integrated app | Existing payload unchanged except entry signature/CodeResources; entry code unchanged, signature PASS; 20,987 access entries, zero ACLs; [final preview](final-preview.json) |

The first component matcher missed installed symlink aliases and the data-only ICU image. Its [incomplete result](components-initial.json) is superseded by the mapped summary; the detailed `components.json` contains the successful retry's rows. Original raw attempts remain outside Git. Code-section matches and provider mappings identify source families; they do not prove every statically linked member's contribution or select combined-work license terms.

Qt WebEngine/PDF provider SBOMs explicitly declare incomplete third-party coverage. The installed formula references an extra ICU patch not recorded in its source SBOM; recovered bytes match current cached API, whose recipe hash differs from the installed recipe. The installed receipt lacks a tap commit. Attempts to retrieve Chromium's internal credits resource with a small bundled-runtime helper failed; both [attempt](webengine-credits.json) and [resource retry](webengine-credits-resource-retry.json) remain FAIL, with no renderer sandbox override. The conservative full source notice collection remains available; no compiled Chromium closure is claimed.

The full Qt/Chromium source rebuild, codec/combined-work distribution terms, Developer ID/hardened replacement and notarization remain release gates. The framework test used recorded installed Qt binaries and locally rebuilt Cocoa; see [procedure](../../docs/QT-REPLACEMENT.md). This final candidate has not rerun the other Mini's real Standard-account login/full OMEdit GUI baseline. Prior Mini acceptance belongs to its exact r2 artifact.

All binary/source trees, full logs and CSVs stay under a fresh external `om-macos-release-build-20261108-01` root. [Import hashes](IMPORTED-FILES.json) record normalization of paths in repository evidence. No upstream contact, public upload, visibility change, enrollment or working-installation replacement occurred.

The exact final notice-integrated copy also passes a fresh native-launcher Decay compile/simulation (202 rows, maximum analytical error2.7321e-8, limit1e-6) and deep strict signature verification; [smoke result](final-smoke.json).

The paired source archive verifies **14,290 files**, exact final app payload and its mode manifest: [binding](source-kit-binding.json), [artifact hash/location](artifacts.json). The recipe snapshot is commit`f4b5806`; later commits add artifact evidence only. No compiled apps/source caches are stored in Git.

The local read-only [DMG](dmg.json) includes this exact app/source pair. [Mounted checks](mounted-check.json) pass payload/source hashes, access modes, version, a fresh Decay compile/simulation and signature verification; the volume detached normally. Artifact SHA256 is in [artifacts.json](artifacts.json). No artifact was uploaded.
