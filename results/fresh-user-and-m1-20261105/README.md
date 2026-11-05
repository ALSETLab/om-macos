# Fresh-user and M1 preflight, 2026-11-05

The owner created omtest on the laptop. Directory-service checks confirm UID503 and no admin-group membership. The shared test kit passes deep/strict signature verification and shell syntax checks; no shared test results exist. No different-account login or numerical/GUI acceptance is claimed. [Preflight record](preflight.json).

The owner also reports an M1 Mac mini with a fresh OS and only ChatGPT installed. This host is now available; its starting inventory has not been captured, and no M1 device is connected to the current remote tools. Keep it unchanged until the baseline is recorded. The preview currently targets macOS27.2, so inspect OS/RAM/disk/toolchain before choosing package acceptance or a separate compatibility build.

[Inventory helper](../../scripts/inventory-package-host.sh) records chip/RAM/OS/disk, selected SDKs, conventional installation roots and available tooling without invoking missing Xcode shims or installing dependencies. It writes a new local text report and refuses an existing filename. Execution was checked on the existing M2 Max only, not the M1. This inventory is limited to conventional roots and cannot prove the absence of every custom installation.

The owner confirms no Apple Developer Program membership. No enrollment, purchase, certificate creation, credential change or Apple upload was performed. Signing setup remains separate from local package tests. The [signing guide](../../docs/SIGNING-AND-NOTARIZATION.md) describes individual/institutional options; OM team contact and new scientific stress research remain on hold.
