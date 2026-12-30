# Round 16: gate proposals under (c) (written 2026-12-24)

Proposals only. No gate, threshold or test was changed; the item below stays FAIL. Gates are never lowered (CLAUDE.md "The Law" cl. 8); a change to the check itself is the integrator's or the owner's.

## 1. Q23.8 `units-map-marker`: test the product's marks of unplaced units, not the source text of `overlay.mjs`

**What the gate tests** (`tools/bt/gates/q23_marking.py` l.377-390). For the open-gap units that the layer does not draw (`tier` open gap, `drawn` false) it reads `app/src/overlay.mjs` and fails when the text `if (!st.present[i]) continue;` is in it ("the overlay draws a mark only for a unit that is present on the stage"). The only way to pass is to delete or reword that line, which makes the overlay draw a mark for a unit that is not on the stage.

**Why the data change of R16-2 cannot clear it.** A mark in the overlay needs a world coordinate (`st.cx[i]`, `st.cz[i]`). These units have no place at any time (EG-UI-0001; 76 of them on the freeze tree, 93 before the 17 Johnson units were drawn), so a coordinate would be an invention (Law cl. 4): the product's own comment on the line says what has no place cannot be drawn on the map without inventing one. Rewording the line would pass the test and leave the product unchanged: a lowered test (Law cl. 8). Nothing was done.

**What the product already does** (measured by the gate's own app child, `q23_app.mjs`, run on the patched scratch tree of 2026-12-24): `overlay_gaps` = `{"tray_drawn": true, "units_without_place": 76, "works_without_place": 1, "problems": []}`; the gap tray says "Open gap: 76 units and 1 work on the record have no place, so they are not drawn", and the Units list names each one "position not documented" with its register entry. The holding strip (DEC-Q23-UNPLACED, `app/src/ui/holding-strip.mjs`, 11 unit tests and 20 checks in the running page, EG-UI-0001) draws one mark per unit with the open-gap glyph, the unit's name and a link to its register entry, at no coordinate. Since R16-2 every one of these units carries an open register entry (`layer.units` passes Q23.8).

**Proposal.** Replace the source-text test by a test of the marks themselves, in the same item and with the same FAIL condition (a gap unit with no visible mark is a FAIL):
1. the app child reports `overlay_gaps.tray_drawn` true and `units_without_place` equal to the number of open-gap units that are not drawn (the `nd` of l.383), with `problems` empty; and
2. the app child also builds the holding strip's list (`holdingUnits(layer)`) and reports its length (equal to `nd`) and that every entry names an open register entry (`register` in the index and a file).
A unit absent from the tray or the strip, a count that differs, or a unit with no register entry is a FAIL. The literal line may stay as a separate negative rule ("no unplaced unit has a coordinate in the overlay"), which is what the line is for.

**What the proposal does not decide.** PDF B.2 says gap nodes "surface as map markers in the evidence layer" (plan-clean.txt l.1540). Whether a mark in a band of the dock satisfies "map marker", or the owner wants the mark at another place (DEC-Q23-UNPLACED's alternative: the formation's own marker, which places a unit by inference from another unit), is the owner's (Law cl. 6). Until it is decided the item is reported FAIL with its reason, as the Q23 run of the patched tree does.

## 2. Q19.3 independence: a relation per source is coarser than the evidence of one datum (a proposal; nothing was changed)

**What the gate does** (`tools/bt/gates/q19_claims.py` `Rel`): two sources are independent only when the Source Manifest records a relation for BOTH (`independent_of` or `derived_from`), neither is in the other's ancestry and they share no root. The relation is a property of the source.

**What was recorded** (`tools/bt/gates/lib/source_relations.json`, from the held texts, rule in `tools/bt/source_relations_scan.py`): a report that cites another source of the set anywhere in its notes, quotations or bibliography is recorded as derived from it. That is the only reading that cannot show an independence the text contradicts, because the manifest is shared by every class that cites the source.

**Where that is coarser than the datum.** The two Q19.3 items of the freeze (`structures.state_schedule`, `structures.structures`) keep 5 and 1 failing members. In some of them the two passages that the row quotes have independent origins although the reports share a root elsewhere in their text: for S-106 the quoted passage of the First Day report is farm history (the farm was subdivided around the time the Chambersburg Pike was built in 1812), while the other source is Dawes's report of 1 July (OR27-1-R035, a fence on the turnpike); the report cites the Official Records in the notes of the same chapter for other statements (briars, the Forney farm, breastworks), and whether a note of the quoted sentence cites them was not traced to the note number. The other pairs (S-103, S-107, S-096) were not read at passage level.

**Proposal.** Let a datum name the evidence it rests on (the evidence ids of the row: `evidence_ids` already hold them) and let Q19.3 test the origin chain of each evidence item (the note or citation printed at the passage) instead of the source's chain. The relation file would then hold per-passage origins, each with the words read. Until the owner or the integrator decides, the two items are reported FAIL with the reason above; no relation was weakened to pass them.

## 3. Staged 2026-12-30 (DEC-CIN16-FREEZE-7)

Proposal 1 is implemented as a **staged patch, not applied**: `staging/gate-q23-marks/` (freeze step 7.96). The item tests the gap tray and the holding strip as the app child builds them; the literal rule is kept as the item `units-no-coordinate-in-overlay`. On the patched scratch tree Q23.8 has no FAIL item. The owner question of this file's last paragraph (does a mark in the strip satisfy PDF B.2 "map marker"?) is unchanged and is written into the item's evidence. Proposal 2 (Q19.3 per passage) is untouched.

