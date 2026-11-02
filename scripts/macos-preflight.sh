#!/bin/bash
# Future read-only inventory. No installation, network calls, configuration or build.
set -u
if [ "$(uname -s)" != "Darwin" ]; then
  printf '%s\n' "This inventory is for macOS only." >&2
  exit 1
fi

section() { printf '\n%s\n' "$1"; }
section "macOS and architecture"
sw_vers
uname -m
sysctl -n machdep.cpu.brand_string 2>/dev/null || true
printf 'Physical memory (bytes): '
sysctl -n hw.memsize
printf 'Logical CPUs: '
sysctl -n hw.logicalcpu
printf 'Rosetta translation flag (1=translated, 0=native): '
sysctl -n sysctl.proc_translated 2>/dev/null || printf '0 or unavailable\n'
section "Free disk at current folder"
df -h .

section "Selected developer tools"
developer_tools_ready=0
if xcode-select -p 2>/dev/null; then
  developer_tools_ready=1
  xcrun --sdk macosx --show-sdk-version 2>/dev/null || true
  xcrun --sdk macosx --show-sdk-path 2>/dev/null || true
  xcrun clang --version 2>/dev/null | head -n 2
else
  printf '%s\n' "No selected developer tools; no installer started."
fi

section "Existing tools on PATH"
for tool in cmake make ninja ccache java gfortran cargo rustc; do
  if [ "$tool" = "make" ] && [ "$developer_tools_ready" = "0" ]; then
    printf '%s\n' "make: skipped to avoid invoking a developer-tools stub."
    continue
  fi
  if command -v "$tool" >/dev/null 2>&1; then
    command -v "$tool"
    if [ "$tool" = "java" ]; then
      # Avoid invoking the macOS Java stub when no actual JDK exists.
      if /usr/libexec/java_home >/dev/null 2>&1; then
        java -version 2>&1 | head -n 3
      else
        printf '%s\n' "No registered JDK."
      fi
    else
      "$tool" --version 2>&1 | head -n 2
    fi
  else
    printf '%s: not on PATH\n' "$tool"
  fi
done

if command -v brew >/dev/null 2>&1; then
  section "Homebrew (read-only; auto-update disabled)"
  export HOMEBREW_NO_AUTO_UPDATE=1
  export HOMEBREW_NO_ANALYTICS=1
  brew --prefix
  brew --version | head -n 2
  for formula in cmake ccache openjdk gcc boost libomp qt qtbase qtwebengine qt5compat qtsvg qtquick3d open-scene-graph; do
    brew list --formula --versions "$formula" 2>/dev/null || true
  done
fi

if command -v port >/dev/null 2>&1; then
  section "MacPorts (read-only)"
  command -v port
  port version
  port installed 2>/dev/null | awk '/cmake|ccache|openjdk|boost|libomp|qt6|OpenSceneGraph|libiconv|gettext/ {print}'
fi

section "Review items"
printf '%s\n' "Check for mixed Intel/arm64 or conda paths before choosing dependencies."
printf '%s\n' "No packages were installed or updated; no configure/build/simulation was run."
