# Set up a clean Apple Silicon Mac

Use this page before [Build locally](BUILD-LOCALLY.md). The setup script installs
dependencies; it does not compile OpenModelica, erase a disk, or change an
existing unmanaged Homebrew installation. The Mac session reports a successful
fresh-Mac GUI setup/build; see [results and evidence limits](CLEAN-MAC-RESULT-20261211.md).
The compact evidence collection was received and verified on 2026-12-12;
the CLI-only route was not rerun.

## 1. Prepare macOS and Xcode

1. Preserve your working Mac installation. For the clean test, install macOS
   **27.2** on a separate APFS volume, or use a backed-up spare Mini. Set it up
   without Migration Assistant, restored developer settings, Homebrew or caches.
   [Apple's additional-volume instructions](https://support.apple.com/en-us/118282)
   describe the OS installation. Erase All Content and Settings keeps the
   installed OS version; it does not select the recorded version for you.
2. Install **Xcode 27.2** as `/Applications/Xcode.app` from
   [Apple's downloads](https://developer.apple.com/download/all/). Open it and
   complete the agreements and required components. Apple sign-in, OS setup and
   administrator passwords are owner steps. The script checks the SDK is 27.2;
   Command Line Tools alone do not satisfy this profile.
3. Open a native Terminal. Keep the checkout and build data in local storage,
   outside Dropbox/iCloud/OneDrive. Do not install Homebrew or Java manually.

If this OS/Xcode combination is unavailable for the machine, stop and record
the actual versions. A different toolchain needs a separate validation profile.

## 2. Run the setup script

Get the repository into `~/Developer/om-macos` using your existing GitHub access
(the repository remains private during review). For a Git clone:

```bash
mkdir -p "$HOME/Developer"
cd "$HOME/Developer"
git clone https://github.com/ALSETLab/om-macos.git
cd om-macos
```

**Before PR26 is merged**, select its reviewed head in this new checkout:

```bash
git fetch origin pull/26/head
git checkout --detach FETCH_HEAD
git rev-parse HEAD
```

Record that full commit in the test report; stop if it differs from the commit
selected for the test. After merge, use the selected release/main commit instead.

Then run one command for OMEdit and its compiler:

```bash
env -u BASH_ENV /bin/bash scripts/setup-macos.sh install gui
```

For compiler-only prerequisites, replace `gui` with `cli`. The official Homebrew
installer may prompt for your administrator password and Return. Enter those
locally. No credentials are saved by this script. No system Java or shell startup
file is changed. The Homebrew prefix is `/opt/homebrew`; the isolated JDK,
downloads, cache and logs are under `~/Developer/om-macos-setup`.

The script refuses an existing Homebrew prefix unless matching ownership
receipts prove this setup completed its installer. The receipts are created
only after the official installer succeeds, in the setup state directory and
Homebrew's `.git` directory. A download failure before the prefix exists can be
retried with the same command. After both receipts exist, later pin/download
failures can also be retried: completed downloads are rechecked, installed
formulas are reused, and each invocation gets a new log directory.

If the installer stops after creating a partial prefix, or receipt creation is
interrupted, the next invocation refuses that prefix. Preserve the logs and
installation for investigation; the script does not adopt or remove it.
Earlier script versions wrote an intent marker before installation. That marker
alone is insufficient for the updated `install` command, including on the
successfully tested `a730697` checkout; its read-only `check` remains available.
A version/pin mismatch also requires investigation. Do not work around these
guards by copying ownership receipts, deleting state, running `brew update`,
or forcing newer Qt into the profile. The ownership correction has Windows
regression coverage but has not been rerun as a native Mac installation; see
[the dated validation addendum](MAC-SETUP-VALIDATION.md#ownership-correction--2026-12-12).

## 3. Check, then build

```bash
env -u BASH_ENV /bin/bash scripts/setup-macos.sh check gui
source "$HOME/Developer/om-macos-setup/environment.sh"
```

`check` performs local checks without downloading/installing anything. A missing
prerequisite causes a nonzero exit. With both commands successful, continue to
[OMEdit + compiler](BUILD-LOCALLY.md#omedit-and-compiler), first running the common
exports/preflight in [Get the recipes](BUILD-LOCALLY.md#get-the-recipes) from your
existing checkout. That block preserves the isolated `OM_JAVA_HOME` above.
Every build attempt needs a new `OM_BUILD_ROOT`.

Keep `~/Developer/om-macos-setup/runs/run.*/setup.log`, `exit-status.txt`, formula
metadata and host inventory together with the compiler/build logs. These local
logs can contain account paths; inspect and normalize copies before committing
them. Record every manual intervention, including failed setup/build attempts.
After compilation, verify visible Documentation, edit/save, simulation and plots
using the linked build guide. Do not call a successful installer a successful
OpenModelica build or GUI test.

## What is pinned

| Input | Setup selection |
| --- | --- |
| Homebrew | 7.0.11, commit `c6069d2a943b71b0a90d91fc1ac93cb9c1634dcc` |
| Homebrew/core | `7b287a32b04dc693d87e5b970cd0f1984b88ceb5` (2026-10-31) |
| Installer | Commit and SHA256 in [setup lock](../locks/macos-setup.env) |
| Direct formulas | [Version list](../locks/macos-setup-formulas.txt), including Boost 1.92.0_1 and Qt 6.12.0_2 |
| Java | Native Corretto 11.0.22.7.1 archive, published SHA256 in the setup lock |

This is a **reconstructed dependency installation recipe**, not a recovered
original Homebrew lock. The historical manifests recorded installed versions,
not a complete tap/bottle lock. The selected full core snapshot pins transitive
formula recipes as well. Libtool 2.6.2 comes from this snapshot; it was listed as
a prerequisite but absent from the historical GUI inventory. No bit-identical
compiler or dependency reproduction is claimed.

The official installer initially bootstraps Homebrew; the script then selects
the pinned brew/core commits before installing any formula. It disables API-based
formula resolution, automatic updates and cleanup for its commands, checks the
dependency closure for ARM64 macOS 27/universal bottles, and fetches those bottles
before installation. Homebrew verifies their hashes from the pinned formulas.
Future server availability remains a dependency; one successful native GUI
installation is now reported in the result above.
Do not use this deliberately frozen test environment as an automatically updated
general-purpose package environment.

On 2026-12-11, upstream metadata matched all 19 direct version selections and
HTTP checks found their bottles and the Java archive available. This did not
download/validate every transitive bottle or execute Homebrew on macOS. Windows
shell/control-flow tests are documented in [setup validation](MAC-SETUP-VALIDATION.md).

Sources: [Homebrew installation](https://docs.brew.sh/Installation),
[formula versions](https://docs.brew.sh/Versions),
[pinned core tree](https://github.com/Homebrew/homebrew-core/tree/7b287a32b04dc693d87e5b970cd0f1984b88ceb5),
[Corretto release and checksums](https://github.com/corretto/corretto-11/releases/tag/11.0.22.7.1).
