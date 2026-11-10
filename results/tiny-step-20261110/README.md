# Tiny-step candidate, 2026-11-10

**Event-boundary scope passes; full focused gate fails.** All 160 candidate scheduled/neighbor runs pass. The 464-trial focused matrix retains 106 fatal workers and 12 completed numerical failures across all variants. With both input restart and the tiny hint, all 116 trials complete, but eight linear probes exceed the unchanged accuracy limit. [Explanation and reproduction](../../docs/TINY-STEP-CANDIDATE.md).

`focused-summary.json` preserves all cases and commands. `focused-independent.json` independently checks 7,862 returned points, all 80 original full/partial baseline CSV identities, 48 repeat identities, the actual call grids, all eight 264-file FMU source/archive pairs, and installed-file integrity. Its `candidate_pass` remains false. `csv/` preserves all 464 numerical CSVs, including partial failures.

`probe-attribution.json` records 36 accurate nonzero tiny first steps (maximum error 4.44e-16) and 36 byte-identical inactive-branch comparisons. Selected logs show the contiguous control failure, successful candidate, hint/restoration pairs and unresolved high-derivative errors. `tiny-initial-step.patch` is experimental; it is not added to any accepted installation patch list.

`input-*`, `lifecycle-*`, `coupled-*` and `compatibility-audit.json` separately record passing historical compatibility: 720 input, 384 lifecycle and 26 main coupled CSV identities, plus the separate loader repeat. All previous numerical classifications remain; six original input controls still fail. Seven regression FMUs use the same candidate solver source as the focused experiment. Six selected installation hashes are unchanged; this is not a whole-app audit.

The frozen specification first entered commit `36b8596`. The later regression addendum preserves its failed gate and explains the compatibility-only follow-up. `executed/` preserves the focused runner/helper before later CLI/reporting edits and the original verifier before source-snapshot support. `runner-exit-correction.patch` fixes only the top-level nonzero failure exit: the executed runner returned 0 while correctly recording CANDIDATE_FAILURE in JSON. No simulation is relabeled or rerun for that reporting fix.

`failures/loader-wrong-directory.log` preserves the failed extra loader attempt: generated initialization XML was absent from its working directory, so simulation never started. The successful repeat used a new directory for output and ran beside the generated XML. `coupled-preflight.json` explicitly identifies the original focused-run protected-hash capture; its wrapper was assembled later and is not misrepresented as a separate pre-run inventory.

`source-review.json` records pinned source excerpts and API context. `import-manifest.json` binds raw/normalized artifact bytes; `raw-log-receipts.json` covers surviving logs. Personal home paths are normalized, CSV bytes unchanged. Raw root: `/Users/USER/Developer/om-macos-tiny-step-build-20261110-01`. All source/build/binary/cache trees remain external, and prior dated evidence is preserved.

Next reduce the large-time/large-derivative accuracy case separately. No runtime promotion, compiler rebuild, GUI/release clearance or upstream contact occurred.
