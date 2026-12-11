# Independent source-release review, 2026-12-11

At the owner's request, Antigravity independently reviewed PR26 at
`caf4b2d744aa6faac8ab997cd83d7440b5186ad5` against
`dab7807bdb7a4377ddf172f41691f4fe896f57c2`, read-only. It reported three P2
findings and three P3 improvements, no P1 source-publication blocker, and
recommended source publication after fixes. It did not approve a binary release.

## Response

1. **Portable export text (P2):** confirmed that the first Windows preview wrote
   CRLF receipt/checksum files. The exporter and history auditor now explicitly
   write UTF-8 with LF. The old preview is retained; use a fresh reviewed export.
   Linux execution was not part of this Windows check.
2. **Publication procedure (P2):** the release guide now requires fresh final
   refs, tag, history audit and GitHub text/artifact review, explicit final-tag
   push and verification, and a finalized published release body. The linked
   dated draft is explicitly retained as a preparation record.
3. **Artifact attribution (P2):** the guide distinguishes the M2 Max installed
   baseline from the older relocated preview's Standard-account acceptance.
   The README specifies that account result's baseline native/GUI scope.
4. **Historical privacy statement (P3):** the maintainer guide now dates its
   handoff/privacy statements and points to the current publication procedure.
5. **Audit provenance and exclusions (P3):** recorded below without rewriting
   the original audit records. The seven source-kit rejection tests are rerun
   with their output retained in the external review folder.
6. **Windows checks (P3):** current-file checks now recognize personal Windows
   paths, and the history Windows-path pattern accepts either separator.
   Sixteen positive/negative pattern cases pass. The existing macOS-home pattern
   already caught forward-slash Windows paths; the gap in the current-file
   checker was backslash paths. Contribution guidance now specifies staged Git
   blob bytes for checksums. Case-sensitive path/anchor checking remains a
   separately documented review task rather than a new verifier feature.

The reviewer independently confirmed exact preservation of the previous README
apart from relocated links, all 843 local links and their existing anchors,
prior evidence, snapshot hashes/modes, and the scoped Git-history scan. It could
not run Bash in its sandbox (DLL initialization failure); the primary Windows
session's direct Git Bash syntax checks pass. Live GitHub state and test
execution were outside that independent review's checks. Review conclusions
are not a claim of newly executed macOS build, GUI or scientific acceptance.

## Provenance of the original hosting audits

The reports in [the preparation record](../results/public-source-preparation-20261211/README.md)
were produced on 2026-12-11 using Python and GitHub CLI 2.101.0. They did not
record an exact audit timestamp; none is reconstructed here. Two local read-only
helpers reused the `PATTERNS` mapping from `scripts/audit-git-handoff.py` at
the original preparation commit `caf4b2d`:

| Helper | SHA256 of the script used |
| --- | --- |
| `audit-hosting.py` | `45a5b6e3ea6c87bbc42c0ed2f89419dbc8a5fd34682c560bb9f4bbe159eaecbb` |
| `audit-actions.py` | `6af936102b139c03e7dbb5d3a23bd95d1617b21bb229c212b8a4001af0b3f2d7` |

Patterns: `github-token`, `aws-access-key`, `private-key`, `slack-token`,
`google-api-key`, `jwt-shaped-value`, `credential-assignment`, `http-credentials`,
`authorization-value`, `personal-macos-path`, `personal-windows-path`, and
`lfs-pointer`. The hosting helper scanned title/body/name/description/path fields
of the listed collections; it also counted attachment links. The Actions helper
read each entry of the two artifact ZIPs and the existing run-log ZIP in memory,
scanned UTF-8 text, and inventoried SARIF result entries. It did not execute or
extract recovered content. Their original reports and helper copies are retained
locally; the exact Git-pattern source remains available at the specified commit.

Excluded hosting surfaces include PR/issue edit histories, Security/code-scanning/
secret-scanning/Dependabot alert tabs, Actions caches, environments/deployments,
repository description/topics/settings beyond the recorded feature flags, and
attachment bytes. No attachment links were found in the examined text. Git
server-internal/unreachable objects and unlisted external resources also remain
excluded. These targeted scans cannot establish absence of every private fact
or vulnerability. Repeat the final checks against the actual publication state.

## Subsequent Copilot review

The owner requested Copilot review of `fd1fb74`. Its
[one medium-severity finding](https://github.com/ALSETLab/om-macos/pull/26#discussion_r4890880728)
identified two gaps missed by the earlier pattern cases: JSON-escaped Windows
separators and the word-boundary exemption for usernames such as `Public-Jane`
and `Public.Jane`. Both misses were reproduced before correction.

Both scanners now accept repeated/mixed separators and exempt only complete
placeholder username components, including quoted root-only paths. The new
`tests/test_privacy_scanners.py` exercises the actual command-line scanners:
32 current-file cases cover raw, JSON-escaped and nested JSON text, mixed
separators, placeholder prefixes and exact backslash placeholders. A real
throwaway Git repository verifies five personal paths remain detectable after
file deletion while three exact placeholders stay exempt. The history report
must retain LF output. All four integration tests pass on Windows.

Run this focused regression with `python -I -B tests/test_privacy_scanners.py -v`.
It creates only temporary fixtures and local Git history; it does not build or
run OpenModelica. The earlier reviewer conclusions and audit reports retain
their exact commit scope. This correction requires a fresh source preview and
renewed history/hosting checks; it does not authorize publication or Mac testing.

## Focused review of the local-build shortcuts

Antigravity reviewed the documentation change at `32d0350` and raised one P1,
two P2 and one P3 finding. Corrections in `docs/BUILD-LOCALLY.md` explicitly run
the pasted blocks in a noninteractive Bash child with `BASH_ENV` removed, clear
inherited Qt compiler/search/toolchain flags, pin Objective-C compilers/SDK/Ninja,
check the active Qt keg rather than every installed keg, and check key GUI
prerequisites before cloning/building. Recorded macOS/Boost requirements and
the version-list link are clarified. The 29-line README remains unchanged.

The shell concern is consistent with zsh's documented
[interactive comment option](https://zsh.sourceforge.io/Doc/Release/Options.html).
The inline comment was also moved into prose. Four Bash syntax checks and nine
simulated control-flow/environment cases pass: both success paths, wrong active
Qt, missing MoltenVK/Vulkan headers/Boost/Java, and a failing build stage for each
route. Test doubles replace all build/download commands. These checks do not
execute zsh or establish native macOS build/GUI acceptance. The independent
review predates these corrections; no second approval of the revised blocks is
claimed. Existing build helpers, scientific evidence and accepted patches are
unchanged.
