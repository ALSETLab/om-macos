# Fresh-Mac GUI baseline: collected evidence

The December 11 M2 Pro GUI baseline used recipe commit
`a730697ae6ebade4ff980a30eb4c6e977a9144f0`, native arm64 macOS 27.2 (26B123),
Xcode 27.2 (27B52) and SDK 27.2. See the [dated result](../../docs/CLEAN-MAC-RESULT-20261211.md)
for assisted setup, earlier failures and coverage limits.

1. The separate collector ran on the Mac on 2026-12-12T17:27:05Z and returned
   **COLLECTED**: 34/34 checks, 36 input hashes, zero issues. It read existing
   records and recomputed existing CSV checks; it did not rebuild, simulate or
   operate the GUI. Its SHA256 is
   `bdc2464e494d747f6ccde673a5e516802c4129cee92e600bc9a5f34222370534`.
2. [evidence.json](evidence.json), [SUMMARY.md](SUMMARY.md) and
   [SHA256SUMS.txt](SHA256SUMS.txt) preserve the three received files byte for
   byte. The JSON includes selected dependency versions, build-stage statuses,
   numerical metrics, artifact hashes and explicit limits. No raw logs, CSVs,
   screenshots, binaries or account paths are included.
3. [RECEIPT.json](RECEIPT.json) records Windows receipt and verification of byte
   sizes, SHA256 values, the manifest, cloud-extracted content and internal
   result consistency. This is verification of the compact package; Windows
   did not independently recompute the Mac's raw CSVs or execute native code.
4. Numerical checks cover analytic Decay (102 rows), a finite MSL Chua trajectory
   (1,002 rows), and GUI Decay (102 rows). The two Decay CSV hashes match. The MSL
   test does not compare against an independent chaotic reference trajectory.
5. GUI Documentation, edit/save, simulation and plotting observations were
   transcribed from the Mac session's December 11 record. The supplement is
   bound as `gui/report-002`; collection did not independently observe these
   actions. The received audit projection records 59 images and 2,206 dependency
   edges with zero problems; its full raw report remains on the Mac.
6. Later setup-resume fixes and documentation/collector commits did not produce
   these binaries. No CLI-only profile, full MSL/FMI/OpenIPSL, extended
   accessibility, other-host or binary-distribution acceptance is added.
   Hashes establish consistency, not proof of historical execution or identity.
