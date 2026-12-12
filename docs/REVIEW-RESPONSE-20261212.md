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

Cursor's follow-up at `d7c2c3891f07d6d22d11f05656c994ffb1c01485` confirmed the
ownership finding is fixed and reported no collector false-pass, destructive
write or evidence-attribution defect in its reviewed scope. It found one low
documentation issue: the setup guide still called collection pending. That
sentence now states the collection was received and verified on December 12;
the separate CLI-only limitation remains.

The reviewer inspected the scripts, tests, setup/build/collection guides and
received evidence. Its command runner rejected shell invocations, so it did
not run tests, recompute raw CSVs or hash the received files itself. The 19
setup tests and 16 collector tests were run separately on Windows; the receipt
records the actual file hash checks. No new native run is claimed. Earlier
reviews apply only to their named commits. Merge, publication and upstream
contact remain separate owner decisions.
