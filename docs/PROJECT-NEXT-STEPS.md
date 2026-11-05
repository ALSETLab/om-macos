# Project next steps

Updated 2026-11-04. The M2 Max rebuild, GUI acceptance, OpenIPSL 3.1.0 follow-up and documented numerical FMI routes are complete. Evidence baseline: `060d919c23b9b07a29e17f6bdddfc231fa7de508`.

| Task | Current state | Completion evidence |
| --- | --- | --- |
| Prepare repository for OpenModelica team reuse | Complete for technical review: guide, patch index, draft cover note and source checks prepared; original ALSETLab material licensed BSD-3-Clause | [Review entry point](OM-TEAM-REVIEW.md) and [license scope](../LICENSE-SCOPE.md); no team contact or access change made |
| Freeze a named laptop baseline | Complete: `validated-m2max-2026-11-04` points to `060d919` | Annotated acceptance tag; original M2 Pro tag unchanged; no binary release claimed |
| Reliable everyday launcher | Pending | Clearly named launch entry uses the tested prefix and library paths, preserves existing apps and passes cold-launch/library-catalog checks |
| Version-selectable regression commands | Pending | Select pinned OpenIPSL 3.1.0 or 3.2.0-dev with explicit revision checks and fresh outputs; preserve current criteria and historical reports |
| Distributable app/package | Pending, after launcher/regression work | Dependency/license inventory, relocation and fresh-user checks, GUI/numerical acceptance, and an agreed signing/notarization route |
| New scientific FMU stress research | Paused at the user's instruction | Resume only when requested; existing validation does not establish the proposed new cases |

For the team handoff, technical review can start with the recorded v1.27.2 patch groups. Porting to current upstream, submitting PRs, contacting maintainers, granting access or making the repository public are separate actions. This preparation does not claim that any team has accepted the patches or committed to macOS maintenance.
