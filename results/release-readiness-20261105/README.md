# Release preparation, 2026-11-05

**Native process-isolation checks pass; fresh-account, signing and complete distribution review remain open.** These results extend the accepted laptop/preview evidence without removing dependencies, modifying the working installation or contacting the OpenModelica team. [Structured status](summary.json).

## Sources and notices

All **29 Homebrew source archives and four associated patches** were recovered and SHA256-verified against the preview's SBOM inputs. All **195 registry crate archives** in the accepted Cargo.lock were recovered and checksum-verified; this is a conservative lockfile superset. [Source inputs](source-recovery.json), [crate metadata](rust-crates.json).

The final notice collection retains **3,583** original notice, copyright, author and attribution files, including the full conservative Qt/Chromium source collection. It includes source/platform/build/test notices and does not imply that every listed component is linked into the app. GC/CMinpack nonstandard notice filenames were explicitly added after source inspection. [Notice index](notice-index.json).

The local source kit includes nine pinned Git snapshots, local diffs, repaired FMI/OMSimulator/Modelica-FMI source copies, pinned Modelica source/assets/metadata, recorded Homebrew archives/patches and matching installed recipes/receipts, Rust crate sources and recipe inputs. Its inventory is retained here; full source archives remain outside Git. [Source-kit summary](source-kit-summary.json), [Git snapshots](source-snapshots.json), [file hashes](source-kit-files.sha256). Intermediate collection/source-kit roots remain preserved locally.

A separate preview copy now includes the notice collection. The stage validates all notice hashes and proves that existing payload bytes remain unchanged except the enclosing app entry signature and CodeResources; entry machine code is unchanged. The copied app passes deep/strict ad-hoc signature verification and a fresh denied-dependency decay smoke test, maximum trajectory error **2.7321e-8**. [Notice integration](notice-stage.json), [decay](notice-smoke.json). The previously tested DMG and original preview are preserved; this new candidate has no new DMG/notarization result.

This closes notice recovery/integration work, not complete distribution clearance. Actual image/static-link/Chromium coverage, applicable terms, matching source delivery and a signing-compatible replacement/rebuild route remain under review. See [license review](../../docs/PACKAGE-LICENSE-REVIEW.md).

## Enforced process isolation

The tested process tree uses a fresh HOME/TMPDIR and only packaged/system tools. Its sandbox denies Homebrew, the old build root and existing OpenModelica libraries/profile paths. A readable Homebrew canary is denied with Operation not permitted. No installed package or original directory is renamed/removed.

| Executed native route | Result |
| --- | --- |
| Compiler version and four freshly built OpenIPSL cases, including accepted Nordic44 settings/tolerances | PASS |
| Fresh SMIB ME export and native reference | PASS |
| Five ME reimport/runs and OMSimulator comparison | PASS |
| Fresh decay/dual-SMIB CS controls and five runs each | PASS |
| Post-run app signature | PASS |

[Full isolation report](isolation-summary.json) and the adjacent model/ME/CS reports retain the unchanged numerical comparisons. Apple's Python3.9.6 drives these native tests. Lazy FMPy imports allow CSV/native checks without adding FMPy as an app prerequisite; the read_csv/compare numerical ASTs are unchanged.

A separate FMPy0.3.32 run on the newly exported ME FMU passes the existing comparison. Its Python environment is explicitly **outside** the denial sandbox and is an external validation tool: [FMPy report](external-fmpy.json). Genuine CS-only, coupled and GUI cases were not rerun in this process-isolation run; earlier full numerical/GUI evidence remains separate. This is neither a new macOS account nor a pristine-machine result.

## New account and signing

The local fresh-account kit is prepared under `/Users/Shared/om-macos-fresh-user-20261105`, using the notice-integrated candidate. It refuses the preparation UID and existing output/app paths. The owner was asked to create a Standard local `omtest` account and keep credentials local. No new account/login test has been reported. [Kit metadata](fresh-user-kit.json), [preparation-account refusal](fresh-user-guard.json), [test instructions](../../docs/FRESH-USER-TEST.md). The old M1 Mac mini may supply a later independent host; no result is claimed for it.

The signing audit finds **zero Developer ID Application identities**. The candidate's 100 Mach-O images remain ad-hoc signed; no hardened-runtime/timestamp/notarization acceptance is claimed. No keychain change or Apple upload was performed. [Signing preflight](signing-preflight.json), [owner setup guide](../../docs/SIGNING-AND-NOTARIZATION.md).

Six output/hash negative controls pass, numerical comparison functions are unchanged, and all **413** previous tracked result/log files remain byte-identical. [Review checks](review-checks.json). [Import provenance](IMPORTED-FILES.json) records raw/normalized hashes. Compiled apps, full sources, credentials and screenshots are not committed. New scientific stress research remains paused, and the user explicitly requested waiting until preparation is complete before contacting the OM team.
