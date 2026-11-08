# Mini Standard-account native and GUI acceptance, 2026-11-08

The source-paired r2 preview passes the documented native isolation and seven named baseline GUI checks in the real Mini Standard account (UID502), with **B accepted from a separate successful retry**. The first GUI attempt remains FAIL because the agent installed AES instead of canceling the catalog dialog. That protocol error and its side effect are preserved; no catalog product defect is inferred. [Aggregate acceptance](acceptance.json), [original GUI report](gui-first-report.txt), [separate B report](b-recheck-report.txt).

## Actual account and native scope

The owner executed the prepared launcher while logged into the Standard account. Its Shared files are UID502-owned; the reports name the test account HOME and app. Version, four OpenIPSL cases, fresh ME export/native reference, five ME imports/OMSimulator, fresh Modelica-FMI CS controls/repeats and final signature pass. The copy payload/mode manifest and non-owner access audit pass. [Native summary](native-summary.json), [collection context](native-collection.json), [copy check](native-copy-validation.json), [OpenIPSL](openipsl.json), [ME](me-import.json), [OMSimulator](omsimulator.json), [CS controls](cs-controls.json), [repeats](cs-repeat.json).

The native harness's generic `not_exercised` list describes its process sandbox; its own code does not prove a login. The surrounding owner execution, UID502-owned output and target HOME establish this real-account run. The original raw summary is preserved. This account is already used, and the starting Mini inventory already had CLT/Homebrew, so no pristine-account or clean-machine claim is made.

## GUI observations from the target Work sessions

The original local Work session stayed attached to preparation UID501. Its direct launch probe also ran as UID501 and was quit normally; that probe is excluded. The owner started a separate Work session under the Standard account using the prepared handover. GUI agents verified Finder home, shell/console UID502 and Activity Monitor process ownership. App Translocation required binding the observed app path; no quarantine or security change was made. The receiving UID501 collector did not claim these as its own direct GUI observations.

| Check | Accepted observation | Evidence |
| --- | --- | --- |
| A | Visible launch, ModelicaServices/Complex/Modelica and version; process UID502 | First GUI report |
| B | Populated Name/Version; explicit Cancel closes dialog; unchanged installed inventory; zero new install calls | Separate B retry |
| C | Fresh working directory, writable decay description edit/save; equations unchanged | First GUI report and archived fixture |
| D | Rendered Documentation heading, text and equation | First GUI agent visual observation |
| E | Fresh GUI CSV simulation with stop 1, interval 0.01, tolerance 1e-8 and four processors; visible x decay plot | First GUI report, CSV and analytical check |
| F | Explicit bundled OpenIPSL source load and expanded Libraries tree | First GUI report and communication excerpt |
| G | Normal quit/termination, new cold PID under UID502, libraries and populated catalog, successful cancel | First GUI report |

The [first summary](gui-first-summary.json) records initial PID 52991, cold PID 53178 and B FAIL. The [retry summary](b-recheck-summary.json) records PID 54105 and B PASS. All target GUI processes were observed as UID502. Full screenshots were inspected through Computer Use and are not published.

The GUI CSV has 102 rows and SHA256 `cd8e79ce67c8ff3989f3cc41af8dab6bcc12f4e5dba2503c82cc4df6381e2cc6`. Maximum trajectory error is 2.7320617101977973e-8 against exp(-t), below 1e-4. The collector independently reran the existing checker on that generated CSV; no simulation was rerun. [CSV](GuiDecay.csv), [numerical check](collector-numerical-check.json), [edited source fixture](GuiDecay.mo). Post-GUI deep strict signature and full payload/mode/access audit pass, with 20,984 entries, zero ACL entries and unchanged mode manifest. [Signature](gui-signature.txt), [audit](gui-package-audit.json).

## B failure and separate retry

The first run dispatched one `installPackage(AES,"main",true)` call and returned success. The first GUI agent recorded the unintended action rather than declaring acceptance. Its later cold-launch catalog cancel already passed, and that saved command log has zero install calls. [Initial review](gui-first-review.json), [communication excerpt](gui-first-communication-excerpts.txt).

The targeted B retry changed no selection and clicked an explicit Cancel button. Before/after installed directories are exactly `AES main`; all 56 recursive package.mo checksums match. The two live-log snapshots grow by 20,480 and 61,440 bytes respectively, with identical before-byte prefixes and exact saved deltas. Recomputed dispatched installPackage call counts are 0 before, after and in each delta. Matching inode metadata and all 13 retry manifest entries verify; all 17 original GUI evidence entries also verify. The original failed summary hash remains `6f6873f0c1dda8c2cd1f5803c046a3232933680daa8ccc743373516df47dc244`. [Independent B review](b-review.json), [before inventory](b-before-inventory.json), [after inventory](b-after-inventory.json).

The live logs contain bytes available while OMEdit runs and may buffer a trailing portion. Positive GUI Cancel observation and unchanged installed inventory complement the zero-call evidence. Catalog index refresh is recorded separately from package installation. AES is retained and documented; no cleanup or state reset disguises the initial error. The original FAIL and separate retry PASS remain distinct.

## Limits and preservation

This closes the named baseline Standard-account native/GUI acceptance for this relocated ad-hoc app. It does not repeat independent FMPy, genuine CS-only or coupled cases under this account; the earlier full Mini numerical acceptance remains separately scoped. This is not an OpenModelica source rebuild, full Qt/upstream/FMI validation, pristine-machine result or supported release. Missing translations/font alias and Qt table-cache warnings remain recorded; no crash/hang occurred in these account GUI checks.

Original apps, archives, failed r1/r2 attempts and earlier dated results/logs remain unchanged. No runtime/recipe patch, dependency install/removal, signing/quarantine/security change, new stress research or upstream contact was performed by this integration. Full raw logs, binaries, source/build caches and private screenshots remain outside Git. [Import hashes](IMPORTED-FILES.json) and [local evidence receipt](local-evidence-receipt.json) preserve provenance. Complete component/source/terms review, full Qt replacement/relink/hardened-signing validation, Developer ID/notarization and final current-package host/distribution testing remain open.
