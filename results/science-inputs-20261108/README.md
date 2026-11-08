# Single-FMU discontinuity and initialization tests, 2026-11-08

The user resumed scientific stress work. The new exact linear fixture ran through FMPy against freshly exported FMI2 CS FMUs from the reconstructed preview, with unmodified control and export-local restart variants. Installed compiler/runtime hashes are unchanged.

The [expanded run](expanded-summary.json) covers **216 cases**, 108 per variant: three initial states, three input assignment phases, two communication steps and six input schedules. All cases pass the existing absolute tolerance 2e-7. Control worst error is 2.3321478082038993e-10; restart worst error is 2.3262863857453908e-10; initialized-output error is zero. The [initial 144-case subset](initial-summary.json) remains separately recorded.

[Control cases](expanded-control.json) and [restart cases](expanded-input-restart.json) retain every outcome and CSV hash. Twelve selected CSVs preserve all schedules for x0=1, input set during initialization and h=0.025; full CSVs/logs/FMUs remain outside Git. [Import hashes](IMPORTED-FILES.json) distinguish raw and normalized records.

Both controls and repaired cases pass. Therefore this fixture does **not discriminate the repair**, establish its general necessity, or justify changing accepted installed runtimes. It supplements the earlier coupled evidence. Read the [protocol/reference and next experiment](../../docs/SCIENTIFIC-STRESS-TESTS.md): reduce the earlier failing coupled input/call history before expanding to nonlinear/event-rich models or making upstream repair claims. No input-derivative interpolation, reset/rollback, broad FMI compliance or new Modelica-FMI wrapper acceptance is claimed by this suite.
