# Draft cover note for the OpenModelica team

Unsent draft. The repository is private; arrange recipient access or provide the verified tracked-tree archive before sending. Named handoff: `om-team-review-2026-11-16`; the accompanying receipt binds the exact commit, tree and archive SHA256. No binary is included.

---

Hi everyone,

I've put together a repository with the recipes, patches and test results from our work on native Apple Silicon builds of OpenModelica v1.27.2. The aim is to make the work reproducible and give you concrete cases to review for macOS support.

The earlier CLI/OMEdit/OpenIPSL/FMI baseline was rebuilt on an M2 Pro Mac mini and an M2 Max laptop. We also tested a relocated preview on a separate Mini, including a Standard account. The latest addition is a small compiler repair for CS export of a model with a reinitialized continuous output and a sampled discrete Real output. It passed fresh full CLI and GUI builds, the focused 58-artifact matrix and the documented numerical/interactive checks. That latest candidate was tested on the original Mac and has its own app profile; it has not replaced the working app or been repeated on another Mac.

Please start with [the review guide](OM-TEAM-REVIEW.md), then [the patch index](PATCH-REVIEW-INDEX.md). They separate OpenModelica changes from Qt, OMSimulator and Modelica-FMI work, and point to the minimal reproducer and build instructions. Source pins, failed attempts and numerical evidence are included. The solver clock/root experiments still have unresolved failures and are kept separate from the compiler repair.

It would help to agree on a target upstream branch, the order in which you'd like to review the patches, and a macOS/Qt/CI profile the team would consider maintaining. We haven't tested these changes against current upstream branches. This is a source and evidence handoff; it does not claim a pristine-machine rebuild, general FMI compliance or a supported signed installer.

Repository: [ALSETLab/om-macos](https://github.com/ALSETLab/om-macos), handoff tag `om-team-review-2026-11-16`.

Original ALSETLab contributions are available under BSD-3-Clause; third-party terms and authorship are retained. If there is a particular patch or test you would like us to prioritize, please let me know.

Best,
Luigi
