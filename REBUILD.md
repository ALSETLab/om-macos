# Recover the recorded installation

For the short copy-and-paste build path, start with [Build locally](docs/BUILD-LOCALLY.md).
This document retains the detailed recovery, validation and optional FMI steps.

For the separately tested discrete-output compiler candidate, follow [the full CLI recipe](docs/DISCRETE-OUTPUT-FULL-BUILD.md) or [full GUI candidate recipe](docs/DISCRETE-OUTPUT-GUI.md). These explicitly add the experimental patch and preserve the default baseline recipe below. Neither route replaces an existing installation.

The full documented build/recovery chain passed on the original M2 Pro in fresh directories on 2026-11-02. See [the fresh rebuild report](results/FRESH-REBUILD-2026-11-02.txt). Existing Xcode/Homebrew were reused in that run. The [M2 Max laptop continuation](results/M2MAX-LAPTOP-2026-11-03.txt) subsequently restored dependencies and passed the full documented CLI/GUI/OpenIPSL/FMI scope on2026-11-03–04; those runs did not establish a pristine clean-machine test. A later [fresh-Mac GUI baseline](docs/CLEAN-MAC-RESULT-20261211.md) has a compact collection received and verified on 2026-12-12. See [the handoff](docs/M2-LAPTOP-HANDOFF.md) for its original checklist and dated completion.

Use a native ARM64 Mac, an unsynced build directory and a dedicated Bash session. These recipes recreate the recorded layout. Never run a checkout, patch or output-creation stage over an accepted directory. On the original Mac those directories already exist: choose a new root for a rebuild.

The tested versions are macOS/SDK27.2, Xcode27.2, AppleClang21, CMake4.4.5, Ninja1.13.2, GNU Make4.4.1, ccache4.14.2, Boost1.92.0_1, gettext1.0, pkgconf3.0.10 and Corretto11.0.22. See the [CLI manifest](results/CLI-BUILD-MANIFEST.json) and [complete GUI dependency inventory](results/GUI-BUILD-MANIFEST.json). The recipes assume Homebrew at `/opt/homebrew` and Corretto at `/Library/Java/JavaVirtualMachines/amazon-corretto-11.jdk/Contents/Home`.

The historical builds did not record a complete Homebrew lock. [Clean Mac setup](docs/CLEAN-MAC-SETUP.md) now provides a reconstructed installation script with pinned brew/core commits and direct dependency versions; the Mac session reports a successful native GUI run, with [scope and evidence limits](docs/CLEAN-MAC-RESULT-20261211.md). Installing today's formulas can change the experiment. Restore the recorded versions or explicitly record a new toolchain profile and revalidate it. Exact source pins alone cannot guarantee identical binaries when the SDK, compiler or Homebrew bottles differ.

```bash
cd /absolute/path/to/om-macos
export PROJECT="$(pwd -P)"
export OM_BUILD_ROOT="$HOME/Developer/om-macos-build"
export BASE="$OM_BUILD_ROOT"
export OMC="$BASE/install-gui-v1.27.2-apple-04/bin/omc"
```

Set `OM_JAVA_HOME` to an isolated Corretto11 `Contents/Home` directory when preserving system Java installations. Its default remains the recorded system JDK path.

`OM_BUILD_ROOT` is supported by the CLI/GUI/Qt build helpers. FMI runners accept `--base`, `--root` or explicit paths as shown below. Some historical diagnostic/report scripts still assume the original `~/Developer/om-macos-build` layout; they are not required to rebuild. Run code blocks here from the repository root unless an explicit `cd` is shown.

## 1. Toolchain and CLI

Install Xcode and Corretto11 using their official distributions, select Xcode, and verify SDK/clang/JDK versions. Required Homebrew formula names for the CLI are `cmake ninja make ccache gettext boost pkgconf autoconf automake libtool`; GUI additions are `qtbase qtwebengine qt5compat qtsvg qttools open-scene-graph` and their dependencies. The Cocoa repair additionally needs `molten-vk vulkan-headers`. The FMI Python environment uses native Python3.15.2. These are dependency names, not a guarantee that the current formula versions match the recorded ones.

Review [the CLI recipe](plans/CLI-BUILD-RECIPE.txt), then execute each stage separately and inspect its log/exit status before the next:

```bash
bash scripts/run-cli-trial.sh inventory
bash scripts/run-cli-trial.sh checkout
bash scripts/run-cli-trial.sh patch
bash scripts/run-cli-trial.sh configure
bash scripts/run-cli-trial.sh build
bash scripts/run-cli-trial.sh install
bash scripts/run-cli-trial.sh smoke
bash scripts/run-cli-trial.sh msl
```

The checkout stage verifies v1.27.2 and all eight recursive gitlinks. `patch` applies exactly three accepted CLI patches. The MSL test fetches vanilla v4.0.0 at `6626538a236a34a390655b55d5e8c906bfe31772`; it is distinct from the package-manager MSL used later. Finish with the Mach-O and independent FFI probes documented at the end of the CLI recipe. A process exit0 alone does not prove Modelica translation/simulation succeeded. When auditing an isolated rebuild, pass `--forbid-prefix /absolute/path/to/previous-build-root` to `scripts/audit-macho.py` to detect accidental links to the old installation. Build/source-directory checks use the selected prefix location, not a fixed root name.

## 2. OMEdit and Qt Cocoa

After the GUI dependencies match the manifest, use the [GUI recipe](plans/GUI-BUILD-RECIPE.txt):

```bash
bash scripts/run-gui-trial.sh source
bash scripts/run-gui-trial.sh configure
bash scripts/run-gui-trial.sh build
bash scripts/run-gui-trial.sh install
bash scripts/run-gui-trial.sh smoke
bash scripts/run-gui-trial.sh msl
```

`source` now creates a separate fresh checkout and log directory and applies exactly five accepted patches. Historical `prepare-*` stages are recovery records from the original investigation; they are not steps in this clean sequence.

For the Cocoa fix, create `$BASE/qt-cocoa-6.12.0-fix01/downloads`, download both inputs at the exact URLs in [QT-COCOA-FIX-RECIPE.txt](plans/QT-COCOA-FIX-RECIPE.txt), and verify the recorded SHA256 hashes. Then:

```bash
python3 scripts/prepare-qt-cocoa-fix.py
cmake -S "$BASE/qt-cocoa-6.12.0-fix01" \
  -B "$BASE/qt-cocoa-6.12.0-fix01/build03" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qtbase \
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=27.2
cmake --build "$BASE/qt-cocoa-6.12.0-fix01/build03" --parallel 4
python3 scripts/package-qt-cocoa-fix.py
```

Use the resulting `install-gui-v1.27.2-apple-04/Applications/OMEdit-QtFix.app`. The plugin is tied to Homebrew Qt6.12.0_2 private ABI. Rebuild or remove it when Qt changes. For isolated libraries, set OMEdit Options > Libraries > MODELICAPATH to `$BASE/libraries:$HOME/.openmodelica/libraries` (expand both variables to absolute paths when entering the GUI field); verify the pinned MSL loads and Install Library lists package names/versions after a cold launch. The package catalog requires the default user-library directory on MODELICAPATH; an isolated-only path loads pinned models but disables the package manager. Keep CLI/FMI test runners isolated with `OPENMODELICALIBRARY="$BASE/libraries"` as documented below. Set its working directory under the fresh build root. Repeat the bundle/dependency checks and actual GUI acceptance in the Qt recipe; static checks cannot establish visible Documentation, accessibility stability or plotting. In Simulation Setup, use a filename in Result File; this version prepends its working directory even when an absolute path is entered. Preserve the generated CSV afterward for checking.

## 3. Installed Modelica libraries and FMPy

Installing a package and loading it into OMEdit are separate actions. If Install Library reports success but the package is absent from the Libraries tree, use File > Open Model/Library File(s) and select its installed `package.mo`, for example `$HOME/.openmodelica/libraries/OpenIPSL 3.1.0/package.mo`. Loading this release is separate from the pinned OpenIPSL3.2.0-dev numerical validation below.

The additional [OpenIPSL 3.1.0 laptop acceptance](results/openipsl-3.1.0-20261104/README.md) reruns the same four cases and documented numerical FMU routes at revision `0ee96c3bcf71330916fbaba60a82eeaac5e1ffb5`. Its source-adaptation patch records only version/revision substitutions; the validated recipe and numerical criteria remain unchanged.

The official package-manager command in `models/install-gui-msl.mos` originally installed MSL4.0.0+maint.om. OpenIPSL3.2.0-dev was installed at a recorded revision. A later package index may resolve the same version name to a different commit. Use [the pinned library recovery guide](docs/LIBRARY-RECOVERY.md) and compare metadata before validation. For an isolated recovery, restore to `$BASE/libraries`, export `OPENMODELICALIBRARY="$BASE/libraries"`, and pass `--libraries "$BASE/libraries"` to the FMI/OpenIPSL runners. This avoids replacing existing packages.

Create the Python environment at the layout expected by the downstream runners:

```bash
mkdir -p "$BASE/fmi-acceptance-20261101-01"
/opt/homebrew/bin/python3 -m venv "$BASE/fmi-acceptance-20261101-01/fmpy-venv"
export PY="$BASE/fmi-acceptance-20261101-01/fmpy-venv/bin/python"
env -u PIP_INDEX_URL -u PIP_EXTRA_INDEX_URL -u PIP_FIND_LINKS \
  -u PIP_TRUSTED_HOST -u PYTHONPATH PIP_CONFIG_FILE=/dev/null \
  "$PY" -m pip --disable-pip-version-check --no-input install \
  --index-url https://pypi.org/simple --only-binary=:all: --require-hashes \
  --report "$BASE/fmi-acceptance-20261101-01/pip-install.json" \
  -r "$PROJECT/scripts/fmi-requirements.txt"
"$PY" scripts/run-fmi-validation.py \
  --root "$BASE/fmi-acceptance-20261101-01/final" \
  --install "$BASE/install-gui-v1.27.2-apple-04" --libraries "$BASE/libraries"
```

This produces the ME FMU and native reference used by subsequent steps. The wheel lock is specific to native Python3.15.2 and FMPy0.3.32. The original installation passed, and the 2026-11-02 fresh rebuild successfully recreated this environment from the hash lock using fresh downloads. `results/reference/SMIB-native.csv` preserves the original reference as evidence, but a rebuild should generate and inspect its own reference.

For daily-use OpenIPSL checks, see [the acceptance report](results/OPENIPSL-ACCEPTANCE.txt), `scripts/check-openipsl.py --help`, and [the Nordic44 recipe](plans/NORDIC44-RECOVERY.txt). Do not interpret the model-specific tearing settings as a universal compiler fix.

The [daily-use guide](docs/DAILY-USE.md) adds a one-command numerical regression with explicit `--openipsl-version 3.1.0` or `3.2.0-dev`, revision checks and fresh Nordic44/FMUs/wrappers. Defaults retain the original pinned profile. This does not replace the staged rebuild above or constitute another compiler build. The [developer-preview package](docs/NATIVE-PACKAGE.md) has separate relocation, GUI and release requirements.

## 4. FMI2 Model Exchange repairs

Keep the profile04 build tree: its static zlib archive is a required input. From [the ME recipe](plans/FMI-REPAIR-RECIPE.txt):

```bash
python3 scripts/prepare-fmi-repairs.py --base "$BASE" \
  --output-directory "$BASE/fmi-repair-rebuild-01"
"$PY" scripts/check-fmi-repairs.py \
  --install "$BASE/fmi-repair-rebuild-01/install-test" \
  --fmu "$BASE/fmi-acceptance-20261101-01/final/export/OpenIPSL_SMIB_FMU.fmu" \
  --native "$BASE/fmi-acceptance-20261101-01/final/native/result.csv" \
  --output-directory "$BASE/fmi-repair-rebuild-01/acceptance"
```

Only fmi4c architecture detection, the Python getTime signature, the Boolean-array ABI and static zlib linkage are repaired. Do not apply the two event-runtime experiments. `models/SMIB_FMI_ME.mo` is a historical GUI snapshot; adapt a freshly imported wrapper to the new repaired archives and extracted resources before GUI acceptance. The original accepted app's generic importer remains unchanged.

## 5. Modelica-FMI Co-Simulation

Follow [FMI-CS-REPAIR-RECIPE.txt](plans/FMI-CS-REPAIR-RECIPE.txt), using `$BASE/cs-repair-20261101-01` as a new root on a clean layout. It records official source/release URLs and hashes, isolated Rust1.99.1 setup, the owner-lifetime patch, `cargo build --locked`, library replacement/ID/signing, dual-interface SMIB export, compatibility packaging and import/build commands.

Compare the extracted source Cargo.lock with `locks/modelica-fmi-v0.0.11-Cargo.lock` before building. Keep the official release importer; rebuild only `ModelicaFMI` in the isolated root. The pinned ZIP stores the importer as mode0644; apply the documented `chmod u+x` to that copied binary before execution. Step8 now links to [the fresh decay recipe](docs/DECAY-CS-REBUILD.md), so no old exported FMU or `26efb93` resource directory is needed. Run the three Rust lifetime tests and five decay/SMIB processes; inspect exit status and numerical checks.

The accepted SMIB CS-only route then runs separately:

```bash
"$PY" scripts/run-cs-only-acceptance.py --base "$BASE" \
  --root "$BASE/cs-only-repair-20261101-01/final"
```

The runner uses the pinned compiler, repaired Modelica-FMI library and native reference from steps2–3. It exports a genuine CS-only FMU from `models/OpenIPSL_SMIB_CS_FMU.mo`, packages both ARM64 directory names, imports, repeats both hosts and tests output derivatives. See [its recipe](plans/FMI-CS-ONLY-RECIPE.txt) for the GUI wrapper procedure.

## 6. Coupled linear CS case

After the compiler/app, FMPy and Modelica-FMI library exist, use a fresh output directory:

```bash
"$PY" scripts/run-coupled-cs.py --base "$BASE" \
  --root "$BASE/coupled-cs-rebuild-01" --restart-input-solver
```

This exports new FMUs, scopes the changed-input solver repair to them, fixes generated initialization, runs the step sweep/repetitions and writes a fresh `Coupled_FMI_CS.mo`. Load the repaired `FMI/package.mo`, then this new model in OMEdit. Follow [FMI-COUPLED-RECIPE.txt](plans/FMI-COUPLED-RECIPE.txt) for GUI settings and CSV comparison. The original GUI/CLI CSV pair is included in `results/reference` and is byte-identical.

Keep each stage's commands, versions, exit status and numerical criteria. A regenerated FMU can have a new GUID/timestamp/archive hash; compare source pins, interface, architecture, dependencies and numerical output. Do not claim a new machine passed based only on the archived results.

## Additional Mini Cocoa repair, 2026-11-06

The separate [destruction-event recipe](docs/QT-COCOA-DESTROY-EVENT.md) extends the lifetime backport with one explicitly named local patch for Qt6.12.0_2. It includes a controlled failing/passing native regression and a separate relocated-app copy. [Dated evidence](results/qt-a11y-destroy-event-20261106/README.md) records Cocoa-only compilation plus GUI/numerical reruns; the original OpenModelica source rebuilds and installed previews remain unchanged.
