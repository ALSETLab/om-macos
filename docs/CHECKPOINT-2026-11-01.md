# Historical local checkpoint

Sanitized record of the original project. Use the repository README and REBUILD.md for current repository paths and instructions. Local authorization statements describe the original session only.

# OpenModelica on macOS Apple Silicon

**Current checkpoint: 2026-11-01 — native CLI and the scoped OMEdit workflow pass on this Mac.** The final app opens from Finder, loads Modelica 4.0.0, browses library classes, renders Documentation, and simulates and plots the validation model. Open/edit/save and clean relaunch also passed. The numerical result matches the CLI baseline.

Open the validated app at `/Users/USER/Developer/om-macos-build/install-gui-v1.27.2-apple-04/Applications/OMEdit-QtFix.app`.

**Coupled FMUs now pass a scoped linear validation (2026-11-01):** two FMI2 CS-only units exchange real inputs in FMPy, Modelica-FMI and OMEdit. Four communication step sizes, two input-dependency cases and repeated runs agree with an independent analytical reference and show first-order convergence. Local fixes in the new FMUs/wrappers handle changed-input solver history and initialization; existing installations remain unchanged. Open `Coupled_FMI_CS.mo` using [the usage guide](../USAGE.txt). See [results and limits](../results/FMI-COUPLED.txt) and [reproduction recipe](../plans/FMI-COUPLED-RECIPE.txt). Larger nonlinear/event-rich coupling and FMI3 remain future scope.

**FMI follow-up (2026-11-01):** native FMI 2.0 Model Exchange export passes in FMPy. Isolated repairs now also pass in OMSimulator and OpenModelica re-import, including direct OMEdit simulation and plotting. Five repeated re-import results and the GUI result are identical; maximum voltage difference from native simulation is 6.33e-8 pu. Open `user-models/SMIB_FMI_ME.mo` using the [usage guide](../USAGE.txt). See [repair results](../results/FMI-IMPORT-REPAIR.txt), [repair recipe](../plans/FMI-REPAIR-RECIPE.txt), and [original export acceptance](../results/FMI-ACCEPTANCE.txt). The accepted app remains unchanged; the wrapper selects the repaired libraries explicitly.

**Modelica-FMI Co-Simulation now passes in both export forms:** the original dual-interface route remains available, and a separate SMIB wrapper now exports a genuine **CS-only FMU** by explicitly retaining three generator states. Five runs in each host, output-derivative checks, and direct OMEdit simulation/voltage plotting pass; the GUI CSV matches the Modelica-FMI CLI output. Open `SMIB_FMI_CS_Only.mo` after the local FMI library using the [usage guide](../USAGE.txt). See [CS-only results](../results/FMI-CS-ONLY.txt) and [reproduction recipe](../plans/FMI-CS-ONLY-RECIPE.txt). This is a model-specific state-selection workaround; the original unmodified CS-only export still fails. The [earlier library repair](../results/FMI-CS-REPAIR.txt) and dual-interface example are retained.

**Daily-use follow-up (2026-11-01):** `Nordic44_Mac.mo` now saves the workaround and has compiled, simulated 0..10 seconds, and plotted directly in OMEdit. Its CSV matches the earlier isolated result exactly. A Finder launcher and Models shortcut are in `~/Applications/OpenModelica Mac`; start with [the usage guide](../USAGE.txt). SMIB, IEEE9, IEEE14 and Nordic44 completed the documented numerical checks. SMIB uses tighter tolerances; Nordic44 passes at 1e-6/1e-7 but times out at 1e-8 after its t=2 event. See [OpenIPSL acceptance](../results/OPENIPSL-ACCEPTANCE.txt), [original diagnosis](../results/NORDIC44-DIAGNOSIS.txt) and [recovery recipe](../plans/NORDIC44-RECOVERY.txt). Original library files and global translation settings are unchanged.

Two observed GUI defects were repaired: a Qt graphics backend mismatch and an upstream Qt Cocoa accessibility crash. The latter uses an app-local plugin built from Qt's merged fix; Homebrew's Qt binaries are unchanged. **Rebuild or remove that plugin before changing Qt versions**, because it uses Qt private ABI. See [interactive acceptance](../results/GUI-INTERACTIVE.txt), [build manifest](../results/GUI-BUILD-MANIFEST.json), [GUI recipe](../plans/GUI-BUILD-RECIPE.txt) and [Qt plugin recipe](../plans/QT-COCOA-FIX-RECIPE.txt).

The accepted CLI remains `cli-v1.27.2-apple-03`. Earlier GUI apps are preserved for comparison. The app uses this Mac's Homebrew libraries and its recorded local prefix; it is not a portable redistributable bundle. All build/package/computer-use task authorization is already granted.

The macOS update is complete: local inspection verified **macOS 27.2 (26B123)**. See the [post-update check](../results/MAC-POST-UPDATE.txt). Its earlier build-pause status is superseded by the authorization above.

The machine is an Apple M2 Pro Mac mini with 32 GB RAM, running macOS 27.2 with Xcode/SDK 27.2 and a native Homebrew toolchain. The CLI phase needed no dependency changes. The GUI phase added 19 Homebrew formulas, including Qt6 and OpenSceneGraph; the Cocoa plugin fix added molten-vk and vulkan-headers. No existing formula versions changed. Accepted profile `cli-v1.27.2-apple-03` passes Decay, pinned MSL 4.0.0 ChuaCircuit, the installed-library audit, and independent loading of the four FFI libraries.

Start with [the completed trial](../results/CLI-TRIAL.txt), [the concrete CLI recipe](../plans/CLI-BUILD-RECIPE.txt), and [the staged runner](../scripts/run-cli-trial.sh). Earlier failed attempts, preflight and preparation reports are preserved. Do not rerun checkout/patch/test creation stages against existing directories; the recipe describes reproduction in a fresh root.

The earlier Homebrew `libiconv` minimum-OS mismatch is resolved. The recipe uses Apple's matching SDK header/link-stub pair and deployment target 27.2; this choice has now passed build and runtime validation.

The compiler is available without changing shell startup files:

```bash
/Users/USER/Developer/om-macos-build/install-cli-v1.27.2-apple-03/bin/omc --version
```

This validates the CLI and C simulation runtime. The scoped OMEdit workflow passed; the full upstream regression suite has not been run. The upstream MSL checkout emits a ModelicaServices compatibility warning; visualization/platform services remain outside this acceptance scope.

## Research and reproducibility

- [Original research](../research/RESEARCH-2026-10-31.txt) and [known failures](../research/KNOWN-FAILURES.txt) preserve the earlier research phase.
- [Staged build plan](../plans/BUILD-PLAN.txt) covers CLI, OMEdit and optional capabilities separately.
- [Source register](../research/SOURCES.json) records the original research references.
- [Recipe source audit](../research/RECIPE-SOURCE-AUDIT-2026-10-31.json) records the pinned source files rechecked through GitHub in this Mac session.
- [Release and recursive submodule pins](../research/SOURCE-PINS-v1.27.2.json) records v1.27.2 at `4f2b2b1d9475214ff7fdcf234133226e426c3fb9` and all eight recursive submodules. The local checkout was verified against every pin before patching.

The stable CLI profile comes first. Three local patches make OMSICpp obey the C++ runtime OFF option, fix explicit ARM64 target detection, and correct installed FFI-library search paths on macOS. Boost remains required by ParModelica. Optional OpenMP/OpenCL and PRIMME are deferred. This trial uses patched stable source. Stable v1.27.2 OMEdit uses Qt6 and OpenSceneGraph; the earlier inspected development branch uses Qt Quick3D. Keep those profiles separate.

An additional draft, `plans/CLI-BUILD-RECIPE.md`, appeared during preparation and is preserved. Use [CLI-BUILD-RECIPE.txt](../plans/CLI-BUILD-RECIPE.txt) as the current recipe: it reconciles independently verified findings and the local `libiconv` minimum-OS concern. Do not mix commands from the two drafts.

## Local workspace

This project is at `/path/to/om-macos`. Keep decisions, concise evidence and progress here and in the current Mac chat; no Windows relay is needed.

The source, build, install, test and cache directories are under `~/Developer/om-macos-build`, outside Dropbox. Full logs live there; compact evidence is retained here. A `.gitignore` does not stop Dropbox syncing.

- `research/`, `plans/`, `results/` — evidence, future recipe and checkpoints.
- `scripts/macos-preflight.sh` — reviewed inventory helper; no installation or compilation.
- `models/` — Decay and pinned-MSL acceptance scripts; execution status is recorded in results.
- `logs/`, `patches/`, `work/` — compact diagnostics, reviewed patches and small scratch files.
- `scripts/Start-Codex.ps1` — retained helper from the original Windows setup.

This is a project preparation folder, not an OpenModelica checkout. No Git repository has been initialized here by this work. `AGENTS.md` records the authorization boundary for subsequent sessions.
