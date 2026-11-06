# Fresh-user and clean Mac mini preflight, 2026-11-05

The owner created omtest on the laptop. Directory-service checks confirm UID503 and no admin-group membership. The shared test kit passes deep/strict signature verification and shell syntax checks; no shared test results exist. No different-account login or numerical/GUI acceptance is claimed. [Preflight record](preflight.json).

The owner now identifies the clean-install Mac mini as an M2 Pro, correcting the earlier M1 label. The fresh-OS/only-ChatGPT description remains user-reported. The [initial report](preflight-initial-report.json) is preserved; the [current preflight](preflight.json) records the correction. Physical identity relative to the original validated M2 Pro is not yet established; keep this new run separate. This host is now available; its starting inventory has not been captured, and no clean-install Mac mini is connected to the current remote tools. Keep it unchanged until the baseline is recorded. The preview currently targets macOS27.2, so inspect OS/RAM/disk/toolchain before choosing package acceptance or a separate compatibility build.

[Inventory helper](../../scripts/inventory-package-host.sh) records chip/RAM/OS/disk, selected SDKs, conventional installation roots and available tooling without invoking missing Xcode shims or installing dependencies. It writes a new local text report and refuses an existing filename. Execution was checked on the existing M2 Max only, not the clean-install Mac mini. This inventory is limited to conventional roots and cannot prove the absence of every custom installation.

The owner confirms no Apple Developer Program membership. No enrollment, purchase, certificate creation, credential change or Apple upload was performed. Signing setup remains separate from local package tests. The [signing guide](../../docs/SIGNING-AND-NOTARIZATION.md) describes individual/institutional options; OM team contact and new scientific stress research remain on hold.

## Screenshot baseline received

The owner supplied Terminal output from the target: Apple M2 Pro, 32GiB RAM, macOS27.2/build26B123, 876GiB available as printed by df, and no selected developer directory. brew/cmake/ninja were not found on PATH; make/python3 paths were listed but not executed. Their paths do not establish an installed compiler/Python toolchain. [Transcribed observations and image hash](screenshot-baseline.json); no screenshot is committed. The OS matches the preview's declared minimum, but no runtime test has run. Full conventional-root/dependency inventory and authenticated tool access are still pending.

The owner confirms both Macs share a local network. A [built-in SSH procedure](../../docs/CLEAN-MINI-CONNECTION.md) and interactive laptop helper are prepared; input/output/configuration checks pass, but no remote login has run. The owner is enabling Remote Login for their own account and will supply the connection line. [Connection status](connection-readiness.json), [helper checks](ssh-helper-checks.json).

## Local continuation selected

The supplied SSH target resolved but laptop probes returned No route to host; no authentication was attempted. The helper exists on the laptop, but the owner reported a missing-file error when trying it. Computer use refused Terminal access. Native ChatGPT remote setup twice failed with “Couldn’t check security requirements.” No remote session, target dependency installation or numerical/GUI validation resulted. These setup attempts are superseded by the [local Mini handoff](../../docs/MINI-LOCAL-HANDOFF.md); no further remote setup is required. The app/source/archive transfer is external to Git and must be verified on the target.

The notice-integrated app again passes all native isolation stages on the laptop: [full report](handoff-isolation-03.json). The clean-host control no longer assumes Homebrew exists, and now requires a named-file denial rather than accepting sandbox setup failure. Two failed synthetic nested-sandbox preparation attempts are preserved and [explicitly excluded](handoff-harness-preparation.json). No clean-Mini result is claimed.
