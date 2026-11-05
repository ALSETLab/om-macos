#!/bin/bash
# Record conventional package/toolchain roots before dependency installation.
# Read-only except for a new inventory text file. No Xcode shims are executed.
set -euo pipefail
report="${1:-$HOME/Desktop/om-package-host-$(/bin/date -u +%Y%m%dT%H%M%SZ)-$$.txt}"
[[ ! -e "$report" ]] || { echo 'Inventory output exists; preserve it and choose a new filename.' >&2; exit 2; }
umask 077
{
  /bin/date -u '+Recorded UTC: %Y-%m-%dT%H:%M:%SZ'
  /usr/bin/sw_vers
  /usr/sbin/sysctl machdep.cpu.brand_string hw.model hw.memsize hw.ncpu
  /bin/df -h "$HOME"
  if developer=$(/usr/bin/xcode-select -p 2>/dev/null); then
    echo "Selected developer directory: $developer"
    for sdk in "$developer"/SDKs/MacOSX*.sdk "$developer"/Platforms/MacOSX.platform/Developer/SDKs/MacOSX*.sdk; do
      if [[ -d "$sdk" ]]; then
        echo "SDK: $sdk"
        /usr/bin/plutil -extract Version raw -o - "$sdk/SDKSettings.plist" 2>/dev/null || true
      fi
    done
  else
    echo 'No selected developer directory; no installation requested.'
  fi
  if [[ -f /Applications/Xcode.app/Contents/Info.plist ]]; then
    echo 'Installed Xcode version:'
    /usr/bin/plutil -extract CFBundleShortVersionString raw -o - /Applications/Xcode.app/Contents/Info.plist
  fi
  for brew in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [[ -x "$brew" ]]; then
      echo "Homebrew: $brew"
      env HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ANALYTICS=1 "$brew" --version
      env HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ANALYTICS=1 "$brew" list --versions
    else
      echo "Homebrew absent at $brew"
    fi
  done
  for tool in cmake ninja make gmake ccache gettext pkgconf git java python3 cargo rustc; do
    if location=$(command -v "$tool"); then
      echo "Tool path only (not executed): $tool = $location"
    else
      echo "Tool not on PATH: $tool"
    fi
  done
  for path in /Library/Developer/CommandLineTools /Library/Java/JavaVirtualMachines /Library/Frameworks/Python.framework /opt/local \
              "$HOME/.openmodelica" "$HOME/.config/openmodelica" "$HOME/Library/Caches/Homebrew"; do
    if [[ -e "$path" ]]; then echo "Present: $path"; else echo "Absent: $path"; fi
  done
  for app in /Applications/ChatGPT.app /Applications/OMEdit*.app /Applications/OpenModelica*.app \
             "$HOME"/Applications/OMEdit*.app "$HOME"/Applications/OpenModelica*.app; do
    [[ ! -d "$app" ]] || echo "Relevant app: $app"
  done
  /usr/sbin/pkgutil --pkgs | /usr/bin/grep -Ei 'CLTools|Xcode|OpenModelica|Homebrew|MacPorts' || true
  echo 'Scope: conventional roots/selected tools only; not proof that no custom installation exists.'
} > "$report" 2>&1
/bin/cat "$report"
echo "Saved: $report"
