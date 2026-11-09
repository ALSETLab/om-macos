# Exact-preview GUI acceptance and single-FMU reduction

Completed 2026-11-09 on the original Apple M2 Pro, macOS27.2/26B123. Work began Nov8; external work/output directory names retain that start date. Base recipe repository: `402c63f3a9617e770d47e53ab8bfdb339983ea0c`. The tested app is the exact reconstructed Nov8 `final-preview/OpenModelica 1.27.2 Preview.app`, bound to its final source kit (recipe snapshot `f4b5806415e5d1440381346bf47c7ab6231a7c4d`). No accepted installation was replaced.

## GUI result

Owner-account baseline GUI acceptance passes. Direct computer-use screenshots showed the model's Documentation rendered, a decay curve before/after cold launch, and three retained result trees after collapse/expansion. Filtering for x and clearing the filter worked. Normal quit and cold launch changed the process from PID62253 to PID63227; the latter loaded bundled QtCore and the repaired bundled Cocoa plugin.

Four successful CSV simulations (three before relaunch and one after) produced identical values and file hashes: maximum error against exp(-t) is **2.7320617101977973e-8**, and x(1) is **0.3678794523833791**. The [GUI report](gui-summary.json), [first accepted CSV](gui-run2.csv) and [cold CSV](gui-cold.csv) preserve the observations and numerical checks.

The first automated format-selection click did not change MAT to CSV. That first output has a misleading .csv suffix and was rejected by OMEdit's CSV reader. It remains preserved outside Git and is explicitly excluded; the binary is not imported here. Keyboard selection was then checked before running valid CSV cases. A later re-simulate request without an active output tab produced the expected diagnostic and recovered after selecting the tab. These automation corrections did not require an app repair.

Qt table-cache out-of-bounds/resizing warnings still appear, and accessibility text can omit rows that screenshots visibly show. English translation/font fallback warnings remain. No new-account, full accessibility-suite, library-catalog or larger-model GUI acceptance is claimed here. Earlier Mini account results remain evidence for their own exact app bytes.

[Post-test integrity](app-after.json) passes: payload/source-kit equality, deep strict signature, 20,987 access entries, zero ACL entries, and unchanged protected compiler/launcher/Modelica-FMI library hashes. Full source archive integrity and mounted-DMG tests belong to the preceding [Nov8 evidence](../reproducible-preview-20261108/README.md).

## Scientific result

The fresh unmodified coupled control again **fails** at direct gain0/h0.05: max z error **4.330992933176958e-7** against the sampled recurrence. Its [failed summary](coupled-control-fail.json) is preserved; the runner stopped before the corresponding Modelica-FMI case. Its missing end-of-run protection check was independently completed in the app-after report.

Freezing its StageB input sequence reduces the failure to one FMU, one state and 99 held inputs. The exact scalar held-input recurrence is independent of either host or the repaired FMU. The threshold remains **2e-7**, with FMU tolerance **1e-12**. The final paired builds compare 264 source files; only `fmi-export/fmu2_model_interface.c` differs. The existing local restart experiment is scoped to new FMU copies. No compiler/runtime/app bytes changed.

| Variant / host clock | Maximum absolute error | Numerical acceptance |
| --- | ---: | --- |
| Unmodified FMPy, indexed n*h | 4.3278496081322615e-7 | FAIL, first at4.95 |
| Unmodified FMPy, accumulated event time minus h | 2.3037379226487076e-9 | PASS |
| Unmodified generated Modelica-FMI | 2.303737950404283e-9 | PASS |
| Repaired FMPy, indexed | 4.382244567224802e-11 | PASS |
| Repaired FMPy, accumulated | 4.382202933861379e-11 | PASS |
| Repaired generated Modelica-FMI | 4.382197382746256e-11 | PASS |

Each of the four FMPy variant/clock combinations ran three times in separate processes with identical results. Matching accumulated clock arithmetic gives a maximum cross-host difference of **5.551115123125783e-17** for both variants. The input values are bit-identical across clocks; communication points differ by at most **9.769962616701378e-15** seconds. The call traces preserve their hexadecimal representations.

The [initial cross-host expectation run](initial-host-expectation-fail.json) remains FAIL: it incorrectly expected the unmodified control to fail in both hosts and exposed a 4.32668e-7 host discrepancy. Investigation changed only clock arithmetic within FMPy and reproduced Modelica-FMI's passing control. The [clock comparison](clock-comparison-summary.json) and the [final full paired-build run](final-replay-summary.json) now pass **differential reproduction**, while retaining the indexed-control numerical FAIL entries. This is not a weakened numerical threshold or blanket unmodified-FMU acceptance.

Exploratory runs outside the formal matrix used the recorded full100-step replay and constant/single-step/alternating/ramp/exponential inputs. Only the recorded replay failed; analytically regenerated coupled inputs passed too. These findings motivate tracing runtime solver-history and time-comparison behavior; they do not prove its internal cause or general correctness of the repair. The fixed99-step trace is the shortest failing prefix of this recorded input order, not a globally minimal counterexample.

Use [the reproducer recipe](../../docs/HELD-INPUT-REPRODUCER.md). No nonlinear/algebraic-loop, rollback/reset, broad FMI compliance or FMI3 claim follows. Full Qt/Chromium provenance, distribution terms, hardened signing and Developer ID/notarization remain separate release work. No upstream contact or repository visibility/access change was made.

## Evidence handling

Raw builds, FMUs, binaries and the excluded MAT output remain in the external unsynchronized Nov8-named run directory. [Imported-file manifest](IMPORTED-FILES.json) records raw and normalized hashes. Only home/account identifiers were normalized; numerical CSV bytes are preserved. Screenshots were inspected in-session and are not committed. Existing dated evidence is unchanged.
