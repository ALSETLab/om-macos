# Setup review and native evidence receipt — 2026-12-12

Cursor reviewed the setup and documentation at `3232aa6`. Its review excluded
the subsequently added collector and had no access to private Mac logs. It
reported one medium finding: a pre-install intent marker could allow a later
external Homebrew installation with an empty Cellar to be repinned on retry.

The fix records ownership only after the official installer succeeds. A unique
receipt in setup state must match the copy inside Homebrew's `.git` directory
before resumption. Setup rechecks the prefix after downloads. Partial installs,
old intent markers and replacement prefixes are refused and preserved for
investigation. Read-only checks remain available. See the
[validation addendum](MAC-SETUP-VALIDATION.md#ownership-correction--2026-12-12)
and [recovery instructions](CLEAN-MAC-SETUP.md).

Nineteen Windows/Git Bash setup tests pass, covering both the external-prefix
failure scenario and legitimate post-installer pin-failure resumption. These
are controlled tests, not a new native installation. The successful Mac
setup/build used `a730697`, before the ownership change.

The [native compact collection](../results/clean-mac-20261211/README.md) has also
arrived: 34/34 checks, 36 input hashes and zero issues. Windows verified the
received file hashes, sizes, manifest, cloud-extracted content and internal
consistency. Existing CSV checks were recomputed on the Mac. GUI observations
remain transcriptions of the earlier session record; no GUI rerun is claimed.

Follow-up review of the ownership correction, collector and evidence wording
is pending. Earlier reviews apply only to their named commits. No merge,
publication, upstream contact or Mac installation change follows from receipt.
