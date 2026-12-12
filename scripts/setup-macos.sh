#!/bin/bash
# Bash 3.2 compatible. Installs dependencies only; never builds OpenModelica.
set -euo pipefail

setup_die() { printf 'STOP: %s\n' "$*" >&2; exit 1; }
setup_project="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
# This is a trusted, checked-in shell assignment file, not downloaded input.
source "$setup_project/locks/macos-setup.env"
setup_prefix=/opt/homebrew
setup_core="$setup_prefix/Library/Taps/homebrew/homebrew-core"
setup_root="$HOME/Developer/om-macos-setup"
setup_java="$setup_root/java/amazon-corretto-11.jdk/Contents/Home"

setup_host_check() {
  test "$(uname -s)" = Darwin || setup_die 'Run on the target Mac.'
  test "$(uname -m)" = arm64 || setup_die 'Run a native arm64 Terminal, without Rosetta.'
  test "$(id -u)" != 0 || setup_die 'Run as your normal administrator account, without sudo.'
  test "$(sw_vers -productVersion)" = "$OM_SETUP_MACOS" || setup_die "This profile requires macOS $OM_SETUP_MACOS. Do not substitute another OS silently."
  export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
  test -d "$DEVELOPER_DIR" || setup_die 'Install Xcode 27.2 at /Applications/Xcode.app and open it once.'
  test "$(xcodebuild -version | head -n 1)" = "Xcode $OM_SETUP_XCODE" || setup_die 'Wrong Xcode version.'
  xcodebuild -checkFirstLaunchStatus || setup_die 'Open Xcode and finish its license/component setup.'
  test "$(xcrun --sdk macosx --show-sdk-version)" = "$OM_SETUP_SDK" || setup_die 'Wrong macOS SDK.'
}

setup_clean_env() {
  env -i HOME="$HOME" USER="$(id -un)" LOGNAME="$(id -un)" \
    PATH="$setup_prefix/bin:/usr/bin:/bin:/usr/sbin:/sbin" TERM="${TERM:-dumb}" \
    DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer \
    HOMEBREW_NO_ANALYTICS=1 HOMEBREW_NO_AUTO_UPDATE=1 \
    HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK=1 \
    HOMEBREW_NO_ENV_HINTS=1 HOMEBREW_NO_INSTALL_FROM_API=1 \
    HOMEBREW_CACHE="$setup_root/cache" "$@"
}
setup_brew() { setup_clean_env "$setup_prefix/bin/brew" "$@"; }

setup_download() {
  local url="$1" expected="$2" destination="$3" actual
  if test ! -f "$destination"; then
    curl --fail --location --proto '=https' --proto-redir '=https' --retry 3 \
      "$url" --output "$destination.part"
    actual="$(shasum -a 256 "$destination.part" | cut -d ' ' -f 1)"
    test "$actual" = "$expected" || setup_die "Download checksum mismatch: $destination.part"
    mv "$destination.part" "$destination"
  fi
  actual="$(shasum -a 256 "$destination" | cut -d ' ' -f 1)"
  test "$actual" = "$expected" || setup_die "Cached checksum mismatch: $destination"
}

setup_git_check() {
  local directory="$1" expected="$2"
  test "$(git -C "$directory" rev-parse HEAD)" = "$expected" || setup_die "Git pin differs: $directory"
  git -C "$directory" diff --quiet || setup_die "Modified tracked files: $directory"
  git -C "$directory" diff --cached --quiet || setup_die "Staged changes: $directory"
  test -z "$(git -C "$directory" ls-files --others --exclude-standard)" || setup_die "Unexpected untracked files: $directory"
}

setup_formula_check() {
  local group name version actual
  while read -r group name version; do
    case "$group" in ''|'#'*) continue ;; esac
    test "$group" = common || test "$setup_profile" = gui || continue
    actual="$(basename "$(readlink "$setup_prefix/opt/$name")")"
    test "$actual" = "$version" || setup_die "Expected active $name $version; found ${actual:-missing}."
  done < "$setup_project/locks/macos-setup-formulas.txt"
}

setup_java_check() {
  test -x "$setup_java/bin/java" || setup_die 'The isolated Corretto installation is missing.'
  file "$setup_java/bin/java" | grep -q arm64 || setup_die 'Java is not arm64.'
  local version
  version="$("$setup_java/bin/java" -version 2>&1)"
  case "$version" in *Corretto-11.0.22.7.1*) ;; *) setup_die 'Wrong Corretto version.' ;; esac
}

setup_ready_check() {
  setup_git_check "$setup_prefix" "$OM_SETUP_BREW_COMMIT"
  setup_git_check "$setup_core" "$OM_SETUP_CORE_COMMIT"
  setup_formula_check
  setup_java_check
  test -x "$setup_prefix/bin/python3" || setup_die 'Homebrew python3 is not linked.'
  test "$("$setup_prefix/bin/python3" --version)" = 'Python 3.15.2' || setup_die 'Wrong Python version.'
  test -f "$setup_prefix/opt/boost/lib/cmake/Boost-1.92.0/BoostConfig.cmake" || setup_die 'Boost CMake config missing.'
  printf 'Dependency checks passed for %s. No OpenModelica build or GUI acceptance is implied.\n' "$setup_profile"
}

setup_claim_prefix() {
  local fingerprint receipt witness
  fingerprint="$(cat "$setup_project/locks/macos-setup.env" "$setup_project/locks/macos-setup-formulas.txt" | shasum -a 256 | cut -d ' ' -f 1)"
  receipt="$setup_root/managed-prefix.txt"
  witness="$setup_prefix/.git/om-macos-setup-owner"
  test ! -L "$setup_prefix" || setup_die 'Homebrew prefix is a symlink.'
  test ! -L "$receipt" || setup_die 'Homebrew ownership receipt is a symlink.'
  if test -f "$receipt"; then
    test "$(head -n 1 "$receipt")" = "$setup_prefix $fingerprint" || setup_die 'Setup lock changed; preserve this attempt and investigate.'
    test -d "$setup_prefix/.git" && test ! -L "$setup_prefix/.git" &&
      test -f "$witness" && test ! -L "$witness" && cmp -s "$receipt" "$witness" ||
      setup_die 'Completed-install ownership receipt is missing or differs. Preserve this prefix and investigate; legacy or interrupted setup is not adopted automatically.'
    test -x "$setup_prefix/bin/brew" || setup_die 'Managed Homebrew executable is missing; preserve this prefix and investigate.'
  else
    test ! -e "$setup_prefix" || setup_die 'Existing Homebrew detected. Use the fresh test OS; this script will not modify an unmanaged installation.'
    test ! -e "$receipt" && test ! -e "$setup_root/pinned-homebrew.txt" ||
      setup_die 'Setup state exists without a completed-install ownership receipt; preserve this attempt and investigate.'
  fi
}

setup_record_prefix() {
  # Only called after the official installer returns success. Keep a paired,
  # unique receipt inside .git so a later replacement prefix is not adopted.
  local fingerprint receipt witness temporary token
  receipt="$setup_root/managed-prefix.txt"
  witness="$setup_prefix/.git/om-macos-setup-owner"
  test -d "$setup_prefix" && test ! -L "$setup_prefix" &&
    test -d "$setup_prefix/.git" && test ! -L "$setup_prefix/.git" &&
    test -x "$setup_prefix/bin/brew" || setup_die 'Installer did not leave the expected Homebrew layout; preserve this attempt and investigate.'
  test ! -e "$receipt" && test ! -L "$receipt" && test ! -e "$witness" && test ! -L "$witness" ||
    setup_die 'Ownership state appeared during installation; preserve this attempt and investigate.'
  fingerprint="$(cat "$setup_project/locks/macos-setup.env" "$setup_project/locks/macos-setup-formulas.txt" | shasum -a 256 | cut -d ' ' -f 1)"
  token="$(uuidgen)"
  test -n "$token" || setup_die 'Could not create the Homebrew ownership token.'
  temporary="$(mktemp "$setup_root/managed-prefix.XXXXXX")"
  printf '%s %s\n%s\n' "$setup_prefix" "$fingerprint" "$token" > "$temporary"
  cp "$temporary" "$witness"
  mv "$temporary" "$receipt"
}

setup_install() {
  local group name version java_unpack
  local formulas=() closure=()
  setup_claim_prefix
  setup_download "https://raw.githubusercontent.com/Homebrew/install/$OM_SETUP_INSTALLER_COMMIT/install.sh" \
    "$OM_SETUP_INSTALLER_SHA256" "$setup_root/downloads/homebrew-install.sh"
  setup_download "$OM_SETUP_JAVA_URL" "$OM_SETUP_JAVA_SHA256" "$setup_root/downloads/corretto.tar.gz"
  # Downloads may take time; recheck immediately before starting the installer.
  setup_claim_prefix
  if test ! -e "$setup_prefix"; then
    # Official interactive installer: the owner supplies any administrator password.
    setup_clean_env /bin/bash "$setup_root/downloads/homebrew-install.sh" ||
      setup_die 'Homebrew installer did not complete. Preserve any partial prefix and the setup log.'
    setup_record_prefix
  fi
  setup_claim_prefix
  if test ! -f "$setup_root/pinned-homebrew.txt"; then
    test -z "$(find "$setup_prefix/Cellar" -mindepth 1 -maxdepth 1 -print 2>/dev/null)" || setup_die 'Unexpected installed formulas before pinning Homebrew.'
    git -C "$setup_prefix" diff --quiet || setup_die 'Homebrew has local changes.'
    git -C "$setup_prefix" fetch --depth=1 origin "$OM_SETUP_BREW_COMMIT"
    git -C "$setup_prefix" checkout --detach "$OM_SETUP_BREW_COMMIT"
    # The official installer may already have tapped core. Only this managed
    # fresh prefix is changed; no existing user tap is repointed.
    if test ! -d "$setup_core/.git"; then
      git init "$setup_core"
      git -C "$setup_core" remote add origin https://github.com/Homebrew/homebrew-core.git
    fi
    git -C "$setup_core" diff --quiet || setup_die 'Homebrew/core has local changes.'
    git -C "$setup_core" fetch --depth=1 origin "$OM_SETUP_CORE_COMMIT"
    git -C "$setup_core" checkout --detach "$OM_SETUP_CORE_COMMIT"
    setup_git_check "$setup_prefix" "$OM_SETUP_BREW_COMMIT"
    setup_git_check "$setup_core" "$OM_SETUP_CORE_COMMIT"
    printf '%s\n' "$OM_SETUP_CORE_COMMIT" > "$setup_root/pinned-homebrew.txt"
  fi
  setup_git_check "$setup_prefix" "$OM_SETUP_BREW_COMMIT"
  setup_git_check "$setup_core" "$OM_SETUP_CORE_COMMIT"
  while read -r group name version; do
    case "$group" in ''|'#'*) continue ;; esac
    test "$group" = common || test "$setup_profile" = gui || continue
    formulas+=("$name")
  done < "$setup_project/locks/macos-setup-formulas.txt"
  setup_brew config
  setup_brew deps --formula --union "${formulas[@]}" > "$setup_run/dependencies.txt"
  { cat "$setup_run/dependencies.txt"; printf '%s\n' "${formulas[@]}"; } | sort -u > "$setup_run/closure.txt"
  while read -r name; do
    test -z "$name" || closure+=("$name")
  done < "$setup_run/closure.txt"
  setup_brew info --json=v2 "${closure[@]}" > "$setup_run/formulas-before.json"
  setup_brew ruby "$setup_project/scripts/check-setup-bottles.rb" \
    "$setup_run/formulas-before.json" "$setup_project/locks/macos-setup-formulas.txt" \
    "$setup_profile" "$setup_run/closure.txt"
  # Download/check the bottle closure before installing formulas. Brew checks
  # the bottle hashes in the pinned core tree; never fall back to source builds.
  setup_brew fetch --force-bottle "${closure[@]}"
  setup_brew install --force-bottle "${formulas[@]}"
  setup_brew list --versions > "$setup_run/formulas-after.txt"
  setup_formula_check
  if test ! -d "$setup_root/java"; then
    java_unpack="$(mktemp -d "$setup_root/java-unpack.XXXXXX")"
    tar -xzf "$setup_root/downloads/corretto.tar.gz" -C "$java_unpack"
    test -x "$java_unpack/amazon-corretto-11.jdk/Contents/Home/bin/java" || setup_die "Unexpected JDK archive layout; retained at $java_unpack"
    mv "$java_unpack" "$setup_root/java"
  fi
  setup_ready_check
  setup_brew info --json=v2 --installed > "$setup_run/installed-formulas.json"
  setup_brew config > "$setup_run/brew-config.txt"
  sw_vers > "$setup_run/macos.txt"
  xcodebuild -version > "$setup_run/xcode.txt"
  "$setup_java/bin/java" -version > "$setup_run/java.txt" 2>&1
  git -C "$setup_project" rev-parse HEAD > "$setup_run/recipe-commit.txt"
  {
    printf 'export OM_JAVA_HOME=%q\n' "$setup_java"
    printf 'export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer\n'
    printf 'export PATH="/opt/homebrew/bin:$PATH"\n'
    printf 'export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_FROM_API=1\n'
    printf 'export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"\n'
    printf 'export CC=/usr/bin/clang CXX=/usr/bin/clang++\n'
  } > "$setup_root/environment.sh"
  printf '\nSetup complete. Load: source %q\nThen follow docs/BUILD-LOCALLY.md.\n' "$setup_root/environment.sh"
}

setup_main() {
  test "$#" -le 2 || setup_die 'Usage: setup-macos.sh check|install [gui|cli]'
  local mode="${1:-check}"
  setup_profile="${2:-gui}"
  case "$mode" in check|install) ;; *) setup_die 'Usage: setup-macos.sh check|install [gui|cli]' ;; esac
  case "$setup_profile" in gui|cli) ;; *) setup_die 'Profile must be gui or cli.' ;; esac
  export PATH=/usr/bin:/bin:/usr/sbin:/sbin
  unset BASH_ENV ENV CDPATH GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
  setup_host_check
  if test "$mode" = check; then
    setup_ready_check
    return
  fi
  umask 077
  test ! -L "$HOME/Developer" && test ! -L "$setup_root" || setup_die 'Setup directories must not be symlinks.'
  case "$setup_root" in *Dropbox*|*OneDrive*|*CloudStorage*|*'Mobile Documents'*) setup_die 'Use local unsynced storage.' ;; esac
  mkdir -p "$setup_root/downloads" "$setup_root/runs"
  setup_run="$(mktemp -d "$setup_root/runs/run.XXXXXX")"
  exec > >(tee "$setup_run/setup.log") 2>&1
  trap 'code=$?; printf "%s\n" "$code" > "$setup_run/exit-status.txt"' EXIT
  printf 'Setup profile: %s\nLogs: %s\n' "$setup_profile" "$setup_run"
  setup_install
}

if test "${BASH_SOURCE[0]}" = "$0"; then
  setup_main "$@"
fi
