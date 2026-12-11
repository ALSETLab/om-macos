# Public source release

Prepared 2026-12-11. The release unit is this repository's source, recipes,
patches, model fixtures, and recorded evidence. It contains no installable Mac
application. Publication and upstream contact are separate owner decisions.

## What this checkpoint establishes

- Native CLI and OMEdit builds and documented acceptance on M2 Pro and M2 Max,
  with exact scope in the [validation history](VALIDATION-HISTORY.md).
- A later complete isolated GUI/compiler candidate on the original M2 Pro;
  this candidate remains opt-in and has not inherited the earlier baseline's
  M2 Max second-host acceptance or the earlier relocated preview's
  Standard-account acceptance.
- Original ALSETLab material licensed BSD-3-Clause, with
  [third-party notices](../THIRD_PARTY_NOTICES.md) and a separate
  [license scope](../LICENSE-SCOPE.md).

This is not an official OpenModelica release, a pristine-machine guarantee,
full upstream regression/FMI certification, or a supported binary distribution.
See the [draft release notes](RELEASE-NOTES-20261211.md) for known limitations.

## Local checks

Python 3 and Bash suffice for the static source checks. They do not install
dependencies or execute the Mac build and simulation runners.

```bash
python3 scripts/verify-repository.py
python3 scripts/audit-git-handoff.py --repo . --output ../history-audit.json
```

On Windows with Python and Git for Windows, use PowerShell:

```powershell
python scripts/verify-repository.py --bash 'C:\Program Files\Git\bin\bash.exe'
python scripts/audit-git-handoff.py --repo . --output ../history-audit.json
```

The history audit reports `NO_PATTERN_FINDINGS` or `REVIEW_REQUIRED` in its JSON;
inspect that status even if the command exits successfully. It examines all
locally fetched refs, so use a full clone and fetch pull-request heads before a
publication audit:

```bash
git fetch origin '+refs/pull/*/head:refs/remotes/origin-pr/*'
```

Its pattern scan cannot prove the absence of every secret or private fact. Git
author identities remain normal attribution. GitHub issue/PR text, attachments,
Actions artifacts, releases, wiki, and other hosting surfaces need separate
inspection; they are not part of the Git-object scan.

The current-file Markdown check uses filesystem existence; it does not validate
fragment anchors or enforce case-sensitive Git paths on Windows. Review those
separately. The [review response](REVIEW-RESPONSE-20261211.md) records independent
link checks and the exact scope and provenance of the earlier hosting audits.

For an exact annotated checkpoint, the existing exporter checks every tracked
file against the active manifest, verifies archive bytes and file modes, and
creates a source-only archive plus receipt in a **new external directory**:

```bash
python3 scripts/freeze-review-snapshot.py \
  --ref ANNOTATED_TAG_NAME --output ../source-release-export
```

On Windows, run that command on one line with `python`. Do not reuse an output
directory. Checksums establish consistency, not publisher authentication; these
preview tags and receipts are not a substitute for signing.

## Maintainer publication sequence

1. Review the preparation diff and the local validation/audit report. Preserve
   historical evidence and failed gates. Resolve any exposure finding before
   publication; deleting a current file does not erase its Git history.
2. Merge the reviewed preparation branch and fetch the updated branch, tags,
   and all PR heads (including PR26). Revalidate the final tree/manifest, annotate
   the selected source checkpoint, and export it into a fresh directory. Run
   `audit-git-handoff.py` again with that final tag present, writing
   `history-final.json` beside the receipt. Recheck current GitHub PR/review/comment
   text and any new hosting artifacts before changing visibility. Inspect both
   audit results; earlier reports do not cover later comments or commits.
   A changed final commit needs its own tag, archive, receipt and audit.
3. Obtain the owner's explicit approval for the final visibility change. This
   preparation does not change visibility, publish a release, or contact anyone.
4. After approval, push only the explicit final release tag; never use
   `git push --tags` while local preview tags exist. Verify the remote tag resolves
   to the receipt's commit. Make the repository public and verify anonymous access
   to the intended branch, documentation and license. If the owner chooses a
   GitHub prerelease, select that existing final tag and use a clearly labeled
   source/evidence release body derived from the draft notes. Remove `Draft:` and
   `not yet published` from that published body and give its publication date;
   the dated in-repository draft remains a historical preparation record.
   Attach only the verified source archive, receipt and checksums, then verify
   anonymous access to the actual assets.

## Separate binary work

A Mac app release still needs its own final artifact review, dependency/source
and notice coverage, distribution testing, and signing/notarization decision.
See [packaging](NATIVE-PACKAGE.md), [license inventory](PACKAGE-LICENSE-REVIEW.md),
and [signing](SIGNING-AND-NOTARIZATION.md). Earlier app tests describe their exact
bytes and environment. No additional machine test campaign is introduced by
this source-release preparation.
