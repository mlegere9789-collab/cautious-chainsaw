# Step 6.5: Q02.5 `data.placement_claims` (2026-12-30, DEC-CIN16-FREEZE-7)

The gate item `Q02/Q02.5/data.placement_claims` failed on three members ("no procedural block; no register id for the gap"): the plausible-procedural readings of the road conflicts (`CF-ROAD-2C-RESERVE` harrisburg-road and carlisle-road, `CF-ROAD-2C-JONES` harrisburg-road), which come from `claim-curation.json` through `build-claim-placement.mjs` into `placement-claims.json`.

* `statements.json`: the three statements (the reviewable text). The same text is in `../road-conflicts/curation.road_conflicts.json`, which step 6 writes into `claim-curation.json` (step 6 stays the only writer of that file, so it stays idempotent).
* `apply_patch.py` (step 6.5, dry run by default, `--apply`): checks that the three readings carry exactly these statements, and edits `build-claim-placement.mjs` so that the readings map passes `procedural` and `register` through (one exact string). `manifest.json`: the files as the full freeze leaves them.

What the statements say: the register id is EG-0947 (open: the sibling formations of the corps name different roads); `documented_context` names what the held reports print (report ids and pages as the readings' own `words` give them) and states the plausible-procedural part (the attachment of the unit to a formation no held report attaches it to); `generator` says it is a selection from the record, no random generator; `seed` says that no seed exists (stated because the gate asks for the key, no value invented); `distribution` says it is a categorical choice, none weighted; `substitute` says the unit's own printed road stays the starting view and a unit with no reachable place is not drawn.

If the `seed` sentence is judged not to satisfy the intent of Q02.5, delete the key from the three readings (and `statements.json`): the item returns to FAIL, as `terrain.ground` was left failing in R16-4. The gate is not touched.
