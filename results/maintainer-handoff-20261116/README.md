# Maintainer handoff audit, 2026-11-16–17

**Prepared for technical source/evidence review.** No external contact or repository access/visibility change occurred. All earlier dated results and patch bytes are preserved. This is a documentation, integrity and attribution audit; no build or numerical acceptance was rerun.

## Reachable history

[The initial scan](history-before.json) covers all 114 commits, 3,724 distinct blobs (88,589,045 bytes), 1,456 trees and three annotated tags reachable from 71 locally fetched refs at PR24 `b64cba74cdd824a91b0c4f3dd5901c8ef253520a`. All remote branch/tag targets and 24 GitHub PR heads were fetched before scanning; 5,757 historical paths were inspected. No configured credential/private-path patterns, non-UTF-8 objects, packaged binary/image filenames or LFS pointers matched.

[The scanner](../../scripts/audit-git-handoff.py) checks GitHub/AWS/Slack/Google/JWT-shaped tokens, private-key markers, credential assignments, HTTP credentials/authorization, personal Mac/Windows home paths, UTF-8 content and historical sensitive filenames. Commit/tag messages are scanned as well as file contents. [Synthetic validation](scanner-validation.json) confirms that a clean HEAD does not hide deleted token/path/binary fixtures, sensitive filenames or annotated-tag markers. Fixture values are artificial and are not included here.

The email-like inventory is lexical: it includes formula/npm paths that resemble addresses. Manual inspection classified actual addresses as the owner's Git authorship, GitHub service metadata and retained upstream Qt patch authorship. Those identities are deliberately retained, not treated as secret credentials. No private correspondence is included in the snapshot.

The completed preparation and merge/tag objects receive another scan before the final export; that report is beside the archive, named `history-final.json`. It is external to avoid making the scanned commit depend on its own report. The committed initial scan does not claim to cover future commits. No Git history was rewritten.

Limits: this is a targeted scan, not proof that every kind of secret/private data is absent. Unreachable/reflog-only/server-internal objects, unfetched refs, LFS payloads, GitHub conversations/attachments and external logs/apps/source caches are outside the scan. No LFS pointers were found in the scanned content. All branch/tag/PR heads available at the inventory time were fetched; later server changes require a new audit.

## Attribution and preservation

[The attribution inventory](attribution.json) binds included notice files. The Qt backport retains its original commit/authorship. OpenModelica/OMSimulator, fmi4c and Modelica-FMI notices remain unchanged. The audit found that later diagnostic reports quote SUNDIALS 5.4.0; exact `LICENSE` and `NOTICE` bytes were recovered from the recorded 3rdParty gitlink `dfc66f9ee9ab081c79a33bcb208e3b307f48f16f` and added without modifying the excerpts or old reports.

The [preservation check](preservation.json) verifies all pre-existing `results/`, `research/`, `models/`, `patches/`, `locks/` and `LICENSES/` files against PR24. [License scope](../../LICENSE-SCOPE.md) continues to distinguish original ALSETLab contributions from upstream material. This inventory is not binary distribution clearance; transitive app/framework/crate source/notice obligations remain separate.

## Snapshot and transfer

[Static validation](static-check.json) covers Python/shell syntax, JSON, local Markdown links and the existing targeted privacy scan. The active `provenance/SHA256SUMS.txt` is regenerated with complete tracked-file coverage, excluding itself. The older extensionless manifest remains byte-identical historical evidence. Final static/checksum checks and archive-to-Git byte/mode comparisons are recorded in the export receipt and adjacent verification files. The archive omits Git metadata and all untracked local files.

See [the frozen handoff record](../../docs/OM-TEAM-HANDOFF-20261116.md) for recipient verification and [the maintainer guide](../../docs/OM-TEAM-REVIEW.md) for the actual acceptance boundaries. Source-patch applicability to current upstream is untested; the latest compiler patch remains explicit/experimental. Earlier root/clock failures, current-candidate additional-host/account tests and supported-release work remain open.
