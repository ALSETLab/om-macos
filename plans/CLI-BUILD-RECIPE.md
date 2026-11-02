# Proposed native CLI trial — OpenModelica v1.27.2

Prepared 2026-10-31. **UNEXECUTED.** This document authorizes no installation or build. All shell blocks below are proposed future commands, to be run sequentially in one Bash session only after authorization. Research used remote file/API reads and limited local file/version checks; no checkout, configuration, compilation or simulation occurred.

## Decision

The M2 Pro Mac mini (10 cores, 32 GB, 576 GiB available), macOS 27.0.1 build 26A434, Xcode 27.2 build 27B52, Apple Clang 21.0.0 and CMake 4.4.5 justify a controlled trial. No required external dependency is demonstrably missing for the profile below. This exact combination has no verified OpenModelica build/run result in the evidence inspected.

One source change is necessary to implement the requested scope strictly: stable's `OM_OMC_ENABLE_CPP_RUNTIME=OFF` skips `SimulationRuntime/cpp` but **does not skip OMSICpp**. The parent adds OMSICpp unconditionally. The proposed guarded edit below makes OMSICpp obey that option too. This is therefore **pinned v1.27.2 plus one local build-system patch**, not a claim to test pristine upstream stable. If a pristine-source trial is required instead, this scope discrepancy must be resolved before starting; do not silently build OMSICpp.

## Refreshed evidence and compatibility assessment

The GitHub connector successfully refreshed the stable tag, source files, dependency git trees and issue metadata/comments, overcoming the web tool's blob-page cache misses. The following are source inspection and third-party reports, not tests on this Mac.

| Area | Finding and trial decision |
|---|---|
| Stable pin | Annotated tag object `679fdd2811abb4935e61619e781c41e8de03dd8d` resolves to commit `4f2b2b1d9475214ff7fdcf234133226e426c3fb9`. Use that commit, never moving master. [Tag object](https://api.github.com/repos/OpenModelica/OpenModelica/git/tags/679fdd2811abb4935e61619e781c41e8de03dd8d). |
| Compiler/options | Top-level minimum CMake 3.14, C++17; Release must be explicit. All six requested feature switches exist. Stable strips `-DNDEBUG` from Release flags because some assertions have side effects; retain upstream behavior. [Top-level source](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/CMakeLists.txt), [compiler options](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/OMCompiler/CMakeLists.txt). |
| macOS 27 / SDK 27.2 | No explicit upper OS/SDK bound was found in the inspected files. Native arm64, explicit `/usr/bin/clang` and `clang++`, explicit SDK 27.2, deployment target 27.0 for this local machine. This target is a choice for the trial, not a supported distribution minimum. No downgrade or SDK switch is justified by inventory alone. |
| CMake 4.4.5 | Keep the existing version. Inspected bundled entry points use minimums 3.14/3.18 or ranges ending in 3.14 or newer (e.g. SUNDIALS `2.8...3.14`, GC `3.1...3.14`, oneTBB `3.5.0...3.31.3`). A low minimum with a sufficiently recent policy maximum is allowed by CMake 4; do not rewrite these based only on the minimum. No global policy-floor override is proposed. This is a targeted audit, not proof every nested file works. [CMake 4 changes](https://cmake.org/cmake/help/latest/release/4.0.html), [pinned third-party source](https://github.com/OpenModelica/OMCompiler-3rdParty/tree/dfc66f9ee9ab081c79a33bcb208e3b307f48f16f). |
| New CMake issue | [#17154](https://github.com/OpenModelica/OpenModelica/issues/17154) is open, titled “Fails to configure with CMake 4.5”; API body is null and there are no comments. It does not establish a cause, affected revision, macOS failure or blocker for 4.4.5. Stop and inspect actual errors if encountered. |
| Clang / OpenMP | [#15906](https://github.com/OpenModelica/OpenModelica/issues/15906) remains open. Original evidence is Intel/Clang 17. Its later automated audit concerns master and explicitly did not compile with Apple Clang. Direct inspection here finds stable still has the reported DASSL/IDA OpenMP regions with missing shared variables. Disable optional OpenMP discovery for this profile, in addition to ColPack. Do not copy master's claimed fix into stable. [Stable DASSL](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/OMCompiler/SimulationRuntime/c/simulation/solver/dassl.c), [runtime discovery](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/OMCompiler/Compiler/runtime/CMakeLists.txt). |
| Boost | [#16687](https://github.com/OpenModelica/OpenModelica/issues/16687) is closed; the reporter used MacPorts/version-specific Boost and OpenMP hints. Use this Mac's actual Homebrew Boost config, not those paths. ParModelica requires graph/chrono even with the main C++ runtime disabled. Prefer config-package discovery to avoid old FindBoost assumptions about Boost 1.92. [ParModelica source](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/OMCompiler/SimulationRuntime/ParModelica/CMakeLists.txt), [CMake CMP0167](https://cmake.org/cmake/help/latest/policy/CMP0167.html). |
| GUI / OMSimulator | GUI OFF excludes OMEdit, Qt clients and top-level OMSimulator. Thus Qt6/OSG are not prerequisites for this trial. [#15108](https://github.com/OpenModelica/OpenModelica/issues/15108) (old OMSimulator zlib) and [#15657](https://github.com/OpenModelica/OpenModelica/issues/15657) (M1 GUI-era build) are closed historical reports; no patches are transplanted. The strict OMSICpp exclusion is an additional local guard, described below. |
| Stable vs master | Stable GUI uses OSG; master Quick3D/Rust requirements are not imported. No Rust/Cargo dependency was found in the inspected stable compiler path. Prior M4/Clang 21/CMake 4.4.1 community success is encouraging third-party evidence for v1.27.0/macOS 26.6, not verification of this M2/macOS 27/stable trial. |

Issue searches included repository queries for macOS 27, AppleClang 21 and CMake 4, plus direct refreshes of the issues above. Search results were broad; no exact-machine success or definitive macOS 27 blocker was identified. This is not an exhaustive issue audit.

## Existing dependencies selected

| Dependency | Choice and purpose |
|---|---|
| Java | **Amazon Corretto 11.0.22**, arm64, `/Library/Java/JavaVirtualMachines/amazon-corretto-11.jdk/Contents/Home`. Both `java` and `javac` exist; `javac -version` was checked read-only. Stable Parser uses `find_package(Java REQUIRED Runtime)` to run bundled ANTLR 3.2; the stable macOS instructions explicitly list openjdk11. No newer Java language/API requirement was found. This makes existing JDK 11 the conservative choice over untested JDK 27 for the old generator. Pin JAVA_HOME and Java_JAVA_EXECUTABLE without registering another JDK or changing shell startup. Compatibility remains to be tested during parser generation. [Parser source](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/OMCompiler/Parser/CMakeLists.txt), [stable instructions](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/README.cmake.md). |
| Build tools | Existing CMake 4.4.5, Ninja 1.13.2, ccache 4.14.2; Homebrew Make 4.4.1 first on PATH for generated simulation Makefiles. Apple Git 2.54.0; existing pkgconf 3.0.10. |
| gettext / iconv | Homebrew gettext 1.0 (`libintl`) and libiconv 1.19.1. Headers and dylibs exist; sampled dylibs are arm64. Specify matched headers/libraries explicitly to avoid SDK/Homebrew iconv mismatches. |
| Boost | Homebrew 1.92.0_1, config `/opt/homebrew/opt/boost/lib/cmake/Boost-1.92.0`. graph/chrono libraries confirmed present, graph sampled arm64. Retained ParModelica accounts for this requirement. |
| CURL | Use SDK curl headers and `/usr/lib/libcurl.tbd` in SDK 27.2, both confirmed present. A missing Homebrew curl formula is **not** a missing dependency. Runtime uses the macOS system libcurl. |
| BLAS/LAPACK | Retain LAPACK ON; use Apple's Accelerate implementation (`BLA_VENDOR=Apple`, 32-bit BLAS integers), available through SDK/system libraries. SDK `libblas.tbd` and `liblapack.tbd` exist. This also fits stable's generated macOS link flags `-llapack -lblas`. Configure-time checks must succeed; do not force FOUND variables. [FindBLAS](https://cmake.org/cmake/help/v4.4/module/FindBLAS.html). |
| Bundled libraries | Obtain ANTLR/JAR, GC, libffi, zlib, FMIL/Expat, SUNDIALS, SuiteSparse, CMinpack, CDaskr, LIS, oneTBB, PRIMME and other bundled sources from the pinned 3rdParty commit. Do not separately install their Homebrew equivalents. PRIMME remains at its stable default ON. |
| Present but unused | Homebrew OpenJDK 27.0.1.0.3, GCC/gfortran 16.2.0, libomp 23.1.4 and OpenBLAS 0.3.34. Their presence does not require enabling them. Autoconf 2.73, automake 1.19, bison 3.8.2 and flex 2.6.4_2 are also present; no autoconf regeneration is proposed. |

**Genuinely missing:** none established for this CLI profile. Qt6/OSG and PATH Rust/Cargo are absent but outside this profile. Modelica Standard Library is not supplied by the compiler install; its separate pinned validation stage is below. Dependency versions are the current inventory, not a portable package lock. Record resolved Cellar paths and versions at trial time; stop and revise if they have changed. Dynamic Homebrew opt links must not be treated as permanent pins.

## Full recursive source pins

Remote recursive trees were not truncated. The three nested submodules below have no further gitlinks; neither do compiler 3rdParty or bootstrapping. Initialize exactly the recorded gitlinks, without `--remote`.

| Path | Commit |
|---|---|
| OpenModelica | `4f2b2b1d9475214ff7fdcf234133226e426c3fb9` |
| OMCompiler/3rdParty | `dfc66f9ee9ab081c79a33bcb208e3b307f48f16f` |
| OMCompiler/Compiler/boot/bomc | `65b9723845221cff46bc3e1b8a7313bdd0598cb3` |
| OMOptim | `87f72d594906dac0597591c938f2008fc82160de` |
| OMOptim/common | `08a01802db5ba5edb540383c46718b89ff229ef2` |
| OMSens_Qt | `bd321e3e09a91748cf197bdaa571f571734a30e8` |
| OMSens_Qt/common | `6e6d4fd78c74da79ef079ee412d5325eb3b60166` |
| OMSimulator | `81bd489c4cd190397182b8c4892cc3f02f9353d4` |
| OMSimulator/3rdParty | `d688271c317d4093620076e9d5a1a4030d036446` |

GUI submodules are pinned/recorded for complete provenance, but will not build. Source evidence: [root tree](https://api.github.com/repos/OpenModelica/OpenModelica/git/trees/4f2b2b1d9475214ff7fdcf234133226e426c3fb9?recursive=1), [.gitmodules](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/.gitmodules), and the pinned child trees referenced by those gitlinks.

## Proposed commands — environment and fresh workspace

Run from this project folder in a **new Bash session**. Exports are session-local. First verify `~/Developer` and the intended root are local unsynced paths, with no symlink into Dropbox/iCloud/network storage; stop if not. The commands create a new profile and refuse to reuse it. No broad clean/reset is included.

```bash
set -euo pipefail
export OM_PROJECT="$PWD"
test -f "$OM_PROJECT/models/Decay.mo"
export OM_ROOT="$HOME/Developer/om-macos-build"
export OM_TRIAL="$OM_ROOT/trial-cli-v1.27.2-r1"
export OM_SRC="$OM_TRIAL/source/OpenModelica"
export OM_BUILD="$OM_TRIAL/build-cli"
export OM_INSTALL="$OM_TRIAL/install-cli"
export OM_LOG="$OM_TRIAL/logs"
export OM_REV=4f2b2b1d9475214ff7fdcf234133226e426c3fb9

export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
export SDKROOT="$DEVELOPER_DIR/Platforms/MacOSX.platform/Developer/SDKs/MacOSX27.2.sdk"
export MACOSX_DEPLOYMENT_TARGET=27.0
export JAVA_HOME=/Library/Java/JavaVirtualMachines/amazon-corretto-11.jdk/Contents/Home
export PATH="$JAVA_HOME/bin:/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:/opt/homebrew/sbin:/usr/bin:/bin:/usr/sbin:/sbin"
export CC=/usr/bin/clang
export CXX=/usr/bin/clang++
export HOMEBREW_NO_AUTO_UPDATE=1
export HOMEBREW_NO_ANALYTICS=1
unset CFLAGS CXXFLAGS CPPFLAGS LDFLAGS CPATH C_INCLUDE_PATH CPLUS_INCLUDE_PATH
unset LIBRARY_PATH DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH
unset CMAKE_PREFIX_PATH CMAKE_TOOLCHAIN_FILE CONDA_PREFIX PKG_CONFIG_PATH
export PKG_CONFIG_LIBDIR=/opt/homebrew/lib/pkgconfig:/opt/homebrew/share/pkgconfig
test "$(uname -m)" = arm64
test -d "$SDKROOT"
test "$(xcrun --sdk macosx --show-sdk-version)" = 27.2
test -x "$JAVA_HOME/bin/java"
test -f /opt/homebrew/opt/boost/lib/cmake/Boost-1.92.0/BoostConfig.cmake

mkdir -p "$OM_ROOT"
test ! -e "$OM_TRIAL"
mkdir "$OM_TRIAL"
mkdir -p "$OM_TRIAL/source" "$OM_LOG" "$OM_TRIAL/cache/ccache" "$OM_TRIAL/tmp"
export CCACHE_DIR="$OM_TRIAL/cache/ccache"
export XDG_CACHE_HOME="$OM_TRIAL/cache"
export TMPDIR="$OM_TRIAL/tmp/"
{
  sw_vers
  uname -m
  df -h "$OM_ROOT"
  xcodebuild -version
  xcrun clang --version
  cmake --version
  ninja --version
  make --version
  ccache --version
  "$JAVA_HOME/bin/java" -version
  "$JAVA_HOME/bin/javac" -version
  brew --prefix
  brew list --formula --versions
  /usr/bin/python3 -c 'import os; print("\n".join(os.path.realpath("/opt/homebrew/opt/"+p) for p in ("cmake","ninja","make","ccache","boost","gettext","libiconv")))'
} > "$OM_LOG/toolchain.txt" 2>&1
cat "$OM_LOG/toolchain.txt"
```

**Gate:** compare this log with the dependency table/preflight. Stop on drift, insufficient space, an unexpected architecture, missing SDK/JDK or synced workspace. No package-manager repair is implicit.

## Proposed commands — pinned checkout and local scope patch

```bash
git clone --no-checkout --single-branch --branch v1.27.2 \
  https://github.com/OpenModelica/OpenModelica.git "$OM_SRC"
test "$(git -C "$OM_SRC" rev-parse 'v1.27.2^{commit}')" = "$OM_REV"
git -C "$OM_SRC" checkout --detach "$OM_REV"
git -C "$OM_SRC" submodule update --init --recursive
git -C "$OM_SRC" submodule status --recursive > "$OM_LOG/submodule-status.txt"
if /usr/bin/grep -Eq '^[-+U]' "$OM_LOG/submodule-status.txt"; then
  echo 'Submodule checkout mismatch; stop.' >&2
  exit 1
fi
git -C "$OM_SRC" submodule --quiet foreach --recursive \
  'printf "%s %s\n" "$displaypath" "$(git rev-parse HEAD)"' \
  | LC_ALL=C sort > "$OM_LOG/submodules.actual"
cat > "$OM_LOG/submodules.expected" <<'PINS'
OMCompiler/3rdParty dfc66f9ee9ab081c79a33bcb208e3b307f48f16f
OMCompiler/Compiler/boot/bomc 65b9723845221cff46bc3e1b8a7313bdd0598cb3
OMOptim 87f72d594906dac0597591c938f2008fc82160de
OMOptim/common 08a01802db5ba5edb540383c46718b89ff229ef2
OMSens_Qt bd321e3e09a91748cf197bdaa571f571734a30e8
OMSens_Qt/common 6e6d4fd78c74da79ef079ee412d5325eb3b60166
OMSimulator 81bd489c4cd190397182b8c4892cc3f02f9353d4
OMSimulator/3rdParty d688271c317d4093620076e9d5a1a4030d036446
PINS
LC_ALL=C sort -o "$OM_LOG/submodules.expected" "$OM_LOG/submodules.expected"
diff -u "$OM_LOG/submodules.expected" "$OM_LOG/submodules.actual"
git -C "$OM_SRC" diff --exit-code
git -C "$OM_SRC" submodule --quiet foreach --recursive 'git diff --exit-code'
git -C "$OM_SRC" rev-parse HEAD > "$OM_LOG/source-revision.txt"

# Deliberate local build-system change; fail if the expected source is different.
/usr/bin/python3 - <<'PY'
import os
from pathlib import Path
p = Path(os.environ['OM_SRC']) / 'OMCompiler/SimulationRuntime/CMakeLists.txt'
s = p.read_text()
old = 'omc_add_subdirectory(OMSICpp)\n'
new = 'if(OM_OMC_ENABLE_CPP_RUNTIME)\n  omc_add_subdirectory(OMSICpp)\nendif()\n'
assert s.count(old) == 1, 'Unexpected OMSICpp source; stop and review'
p.write_text(s.replace(old, new))
PY
git -C "$OM_SRC" diff --check
git -C "$OM_SRC" diff -- OMCompiler/SimulationRuntime/CMakeLists.txt \
  > "$OM_LOG/disable-omsicpp.patch"
shasum -a 256 "$OM_LOG/disable-omsicpp.patch" > "$OM_LOG/patch.sha256"
cat "$OM_LOG/disable-omsicpp.patch"
```

Review the resulting single guard before proceeding. Its basis is [stable parent source](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/OMCompiler/SimulationRuntime/CMakeLists.txt) and [unconditional integrated OMSICpp build](https://github.com/OpenModelica/OpenModelica/blob/v1.27.2/OMCompiler/SimulationRuntime/OMSICpp/cmake_integrated.cmake). No community patch, signing change or WebEngine sandbox change is included. This guard has not been compiled here. “C++ runtime disabled” does not mean the compiler or its required libraries contain no C++.

## Proposed commands — configure, inspect, build, install

Use Ninja, Release, four jobs initially. Keep PRIMME and LAPACK at stable defaults. Disable OpenMP discovery to avoid the stable Jacobian path and OpenCL discovery to exclude optional ParModelica OpenCL runtime work. These are additional conservative profile choices.

```bash
test ! -e "$OM_BUILD"
test ! -e "$OM_INSTALL"
cmake -S "$OM_SRC" -B "$OM_BUILD" -G Ninja \
  -DCMAKE_MAKE_PROGRAM:FILEPATH=/opt/homebrew/bin/ninja \
  -DCMAKE_BUILD_TYPE:STRING=Release \
  -DCMAKE_C_COMPILER:FILEPATH=/usr/bin/clang \
  -DCMAKE_CXX_COMPILER:FILEPATH=/usr/bin/clang++ \
  -DCMAKE_OSX_ARCHITECTURES:STRING=arm64 \
  -DCMAKE_OSX_SYSROOT:PATH="$SDKROOT" \
  -DCMAKE_OSX_DEPLOYMENT_TARGET:STRING=27.0 \
  -DCMAKE_INSTALL_PREFIX:PATH="$OM_INSTALL" \
  -DCMAKE_INSTALL_LIBDIR:PATH=lib \
  -DCMAKE_PREFIX_PATH:PATH=/opt/homebrew \
  -DCMAKE_FIND_PACKAGE_PREFER_CONFIG:BOOL=ON \
  -DBoost_DIR:PATH=/opt/homebrew/opt/boost/lib/cmake/Boost-1.92.0 \
  -DJava_JAVA_EXECUTABLE:FILEPATH="$JAVA_HOME/bin/java" \
  -DIntl_INCLUDE_DIR:PATH=/opt/homebrew/opt/gettext/include \
  -DIntl_LIBRARY:FILEPATH=/opt/homebrew/opt/gettext/lib/libintl.dylib \
  -DIconv_INCLUDE_DIR:PATH=/opt/homebrew/opt/libiconv/include \
  -DIconv_LIBRARY:FILEPATH=/opt/homebrew/opt/libiconv/lib/libiconv.dylib \
  -DCURL_INCLUDE_DIR:PATH="$SDKROOT/usr/include" \
  -DCURL_LIBRARY:FILEPATH="$SDKROOT/usr/lib/libcurl.tbd" \
  -DBLA_VENDOR:STRING=Apple \
  -DBLA_SIZEOF_INTEGER:STRING=4 \
  -DOM_ENABLE_GUI_CLIENTS:BOOL=OFF \
  -DOM_OMC_ENABLE_FORTRAN:BOOL=OFF \
  -DOM_OMC_ENABLE_OPTIMIZATION:BOOL=OFF \
  -DOM_OMC_ENABLE_MOO:BOOL=OFF \
  -DOM_OMC_ENABLE_COLPACK:BOOL=OFF \
  -DOM_OMC_ENABLE_CPP_RUNTIME:BOOL=OFF \
  -DOM_USE_CCACHE:BOOL=ON \
  -DCMAKE_DISABLE_FIND_PACKAGE_OpenMP:BOOL=TRUE \
  -DCMAKE_DISABLE_FIND_PACKAGE_OpenCL:BOOL=TRUE \
  2>&1 | tee "$OM_LOG/configure.txt"
cp "$OM_BUILD/CMakeCache.txt" "$OM_LOG/CMakeCache.txt"
cmake -N -LA "$OM_BUILD" > "$OM_LOG/cache-readable.txt"
ninja -C "$OM_BUILD" -t targets all > "$OM_LOG/targets.txt"
```

**Mandatory gate before compilation:** configure must exit zero. Inspect the complete log/cache, including any unused-variable warning; all supplied switches must be recognized. Verify all six feature switches OFF, Release/arm64/SDK/JDK/install prefix, actual AppleClang compilers and ccache. Confirm Boost config/graph/chrono, CURL, Intl, matched iconv and functional Apple BLAS/LAPACK discovery; no Intel/MacPorts/conda paths. Confirm there are no OMSICpp, main cpp-runtime, GUI, ColPack, MOO or optimization build targets. OpenMP must not be enabled in generated config/compile flags. Inspect any legacy-library policy warning individually; do not hide warnings or add blanket compatibility overrides. A missing optional component notice is not automatically a failure, but every REQUIRED dependency must resolve.

```bash
cmake --build "$OM_BUILD" --parallel 4 2>&1 | tee "$OM_LOG/build.txt"
cmake --install "$OM_BUILD" 2>&1 | tee "$OM_LOG/install.txt"
cp "$OM_BUILD/install_manifest.txt" "$OM_LOG/install_manifest.txt"
git -C "$OM_SRC" status --short > "$OM_LOG/source-status-after-build.txt"
git -C "$OM_SRC" diff > "$OM_LOG/source-diff-after-build.patch"
git -C "$OM_SRC" submodule status --recursive > "$OM_LOG/submodules-after-build.txt"
export OPENMODELICAHOME="$OM_INSTALL"
export PATH="$OM_INSTALL/bin:$PATH"
file "$OM_INSTALL/bin/omc" | tee "$OM_LOG/omc-file.txt"
lipo -archs "$OM_INSTALL/bin/omc" | tee "$OM_LOG/omc-architecture.txt"
otool -L "$OM_INSTALL/bin/omc" | tee "$OM_LOG/omc-linked.txt"
"$OM_INSTALL/bin/omc" --version 2>&1 | tee "$OM_LOG/omc-version.txt"
```

The upstream CMake build generates some files inside the source tree; preserve and record them. Distinguish the deliberate guard from generated changes. The version banner alone will not identify the local patch; retain the diff and hash. Successful install is not successful simulation. No full-suite claim follows from these checks.

## Proposed commands — numerical C-runtime acceptance

Use a fresh directory; no MSL or package downloads are needed for Decay. The existing MAT smoke script is retained as a reference; the proposed CSV variant below provides an independent numeric assertion and retains compiler/runtime messages.

```bash
export OM_SMOKE="$OM_TRIAL/validation/decay"
mkdir -p "$OM_SMOKE"
cp "$OM_PROJECT/models/Decay.mo" "$OM_SMOKE/Decay.mo"
cp "$OM_PROJECT/models/smoke.mos" "$OM_SMOKE/reference-smoke.mos"
shasum -a 256 "$OM_SMOKE/Decay.mo" > "$OM_LOG/smoke-input.sha256"
cat > "$OM_SMOKE/validate.mos" <<'MOS'
getVersion();
setCommandLineOptions("--simCodeTarget=C");
setCCompiler("/usr/bin/clang");
setCXXCompiler("/usr/bin/clang++");
loadFile("Decay.mo");
getErrorString();
simulate(Decay, stopTime=1.0, tolerance=1e-8, numberOfIntervals=100, outputFormat="csv");
getErrorString();
MOS
(
  cd "$OM_SMOKE"
  "$OM_INSTALL/bin/omc" validate.mos 2>&1 | tee "$OM_LOG/decay.txt"
  test -s Decay_res.csv
  test -x Decay
  file Decay
  lipo -archs Decay
  otool -L Decay
  /usr/bin/python3 - <<'PY'
import csv, math
with open('Decay_res.csv', newline='') as f:
    rows = list(csv.DictReader(f))
assert rows, 'No result rows'
t, x = float(rows[-1]['time']), float(rows[-1]['x'])
assert math.isfinite(x) and abs(t-1.0) < 1e-9, (t, x)
assert abs(x-math.exp(-1.0)) < 1e-4, x
print('PASS Decay: t=', t, 'x=', x, 'abs_error=', abs(x-math.exp(-1.0)))
PY
) 2>&1 | tee "$OM_LOG/decay-acceptance.txt"
```

Require no load/translation/compilation/runtime errors, successful simulator termination, native arm64 `omc` **and** simulator, and the numeric PASS. Review simulator and omc non-system dylib dependencies recursively with `otool -L`/`file -L` as needed, including installed runtime dylibs and Homebrew dependencies. Universal libraries containing arm64 are acceptable; x86_64-only libraries are not. No `DYLD_LIBRARY_PATH` workaround is proposed.

## Proposed commands — separate pinned MSL example acceptance

Only after the core smoke passes, and within later authorization covering library retrieval and simulation. This uses a separate source checkout under the same unsynced trial, with no `installPackage`, global library registration or package-manager changes. MSL 4.0.0 is a fixed baseline for validation, not a claim about the latest release. Its [tag object](https://api.github.com/repos/modelica/ModelicaStandardLibrary/git/tags/f1138440e53ccfe3ab203fe584718f1081667dd6) resolves to the commit below; the [ChuaCircuit source](https://github.com/modelica/ModelicaStandardLibrary/blob/6626538a236a34a390655b55d5e8c906bfe31772/Modelica/Electrical/Analog/Examples/ChuaCircuit.mo) was inspected remotely.

```bash
export OM_MSL="$OM_TRIAL/source/MSL-4.0.0"
git clone --no-checkout --single-branch --branch v4.0.0 \
  https://github.com/modelica/ModelicaStandardLibrary.git "$OM_MSL"
test "$(git -C "$OM_MSL" rev-parse 'v4.0.0^{commit}')" = 6626538a236a34a390655b55d5e8c906bfe31772
git -C "$OM_MSL" checkout --detach 6626538a236a34a390655b55d5e8c906bfe31772
git -C "$OM_MSL" rev-parse HEAD > "$OM_LOG/msl-revision.txt"
export OPENMODELICALIBRARY="$OM_MSL:$OM_INSTALL/lib/omlibrary"
mkdir -p "$OM_TRIAL/validation/msl"
cat > "$OM_TRIAL/validation/msl/validate-msl.mos" <<'MOS'
setCommandLineOptions("--simCodeTarget=C");
setCCompiler("/usr/bin/clang");
setCXXCompiler("/usr/bin/clang++");
loadModel(Modelica, {"4.0.0"}, requireExactVersion=true);
getVersion(Modelica);
getSourceFile(Modelica);
getErrorString();
simulate(Modelica.Electrical.Analog.Examples.ChuaCircuit, stopTime=100.0, numberOfIntervals=1000, tolerance=1e-6, outputFormat="csv", fileNamePrefix="Chua");
getErrorString();
MOS
(
  cd "$OM_TRIAL/validation/msl"
  "$OM_INSTALL/bin/omc" validate-msl.mos 2>&1 | tee "$OM_LOG/msl.txt"
  test -s Chua_res.csv
  lipo -archs Chua
  otool -L Chua
  /usr/bin/python3 - <<'PY'
import csv, math
with open('Chua_res.csv', newline='') as f:
    rows = list(csv.DictReader(f))
assert rows and abs(float(rows[-1]['time'])-100.0) < 1e-8
assert all(math.isfinite(float(row[k])) for row in rows for k in ('time','C1.v','C2.v','L.i'))
print('PASS MSL example: reached t=100 with finite state trajectories')
PY
) 2>&1 | tee "$OM_LOG/msl-acceptance.txt"
```

Require loadModel true, reported version exactly 4.0.0, getSourceFile under `OM_MSL`, no compilation/runtime errors, native simulator and finite output through the requested final time. This is a functionality check, not a numerical reference validation of the chaotic circuit. Decay supplies the analytic numeric check. Do not mark full MSL coverage from one example.

## Stop conditions and retained evidence

Stop on any failed command, dependency drift, unused recipe option, unexpected target, architecture mismatch, configure/link/header error, failed bootstrap, or failed simulation/numeric assertion. Preserve logs and diagnose the first error; do not install packages, upgrade, reset source, lower policy checks, disable WebEngine isolation, or apply historical patches automatically. Use a new `r2` source/build/install profile for toolchain/source/profile changes. A compatibility problem found during the trial may require a separately reviewed patch or revision choice.

Retain this recipe, resolved tool/dependency versions and paths, SDK/compiler versions, source and recursive submodule manifest, patch/hash, CMakeCache, compile_commands.json, install manifest, command logs/exit outcomes, architectures/link audit and validation inputs/results outside Dropbox. Copy only compact, redacted evidence back to `results/`/`logs/`.

**Starting status:** no demonstrated dependency or hardware blocker. The deliberate OMSICpp guard and configure-review gate are necessary for the exact requested profile. Upstream/macOS 27/Clang 21/CMake 4.4.5 compatibility remains an empirical question. The trial remains unexecuted pending a later instruction to start it.
