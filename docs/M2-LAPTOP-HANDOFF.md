# Later validation on the M2 laptop

**2026-11-03 update:** the laptop is an M2 Max MacBook Pro with96GB. Fresh dependency restoration and CLI/OpenIPSL/FMI numerical routes passed; interactive OMEdit checks also passed on2026-11-04. See [the dated result](../results/M2MAX-LAPTOP-2026-11-03.txt) and [GUI acceptance](../results/m2max-laptop-20261104/gui-interactive.json). The following checklist and availability statement describe the original 2026-11-02 handoff.

The user has a second M2 Mac laptop available for a later run. No action on that machine has been performed. The current 2026-11-02 rebuild uses the original M2 Pro host and its existing Xcode/Homebrew dependencies; it must be reported separately.

1. Inventory the laptop's macOS, SDK/Xcode, native architecture, RAM, free disk, Homebrew prefix and existing packages. Record what was already present before installing anything. A second-machine build is not automatically a clean dependency-installation test.
2. Clone this private repository through an account with ALSETLab repository access. Use the latest validated rebuild checkpoint, verify its checksums, and read REBUILD.md plus the dated results.
3. Keep source/build/install/cache directories in unsynced local storage. Begin with an empty build root. Do not transfer compiled prefixes, ccache, Python environments, Rust targets or generated FMUs from the M2 Pro.
4. Restore the documented dependencies and exact source pins. The recorded configuration targets macOS/SDK27.2 and the Qt Cocoa override requires Qt6.12.0_2 private ABI. If the laptop's toolchain differs, record a new profile and revalidate; do not load the old private-ABI plugin against different Qt libraries.
5. Follow the CLI, GUI/Qt, Modelica library, FMPy and FMI recovery chain. Start with four jobs only if the laptop's available memory supports it; record any reduction. Keep the laptop powered and prevent sleep only while build/test processes run.
6. Validate actual Documentation rendering, accessibility navigation, editing/saving, simulation/plotting and app relaunch on that screen. Numerical CSVs and successful process exits are both required. Follow the existing acceptance limits rather than inferring success from an executable or FMU merely being created.
7. Publish compact sanitized evidence to the private repository, including starting machine state, installed dependencies, source pins, commands, failures/fixes, architecture/link audits and numerical results. Preserve the M2 Pro records and distinguish any remaining untested scope.

The dependency-restoration test remains pending until this separate environment is available and its starting state is recorded. The full upstream regression suite, broad FMI compliance and new discontinuity/initialization stress research are separate work.
