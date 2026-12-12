# Public source preparation, 2026-12-11

This preparation changes documentation and the static verifier's Windows
compatibility. It does not build OpenModelica, rerun scientific/GUI acceptance,
change default patch sets, publish binaries, or change repository visibility.

## Publication exposure checks

The audited starting commit is
`dab7807bdb7a4377ddf172f41691f4fe896f57c2` (main after PR25).

- [Git history audit](history-before-preparation.json): full clone with all 25
  pull-request heads fetched, 117 commits, four annotated tags, and 3,748 distinct
  blobs. No targeted credential/personal-path/sensitive-filename pattern findings.
- [GitHub metadata audit](hosting-before-preparation.json): 25 pull requests,
  25 issue comments, 22 review comments and six reviews; no targeted pattern
  findings or attachment links. No releases, wiki, Pages, or Discussions.
- [Actions content audit](actions-content.json): both existing CodeQL artifacts
  and the existing run logs, eight UTF-8 entries read without execution or
  extraction. No targeted pattern findings; SARIF contains no reported results.

Pattern checks are limited to their recorded scope; they do not prove that every
private fact or vulnerability is absent. Git author identities remain attribution.
Server-internal/unreachable objects and unlisted external resources are excluded.
The history report intentionally names the starting commit. Final commit/tag and
archive receipts belong outside Git to avoid circular provenance.

## Preparation validation

- The repository verifier passes using Python on Windows with explicit Git Bash:
  Python AST, Bash syntax, JSON parsing, local Markdown targets, and targeted
  current-file patterns. It does not import or run the build/simulation scripts.
- Seven existing source-kit rejection tests pass: modified app, corrupt source,
  undeclared file, traversal, duplicate entry, symlink, duplicate checksum.
  The positive app-permission test and package-access suite need native macOS
  ACL semantics and were not run on Windows.
- Prior tracked evidence, scientific fixtures, patches, recipes, locks, and
  license notices are preserved. The original README chronology is retained in
  [validation history](../../docs/VALIDATION-HISTORY.md) with relocated links.
- The active `provenance/SHA256SUMS.txt` is refreshed for the prepared tracked
  tree; its historical extensionless counterpart is preserved. The existing
  annotated-tag exporter verifies complete manifest coverage, file bytes and
  archive modes for the locally frozen preview, with its receipt outside Git.

For release scope and the final owner-authorized publication sequence, read the
[public source guide](../../docs/PUBLIC-RELEASE.md) and
[draft release notes](../../docs/RELEASE-NOTES-20261211.md).
