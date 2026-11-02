# Recover exact Modelica package revisions

The package version names are insufficient to pin a rebuild. `locks/modelica-library-metadata.json` records the original metadata, exact source SHA and official archive URLs for Modelica, ModelicaServices, Complex and OpenIPSL.

| Library | Required source commit |
| --- | --- |
| Modelica/ModelicaServices/Complex4.0.0+maint.om | `bbdadca3e90d73e42b9c86e184e8a5fb2a8120a8` in OpenModelica/OpenModelica-ModelicaStandardLibrary |
| OpenIPSL3.2.0-dev | `9a595ebfe42696650108dbaa47b112cf7afb24e1` in OpenIPSL/OpenIPSL |

On a fresh machine, the usual package-manager route is `installPackage(Modelica,"4.0.0",exactMatch=true)` and `installPackage(OpenIPSL,"3.2.0-dev",exactMatch=true)` in an OMC script. Inspect `getErrorString()` and the resulting metadata. If the SHAs match, no manual recovery is needed. Do not overwrite an existing package installation to force a match.

If the package index has moved, fetch the pinned Git sources in fresh unsynced directories:

```bash
git clone --no-checkout https://github.com/OpenModelica/OpenModelica-ModelicaStandardLibrary.git "$BASE/library-source-msl"
git -C "$BASE/library-source-msl" checkout --detach bbdadca3e90d73e42b9c86e184e8a5fb2a8120a8
git clone --no-checkout https://github.com/OpenIPSL/OpenIPSL.git "$BASE/library-source-openipsl"
git -C "$BASE/library-source-openipsl" checkout --detach 9a595ebfe42696650108dbaa47b112cf7afb24e1
python3 "$PROJECT/scripts/restore-modelica-libraries.py" \
  --msl-source "$BASE/library-source-msl" \
  --openipsl-source "$BASE/library-source-openipsl" \
  --destination "$HOME/.openmodelica/libraries"
```

The helper verifies the Git commits and clean status, copies each package using the recorded package-manager directory layout, and writes its original metadata. It refuses to overwrite any of the four destinations. This fallback was assembled during repository preparation and statically checked; it was not used for the original accepted installation. Recheck loaded versions and `getSourceFile` paths in OMC before running numerical tests.

The vanilla MSL4.0.0 checkout used for the initial CLI/GUI ChuaCircuit tests has a different commit, `6626538a236a34a390655b55d5e8c906bfe31772`. It is managed by the build runners and must remain separate.
