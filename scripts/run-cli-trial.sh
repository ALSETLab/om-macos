#!/bin/bash
# Authorized staged CLI trial. Execute one explicit stage at a time.
# No dependency installation, shell-startup edits, or cleanup/reset commands.
set -euo pipefail
stage=${1:?Usage: run-cli-trial.sh inventory|checkout|patch|configure|build|install|smoke|msl}
om_project="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
om_root="${OM_BUILD_ROOT:-$HOME/Developer/om-macos-build}"
om_attempt="cli-v1.27.2-apple-03"
om_src="$om_root/source-v1.27.2"
om_build="$om_root/build-$om_attempt"
om_install="$om_root/install-$om_attempt"
om_logs="$om_root/logs/$om_attempt"
om_test="$om_root/test-$om_attempt"
om_commit="4f2b2b1d9475214ff7fdcf234133226e426c3fb9"
export DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer"
export JAVA_HOME="${OM_JAVA_HOME:-/Library/Java/JavaVirtualMachines/amazon-corretto-11.jdk/Contents/Home}"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
export MACOSX_DEPLOYMENT_TARGET=27.2
export CC=/usr/bin/clang
export CXX=/usr/bin/clang++
export PATH="/opt/homebrew/opt/make/libexec/gnubin:$JAVA_HOME/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ANALYTICS=1
export CCACHE_DIR="$om_root/cache/ccache"
unset CPATH C_INCLUDE_PATH CPLUS_INCLUDE_PATH LIBRARY_PATH DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH
unset CFLAGS CXXFLAGS CPPFLAGS LDFLAGS CMAKE_PREFIX_PATH CMAKE_TOOLCHAIN_FILE
unset PKG_CONFIG_PATH PKG_CONFIG_LIBDIR CONDA_PREFIX OPENMODELICAHOME MODELICAPATH OPENMODELICALIBRARY
record_exit() {
  local status=$?
  if [ -d "$om_logs" ]; then
    printf '%s\n' "$status" > "$om_logs/stage-$stage.exit"
  fi
  exit "$status"
}
trap record_exit EXIT
case "$stage" in
inventory)
set -euo pipefail
om_project="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
om_root="${OM_BUILD_ROOT:-$HOME/Developer/om-macos-build}"
om_attempt="cli-v1.27.2-apple-03"
om_src="$om_root/source-v1.27.2"
om_build="$om_root/build-$om_attempt"
om_install="$om_root/install-$om_attempt"
om_logs="$om_root/logs/$om_attempt"
om_test="$om_root/test-$om_attempt"
om_commit="4f2b2b1d9475214ff7fdcf234133226e426c3fb9"

test ! -L "$HOME/Developer"
test ! -L "$om_root"
for om_path in "$om_src" "$om_build" "$om_install" "$om_logs" "$om_test"; do
  if [ -e "$om_path" ] || [ -L "$om_path" ]; then
    printf 'Stop: existing path %s\n' "$om_path" >&2
    exit 1
  fi
done
test "$(uname -m)" = arm64

export DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer"
export JAVA_HOME="${OM_JAVA_HOME:-/Library/Java/JavaVirtualMachines/amazon-corretto-11.jdk/Contents/Home}"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
export MACOSX_DEPLOYMENT_TARGET=27.2
export CC=/usr/bin/clang
export CXX=/usr/bin/clang++
export PATH="/opt/homebrew/opt/make/libexec/gnubin:$JAVA_HOME/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export HOMEBREW_NO_AUTO_UPDATE=1
export HOMEBREW_NO_ANALYTICS=1
export CCACHE_DIR="$om_root/cache/ccache"
unset CPATH C_INCLUDE_PATH CPLUS_INCLUDE_PATH LIBRARY_PATH DYLD_LIBRARY_PATH
unset CFLAGS CXXFLAGS CPPFLAGS LDFLAGS CMAKE_PREFIX_PATH CMAKE_TOOLCHAIN_FILE
unset PKG_CONFIG_PATH PKG_CONFIG_LIBDIR CONDA_PREFIX OPENMODELICAHOME MODELICAPATH

test -x "$JAVA_HOME/bin/java"
test -f "$SDKROOT/usr/include/iconv.h"
test -f "$SDKROOT/usr/lib/libiconv.tbd"
test -f "$SDKROOT/usr/include/curl/curl.h"
test -f "$SDKROOT/usr/lib/libcurl.tbd"
test -f /opt/homebrew/opt/gettext/include/libintl.h
test -f /opt/homebrew/opt/gettext/lib/libintl.dylib
test -f /opt/homebrew/opt/boost/lib/cmake/Boost-1.92.0/BoostConfig.cmake
test -f /opt/homebrew/opt/boost/lib/libboost_graph.dylib
test -f /opt/homebrew/opt/boost/lib/libboost_chrono.dylib
mkdir -p "$om_logs" "$CCACHE_DIR"

bash "$om_project/scripts/macos-preflight.sh" > "$om_logs/preflight.txt" 2>&1
brew list --formula --versions > "$om_logs/formula-versions.txt"
xcodebuild -version > "$om_logs/xcode-version.txt"
xcrun --sdk macosx --show-sdk-path > "$om_logs/sdk-path.txt"
"$JAVA_HOME/bin/java" -version > "$om_logs/java-version.txt" 2>&1
cat "$om_logs/preflight.txt"
;;
checkout)
git clone --no-checkout --branch v1.27.2 \
  https://github.com/OpenModelica/OpenModelica.git "$om_src"
test "$(git -C "$om_src" rev-parse 'v1.27.2^{commit}')" = "$om_commit"
git -C "$om_src" checkout --detach "$om_commit"
git -C "$om_src" submodule update --init --recursive --jobs 4
git -C "$om_src" submodule status --recursive > "$om_logs/submodules.txt"
git -C "$om_src" status --porcelain=v1 > "$om_logs/source-status-before.txt"
python3 - "$om_src" "$om_project/research/SOURCE-PINS-v1.27.2.json" <<'PY'
import json
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
pins = json.loads(Path(sys.argv[2]).read_text())
def git(path, *args):
    return subprocess.check_output(
        ["git", "-C", str(path), *args], text=True
    ).strip()

if git(root, "rev-parse", "HEAD") != pins["commit"]:
    raise SystemExit("Root commit mismatch")
status = subprocess.check_output(
    ["git", "-C", str(root), "submodule", "status", "--recursive"], text=True
).splitlines()
if any(not line.startswith(" ") for line in status):
    raise SystemExit("Uninitialized, conflicted or mismatched submodule")
actual_paths = {line[1:].split()[1] for line in status}
expected_paths = {entry["path"] for entry in pins["submodules"]}
if actual_paths != expected_paths:
    raise SystemExit("Recursive submodule set differs from recorded manifest")
for entry in pins["submodules"]:
    path = root / entry["path"]
    if git(path, "rev-parse", "HEAD") != entry["commit"]:
        raise SystemExit("Submodule pin mismatch: " + entry["path"])
    if git(path, "status", "--porcelain=v1"):
        raise SystemExit("Submodule is not clean: " + entry["path"])
if git(root, "status", "--porcelain=v1"):
    raise SystemExit("Root checkout is not clean")
print("Verified root and all eight recursive submodule pins; checkout clean.")
PY
;;
verify)
git -C "$om_src" submodule status --recursive > "$om_logs/submodules.txt"
git -C "$om_src" status --porcelain=v1 > "$om_logs/source-status-before.txt"
python3 - "$om_src" "$om_project/research/SOURCE-PINS-v1.27.2.json" <<'PY'
import json
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
pins = json.loads(Path(sys.argv[2]).read_text())
def git(path, *args):
    return subprocess.check_output(
        ["git", "-C", str(path), *args], text=True
    ).strip()

if git(root, "rev-parse", "HEAD") != pins["commit"]:
    raise SystemExit("Root commit mismatch")
status = subprocess.check_output(
    ["git", "-C", str(root), "submodule", "status", "--recursive"], text=True
).splitlines()
if any(not line.startswith(" ") for line in status):
    raise SystemExit("Uninitialized, conflicted or mismatched submodule")
actual_paths = {line[1:].split()[1] for line in status}
expected_paths = {entry["path"] for entry in pins["submodules"]}
if actual_paths != expected_paths:
    raise SystemExit("Recursive submodule set differs from recorded manifest")
for entry in pins["submodules"]:
    path = root / entry["path"]
    if git(path, "rev-parse", "HEAD") != entry["commit"]:
        raise SystemExit("Submodule pin mismatch: " + entry["path"])
    if git(path, "status", "--porcelain=v1"):
        raise SystemExit("Submodule is not clean: " + entry["path"])
if git(root, "status", "--porcelain=v1"):
    raise SystemExit("Root checkout is not clean")
print("Verified root and all eight recursive submodule pins; checkout clean.")
PY
;;
patch)
# Fresh-checkout reproduction applies the complete accepted patch set.
# During the original trial, the ARM64 and FFI fixes were added by the
# prepare-arm64 and prepare-ffi stages after their failures were diagnosed.
for om_patch in v1.27.2-guard-omsicpp.patch v1.27.2-arm64-target-detection.patch v1.27.2-macos-ffi-rpath.patch; do
  git -C "$om_src" apply --check "$om_project/patches/$om_patch"
  git -C "$om_src" apply "$om_project/patches/$om_patch"
done
git -C "$om_src" diff --check
git -C "$om_src" diff > "$om_logs/source-patches-before-configure.patch"
shasum -a 256 "$om_logs/source-patches-before-configure.patch" > "$om_logs/source-patches.sha256"
;;

prepare-arm64)
test ! -e "$om_logs"
test ! -e "$om_build"
test ! -e "$om_install"
mkdir -p "$om_logs"
cp "$om_root/logs/cli-v1.27.2-apple-01/preflight.txt" "$om_logs/"
cp "$om_root/logs/cli-v1.27.2-apple-01/formula-versions.txt" "$om_logs/"
git -C "$om_src" apply --check "$om_project/patches/v1.27.2-arm64-target-detection.patch"
git -C "$om_src" apply "$om_project/patches/v1.27.2-arm64-target-detection.patch"
git -C "$om_src" diff --check
git -C "$om_src" diff > "$om_logs/source-patches-before-configure.patch"
git -C "$om_src" submodule status --recursive > "$om_logs/submodules.txt"
;;
prepare-ffi|prepare-ffi-retry)
if [ "$stage" = prepare-ffi-retry ]; then
  test "$(cat "$om_logs/stage-prepare-ffi.exit")" = 128
  test ! -e "$om_logs/source-patches-before-configure.patch"
else
  test ! -e "$om_logs"
fi
test ! -e "$om_build"
test ! -e "$om_install"
mkdir -p "$om_logs"
cp "$om_root/logs/cli-v1.27.2-apple-02/preflight.txt" "$om_logs/"
cp "$om_root/logs/cli-v1.27.2-apple-02/formula-versions.txt" "$om_logs/"
git -C "$om_src" apply --check "$om_project/patches/v1.27.2-macos-ffi-rpath.patch"
git -C "$om_src" apply "$om_project/patches/v1.27.2-macos-ffi-rpath.patch"
git -C "$om_src" diff --check
git -C "$om_src" diff > "$om_logs/source-patches-before-configure.patch"
shasum -a 256 "$om_logs/source-patches-before-configure.patch" > "$om_logs/source-patches.sha256"
git -C "$om_src" submodule status --recursive > "$om_logs/submodules.txt"
;;
configure)
cmake -S "$om_src" -B "$om_build" -G Ninja \
  -DCMAKE_MAKE_PROGRAM:FILEPATH=/opt/homebrew/opt/ninja/bin/ninja \
  -DCMAKE_BUILD_TYPE:STRING=Release \
  -DCMAKE_C_COMPILER:FILEPATH=/usr/bin/clang \
  -DCMAKE_CXX_COMPILER:FILEPATH=/usr/bin/clang++ \
  -DCMAKE_OSX_ARCHITECTURES:STRING=arm64 \
  -DCMAKE_OSX_SYSROOT:PATH="$SDKROOT" \
  -DCMAKE_OSX_DEPLOYMENT_TARGET:STRING=27.2 \
  -DCMAKE_INSTALL_PREFIX:PATH="$om_install" \
  '-DCMAKE_PREFIX_PATH:STRING=/opt/homebrew/opt/gettext;/opt/homebrew/opt/boost' \
  '-DCMAKE_IGNORE_PREFIX_PATH:STRING=/usr/local;/opt/local;/opt/homebrew/opt/libiconv;/opt/homebrew/Cellar/libiconv' \
  -DCMAKE_FIND_PACKAGE_PREFER_CONFIG:BOOL=ON \
  -DBoost_DIR:PATH=/opt/homebrew/opt/boost/lib/cmake/Boost-1.92.0 \
  -DJava_JAVA_EXECUTABLE:FILEPATH="$JAVA_HOME/bin/java" \
  -DIntl_INCLUDE_DIR:PATH=/opt/homebrew/opt/gettext/include \
  -DIntl_LIBRARY:FILEPATH=/opt/homebrew/opt/gettext/lib/libintl.dylib \
  -DIconv_INCLUDE_DIR:PATH="$SDKROOT/usr/include" \
  -DIconv_LIBRARY:FILEPATH="$SDKROOT/usr/lib/libiconv.tbd" \
  -DCURL_NO_CURL_CMAKE:BOOL=ON \
  -DCURL_INCLUDE_DIR:PATH="$SDKROOT/usr/include" \
  -DCURL_LIBRARY:FILEPATH="$SDKROOT/usr/lib/libcurl.tbd" \
  -DBLA_VENDOR:STRING=Apple \
  -DBLA_SIZEOF_INTEGER:STRING=4 \
  -DCMAKE_DISABLE_FIND_PACKAGE_OpenMP:BOOL=TRUE \
  -DCMAKE_DISABLE_FIND_PACKAGE_OpenCL:BOOL=TRUE \
  -DOM_USE_CCACHE:BOOL=ON \
  -DCCACHE_PROGRAM:FILEPATH=/opt/homebrew/bin/ccache \
  -DOM_ENABLE_GUI_CLIENTS:BOOL=OFF \
  -DOM_ENABLE_ENCRYPTION:BOOL=OFF \
  -DOM_OMC_ENABLE_FORTRAN:BOOL=OFF \
  -DOM_OMC_ENABLE_MOO:BOOL=OFF \
  -DOM_OMC_ENABLE_OPTIMIZATION:BOOL=OFF \
  -DOM_OMC_ENABLE_PRIMME:BOOL=OFF \
  -DOM_OMC_ENABLE_COLPACK:BOOL=OFF \
  -DOM_OMC_ENABLE_CPP_RUNTIME:BOOL=OFF \
  -DOM_OMC_USE_LAPACK:BOOL=ON \
  2>&1 | tee "$om_logs/configure.log"
cp "$om_build/CMakeCache.txt" "$om_logs/CMakeCache.after-configure.txt"
;;
finish)
# Configuration is reviewed before invoking this sequential completion stage.
test "$(cat "$om_logs/stage-configure.exit")" = 0
for om_next in build install smoke msl; do
  /bin/bash "$om_project/scripts/run-cli-trial.sh" "$om_next"
done
;;
build)
/usr/bin/time -l cmake --build "$om_build" --parallel 4 \
  2>&1 | tee "$om_logs/build.log"
;;
install)
cmake --install "$om_build" 2>&1 | tee "$om_logs/install.log"
file -L "$om_install/bin/omc" > "$om_logs/omc-file.txt"
lipo -archs "$om_install/bin/omc" > "$om_logs/omc-architectures.txt"
otool -L "$om_install/bin/omc" > "$om_logs/omc-links.txt"
"$om_install/bin/omc" --version 2>&1 | tee "$om_logs/omc-version.txt"
git -C "$om_src" status --porcelain=v1 > "$om_logs/source-status-after.txt"
git -C "$om_src" submodule status --recursive > "$om_logs/submodules-after.txt"
;;

smoke|smoke-clean|smoke-check)
if [ "$stage" = smoke-clean ]; then
  om_test="$om_root/test-$om_attempt-clean"
  test ! -e "$om_test"
  cp "$om_logs/smoke.log" "$om_logs/smoke-first-script-error.log"
fi
test -x "$om_install/bin/omc"
if [ "$stage" = smoke-check ]; then
  om_test="$om_root/test-$om_attempt-clean"
else
test ! -e "$om_test"
mkdir "$om_test"
cp "$om_project/models/Decay.mo" "$om_project/models/validate-decay.mos" "$om_test/"
(
  cd "$om_test"
  "$om_install/bin/omc" validate-decay.mos 2>&1 | tee "$om_logs/smoke.log"
)
fi
if /usr/bin/grep -En 'Error:|Error occurred|LOG_ASSERT' "$om_logs/smoke.log"; then
  exit 1
fi
/usr/bin/grep -q 'LOG_SUCCESS.*The simulation finished successfully' "$om_logs/smoke.log"
test -s "$om_test/Decay_res.csv"
test -x "$om_test/Decay"
file -L "$om_test/Decay" | tee "$om_logs/simulator-file.txt"
lipo -archs "$om_test/Decay" | tee "$om_logs/simulator-architectures.txt"
otool -L "$om_test/Decay" > "$om_logs/simulator-links.txt"
python3 "$om_project/scripts/check-numerical-result.py" decay "$om_test/Decay_res.csv" \
  | tee "$om_logs/decay-numerical.json"
;;
msl|msl-clean|msl-explicit)
om_msl="$om_root/MSL-4.0.0"
om_msl_test="$om_root/test-msl-$om_attempt"
if [ "$stage" != msl ]; then
  om_msl_test="$om_root/test-$stage-$om_attempt"
  test ! -e "$om_msl_test"
  cp "$om_logs/msl.log" "$om_logs/msl-before-$stage.log"
else
test ! -e "$om_msl_test"
if [ ! -d "$om_msl/.git" ]; then
test ! -e "$om_msl"
git clone --no-checkout --single-branch --depth 1 --branch v4.0.0 \
  https://github.com/modelica/ModelicaStandardLibrary.git "$om_msl"
test "$(git -C "$om_msl" rev-parse 'v4.0.0^{commit}')" = 6626538a236a34a390655b55d5e8c906bfe31772
git -C "$om_msl" checkout --detach 6626538a236a34a390655b55d5e8c906bfe31772
fi
fi
test "$(git -C "$om_msl" rev-parse HEAD)" = 6626538a236a34a390655b55d5e8c906bfe31772
test -z "$(git -C "$om_msl" status --porcelain=v1)"
git -C "$om_msl" rev-parse HEAD > "$om_logs/msl-revision.txt"
export OPENMODELICALIBRARY="$om_msl:$om_install/lib/omlibrary"
export OM_TRIAL_MSL="$om_msl"
mkdir "$om_msl_test"
cp "$om_project/models/validate-msl.mos" "$om_msl_test/"
(
  cd "$om_msl_test"
  "$om_install/bin/omc" validate-msl.mos 2>&1 | tee "$om_logs/msl.log"
)
if /usr/bin/grep -En 'Error:|Error occurred|LOG_ASSERT' "$om_logs/msl.log"; then
  exit 1
fi
/usr/bin/grep -q 'LOG_SUCCESS.*The simulation finished successfully' "$om_logs/msl.log"
/usr/bin/grep -Fqx '"4.0.0"' "$om_logs/msl.log"
/usr/bin/grep -Fqx "\"$om_msl/Modelica/package.mo\"" "$om_logs/msl.log"
/usr/bin/grep -Fqx "\"$om_msl/ModelicaServices/package.mo\"" "$om_logs/msl.log"
/usr/bin/grep -Fqx "\"$om_msl/Complex.mo\"" "$om_logs/msl.log"
test -s "$om_msl_test/Chua_res.csv"
test -x "$om_msl_test/Chua"
file -L "$om_msl_test/Chua" | tee "$om_logs/msl-simulator-file.txt"
lipo -archs "$om_msl_test/Chua" | tee "$om_logs/msl-simulator-architectures.txt"
otool -L "$om_msl_test/Chua" > "$om_logs/msl-simulator-links.txt"
python3 "$om_project/scripts/check-numerical-result.py" msl "$om_msl_test/Chua_res.csv" \
  | tee "$om_logs/msl-numerical.json"
;;
*) printf "Unknown stage: %s\n" "$stage" >&2; exit 2 ;;
esac
