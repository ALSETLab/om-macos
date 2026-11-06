# Cocoa accessibility destruction-event repair

The 2026-11-06 Mini candidate passes the documented local GUI and numerical acceptance after a Cocoa-only rebuild. OpenModelica and the bundled Qt frameworks are unchanged. This extends the earlier lifetime backport; it does not replace it. See the [dated results](../results/qt-a11y-destroy-event-20261106/README.md).

## Failure and scope

The transferred preview aborts during Variables tree expansion with accessibility active. A dying Qt cell can retain a valid model index after its visible table row disappears. `QAccessibleCache::deleteInterface` dispatches `ObjectDestroyed` while that interface is still registered. Cocoa's `notifyAccessibilityUpdate` then creates a native peer before examining the event type. The peer initializer indexes the updated, empty native rows array and raises `NSRangeException`.

The [small local patch](../patches/qt-6.12.0-accessibility-destroy-event.patch) returns before native peer creation for `ObjectDestroyed`. This event previously had no switch action. Existing `QAccessibleCache` removal still invalidates an already-created native peer, posts its destruction notification, removes it from the cache, and releases it. Other events and accessibility activation are unchanged. The regression checks both materialized and unmaterialized peers, cache cleanup, live native peers, focus and selection actions.

Source reviewed: Qt v6.12.0 `src/gui/accessible/qaccessiblecache.cpp`, `src/gui/accessible/qaccessiblecache_mac.mm`, `src/plugins/platforms/cocoa/qcocoaaccessibility.mm` and `qcocoaaccessibilityelement.mm`. The existing [upstream lifetime change](https://github.com/qt/qtbase/commit/b74d6cb3c5e8418602494ae549b60839d88ef858) remains applied. This new guard has not been reviewed or accepted upstream. Qt copyright/license context remains covered by [third-party notices](../THIRD_PARTY_NOTICES.md).

## Reproduce in fresh external roots

Start at this repository root. Use exact Qt **6.12.0_2** private headers, MoltenVK **1.4.2**, Vulkan headers **1.4.363.0**, ARM64 and the recorded CLT/SDK27.2 profile. Inventory before dependency changes. Do not upgrade Qt under this private-ABI plugin or overwrite Homebrew libraries. Read the existing [Qt preparation recipe](../plans/QT-COCOA-FIX-RECIPE.txt) for the two immutable download URLs/hashes.

Use the existing preparation helper in a fresh `OM_BUILD_ROOT`; it verifies the official archive and lifetime patch and creates `qt-cocoa-6.12.0-fix01`. The source kit already contains the matching archive. Do not use any old compiled outputs as inputs. Once prepared, set `Q` to that new directory and `APP` to the unchanged relocated preview. The following paths are caller-supplied variables, not historical runtime inputs:

```bash
export DEVELOPER_DIR=/Library/Developer/CommandLineTools
Q="$OM_BUILD_ROOT/qt-cocoa-6.12.0-fix01"
CMAKE="$APP/Contents/Resources/omc/bin/cmake"
NINJA="$APP/Contents/Resources/omc/bin/ninja"
"$CMAKE" -S "$Q" -B "$Q/build-control" -G Ninja \
  -DCMAKE_MAKE_PROGRAM="$NINJA" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qtbase \
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=27.2
"$CMAKE" --build "$Q/build-control" --parallel 4
# Apply only the new, explicitly named patch after saving the control build.
git -C "$Q/qtbase-everywhere-src-6.12.0" apply --check \
  "$PWD/patches/qt-6.12.0-accessibility-destroy-event.patch"
git -C "$Q/qtbase-everywhere-src-6.12.0" apply \
  "$PWD/patches/qt-6.12.0-accessibility-destroy-event.patch"
"$CMAKE" -S "$Q" -B "$Q/build-repaired" -G Ninja \
  -DCMAKE_MAKE_PROGRAM="$NINJA" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qtbase \
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=27.2
"$CMAKE" --build "$Q/build-repaired" --parallel 4
"$CMAKE" -S tests/qt-accessibility-row-change -B "$Q/build-probe" -G Ninja \
  -DCMAKE_MAKE_PROGRAM="$NINJA" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qtbase \
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=27.2
"$CMAKE" --build "$Q/build-probe" --parallel 4
python3 scripts/run-qt-accessibility-probe.py --app "$APP" \
  --probe "$Q/build-probe/row-change-probe" \
  --plugin "$Q/build-control/plugins/platforms/libqcocoa.dylib" \
  --root "$Q/results/probe-control-01" --expect-stale-abort
python3 scripts/run-qt-accessibility-probe.py --app "$APP" \
  --probe "$Q/build-probe/row-change-probe" \
  --plugin "$Q/build-repaired/plugins/platforms/libqcocoa.dylib" \
  --root "$Q/results/probe-repaired-01"
python3 scripts/stage-qt-cocoa-preview.py --app "$APP" \
  --plugin "$Q/build-repaired/plugins/platforms/libqcocoa.dylib" \
  --root "$Q/install/candidate-01"
```

The control intentionally crashes the standalone probe in its controlled stale-cell mode; macOS may show a problem report. No FMU, OMEdit process or user model participates in that probe. It models the observed stale-cell condition rather than claiming a natural minimal OMEdit reproducer. The runner copies/relocates/signs test artifacts and verifies the loaded plugin and single bundled Qt runtime. A wrong plugin or mixed Qt runtime fails validation. Every run needs a fresh output root.

The staging helper changes only the copied Cocoa plugin and signing records; it checks all original payload files/symlinks and the enclosing launcher's machine code. It retains the app identity and quarantine. Launch by full path, approve any required owner Gatekeeper action directly, and keep the original app. Reusing the existing launcher profile does not establish a fresh-user result. The executed candidate used an initial fixed-path staging prototype with the same payload/signing checks; the argument-based helper was derived from it and statically reviewed.

Then run native isolation, full numerical regression, and visible checks from [the Mini handoff](MINI-LOCAL-HANDOFF.md), using the new candidate, fresh roots and regenerated FMUs/wrappers. Reproduce the Variables filter/clear/collapse/expand interactions after three fresh GUI simulations. Check the final CSVs, normal quit/cold relaunch, loaded plugin hash, recursive Mach-O dependencies and deep strict signature.

This is a local developer candidate. Table-cache warnings still occur. Full Qt/accessibility testing, complete corresponding-source/distribution review, Developer ID and notarization remain separate work. The original source-kit archive is preserved; any later binary distribution must pair this additional patch, adapter and exact source with the applicable notices.
