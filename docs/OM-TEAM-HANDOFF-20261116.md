# OpenModelica team handoff: 2026-11-16

Prepared Nov16–17. Named private tag: **`om-team-review-2026-11-16`**. This freezes the recipes, patches, reports and review material through PR24. It contains no app, FMU binary, screenshot, source cache or account settings. It is ready for a technical source/evidence review; upstream contact, access changes and binary distribution remain on hold.

## What to send when sharing is authorized

Use the tracked-tree archive `om-macos-om-team-review-2026-11-16.tar.gz`, its `receipt.json` and `SHA256SUMS` from the local handoff export. The receipt records the full commit/tree IDs, tag object, archive SHA256, active manifest hash and verification counts. It stays beside the archive to avoid a self-referential checksum in Git. The archive is bound to a commit, contains no `.git` directory and includes the [review guide](OM-TEAM-REVIEW.md), [patch index](PATCH-REVIEW-INDEX.md), [unsent cover note](OM-TEAM-COVER-NOTE.md), recipes and all tracked evidence.

The tag points to the merged preparation commit, not to an executable build. The latest build/GUI evidence remains PR24 at `b64cba74cdd824a91b0c4f3dd5901c8ef253520a`; earlier dated checkpoints remain unchanged. Resolve the actual tag commit rather than using a moving branch:

```bash
git rev-parse 'om-team-review-2026-11-16^{commit}'
python3 scripts/freeze-review-snapshot.py   --ref om-team-review-2026-11-16 --output /absolute/path/to/new-handoff-export
```

The export directory must not already exist. The helper requires an annotated tag, verifies every archive entry against Git blobs/modes and checks complete active-manifest coverage. Use the resulting receipt's exact commit and SHA256 in any transfer. Do not substitute an app/source-kit archive or a Git bundle.

## Recipient verification

Check the two outer hashes before opening the archive:

```bash
shasum -a 256 -c SHA256SUMS
```

Extract into a fresh directory, then run from the extracted repository root:

```bash
python3 scripts/verify-repository.py
shasum -a 256 -c provenance/SHA256SUMS.txt
```

The older `provenance/SHA256SUMS` is a retained historical manifest. The current `.txt` manifest includes every tracked file except itself. Hashes check integrity; they do not establish trust in a sender or replace code review. This handoff tag is annotated, not cryptographically signed.

## Completed preparation and remaining decisions

- Maintainer documents now distinguish the earlier cross-Mac baseline, latest separate GUI/compiler candidate, unresolved solver experiments and release requirements.
- [History/snapshot audit](../results/maintainer-handoff-20261116/README.md): targeted scans, attribution inventory, exact pinned SUNDIALS notices, static checks and checksum coverage. The final commit/tag/archive are bound in the external receipt and final history report.
- The private handoff tag and tracked-tree archive provide a fixed review target. No scientific rerun, app replacement or dependency change was needed for this preparation.

The next sharing decision is recipients and delivery: invite selected maintainers to the private repository, or send the verified archive. Neither has been done. Porting to their chosen upstream branch, broader tests, current-candidate second-host/account testing and a signed binary release are subsequent engineering work, not prerequisites for discussing this evidence.
