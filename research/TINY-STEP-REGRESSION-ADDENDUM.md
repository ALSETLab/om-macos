# Compatibility checks after the focused candidate result

The original predeclared `TINY-STEP-MATRIX.json` remains unchanged. The focused run is `CANDIDATE_FAILURE`: both tiny-step variants complete all 120 scheduled and 40 neighbor cases, but the linear probe passes 12/36 with only the hint and 28/36 with the hint plus input restart. The acceptance limit remains 2e-7. These counts do not clear the candidate for promotion.

The exactly contiguous cases reproduce the original boundary failure, removing host gap/overlap as a necessary cause. All80 original baseline CSVs, including partial trajectories, match PR16.

The combined candidate's remaining eight probe failures are at start 1024 and slope ±1e12. At offsets 4 and 8 the override is inactive, and input-restart baseline/candidate trajectories match. The one-increment initial step is accurately integrated by the hint; errors subsequently appear on a longer interval with automatic initial-step estimation. The hint-only variant additionally retains the existing changed-input-history failure mechanism. These observations do not justify widening the threshold or relaxing the acceptance bound.

The original plan placed historical regressions after focused success. Proceed with them now as a separately labeled compatibility investigation because the event-boundary behavior passes and the larger probe failures can be preserved without installing/promoting the candidate. Explicit opt-in flags select the hint in fresh FMUs only. Require the 720 input, 384 lifecycle and existing coupled routes to retain their established numerical outcomes/CSV bytes where the branch is inactive. This amendment does not turn the failed focused criterion into a pass or claim resolution of the large-derivative/absolute-time behavior.
