# Draft cover note for the OpenModelica team

Draft only. No message has been sent. Arrange repository access and use the final commit/archive identifier before sharing. The owner selected BSD-3-Clause for original ALSETLab material on 2026-11-04.

---

We have prepared a repository documenting a native Apple Silicon macOS build of OpenModelica v1.27.2. The build and its documented CLI, OMEdit, OpenIPSL and FMI acceptance routes were reproduced on an M2 Pro Mac mini and an M2 Max laptop. The repository includes exact source pins, build/dependency inventories, targeted patches, failed attempts and numerical evidence.

We would like to make this work available to the OpenModelica team as a starting point for evaluating native macOS support. The review guide separates candidate OpenModelica changes from Qt/OMSimulator/Modelica-FMI fixes and local model/export workarounds. The repository is a recovery and review package; a relocatable installer, full upstream regression coverage and a supported macOS version matrix remain to be developed.

Please start with `docs/OM-TEAM-REVIEW.md`, then `docs/PATCH-REVIEW-INDEX.md` and `REBUILD.md`. The numerical/interactive baseline is commit `060d919c23b9b07a29e17f6bdddfc231fa7de508`; the accompanying handoff snapshot adds the review material. Historical M2 Pro evidence is preserved separately from the laptop results.

It would be useful to agree on a target upstream branch, the preferred order for reviewing the small build/runtime fixes, and the macOS/Qt/CI profile the team would consider maintaining. The repository does not claim general FMI compliance or support beyond the documented tests. New stress-test research is currently paused.

Repository: https://github.com/ALSETLab/om-macos (private; access must be arranged before sending).

Original ALSETLab material is available under BSD-3-Clause. Upstream third-party licenses and notices are preserved; see `LICENSE-SCOPE.md` and `THIRD_PARTY_NOTICES.md` for the boundary of the grant.
