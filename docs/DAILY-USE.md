# Daily use and repeatable regression

The validated M2 Max baseline is tagged `validated-m2max-2026-11-04`. The daily-use work adds a local Finder launcher and version-selectable numerical acceptance. Existing compiler/app installations and historical evidence are preserved. New scientific stress research remains paused.

## Named local launcher

The laptop launcher is `~/Applications/OpenModelica 1.27.2 M2 Max.app`. It opens the accepted `OMEdit-QtFix.app` by full path, with the pinned library directory followed by `~/.openmodelica/libraries` so the package catalog remains available. It uses the recorded Xcode and GNU Make search paths for its child process. It does not change global shell settings, the selected developer directory, file associations or the original app bundle.

The launcher checks the compiler, OMEdit, patched Cocoa plugin and Qt Core/Gui hashes before opening. If a different OMEdit installation is running, it stops and records the reason instead of selecting that app through its shared bundle identifier. Existing instances of the selected app retain their current settings. OMEdit preferences can override environment library/working paths; the cold-launch acceptance must verify those values and package discovery.

Create a new launcher for another accepted root:

```bash
python3 scripts/create-launcher.py --base "$BASE" \
  --output "$HOME/Applications/OpenModelica 1.27.2 Validated.app" \
  --name "OpenModelica 1.27.2 Validated"
```

The generator refuses an existing output. The generated app records its local configuration in `Contents/Resources/launcher.json`. Launch diagnostics append to `~/Library/Logs/ALSETLab-OpenModelica/launcher.log`. Rebuild/revalidate the launcher after changing protected components, particularly the Qt private ABI. The launcher is a convenience entry for this installed prefix; it is not a portable distribution.

## One regression command, two pinned OpenIPSL profiles

```bash
python3 scripts/run-regression.py --base "$BASE" \
  --libraries "$BASE/libraries" --openipsl-version 3.2.0-dev \
  --root "$BASE/regression-NEW-3.2.0-dev"
```

Use `--openipsl-version 3.1.0` and a library directory containing that installed release to run the same acceptance at revision `0ee96c3bcf71330916fbaba60a82eeaac5e1ffb5`. The 3.2.0-dev revision remains `9a595ebfe42696650108dbaa47b112cf7afb24e1`. Both profiles require the recorded Modelica/ModelicaServices/Complex 4.0.0+maint.om revision. A library directory may contain symlinks to verified source packages; its generated output must be fresh. The runner never installs or upgrades a package.

The default `--suite all` runs:

1. SMIB, IEEE9, IEEE14 and a freshly built Nordic44, at the accepted tolerance pairs.
2. Fresh FMI2 ME SMIB export/native reference and independent FMPy execution.
3. Five isolated repaired ME imports and OMSimulator.
4. Fresh decay/dual-SMIB CS exports, imports and build/link checks, then five numerical runs each.
5. Fresh genuine CS-only SMIB, five runs per host and the existing output-derivative checks.
6. The existing coupled linear two-case/four-step/repetition acceptance, regenerating its scoped export/wrapper fixes.

`--suite models` or `--suite fmi` selects a subset. The native FMPy environment defaults to the recorded path below `$BASE`; use `--python` to select its interpreter explicitly. The accepted repaired runtime/importer prefixes are reused, while model translations, references, FMUs and wrappers are regenerated. The independent Rust owner-lifetime tests and GUI checks are not rerun by this numerical command.

Each stage requires both process success and a `PASS` summary. The four-case checker now returns a nonzero status for a failed/review-required result. The runner rejects a wrong recorded revision and an existing output directory. Logs and stage commands remain in the new root, including failures. Criteria, event exclusions, equations and accepted model-specific workarounds are unchanged. Fixture copies record the version substitution and original/rendered hashes; repository model fixtures remain unchanged.

## Developer-preview package

The [packaging guide](NATIVE-PACKAGE.md) describes the separate staging, relocation and package acceptance work. A local launcher and a successful numerical regression do not by themselves establish a relocatable or notarized application.

The final M2 Max launcher passed cold-launch/catalog acceptance. Its process guard recognizes both `OMEdit` and the preview executable `OMEdit.bin`; a running different installation was rejected before the exact accepted target opened after normal shutdown. See the [GUI observations](../results/daily-use-20261104/gui-acceptance.json).
