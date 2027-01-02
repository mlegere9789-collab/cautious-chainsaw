# Shipped-interface defects from the tutorial audit: fixed at source, and one open gap (2027-01-02)

Nothing was deployed. Findings 1 to 6 of `tutorial-pdf-2027-01-02.md`.

| # | Finding | What was done |
|---|---|---|
| 1 | Ribbon said "most units have no place yet" while the count line said 0 | The clause is now built from the layer's own count (`src/ribbon.mjs`, `ribbonGap(layer.counts)`): "N units have no place yet (open gap)", or, with none, "no unit is without a place (open gap: none)". Test `tests/ribbon-gap.test.mjs`. |
| 2 | Low-light note printed "grade.mjs SHADOW_LIFT" and a criterion reference | The Settings note now uses `NIGHT_ADAPT.note` (plain words) and the shadow-lift amount read from the constant; the criterion reference stays in `basis` (code and register, not drawn). `copy_audit.py` has a new scoped strict rule `ui-source-name` (a source-file name, `x.mjs`, in the words of an HTML page or in a string or template of a shipped program; not comments, not data keys, not import paths, not shader source). Its tests hold passing and failing sentences; two mutants added to `copy_audit_mutation.py`. The rule found 11 more strings of the same class (tiers, drill tables, cavalry, weather parameters, the night-adaptation basis); all reworded. |
| 3 | At 1280x720 the ribbon ran under Events | `styles.css`: the ribbon shrinks and clips, the brand and the tools do not; at 1400 px and below the ribbon keeps its first words and the small brand line is dropped. Looked at at 1280x720, 1440x810, 1920x1080 and 600 px (software GL). |
| 4 | Epilogue showed 620 units, 168,856 figures | See below. |
| 5 | Landing said "Modern terrain ... Not the 1863 landscape" | Reworded to the reconstruction statement of the About ground note (no "modern terrain", no "not the 1863 landscape"; says the true 1863 shape of the ground is not shown). |
| 6 | Sources intro said every entry opens on a delegated default | `sourcesIntro(conflicts)` counts them: 54 of 68 open on a delegated default, the other 14 on the plan's recommended value, pending the owner. Test in `tests/scenario-defaults.test.mjs`. |

## Finding 4 in detail (measured)
- Units placed by the history layer: 625. Units with a documented `leave` event: 5 (the last on 5 July 17:49). The stage kept every other unit on the field with no end (`presence.to = null`): 620 units, 168,856 figures, 534 guns, at any time after 15 July, including the epilogue chapter of 18 and 19 November 1863.
- The record puts no army unit at Gettysburg on those dates (the armies left in July); the dedication of the Soldiers' National Cemetery is a civil event. Q03 holds the epilogue manifests 1863-11-18/19 as BLOCKED-INPUT.
- Change: a unit without a documented leave is on the field to the end of the campaign chapter (15 July 00:00, `BATTLE.to`) and not beyond it (`src/stage.mjs`). The epilogue draws no army unit and its count line says so ("No army unit is drawn in the epilogue ... open gap, nothing invented"). Nothing is reconstructed or invented, so this is an absence, not a RECONSTRUCTED scene. Test `tests/epilogue-presence.test.mjs`.

## Open gaps, with the measured facts (not changed)
- **OG-UI-1: end of presence of the 620 units inside the campaign chapter.** Between 5 July 17:49 (the last documented leave) and 15 July 00:00 these units still stand at their last placed position; the record states no departure for them in the layer, although the arrival ledger's left-or-moved cells describe many withdrawals in words. Removing them sooner needs each departure read from a non-lead source; not guessed here. Owner or gate review of departures is still advised.
- **OG-UI-2: crowd of the dedication.** The epilogue has no drawn people at all (no speech text, crowd count or Lincoln detail is invented, as in `epilogue.mjs`).
- **OG-UI-3: build-tool file names inside data notes.** About 30 shipped data files (for example `conflict-defaults.json`, 49 times, `sibling-approach.json`, `audio3d/sources.json`) carry `x.mjs` names in their note fields, some shown on cards. `ui-source-name` does not read data files (the tool and repository paths are already caught by `tool-path`); they need their builders changed and the data regenerated, which touches the keyed data.
