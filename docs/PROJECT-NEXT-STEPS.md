# Project next steps

Updated 2026-11-04. The M2 Max rebuild, GUI acceptance, OpenIPSL 3.1.0 follow-up and documented numerical FMI routes are complete. Evidence baseline: `060d919c23b9b07a29e17f6bdddfc231fa7de508`.

| Task | Current state | Completion evidence |
| --- | --- | --- |
| Prepare repository for OpenModelica team reuse | Complete for technical review: guide, patch index, draft cover note and source checks prepared; original ALSETLab material licensed BSD-3-Clause | [Review entry point](OM-TEAM-REVIEW.md) and [license scope](../LICENSE-SCOPE.md); no team contact or access change made |
| Freeze a named laptop baseline | Complete: `validated-m2max-2026-11-04` points to `060d919` | Annotated acceptance tag; original M2 Pro tag unchanged; no binary release claimed |
| Reliable everyday launcher | Complete: final guarded cold launch, exact app target, catalog and different-installation rejection pass | [Daily use](DAILY-USE.md) and [dated evidence](../results/daily-use-20261104/README.md); original apps preserved |
| Version-selectable regression commands | Complete numerical scope: both pinned versions pass the documented model/FMI routes | Explicit revision checks, fresh Nordic44/FMUs/wrappers, unchanged criteria and negative controls; [results](../results/daily-use-20261104/README.md) |
| Distributable app/package | Ad-hoc preview passes moved-package numerical/dependency/signature and same-host GUI checks; release gates remain | [Packaging](NATIVE-PACKAGE.md): Developer ID/notarization, transitive notice/source review and fresh-user/second-host acceptance remain |
| New scientific FMU stress research | Paused at the user's instruction | Resume only when requested; existing validation does not establish the proposed new cases |

For the team handoff, technical review can start with the recorded v1.27.2 patch groups. Porting to current upstream, submitting PRs, contacting maintainers, granting access or making the repository public are separate actions. This preparation does not claim that any team has accepted the patches or committed to macOS maintenance.
