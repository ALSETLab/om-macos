Model and scripting fixtures for the accepted local trials.

Decay.mo / GuiDecay.mo: analytical CLI/GUI smoke test.
validate-msl.mos: pinned vanilla MSL ChuaCircuit test.
Nordic44_Mac.mo / Nordic44-MinimalTearing.mos: model-specific workaround.
OpenIPSL_SMIB_FMU.mo: native reference and original dual-interface export source.
OpenIPSL_SMIB_CS_FMU.mo: accepted physical-state-constrained CS-only source.
DecayCS.mo / TestDecay.mo: fresh Modelica-FMI decay positive control.
CoupledCSReference.mo: analytical two-stage coupled-CS source fixture.

SMIB_FMI_ME.mo, SMIB_FMI_CS.mo, SMIB_FMI_CS_Only.mo and Coupled_FMI_CS.mo
are historical generated wrapper snapshots. Their paths were normalized for
sharing; FMU GUIDs/resource hashes are tied to original exports. Regenerate
through REBUILD.md before running. Do not substitute new FMUs under old GUIDs.

Run translations in fresh directories outside the repository. Require both
successful process exits and numerical checks; OMC can return exit0 on errors.
