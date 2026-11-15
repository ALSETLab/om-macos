# Fresh full compiler candidate, 2026-11-15

**PASS within the predeclared CLI build and numerical regression scope.** [Build recipe, results and limits](../../docs/DISCRETE-OUTPUT-FULL-BUILD.md). The accepted app remains unchanged.

`summary.json` binds the three final verification reports. `build-audit.json` records the source pins, complete applied diff, all eight stage exits,4,861 build steps,611 installed-file hashes, fresh bootstrap/compiler identities, empty disabled cache, unchanged module interfaces and39 FMU runtime-policy checks. Existing Xcode/Homebrew/Java were reused. `logs/` preserves configuration, compilation, installation and smoke/MSL evidence; `macho-audit.json` and `ffi-probe.json` pass separately.

`focused/` contains all58 executed fixtures/scripts,39 generated FMU metadata/source sets,19 native CSVs and20 CS worker CSVs/logs. `focused-independent.json` verifies339 native and100 FMI observations plus45 derivatives at50 digits. All39 CSVs match PR22 exactly; maps and actual compiler/FMU loading pass.

`regression/` preserves the initial wrong-library-version preflight failure. `regression-02/` preserves passed four-model/ME results and the failed packaged-runtime linkage audit. `regression-cs-03/` records the successful remaining CS stages using the standalone repaired Modelica-FMI package. Its continuation metadata binds the earlier passed stages and native reference. Both correction notes and the original driver snapshot remain available. No failing attempt is relabeled as a pass.

`regression-independent.json` rechecks stage hashes and native screening, independently verifies7,026 coupled grid points, and binds actual compiler/runtime/FMU loads. CS repeats and21 SMIB derivative observations pass. The previous frozen numerical bounds and event exclusions remain unchanged. Coupled exports alone retain the established FMU-local input-restart helper; the compiler runtime is unchanged by that experiment.

`import-manifest.json` records717 imports and97 byte-exact numerical CSVs. Text paths are normalized. General logs omit unrelated dyld diagnostics while preserving all non-dyld output and relevant compiler/runtime/FMU loads; raw hashes bind complete originals. The complete source/build/install/cache trees, generated binaries/FMUs and full local logs remain outside Git under `/Users/USER/Developer/om-macos-full-build-run-20261115-01`.

The build uses only the three accepted CLI patches plus the explicitly named experimental exporter patch. Accepted patch lists and all historical evidence remain unchanged. No GUI/app rebuild, pristine-machine claim, generic FMI compliance, release-signing clearance or upstream contact occurred. A separate GUI preview build and package/visible GUI acceptance remain before promotion.
