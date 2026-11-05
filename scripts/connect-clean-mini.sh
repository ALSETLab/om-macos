#!/bin/bash
# Run interactively on the control laptop. No password/key is stored by this script.
set -euo pipefail
if [[ "${1:-}" == --help ]]; then
  echo 'Usage: bash connect-clean-mini.sh USER@HOST [NEW_SESSION_DIRECTORY]'
  echo 'Requires owner-enabled Remote Login on the target and network reachability.'
  exit 0
fi
[[ $# -ge 1 && $# -le 2 ]] || { echo 'Supply USER@HOST and optional new session directory.' >&2; exit 2; }
target="$1"
[[ "$target" =~ ^[a-zA-Z0-9_][a-zA-Z0-9._-]*@[a-zA-Z0-9][a-zA-Z0-9._-]*$ ]] || {
  echo 'Use a username@hostname or username@IPv4-address, without SSH options.' >&2; exit 2;
}
session="${2:-$HOME/Developer/om-macos-release-20261105/ssh-mini-01}"
[[ "$session" == /* && ! -e "$session" ]] || {
  echo 'Use a new absolute session directory; prior sessions are preserved.' >&2; exit 2;
}
[[ ${#session} -lt 90 ]] || { echo 'Session path is too long for a macOS SSH socket.' >&2; exit 2; }
umask 077
mkdir -p "$(dirname "$session")"
mkdir "$session"
printf '%s\n' "$target" > "$session/target"
echo 'Check the target host fingerprint before accepting the SSH identity.'
echo 'On the Mac mini, its public fingerprint can be shown with:'
echo 'ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub'
echo 'Enter the target account password here in Terminal if SSH requests it.'
echo 'This script creates no SSH key and does not store your password.'
/usr/bin/ssh -F /dev/null -M -S "$session/control" \
  -o ControlPersist=3600 -o ConnectTimeout=10 \
  -o StrictHostKeyChecking=ask -o "UserKnownHostsFile=$session/known_hosts" \
  -fN "$target"
/usr/bin/ssh -F /dev/null -S "$session/control" -O check "$target"
/usr/bin/ssh -F /dev/null -S "$session/control" \
  -o BatchMode=yes -o StrictHostKeyChecking=yes \
  -o "UserKnownHostsFile=$session/known_hosts" "$target" /usr/bin/sw_vers
echo "Authenticated SSH session ready: $session"
echo 'The connection expires after one idle hour; close it earlier with:'
printf 'ssh -F /dev/null -S %q -O exit %q\n' "$session/control" "$target"
