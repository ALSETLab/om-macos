# OpenModelica on Apple Silicon macOS

Build **OpenModelica v1.27.2** and **OMEdit** natively on Apple Silicon.
Recorded builds and validation cover **M2 Pro and M2 Max**.

## Build locally

**[Go to the local build instructions →](docs/BUILD-LOCALLY.md)**

The page lists prerequisites, copy-and-paste build commands, output paths,
and the OMEdit launch command. Choose:

- **[OMEdit + compiler](docs/BUILD-LOCALLY.md#omedit-and-compiler)** — graphical app.
- **[Compiler only](docs/BUILD-LOCALLY.md#compiler-only)** — command-line tools.

**[New Mac? Run the dependency setup script first →](docs/CLEAN-MAC-SETUP.md)**
It installs a pinned toolchain after macOS/Xcode setup. A fresh-Mac GUI build
[passed in the Mac report](docs/CLEAN-MAC-RESULT-20261211.md); detailed evidence
collection is pending. Builds use a separate local folder; no app installer is provided.

## More information

- [Detailed rebuild and validation guide](REBUILD.md)
- [Tested scope, known limitations and repository map](docs/PROJECT-OVERVIEW.md)
- [Maintainer review and patches](docs/OM-TEAM-REVIEW.md)
- [Contributing](CONTRIBUTING.md)

Independent ALSETLab work, not an official OpenModelica distribution.
Original contributions use [BSD-3-Clause](LICENSE); see
[license scope](LICENSE-SCOPE.md) and [third-party notices](THIRD_PARTY_NOTICES.md).
