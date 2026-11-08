# Qt replacement and rebuild procedure

Updated 2026-11-08. [Dated execution evidence](../results/reproducible-preview-20261108/README.md) distinguishes the new Cocoa source build from replacement of all 24 frameworks using the recorded installed binaries. Neither is a full Qt/Chromium source rebuild or a hardened Developer ID test.

## Inputs and source reconstruction

Use an unsynced external directory and preserve the accepted app. The preview uses Qt base 6.12.0_2, WebEngine 6.11.2_1 and the exact split-module versions in its Homebrew inventory. All 35 archived source/patch inputs (including MoltenVK/Vulkan build sources), installed formula recipes/receipts, Qt provider SBOMs, source notices and both Cocoa fixes accompany the new local source kit. Apple Xcode/SDK 27.2 remain external prerequisites.

For a full rebuild, extract each module's verified source archive separately, apply its recorded patches in formula order and use the installed recipe's CMake feature selections. Build Qt base first into a new prefix, then its required modules and WebEngine; direct CMake and Qt's additional package search path to that prefix. Use the recorded deployment target/architecture and matching dependency versions. Preserve configure summaries, generated GN arguments/link graph, module SBOMs and build logs. Do not run `brew upgrade` or install a replacement over the working Qt prefix.

This procedure has an explicit remaining provenance gap: the installed WebEngine formula references `Patches/node/icu4c-79.patch`, omitted from its Homebrew SBOM. The patch was recovered and matches cached API SHA256 `7e6c50808fe8b9406fd2464b66814a9bf2c8d892268374ac9bcb7ec8039a65e9`. The installed recipe and current API recipe hashes differ, and the installed receipt lacks a tap commit. The kit retains these distinctions; it does not assert that current API metadata proves the exact historical bottle build. A source build with preserved inputs/GN records is needed to close that provenance gap. Do not represent the framework replacement test below as that build.

The Cocoa plugin uses Qt private headers. Its two source patches are `qt-6.12.0-accessibility-lifetime.patch` and `qt-6.12.0-accessibility-destroy-event.patch`. Rebuild it against the replacement base's exact private ABI; the existing `build-cocoa-plugin.py` intentionally accepts only the recorded Homebrew ABI. Its adapter, archive hash, patch hashes, CMake cache and build logs are retained. Supporting a different Qt installation requires adapting that prefix check and validating the result, not merely removing the check.

## Executed replacement mechanism

The helper replaces **every Qt framework already present**, including WebEngine resources/helper, in a new app copy. The recorded compatible Cocoa/other plugins remain fixed. It rejects missing/ambiguous framework providers or unbundled load dependencies, rewrites relative load commands, signs leaves/bundles ad-hoc, audits permissions and checks that the original app and all non-Qt machine-code sections remain unchanged.

```bash
python3 scripts/replace-package-qt.py --app "$APP" --root "$RELEASE/qt-replacement" \
  --qt-prefix /opt/homebrew/opt/qtbase --qt-prefix /opt/homebrew/opt/qt5compat \
  --qt-prefix /opt/homebrew/opt/qtdeclarative --qt-prefix /opt/homebrew/opt/qtpositioning \
  --qt-prefix /opt/homebrew/opt/qtserialport --qt-prefix /opt/homebrew/opt/qtsvg \
  --qt-prefix /opt/homebrew/opt/qtwebchannel --qt-prefix /opt/homebrew/opt/qtwebengine
```

A single compatible rebuilt prefix can replace the split prefixes via one `--qt-prefix`. For a changed ABI, plugins must also be rebuilt and validated before acceptance. The helper deliberately does not claim that arbitrary Qt versions are interchangeable.

Validate the copied app with `check-package-isolation.py` and `run-qt-accessibility-probe.py`; the 2026-11-08 run passes both. Repeat actual OMEdit Documentation, simulation, plotting and result-tree checks for any changed Qt build. Re-signing is necessary because replacing libraries invalidates bundle signatures. This preview supports local ad-hoc signing; no Developer ID certificate, hardened runtime policy or notarization service was used. Any future hardened signing recipe must preserve a practical replacement route and be tested separately.

Qt describes corresponding-source and replacement obligations in its [open-source guidance](https://www.qt.io/development/open-source-lgpl-obligations). This document records engineering mechanics and remaining evidence, not a determination that every distribution obligation has been met.
