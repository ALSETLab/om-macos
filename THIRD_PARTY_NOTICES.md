# Third-party material

Original ALSETLab material is licensed under [BSD-3-Clause](LICENSE), as selected by the repository owner on 2026-11-04. See [license scope](LICENSE-SCOPE.md) for the boundary of that grant. This repository also contains patches against upstream projects, generated wrapper snapshots, test models and diagnostic evidence. Their original copyright notices and licenses remain in effect; BSD-3-Clause is not applied as a blanket replacement for upstream terms.

| Material | Upstream and included notice |
| --- | --- |
| OpenModelica/OMSimulator patches and generated runtime context | [OpenModelica](https://github.com/OpenModelica/OpenModelica), [OSMC notice](LICENSES/OpenModelica-OSMC-License.txt), [runtime notice](LICENSES/OpenModelica-Runtime-License.txt) |
| SUNDIALS5.4.0/CVODE source excerpts in time-origin and clock-resolution evidence | Pinned OpenModelica 3rdParty gitlink `dfc66f9ee9ab081c79a33bcb208e3b307f48f16f`, `sundials-5.4.0`; exact [license](LICENSES/SUNDIALS-5.4.0-LICENSE.txt) and [notice](LICENSES/SUNDIALS-5.4.0-NOTICE.txt). Diagnostic excerpts retain upstream ownership; linked binary archives are outside Git. |
| fmi4c platform-detection patch | [fmi4c](https://github.com/robbr48/fmi4c), [MIT notice](LICENSES/fmi4c-MIT.txt) |
| Modelica-FMI patch, generated CS wrappers, Cargo lock | [Modelica-FMI](https://github.com/modelica/Modelica-FMI), [BSD 2-Clause notice](LICENSES/Modelica-FMI-BSD-2-Clause.txt) |
| Qt Cocoa backport, local destruction-event patch and source-list adapter | [Qt fix](https://github.com/qt/qtbase/commit/b74d6cb3c5e8418602494ae549b60839d88ef858); upstream source declares commercial or LGPL3/GPL2/GPL3 alternatives. Included [LGPL3](LICENSES/Qt-LGPL-3.0-only.txt), [GPL2](LICENSES/Qt-GPL-2.0-only.txt), [GPL3](LICENSES/Qt-GPL-3.0-only.txt) notices. |

Modelica Standard Library and OpenIPSL source archives are referenced by exact commit rather than vendored. Retain the notices in those downloaded distributions. Source patch context retains its upstream ownership. Binary hashes in the evidence do not mean binaries are included.
