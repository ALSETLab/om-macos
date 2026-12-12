# Clean-Mac GUI baseline — 2026-12-11, evidence received 2026-12-12

The Mac session reports a successful fresh-install test of recipe commit
`a730697ae6ebade4ff980a30eb4c6e977a9144f0` on an M2 Pro, native arm64,
macOS 27.2 (26B123), Xcode 27.2 (27B52) and SDK 27.2. Homebrew was absent
before setup. This covers [GUI setup](CLEAN-MAC-SETUP.md) and the
[OMEdit + compiler build](BUILD-LOCALLY.md#omedit-and-compiler).

## Reported results

| Check | Mac session result |
| --- | --- |
| Unchanged `setup-macos.sh install gui`, followed by `check gui` | Passed |
| Homebrew/core and Corretto pins | Matched; isolated Corretto 11.0.22.7.1 installed |
| Native Ruby dependency gate | 67 formula/bottle records; direct version pins checked |
| Source and recursive submodules | Pinned revision and eight gitlinks checked |
| Compiler/OMEdit build | All 5,837 Ninja steps passed; compiler `v1.27.2-cmake` |
| Qt Cocoa plugin | 47 build steps passed; packaged bytes matched; arm64 app/plugin |
| Decay smoke | 102 rows; final absolute error 1.1212e-8, maximum error 2.7321e-8 |
| Pinned MSL 4.0.0 smoke | 1,002 rows; finite-trajectory check passed |
| Visible GUI | Documentation, isolated edit/save, simulation and plotting passed |
| GUI CSV | 102 rows; x(1)=0.3678794523833791; numerical check passed |
| Runtime/dependency checks | App-local plugin loaded; audit of 59 images/2,206 edges passed with the original OS mount forbidden |

## Interventions and scope

This was an assisted fresh-OS test. Initial agent-shell attempts failed on
process-substitution and sudo permissions; the owner then ran the unchanged
setup command in Terminal. Homebrew installed Command Line Tools; setup/build
used the full Xcode through explicit `DEVELOPER_DIR`.

Private GitHub HTTPS credentials were unavailable. The exact recipe Git object
was fetched read-only from the original volume into a fresh local checkout;
this does not validate the authenticated clone instructions. A prepared Xcode
bundle was also copied from that volume. The initial copy and shell signature
checks failed; a later full-access deep/strict Apple-anchor check and Xcode
first-launch readiness passed. These earlier failures remain recorded.

The separate CLI-only setup/build route was not exercised. This run does not
establish full MSL/OpenIPSL/FMI coverage, later experimental compiler/runtime
repairs, extended GUI/accessibility testing, another machine/OS, bit-identical
reproduction, portable binary distribution or notarization.

## Evidence status — 2026-12-12

Windows verified delivery of the final Mac status report dated
2026-12-11T23:20:12Z (6,212 bytes), SHA256
`4a94c5de84c4667c70cc91c58c4ba73782e4f370938f30261c5b38cf7d9dc77d`, and
matched its tested commit to PR26's head at review time. The source report is
private; its raw account paths and logs are not included here.

The [compact collection](../results/clean-mac-20261211/README.md) was received
and verified on 2026-12-12. The separate [read-only collector](COLLECT-CLEAN-MAC-EVIDENCE.md)
reported **COLLECTED**, 34/34 checks, 36 SHA256-bound inputs and zero issues.
It verified the recorded setup/build stages and source pins, checked app/plugin
architecture and packaged plugin bytes, and recomputed the existing Decay,
MSL and GUI Decay CSV checks on the Mac. The tested checkout remained clean at
`a730697ae6ebade4ff980a30eb4c6e977a9144f0`.

Windows verified all three received files against the reported byte sizes,
SHA256 values and manifest, compared cloud-extracted content, and checked the
package's declared results for consistency. Detailed setup/build logs, CSVs
and GUI artifacts remain on the Mac; Windows did not rerun their calculations
or GUI actions. The four GUI observations were transcribed from the earlier
session record into a collection supplement. They are historical observations,
not an independent GUI rerun. Hashes establish consistency, not signatures or
proof of historical execution.

Later documentation, collector and setup-resume fixes did not produce these
binaries. In particular, the ownership-receipt change described in
[setup validation](MAC-SETUP-VALIDATION.md) has Windows control-flow coverage;
this native result does not test that later code.

The earlier [Windows setup validation](MAC-SETUP-VALIDATION.md) remains a
historical record of checks performed before this native run.
