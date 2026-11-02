# Recreate the decay positive control

This closes the historical recipe's dependency on a preserved FMU/resource hash. Use the original `models/DecayCS.mo` and `models/TestDecay.mo` included here. New GUIDs/resource hashes are expected. The complete fresh reconstruction sequence passed on 2026-11-02, followed by five numerical repetitions and all three Rust ownership tests. The importer must have its executable bit restored as documented in the main CS recipe.

Assume `PROJECT`, `BASE`, `OMC` and `PY` are set as in REBUILD.md, and the repaired Modelica-FMI package is at `$BASE/cs-repair-20261101-01/install-modelica-fmi/FMI`.

```bash
export CSROOT="$BASE/cs-repair-20261101-01"
export OPENMODELICAHOME="$BASE/install-gui-v1.27.2-apple-04"
export PATH="/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:$PATH"
mkdir "$CSROOT/decay-export"
cp "$PROJECT/models/DecayCS.mo" "$CSROOT/decay-export/"
cat > "$CSROOT/decay-export/export.mos" <<'MOS'
loadModel(Modelica,{"4.0.0"}); getErrorString();
loadFile("DecayCS.mo"); getErrorString();
setCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();
buildModelFMU(DecayCS,version="2.0",fmuType="cs",platforms={"static"}); getErrorString();
MOS
(cd "$CSROOT/decay-export" && "$OMC" export.mos)
"$PY" "$PROJECT/scripts/prepare-arm64-fmu.py" \
  "$CSROOT/decay-export/DecayCS.fmu" "$CSROOT/DecayCS_ARM64.fmu" \
  --report "$CSROOT/decay-packaging.json"
mkdir "$CSROOT/accepted-decay"
(cd "$CSROOT/accepted-decay" && \
  "$CSROOT/install-modelica-fmi/FMI/Resources/Library/darwin64/modelica-fmi" \
  "$CSROOT/DecayCS_ARM64.fmu" "$CSROOT/accepted-decay/ImportedDecay.mo")
cp "$PROJECT/models/TestDecay.mo" "$CSROOT/accepted-decay/"
```

Write `accepted-decay/build.mos` with the actual absolute package path:

```modelica
loadModel(Modelica,{"4.0.0"}); getErrorString();
loadFile("/absolute/CSROOT/install-modelica-fmi/FMI/package.mo"); getErrorString();
setCommandLineOptions("--numProcs=4");
loadFile("ImportedDecay.mo"); loadFile("TestDecay.mo"); getErrorString();
buildModel(TestDecay,startTime=0,stopTime=1,numberOfIntervals=1000,tolerance=1e-8,method="dassl",outputFormat="csv",variableFilter="x"); getErrorString();
```

Run `"$OMC" build.mos` from that folder. Check the generated executable exists and `otool -L TestDecay` selects the repaired library. Run `./TestDecay -r=result.csv` and use `scripts/check-cs-results.py result.csv --report comparison.json` to compare with exp(-t). Then `check-cs-repairs.py` can repeat this executable together with the rebuilt `accepted-smibcs/TestSMIBCS` as described in the main CS recipe.

For the Rust tests, find the fresh `accepted-decay/Resources/FMUs/<hash>/modelDescription.xml`. Set `MODELICA_FMI_TEST_DECAY_DIR` to that extracted FMU directory and `MODELICA_FMI_TEST_DECAY_GUID` to its XML `guid`. Use the isolated CARGO_HOME/RUSTUP_HOME/CARGO_TARGET_DIR from the main recipe, then run:

```bash
cd "$CSROOT/source-modelica-fmi"
cargo test --locked --release -p ModelicaFMI owner_lifetime_tests -- --test-threads=1
```

Require all three tests, including the 25 fail/recover/step/free cycles, to pass. Preserve errors and partial artifacts if a command fails.
