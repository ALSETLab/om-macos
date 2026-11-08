# Package notice and source review

Review started 2026-11-05 against the local v1.27.2 developer preview. This is a technical inventory and remediation record, not a blanket license grant or a completed distribution clearance. BSD-3-Clause remains limited to [original ALSETLab material](../LICENSE-SCOPE.md). No binary or source kit has been published externally.

## Findings and completed recovery

The preview already included the original ALSETLab/selected upstream license texts, Modelica resource licenses and Homebrew inventories/SBOMs. It did not include a complete collection of the bundled tools' and Chromium's component-specific notices. Homebrew's formula-level license expressions and build-dependency SBOM entries do not by themselves identify every component actually linked into the app.

The recovered inventory contains 29 Homebrew source archives and four associated patches, all verified against the preview's recorded SBOM SHA256 values. The local Cocoa fix and build adapters remain in the repository's accepted recipes. All 195 registry crate archives in the accepted Modelica-FMI Cargo.lock were recovered from the existing cache and verified against their lockfile checksums. This is a conservative lockfile superset, including platform/build dependencies; it is not a claim that all crates ship in the Mach-O payload.

The final collection retains 3,583 original notice, copyright, author and attribution files, including Qt/Chromium, CMake's bundled third parties, GNU Make, compiler/runtime subcomponents, Qwt, Modelica libraries and Rust crates. Earlier collection roots remain preserved. Source inspection caught nonstandard notice filenames, including the GC README.QUICK and CMinpack CopyrightMINPACK.txt; the collector now includes those explicitly.

A separate candidate copies those files into `Contents/Resources/Notices/Collected`, adds a notice index/scope explanation and re-signs the copied outer app ad-hoc. The stage verifies every notice hash, unchanged existing payload except the enclosing signature/CodeResources, and unchanged entry-executable machine code. This step does not make the candidate notarized or clear the remaining distribution requirements.

## Components requiring distinct treatment

| Component or family | Observed terms/source evidence | Remaining packaging concern |
| --- | --- | --- |
| Original wrappers, scripts and documents | Repository BSD-3-Clause and scope | Retain attribution; do not apply it to upstream components |
| OpenModelica/OMSimulator and generated runtime context | Included OSMC/runtime notices and pinned source archives | Record applicable upstream terms and exact local modifications, including isolated FMI repairs |
| Qt libraries and patched Cocoa plugin | Recorded Qt license alternatives, complete source archive/patch inputs, collected per-component notices | Select/apply the appropriate terms; provide matching source and a practical library replacement/rebuild route |
| Chromium inside Qt WebEngine | Version-matched Qt WebEngine source and third-party notices | Review compiled-component coverage, rather than relying on LICENSE.Chromium alone |
| GNU Make and GNU gettext components | Recorded GPL/LGPL expressions, matching source archives and notices | Keep executable/library roles distinct and deliver applicable source/terms |
| CMake and bundled third parties | CMake source plus collected individual licenses | Preserve the internal third-party notices as well as CMake's top-level license |
| SuiteSparse archives | Separate upstream component licenses; UMFPACK's included notice specifies GPLv2-or-later, AMD's specifies BSD-3-Clause | Review the actual archive/link graph and resulting distribution terms; do not assign one permissive license to the whole family |
| Sundials, FMIL/Expat/zlib, libffi, GC, CMinpack, oneTBB, simdjson, METIS and other compiler dependencies | Pinned recursive source trees, their individual notices, repaired source copies and build recipes | Account for static code and installed archives as well as dynamic load commands |
| Qwt and other code compiled into OMEdit | Upstream COPYING/source notices in the source snapshot | Retain exceptions and notices exactly; dynamic dependency inspection cannot establish this coverage |
| Modelica-FMI and Rust dependencies | Original BSD-2-Clause notice, exact repaired source and Cargo.lock/checksummed crate archives | Resolve target/build inclusion and preserve selected alternatives, notices and any source obligations |
| MSL and OpenIPSL source libraries | Pinned source trees, Copyright.mo and resource licenses | Retain library and embedded external-code notices independently of ALSETLab's fixtures |
| Other deployed Homebrew libraries | Recorded formulas, source archives, patches, installed recipes/receipts and notices | Match the actual deployed image list to the formula/component inventory |

Qt explicitly requires consideration of both its own and Chromium's component licenses: [Qt WebEngine licensing](https://doc.qt.io/qt-6.11/qtwebengine-licensing.html). Its guidance also explains that source obligations cannot be met merely by linking to a source copy controlled by someone else: [Qt open-source obligations](https://www.qt.io/development/download-open-source). The collected local source kit supports a controlled source-delivery workflow; it has not yet been distributed and no unsupported written offer is claimed.

## Reproduce the review inputs

Use fresh roots outside Git. The source collector reads exact recorded SBOM inputs, downloads no unpinned replacement and never executes recovered code:

```bash
python3 scripts/collect-package-sources.py --app "$APP" --root "$RELEASE/homebrew-sources"
python3 scripts/collect-package-notices.py --app "$APP" --base "$BASE" \
  --sources "$RELEASE/homebrew-sources" --root "$RELEASE/notice-review"
python3 scripts/create-package-source-kit.py --app "$APP" --base "$BASE" \
  --sources "$RELEASE/homebrew-sources" --notices "$RELEASE/notice-review" \
  --root "$RELEASE/source-kit"
python3 scripts/stage-package-notices.py --app "$APP" \
  --review "$RELEASE/notice-review" --root "$RELEASE/notice-preview"
```

The source kit contains nine pinned Git snapshots (root and eight recursive submodules), local diffs, repaired OMSimulator/FMI/Modelica-FMI source copies, Homebrew archives/patches plus matching installed recipes/receipts, locked crate sources, and the local recipe/source inputs. It refuses an installed Homebrew recipe version different from the preview inventory. Xcode/SDK remain prerequisites and are not redistributed.

## Open release requirements

Finish the image/static-link/Chromium component-to-source/notice mapping, verify the exact patched build inputs, resolve the applicable terms for the final linked payload, and pair the reviewed matching source materials with any eventual binary delivery. Confirm that the new signing workflow permits the documented replacement/rebuild route. The conservative notice collection is intentionally broader than the shipped component set and is not a substitute for these checks.

Keep source kits, compiled apps and archives outside Git. Only sanitized summaries, hash inventories and scripts belong in this private repository. See [dated evidence](../results/release-readiness-20261105/README.md), [non-destructive testing](FRESH-USER-TEST.md) and [signing setup](SIGNING-AND-NOTARIZATION.md). Contact with the OpenModelica team remains on hold at the user's instruction.

## Mini r1 technical follow-up, 2026-11-06

The [r1 evidence](../results/mini-preview-r1-20261106/README.md) pairs the repaired candidate with a new checksum-verified source kit, both Cocoa patches, exact additional header-source archives and source/notice references. The historical source-kit exception is AppleDouble metadata; all 14,192 nonmetadata entries match. Its original metadata bytes are not recovered, and the old archive/report remain preserved. A concrete inventory records 100 Mach-O images, 54 installed static archives and 3,583 verified collected notices. These checks advance technical recovery/integrity; they do not close compiled static/Chromium coverage, applicable terms or signing-compatible full Qt replacement review.

## Current component inventory, 2026-11-08

The [new reconstruction](../results/reproducible-preview-20261108/README.md) maps all 100 Mach-O images and54 static archives to recorded source providers using unchanged code/data sections or archive hashes. It records 112 compiler link targets,376 Qt provider package records and locked ARM64 Rust dependency trees. There are35 verified Homebrew source/build archive/patch inputs and3,585 retained notices. The additional WebEngine local patch is separately recovered and checksum-verified with an explicit historical-provenance limitation.

This closes the previously missing per-image/archive engineering inventory. It does not turn conservative source/provider metadata into a complete Chromium link graph: the deployed Qt WebEngine/PDF SBOMs expressly warn of omitted third parties. Attempts to retrieve the internal Chromium credits URL/resource with the bundled runtime did not succeed; no runtime-generated credits result is claimed. The installed WebEngine feature header enables proprietary codecs; applicable codec and combined-work distribution terms need resolution along with license alternatives. Retain exact SuiteSparse/other static component notices rather than assigning one permissive license to the family.

All24 Qt frameworks were replaced in a separate copy, re-signed ad-hoc and passed native isolation plus accessibility tests. [Rebuild/replacement instructions](QT-REPLACEMENT.md) separate this executed mechanism from the still-unexecuted full Qt/Chromium source rebuild and future hardened-signing test. No legal-clearance, complete corresponding-source or external distribution claim follows from this inventory.
