# Road conflicts: the mechanism and the data (Phase B engine round, DEC-CIN16-ENGINE-1)

Problem (FREEZE-REHEARSAL.md section 5): "no mechanism lets a conflict vary an approach road". `stop.conflict` bounds a time, `approach_block` only blocks. DEC-CIN16-ROADS-1 (the two Second Corps reserve battalions) and -2 (Jones' battalion) need a conflict whose readings are roads.

## What the engine does (source, committed; inert on a tree without `road_conflicts`)

| Piece | File | What |
|---|---|---|
| Data | `app/data/claim-curation.json` `road_conflicts` -> `app/data/placement-claims.json` `road_conflicts` | one conflict `CF-ROAD-*`: units, `start` (the starting view), readings `{key, road, label, basis claims/formations, tier, why, why_not_default, evidence[], from[], words[]}` |
| Builder | `app/tools/build-claim-placement.mjs` | checks every evidence claim (usable) and phrase (at most 15 words, in the claim's quote / printed place / road words), writes `words` (page and words of each reading, for the picker), counts the evidence claims as used (`used_approach_support`) and in the digest |
| Loader | `app/src/history/placement.mjs` (`validateRoadConflicts`, `roadConflictEntry`, `roadDocs`, `variant`) | one approach entry (kind `conflict`, id `ARC-nn`) per unit, on the starting reading; refuses a conflict whose phrase is not in its claim, whose start is no reading, whose road does not cross the ground, whose formation records name another road, whose unit has a road of its own or a block it does not supersede, whose reading is `documented` |
| Geometry | `placement.mjs` `planTracks` | the columns of a conflict queue behind every other column of their road (choosing a reading moves no other unit); **a unit with a road conflict and no place it can reach is `unresolved`, not drawn ("nothing is drawn where no place exists")** |
| Scenarios | `app/src/history/real.mjs` `plansFor(scenario)` | the plans of the chosen readings (`placement.variant`), used by `arrivalsFor` and `eventsFor`: entry, first leg, arrival record follow the chosen road; the unit card (`approach.road_conflict`, provenance row) lists every reading with road, tier, page and words |
| Product | `app/src/scenario-defaults.mjs` `roadConflictsToConflicts`, `app/src/data.mjs` `loadConflicts`, `app/src/ui/panels.mjs`, `card.mjs`, `card-sections.mjs` | the starting view is the delegated option ("Default chosen under delegated authority, reversible by the owner", with its tier); every other reading an option under its own key; no PDF value (the plan prints no road: `noPdfDefault`; "switch to the PDF's values" leaves a road conflict on its starting view) |
| Gates | `tools/bt/gates/q456_lib.mjs` `unitDeps` | the units of a conflict list it (and the conflicts queued ahead of them on a shared road); S\* grows by the number of values (DEC-CIN14-1 pattern) |
| Sibling rule | `app/tools/sibling-rule.mjs` | a `conflict` or `sibling` record is never a documented sibling (`isDocumentedAp`); `own_route_formations` in `sibling-review.json` (us-cav-3d, us-cav-art) are never given a sibling road, even where siblings agree; the nearest-formation rule of `routes/sibling-rule-nearest-formation.patch` (regenerated here) needs documented records on **two sub-formations** of the formation (or a named corroboration in `nearest_formation_corroborated`) and is never used for an own-route formation. A unit whose road is a road conflict is no open leaf of the rule. The loader re-checks both (`validateSibling`) |

## What this folder writes (`apply_patch.py`, step 6 of `freeze_apply.py`; dry run by default; idempotent)

1. `history/positions/positions_D.jsonl`: four ledger rows. `PD-2c-res-art-{1vaartbn,nelson}-02` Pendleton OR27-2-R428 p. 349 (road: "came up with Johnson's division on the Cashtown road"); `-03` Brown OR27-2-R468 pp. 456-458 (the attachment; no road). Read on the held OCR with `tools/bt/or27_find.py --verify` (2026-12-24); the scan image was not consulted; accepted (`fidelity_check passed_full_read`) because each says exactly what its quotation says and no more (no hour, no place on the road, no road before Cashtown). Brown's OCR prints "tlie" for "the" (kept in the quotation, `ocr_uncertain`).
2. `app/data/claim-curation.json`: `road_conflicts` = `CF-ROAD-2C-RESERVE` (start Chambersburg Pike, tier inferred: documented attachment, identified road; Harrisburg Road and Carlisle Road selectable, plausible-procedural, resting on no source for these two battalions) and `CF-ROAD-2C-JONES` (start Harrisburg Road, plausible-procedural; York Pike selectable "as Brown prints it").
3. `app/data/sibling-review.json`: `own_route_formations` (us-cav-3d, us-cav-art) and `nearest_formation_corroborated` (us-cav-1d: the division's own reports, three quotations found again on the held OCR, corroborate the single documented record of Merritt's brigade, so the First Cavalry Division keeps the modelled road it had in DEC-CIN16-ROUTES-3 under the hardened rule).

Derived files are rebuilt by step 8 (`build-claim-placement`, `build-sibling-approach`, `build-reconstructions`, `approach-audit`, `history-notes`).

## What the data does to the layer (measured on the patched scratch tree)

* `cs-2c-early-jones`: drawn, 2 ledger stops, on the Harrisburg Road; the York Pike scenario draws it on the York Pike. It leaves the Q06.3 group `road-conflict-reports`.
* `cs-2c-res-art-1vaartbn`, `cs-2c-res-art-nelson`: the road is carried (three selectable readings) and **no place the unit can reach exists**: the First Virginia battalion has no label, Nelson's only single label (J2, TM2-004) lies outside the ground or too near its edge; his own "Cashtown turnpike" is a road, not a place (`stops_exclude`). Not drawn in any scenario; Q06.3 stays FAIL for the two until R16-5 gives them a place.
* The nine cavalry units: unchanged (`siblings_disagree`).
