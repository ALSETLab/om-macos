# Build locally on Apple Silicon

Choose **OMEdit + compiler** or **compiler only** below. These commands collect
the existing v1.27.2 baseline stages into fail-fast blocks. They download pinned
sources, compile locally, and run the existing Decay/MSL smoke checks. The GUI
route builds its own compiler; you do not need to build the CLI route first.

## Before running

For a fresh Mini, follow [Clean Mac setup](CLEAN-MAC-SETUP.md) first. It provides
the dependency installation script and the remaining macOS/Xcode owner steps.

Use a native ARM64 Mac and a local, unsynced folder. Have the recorded toolchain
installed first: **macOS 27.2**, **Xcode 27.2** at `/Applications/Xcode.app`, **SDK 27.2**,
**Corretto 11**, Homebrew at `/opt/homebrew`, and Homebrew Python.

| Build | Required Homebrew formula names |
| --- | --- |
| Both | `cmake ninja make ccache gettext boost pkgconf autoconf automake libtool` |
| OMEdit additions | `qtbase qtwebengine qt5compat qtsvg qttools open-scene-graph molten-vk vulkan-headers` |

Match the [recorded versions](../REBUILD.md) and
[GUI inventory](../results/GUI-BUILD-MANIFEST.json) before building. In particular,
both CLI and GUI recipes expect Boost 1.92.0, and the GUI repair requires **qtbase
6.12.0_2**. Installing today's Homebrew formulas does not guarantee those versions.
Dependency installation is handled by the separate setup script, not these blocks.
For a different toolchain, use [the detailed guide](../REBUILD.md) and record a
new validation profile.

## Get the recipes

In Terminal, from the local folder where you want the recipe checkout:

```bash
git clone https://github.com/ALSETLab/om-macos.git
cd om-macos
export PATH="/opt/homebrew/bin:$PATH"
export DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer"
export CC=/usr/bin/clang CXX=/usr/bin/clang++
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
export OM_BUILD_ROOT="$HOME/Developer/om-macos-build-$(date +%Y%m%d-%H%M%S)"
export OM_JAVA_HOME="${OM_JAVA_HOME:-/Library/Java/JavaVirtualMachines/amazon-corretto-11.jdk/Contents/Home}"
bash scripts/macos-preflight.sh
```

If the recipes are already cloned, just enter that checkout and run the exports
and preflight. If you used the setup script, first source its `environment.sh`
as instructed there. Use the same Terminal session below. Adjust `OM_JAVA_HOME` if your
Corretto 11 installation is elsewhere. Each new attempt needs a fresh build
root; keep failed attempts and their logs for diagnosis.

## OMEdit and compiler

After prerequisites and preflight match, paste this block from the recipe root:
It explicitly runs in Bash, including when your Terminal uses zsh.

```bash
env -u BASH_ENV /bin/bash <<'BUILD'
  set -euo pipefail
  : "${OM_BUILD_ROOT:?Run the setup exports first}"
  : "${OM_JAVA_HOME:?Run the setup exports first}"
  : "${SDKROOT:?Run the setup exports first}"
  export PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
  export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ANALYTICS=1
  unset CPATH C_INCLUDE_PATH CPLUS_INCLUDE_PATH LIBRARY_PATH
  unset DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH
  unset CFLAGS CXXFLAGS CPPFLAGS LDFLAGS OBJCFLAGS OBJCXXFLAGS
  unset CMAKE_PREFIX_PATH CMAKE_TOOLCHAIN_FILE CMAKE_OSX_SYSROOT
  unset PKG_CONFIG_PATH PKG_CONFIG_LIBDIR CONDA_PREFIX
  unset OPENMODELICAHOME MODELICAPATH OPENMODELICALIBRARY
  export CC=/usr/bin/clang CXX=/usr/bin/clang++
  export OBJC=/usr/bin/clang OBJCXX=/usr/bin/clang++
  test "$(uname -m)" = arm64
  test "$(basename "$(readlink /opt/homebrew/opt/qtbase)")" = "6.12.0_2" || {
    printf 'Select the recorded qtbase 6.12.0_2 keg before building.\n' >&2
    exit 1
  }
  for formula in molten-vk vulkan-headers qttools qtwebengine qt5compat qtsvg open-scene-graph; do
    test -d "/opt/homebrew/opt/$formula" || {
      printf 'Missing prerequisite: %s\n' "$formula" >&2
      exit 1
    }
  done
  test -d /opt/homebrew/opt/molten-vk/include
  test -d /opt/homebrew/opt/vulkan-headers/include
  test -f /opt/homebrew/opt/boost/lib/cmake/Boost-1.92.0/BoostConfig.cmake
  test -x "$OM_JAVA_HOME/bin/java"
  test -x /opt/homebrew/bin/python3
  test -x /opt/homebrew/opt/ninja/bin/ninja

  for stage in source configure build install smoke msl; do
    bash scripts/run-gui-trial.sh "$stage"
  done

  qt_root="$OM_BUILD_ROOT/qt-cocoa-6.12.0-fix01"
  mkdir -p "$qt_root/downloads"
  curl --fail --location \
    'https://download.qt.io/official_releases/qt/6.12/6.12.0/submodules/qtbase-everywhere-src-6.12.0.tar.xz' \
    --output "$qt_root/downloads/qtbase-everywhere-src-6.12.0.tar.xz"
  curl --fail --location \
    'https://github.com/qt/qtbase/commit/b74d6cb3c5e8418602494ae549b60839d88ef858.patch' \
    --output "$qt_root/downloads/b74d6cb3c5e8418602494ae549b60839d88ef858.patch"

  python3 -I scripts/prepare-qt-cocoa-fix.py
  cmake -S "$qt_root" -B "$qt_root/build03" -G Ninja \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qtbase \
    -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=27.2 \
    -DCMAKE_OSX_SYSROOT="$SDKROOT" \
    -DCMAKE_MAKE_PROGRAM=/opt/homebrew/opt/ninja/bin/ninja
  cmake --build "$qt_root/build03" --parallel 4
  python3 -I scripts/package-qt-cocoa-fix.py
BUILD
```

The preparation helper verifies the two pinned SHA256 hashes. The checks above
use the active Qt keg, so retaining older installed kegs does not cause a failure.

When the block succeeds, launch the built app:

```bash
open -n "$OM_BUILD_ROOT/install-gui-v1.27.2-apple-04/Applications/OMEdit-QtFix.app"
```

This builds the recorded baseline and its app-local Qt repair. Check visible
Documentation, editing, simulation and plotting using
[the GUI setup/acceptance instructions](../REBUILD.md#2-omedit-and-qt-cocoa).
Compilation and CLI smoke checks alone do not establish GUI acceptance. The
later [Cocoa destruction-event repair](QT-COCOA-DESTROY-EVENT.md) and
[experimental compiler/GUI candidate](DISCRETE-OUTPUT-GUI.md) have separate
recipes; this block does not silently promote either.

## Compiler only

After the common setup, paste this block from the recipe root:

```bash
env -u BASH_ENV /bin/bash <<'BUILD'
  set -euo pipefail
  : "${OM_BUILD_ROOT:?Run the setup exports first}"
  for stage in inventory checkout patch configure build install smoke msl; do
    bash scripts/run-cli-trial.sh "$stage"
  done
  "$OM_BUILD_ROOT/install-cli-v1.27.2-apple-03/bin/omc" --version
BUILD
```

Your compiler is at `$OM_BUILD_ROOT/install-cli-v1.27.2-apple-03/bin/omc`.
For broader FFI/loading, OpenIPSL or FMI checks, continue with
[the detailed rebuild guide](../REBUILD.md).

## If a stage fails

The block stops at the first nonzero exit status. Inspect the terminal and
`$OM_BUILD_ROOT/logs/cli-v1.27.2-apple-03` or
`$OM_BUILD_ROOT/logs/gui-v1.27.2-apple-04`; stage exit codes are recorded there.
Qt preparation/build output is shown in the terminal. Fix the cause before
retrying; do not blindly rerun a whole block over an existing attempt.

These are documentation shortcuts over existing build helpers. The Mac session
reports that the GUI route passed on a fresh installation at commit `a730697`;
see [the result and evidence limits](CLEAN-MAC-RESULT-20261211.md). The compact
collection was received and verified on 2026-12-12. The separate CLI-only route
was not rerun; later setup-resume changes have separate Windows test coverage.
