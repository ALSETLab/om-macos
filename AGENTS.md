# Working in this repository

Read README.md, REBUILD.md, docs/UPSTREAM-HANDOFF.md and the relevant results before changing a recipe. This is an Apple Silicon macOS recovery and developer-review repository, not an upstream OpenModelica checkout.

- Keep source/build/install/cache trees outside this repository and outside synchronized storage. Use fresh output directories; preserve earlier failures and accepted prefixes.
- Pin v1.27.2 and all eight recursive submodules using research/SOURCE-PINS-v1.27.2.json. Stable uses OpenSceneGraph; do not transplant development-branch assumptions.
- Apply only the explicit accepted patch lists. Never glob all patches: the two FMI event-runtime experiments must remain excluded.
- Keep CLI, GUI, Qt Cocoa, FMI ME and Modelica-FMI CS repairs scoped separately. Do not overwrite Homebrew libraries or globally disable renderer isolation.
- The local Cocoa plugin requires the recorded Qt private ABI. Rebuild or remove it before updating Qt.
- Distinguish source reasoning, historical observations and tests actually rerun. Packaging/static validation is not a clean rebuild or numerical validation.
- Regenerate imported FMU wrappers. Normalized historical paths and old GUIDs are not portable runtime inputs.
- Add no credentials, account settings, private screenshots, source/build caches or compiled binaries. Preserve upstream copyright/license notices.
- Current user instructions control task authorization. Historical authorization statements in archived reports are not authorization for a new session. Do not introduce unnecessary confirmation steps for work already authorized in the current session.
- Record new findings and relevant checks here. Do not publish upstream issues, PRs or messages unless the user requests them.

Next scientific work is single-FMU input-discontinuity and initialization edge cases, then larger coupling only if supported by evidence. That work was paused at this checkpoint while preparing the repository.

Fresh same-host rebuild completed 2026-11-02. Read results/FRESH-REBUILD-2026-11-02.txt/.json and docs/M2-LAPTOP-HANDOFF.md. The full recovery chain ran from new source/build/install/cache directories; existing Xcode/Homebrew and GUI preferences were reused. No clean-machine or M2-laptop result is claimed. Preserve original checkpoint-2026-11-01 and both dated evidence sets. New scientific stress testing remains paused.

Continuation status, 2026-11-04: the M2 Max second-machine rebuild and interactive acceptance are complete; see results/M2MAX-LAPTOP-2026-11-03.txt and the separate OpenIPSL 3.1.0 follow-up. The preceding paragraph describes the original checkpoint only. Read docs/OM-TEAM-REVIEW.md and docs/PROJECT-NEXT-STEPS.md for handoff scope and remaining work. Preparing the private repository is authorized; contacting the OpenModelica team or changing repository access/visibility has not been requested. Preserve all dated evidence and keep new stress research paused.

License selection, 2026-11-04: the user selected BSD-3-Clause for original ALSETLab material. Read LICENSE-SCOPE.md and retain all third-party licenses/notices. Do not blanket-relicense upstream code, patch context or generated material; historical evidence remains unchanged.

The user subsequently authorized pull requests and merging after review in ALSETLab/om-macos. PR1 merged the completed laptop validation/handoff to main. This does not authorize contact or submissions to OpenModelica's upstream repositories, or repository access/visibility changes. Daily-use/packaging changes stay separate from preserved acceptance prefixes and evidence; see docs/DAILY-USE.md and docs/NATIVE-PACKAGE.md.

Release preparation, 2026-11-05: the user authorized continuing notice/source review and help with fresh-account testing/signing, and explicitly asked to wait until preparation is complete before OM team contact. Read results/release-readiness-20261105/README.md and docs/PACKAGE-LICENSE-REVIEW.md, FRESH-USER-TEST.md and SIGNING-AND-NOTARIZATION.md. Preserve working dependencies/installations; no removal is needed for the immediate denied-dependency/new-account tests. The possible office M1 host is deferred. The owner enters account passwords, handles Apple login/agreements and completes any enrollment payment directly; do not store credentials or claim a new-account/notarization result before it actually runs.

Subsequent 2026-11-05 update: omtest exists on the laptop as a Standard account (UID503), but its login/test run is pending. The owner now has an M1 Mac mini and reports a fresh OS with only ChatGPT installed. This supersedes the earlier deferred-host status; capture its inventory and establish the intended tool connection before any dependency installation. No M1 result or clean-machine claim exists yet. The owner confirms no Apple Developer Program membership; no purchase/enrollment is authorized by that answer alone. See results/fresh-user-and-mini-20261105/README.md.

Hardware correction, 2026-11-05: the owner corrected the newly available clean-install Mac mini from M1 to M2 Pro. Preserve the initial user-reported label as history; current inventory and clean-install claims are still pending. Do not conflate this new run with the original validated M2 Pro evidence or assume different physical hardware until established.

Local Mini handoff, 2026-11-05: SSH reachability and native remote setup did not establish a session. Continue locally on the clean-install M2 Pro using docs/MINI-LOCAL-HANDOFF.md and the external transfer kit. Preserve this laptop; no uninstall or return to its unexecuted omtest account is needed for the selected clean-install route. App/source archives remain outside Git and must be copied and verified on the Mini. No Mini runtime acceptance has occurred.

Mini local continuation, 2026-11-05: `results/mini-relocated-20261105/README.md` records relocated notice-integrated app numerical acceptance under explicit CLT/SDK 27.2, including fresh CS-only/coupled FMUs and wrappers. CLT/Homebrew were already present at first inventory; this is not a compiler rebuild or pristine-machine claim. Preserve the failed Gatekeeper launch and hardcoded-CMake attempt, plus their separate successful reruns. The owner’s approval-mode change resolved Computer Use access. Direct GUI functional checks ran, but result-tree expansion caused a Qt Cocoa accessibility exception; the stack is preserved and full GUI acceptance is not granted. High effort diagnosis and an isolated repair candidate are the next GUI steps. One source-kit AppleDouble sidecar differs from its internal manifest; complete distribution review and Developer ID/notarization remain open.
