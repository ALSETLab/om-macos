# Project next steps

Updated 2026-12-11. Public source/evidence release preparation is described in
[the release guide](PUBLIC-RELEASE.md). The front page now separates the accepted
baseline from opt-in candidates and binary distribution work. Prior chronological
entries below retain their dated scope. No new Mac test campaign, default patch
promotion, visibility change, or upstream contact is part of this preparation.

Updated 2026-11-16. The [full GUI compiler candidate](DISCRETE-OUTPUT-GUI.md) and [maintainer handoff preparation](OM-TEAM-HANDOFF-20261116.md) are complete within their recorded scopes. The next external step is to choose recipients and share the verified source/evidence snapshot or grant repository access; no contact or access change has been made. Current-candidate second-host/account testing, promotion, upstream porting and binary release work remain separate. No additional scientific test campaign is required before technical review.

Previous overview, 2026-11-12. The planned [elapsed-clock and compatibility tests](ELAPSED-CLOCK-CANDIDATE.md) are complete; the root-enabled precision limitation keeps the original full gate failed. The latest Mini account result is in [Standard-account acceptance](../results/mini-standard-account-20261108/README.md). Historical paragraphs below retain their dated scope.

Original 2026-11-05 overview: The M2 Max rebuild, GUI acceptance, OpenIPSL 3.1.0 follow-up and documented numerical FMI routes are complete. Evidence baseline: `060d919c23b9b07a29e17f6bdddfc231fa7de508`. PR2 delivered daily-use/preview work to main at `2936995a5dd85f9c01c4a53e0456d12ec2e123e9`.

| Task | Current state | Completion evidence |
| --- | --- | --- |
| Prepare repository for OpenModelica team reuse | Complete for technical review: guide, patch index, draft cover note and source checks prepared; original ALSETLab material licensed BSD-3-Clause | [Review entry point](OM-TEAM-REVIEW.md) and [license scope](../LICENSE-SCOPE.md); no team contact or access change made |
| Freeze a named laptop baseline | Complete: `validated-m2max-2026-11-04` points to `060d919` | Annotated acceptance tag; original M2 Pro tag unchanged; no binary release claimed |
| Reliable everyday launcher | Complete: final guarded cold launch, exact app target, catalog and different-installation rejection pass | [Daily use](DAILY-USE.md) and [dated evidence](../results/daily-use-20261104/README.md); original apps preserved |
| Version-selectable regression commands | Complete numerical scope: both pinned versions pass the documented model/FMI routes | Explicit revision checks, fresh Nordic44/FMUs/wrappers, unchanged criteria and negative controls; [results](../results/daily-use-20261104/README.md) |
| Distributable app/package | Ad-hoc preview passes moved-package numerical/dependency/signature and same-host GUI checks; release gates remain | [Packaging](NATIVE-PACKAGE.md): Mini Standard-account acceptance now passes after a recorded B retry; Developer ID/notarization, transitive notice/source review and current-package second-host/release tests remain |
| Recover sources/notices for binary review | 33 Homebrew archive/patch inputs and 195 locked crate archives verified; 3,583 notice/attribution files integrated into a separate copy; complete coverage/terms review remains | [License review](PACKAGE-LICENSE-REVIEW.md) and [dated evidence](../results/release-readiness-20261105/README.md) |
| Test without removing working tools | Mini actual Standard-account native isolation and baseline GUI pass after a separate B retry; original failure/AES side effect retained | [Standard-account evidence](../results/mini-standard-account-20261108/README.md); no pristine-machine/account claim |
| Set up Developer ID/notarization | Xcode/notarytool available, zero valid Developer ID Application identities; owner confirms no membership; enrollment/team decision pending | [Signing guide](SIGNING-AND-NOTARIZATION.md); no certificate creation, keychain changes or Apple upload performed |
| New scientific FMU stress research | Resumed by the user, 2026-11-08 | Isolated single-FMU input-discontinuity and initialization cases first; preserve the accepted package |

For the team handoff, technical review can start with the recorded v1.27.2 patch groups. Porting to current upstream, submitting PRs, contacting maintainers, granting access or making the repository public are separate actions. This preparation does not claim that any team has accepted the patches or committed to macOS maintenance.

The user explicitly requested waiting until preparation is complete before reaching out to the OpenModelica team. Preserve the working laptop/Mac mini installations; fresh-account and denied-dependency tests are the immediate route, with a separate OS/host test later if needed.

The owner subsequently made a clean-install Mac mini available, subsequently correcting its chip to M2 Pro and reports a fresh OS with only ChatGPT installed. Its starting inventory and tool connection are pending; do not install dependencies or claim clean-machine acceptance until that inventory is recorded. The laptop omtest account is verified as a Standard user, with no test run yet. See [follow-up preflight](../results/fresh-user-and-mini-20261105/preflight.json).

A subsequent owner screenshot confirms the target's M2 Pro/32GiB, macOS27.2/build26B123 and no selected developer directory. No brew/cmake/ninja was found on PATH. See [baseline observations](../results/fresh-user-and-mini-20261105/screenshot-baseline.json). Full inventory and connection are still pending; make/python3 path presence alone is not toolchain validation.

The selected next route is a [local Mini session with one artifact transfer](MINI-LOCAL-HANDOFF.md). Remote setup is abandoned for this handoff. Git holds recipes/evidence; the app/source archive and offline Git bundle are transferred outside Git. Verify that transfer on the Mini before treating the laptop as unnecessary. Clean-Mini acceptance, complete distribution review and Developer ID/notarization remain open; the laptop omtest run remains unexecuted.

## Mini numerical continuation, 2026-11-05

[Mini evidence](../results/mini-relocated-20261105/README.md) now records all documented numerical routes passing with the relocated notice-integrated app under CLT/SDK 27.2. Its starting inventory already includes CLT/Homebrew. Direct OMEdit functional checks were exercised after an approval-mode change, but a confirmed result-tree Qt Cocoa accessibility exception blocks full GUI acceptance. High effort diagnosis would help; preserve the candidate and use a separate copy for any repair. The source transfer passes its outer hashes; one AppleDouble sidecar differs from the internal manifest. Complete distribution review and Developer ID/notarization remain open. No source rebuild, pristine-machine or blanket GUI acceptance is claimed.

## Current continuation, 2026-11-08

The user resumed steps 1–2 and scientific stress testing. Fresh package reconstruction and both numerical suites pass; all 24 Qt frameworks were replaced and tested separately. The per-image/static-archive source/notice inventory is now recorded, while compiled Chromium provenance, applicable distribution terms and hardened signing remain release gates. See [reconstruction](../results/reproducible-preview-20261108/README.md), [replacement](QT-REPLACEMENT.md) and [resumed science](SCIENTIFIC-STRESS-TESTS.md). Preserve the prior Mini Standard-account acceptance as evidence for its exact r2 bytes; this new artifact has not repeated that login/GUI test.

## Exact-preview GUI and reduced science, 2026-11-09

The reconstructed Nov8 app now passes owner-account baseline GUI acceptance on the original M2 Pro: visible Documentation, four numerical CSV runs, plotting, repeated result-tree operations and a cold relaunch. Payload/source binding and signature remain intact. Qt table-cache warnings persist, and this does not repeat the Mini Standard-account test on these exact bytes.

The [single-FMU reproducer](HELD-INPUT-REPRODUCER.md) distinguishes unmodified and locally repaired runtimes and explains the observed cross-host difference by communication-clock arithmetic. Read [the evidence](../results/gui-science-20261109/README.md). Next inspect that runtime sensitivity and seek a shorter synthetic failing sequence. Full Qt/Chromium provenance, distribution terms and signing remain separate release gates; upstream contact remains on hold.

The [CVODE runtime diagnosis](CVODE-CLOCK-DIAGNOSIS.md) is now complete for the frozen failing case. Read-only traces preserve its CSVs, and one restart at the final changed-input boundary removes the failure while preserving earlier values. Before promoting any general restart policy, test its scope across both clocks, nearby step/tolerance choices, unchanged inputs and initialization. No installed-runtime change or broader coupling expansion was made.

## Bounded restart regression, 2026-11-09

The [predeclared matrix](INPUT-RESTART-MATRIX.md) is complete:360/360 repaired runs pass; six of 360 unmodified controls reproduce the frozen failure. Both clocks, three exported tolerances/steps, initialization, duplicate setters and unchanged/temporarily restored inputs are covered. All 324 byte-identity checks and the independent 50-digit check of 72,000 points pass. See [results](../results/input-restart-matrix-20261109/README.md).

The next scientific scope is to review multiple real inputs, non-input real parameters and reset/reinitialization/state transitions for the general policy, then define focused regression cases where supported. Wider coupling and any installed-runtime promotion remain deferred. The matrix does not clear release/provenance/signing gates or authorize upstream contact.

## Input scope and reset review, 2026-11-09

The [next review](INPUT-LIFECYCLE.md) is complete for multiple inputs, fixed-parameter initialization and functional reset paths. It found an unsigned input-map guard bug, now corrected in the generated-FMU helper. All 384 focused trajectories pass, including 48 reset/fresh identities, and every CSV from the rerun 720-case matrix matches PR13. [Evidence](../results/input-lifecycle-20261109/README.md) preserves the legacy predicate and the distinction between functional success and leak/general-compliance claims.

Next rerun the established two-FMU acceptance with FMPy and regenerated Modelica-FMI wrappers using the corrected helper. This is existing-route regression before larger or event-rich coupling design. Live tunable parameters, rollback, allocation balance and concurrent instances remain untested. No installed-runtime promotion, release/signing clearance or upstream contact is implied.

## Established coupled-route regression, 2026-11-09

The [corrected-guard rerun](COUPLED-GUARD-REGRESSION.md) now passes FMPy and regenerated Modelica-FMI wrappers across the existing two gains/four steps, native references, repeats and reversed FMPy order. Independent numerical and actual-loader/resource checks pass; [evidence](../results/coupled-guard-20261109/README.md) preserves the verifier-layout assumption failure separately. The installed app remains unchanged under the recorded selective hashes; no new GUI or release result is claimed.

Next define one analytically checkable scalar FMU with a scheduled internal event and test event/input-change interaction at and between communication points. Keep this isolated before increasing coupling complexity. Live tuning, rollback, allocation balance and general compliance remain open; installed-runtime promotion and existing release/signing/contact gates remain separate.

## Scheduled-event boundary findings, 2026-11-09

The [scalar event matrix](SCHEDULED-EVENT.md) is complete as an investigation, not accepted:12 of 80 total workers return FMI fatal. Exact traces isolate CVODE restarts over one-increment intervals on either side of a scheduled event. Independent checking covers all 2,250 available observations; 230 are missing. The discrete-real-output export limitation is a separate reduced compiler finding. [Evidence](../results/scheduled-event-20261109/README.md) retains every failure and partial CSV.

Next design and predeclare a narrowly scoped FMU-local treatment of tiny internal substeps, with event/input ordering, reset-state preservation, neighboring endpoints and genuinely short intervals checked explicitly. Test a separate candidate, then rerun the existing held-input/lifecycle/coupled scope. Keep the current negative controls and accepted runtime intact. Larger coupling and promotion wait for this boundary; release/signing/upstream-contact gates remain separate.

## Tiny startup candidate and remaining accuracy case, 2026-11-10

The [narrow candidate](TINY-STEP-CANDIDATE.md) passes all 160 scheduled/neighbor cases and historical compatibility: all 720 input, 384 lifecycle and 26 coupled/native CSVs plus the loader repeat match prior evidence. The full focused gate remains failed because the combined policy exceeds the accuracy bound in eight large-time/large-derivative probes. [Evidence](../results/tiny-step-20261110/README.md) distinguishes accurate tiny first steps from later inactive-branch errors. No installation promotion is justified.

Next reduce that linear accuracy problem with constant-input and shifted-time controls; inspect automatic startup, represented solver time and dense output before changing the policy. Keep the threshold and acceptance limit fixed, preserve the candidate, and keep the separate discrete-real-output exporter defect isolated. Broader coupling and release/contact/signing gates remain unchanged.

## Absolute-time diagnosis and bounded clock experiment, 2026-11-10

The [time-origin diagnosis](TIME-ORIGIN-DIAGNOSIS.md) completes the preceding reduction: a one-step constant-input standalone CVODE case fails at time1024 and passes for the same elapsed duration at zero. Internal state advances with h while the stored absolute timestamp rounds differently; subsequent dense output quantitatively preserves the discrepancy. The 80-run matrix, 12 trace identities and six native comparisons are preserved in [dated evidence](../results/time-origin-20261110/README.md). The numerical gate remains failed; the current candidate and installation are unchanged.

Next predeclare a separate solver-local elapsed-clock experiment, explicitly mapping callbacks to physical model time. Check event/root/sample scheduling, restart and stop boundaries, returned state/time and uninterrupted continuation. Compare against these frozen failures and then rerun focused event/input/lifecycle/coupled regressions before considering promotion. Shifting this time-invariant fixture to zero is diagnostic, not a general model-time workaround. The exporter defect and release/contact/signing work remain separate.

## Elapsed-clock results and precision boundary, 2026-11-12

The [clock candidate](ELAPSED-CLOCK-CANDIDATE.md) passes all174 focused FMI trials and planned input/lifecycle/coupled compatibility tests. Physical-time equations and sample resets are verified. Its separate native root-enabled probe fails after physical-time rounding flattens the root function; the original full gate remains failed. The committed addendum limits compatibility conclusions to the existing roots-disabled FMI configuration. [Dated evidence](../results/elapsed-clock-20261112/README.md) preserves all failures, changed candidate bytes and unchanged controls.

The planned tests are complete. Before promotion or broader event coupling, define a precision policy for root-enabled physical-time callbacks and long uninterrupted integration, then predeclare discriminating tests. Keep the current candidate and original root failure frozen. Do not solve the root case by silently suppressing roots or rounding event times. Exporter repair, release/signing and upstream contact remain separate.

## Root precision and uninterrupted aging, 2026-11-12

The [predeclared boundary matrix](CLOCK-RESOLUTION-BOUNDARY.md) is complete. All 74 unchanged-input FMI trajectories pass through elapsed 2^20 seconds, with unchanged epochs. Native roots remain unaccepted: six fatal translated time-root runs include two repeats, and four absolute-clock state/mixed-root runs complete outside the 1e-10 bound. All 124 trajectories and logs are [preserved](../results/clock-resolution-20261112/README.md). Keep the candidate opt-in and the failed root gate intact; general root support needs a physical-time resolution and root-stopping contract. No installed runtime changed.

Next reduce the separate CS discrete-real-output exporter failure to a minimal source fixture and record generated-equation/state-selection behavior. Keep it separate from solver-clock repair; broader event coupling follows only within explicit tested FMI capabilities. Continue these bounded planned tests under the user's standing authorization. Release/source/signing gates and upstream contact remain separate.

## Minimal exporter trigger isolated, 2026-11-12

The [discrete-output reduction](DISCRETE-OUTPUT-EXPORT.md) completes the preceding task. ResetOutputStamp has only two variables, no input and no library dependency. Its native/ME routes pass; CS fails dynamic state selection. Removing reinit, making the continuous state local or making the discrete output local restores CS export. The simple discrete-output and sampled-input controls pass, narrowing the original claim. [Full evidence](../results/discrete-output-20261112/README.md) preserves all 71 compiler cases and 18 passing FMI trajectories, with three missing-FMU skips.

Next prepare an isolated compiler candidate that handles discrete output eligibility consistently in derivative introduction and generated reference mapping; removing the pass globally causes template errors. Rebuild separately and require the minimal failure, three single-edit controls, original mixed model and continuous-output derivative API control before considering promotion. Preserve the existing clock/root failure gates and accepted installation. Private review/merge remains authorized; upstream contact, access changes and release/signing work remain separate.

## Paired compiler repair passes, 2026-11-14

The [two-guard compiler candidate](DISCRETE-OUTPUT-CANDIDATE.md) completes the preceding isolated repair gate. All 58 candidate artifacts pass, while the matched control preserves the original/minimal/repeat CS failures. All 37 runnable CS workers and 70 continuous-output derivative observations pass; 39 candidate derivative maps omit discrete outputs. [Evidence](../results/discrete-output-fix-20261114/README.md) preserves the control, rebuild corrections and unchanged installed files.

Next run the portable patch through the normal fresh source/CMake compiler build and broaden compiler/FMI regressions before considering installation or release integration. The present result regenerates and compiles two modules plus records and relinks against preserved original inputs; it is not a clean full compiler build. Keep prior root/clock failures and accepted packages intact. Planned testing/private review remains authorized; upstream contact, access changes and release signing remain separate.

## Fresh compiler build and broader regression complete, 2026-11-15

The [full CLI build](DISCRETE-OUTPUT-FULL-BUILD.md) closes the preceding compiler-build gap. A new source/build/install/cache tree passes normal bootstrap/compiler/runtime compilation and all focused/broader planned tests. [Evidence](../results/discrete-output-full-build-20261115/README.md) includes exact trajectories, actual loader checks and preserved setup failures. No existing app was replaced.

Next build a separate full GUI preview with the experimental compiler patch and the explicit accepted GUI/packaging repairs. Revalidate visible Documentation, simulation/plotting/result-tree behavior and package relocation with its new bytes before considering app promotion. Keep the older root/clock gates open and their experiments opt-in. Upstream contact, access changes and release signing remain separate.

## Separate rebuilt GUI preview accepted, 2026-11-15–16

The [GUI/compiler continuation](DISCRETE-OUTPUT-GUI.md) completes the preceding build/integration gate. The relocated candidate passes native dependency isolation, independent FMI/coupled acceptance, all58 focused artifacts and visible GUI checks, including GUI export of the previously failing minimal model. Original app/configuration and candidate integrity are unchanged; [evidence](../results/discrete-output-gui-20261115/README.md) binds the exact tested bytes.

The planned integration tests are complete. Next consider a versioned candidate promotion/transfer while retaining the current working preview, or prepare the bounded compiler repair for later maintainer review. A new host/account must test these new app bytes explicitly. The two-line patch remains opt-in; earlier solver-clock/root failures and release/source/signing gates stay open. Upstream contact and repository access changes remain on hold.
