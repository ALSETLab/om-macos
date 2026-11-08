# Signing and notarization

Prepared 2026-11-05. The laptop has Xcode/notarytool but no valid code-signing identity. Existing previews use ad-hoc signatures and have not been submitted to Apple. Original installations, preview artifacts and acceptance evidence remain preserved.

## Account setup with the owner

Check whether an Apple Developer Program membership or an institutional developer team already exists before enrolling. An Apple account/Personal Team is sufficient for some local development, but distribution through Developer ID needs the appropriate program/team access. Apple documents an annual individual/program fee of USD99, with regional pricing and possible educational institution fee waivers. Do not purchase a second membership before checking institutional access. See [account overview](https://developer.apple.com/help/account/basics/about-your-developer-account), [enrollment](https://developer.apple.com/help/account/membership/program-enrollment) and [fee waivers](https://developer.apple.com/support/membership-fee-waiver/).

The owner signs in locally through Xcode Settings > Accounts or Apple's developer account website. Login secrets, two-factor codes and agreements stay with the owner. Creating a Developer ID certificate through the documented portal flow requires the Account Holder role; institutional users may need their account holder's help. A Developer ID **Application** identity signs the app/DMG. Developer ID Installer is for installer packages and is not needed for the current DMG workflow. See [Developer ID certificates](https://developer.apple.com/help/account/certificates/create-developer-id-certificates/).

Keep the certificate's private key in the local keychain. Do not put keys, exported identities, account settings or app-specific passwords in Git/chat. Once the identity exists, the agent can verify its availability by reporting counts and proceed with a fresh signing candidate; no password needs to be supplied to the agent.

## Prepare a separate signing candidate

Finish the notice/source review and new-account tests, then copy the accepted app into a new output root. Signing changes hashes: record the new identity/team, artifact hashes, commands and test results separately. Never sign over the preserved ad-hoc candidate.

Apple requires Developer ID signing, secure timestamps and the Hardened Runtime for notarization. Ad-hoc signature success does not establish any of these. Sign nested libraries, native executables, frameworks and helper apps before enclosing bundles; do not use `--deep` as a substitute for that signing order. Use `--deep --strict` to verify afterward. See [notarization preparation](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution) and [common issues](https://developer.apple.com/documentation/security/resolving-common-notarization-issues).

Review entitlements per executable. Qt WebEngine's process needs its upstream-supported JIT/runtime configuration. OpenModelica and OMSimulator load user-built native code/FMU libraries, so test that behavior under the Hardened Runtime. Do not blanket-copy runtime exceptions to every binary or assume current ad-hoc tests prove hardened execution. Preserve renderer isolation. Any required library-validation/JIT exception must be explained and tested in the copied candidate before it becomes a release configuration. See [Apple Hardened Runtime](https://developer.apple.com/documentation/security/hardened-runtime) and [Qt deployment](https://doc.qt.io/qt-6/macos-deployment.html).

Retain source/rebuild instructions and a practical route to replace/relink the LGPL components in a user's own copy, including how users can sign that copy for local testing. Apple signing must not silently remove that documented capability. This is still an open release review item.

## Submit and staple after local checks

The agent can prepare the signed app and DMG after identity setup. The owner then configures a dedicated notarytool keychain profile locally. `xcrun notarytool store-credentials --help` describes interactive credential prompts; leave passwords out of command arguments/history. A local profile name, not the credentials, is sufficient for later commands.

The eventual workflow is `notarytool submit --keychain-profile PROFILE --wait`, inspect Apple's result/log, staple with `xcrun stapler staple`, then verify with `stapler validate` and Gatekeeper assessment. Submission uploads the binary to Apple's notarization service; perform it once the exact candidate has passed local checks and the owner has configured the required account credentials. See [Apple's custom workflow](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow).

After signing/notarization, repeat GUI Documentation/catalog/simulation/plotting and the documented native/FMI regression. Test the quarantined downloaded artifact under a fresh account and on the clean-install Mac mini. A notarization ticket is a security check, not proof of numerical correctness, license compliance, older-macOS support or a clean-machine result. Contact with the OpenModelica team remains on hold until preparation is complete.

## Mini r1 preflight, 2026-11-06

The [r1 report](../results/mini-preview-r1-20261106/signing-preflight.json) finds zero Developer ID Application identities; the local CLT notarytool is available. No keychain change or upload was made. The source-paired DMG remains an ad-hoc local preview. Fresh-account execution, applicable component/terms review and the full replacement/relink route under future hardened signing remain separate prerequisites.

## Account acceptance update, 2026-11-08

The [r2 Standard-account native/baseline GUI result](../results/mini-standard-account-20261108/README.md) passes after a recorded B-only retry. This advances the ad-hoc account gate only. Complete component/source/terms review, full Qt replacement/relink and future hardened-signing validation, Developer ID/notarization and tests on the exact future signed artifact remain open. No identity, keychain, account agreement or Apple upload changed during this evidence integration.
