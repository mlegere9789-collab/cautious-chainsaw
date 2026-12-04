# Request to the kit, figure and artillery owners: what gate Q03.2 and Q03.7 still need after the 2026-12-04 triage

> **RESOLVED BY DELEGATION (DEC-DELEG-K, 2026-12-04; DELEGATED DECISION, reversible, not an owner decision).** Owner order: "there are no owner decisions. you have your orders and you are on auto." K6: the crossed-sabers badge is dropped from the default Union cavalry kit (done: tools/bt/kit_src_union.py, kit tables rebuilt); the open-end window and the Union-only vehicle drawn for the Confederate army are allowed only marked plausible-procedural / inferred; the epilogue stays in scope and owed. See decision_log.md, DEC-DELEG-K.

Workstream bt-gates, 2026-12-04. Source: `horde/Q03-TRIAGE.md` (every non-passing Q03 item by cause). Register entries: EG-0958, EG-0950, EG-0953, EG-0966 (proposals in `register/proposed/q03-triage/`). Nothing here lowers a check; no value is written without a source (Law cl.4).

## Closed in the product by this task
* `Q03/Q03.2/stars/<day>` (13 items): `app/src/figures3d/flags.mjs` now exports `starsOn(dateISO)` (= `unionStarsOn`, 34 to 3 July 1863, 35 from 4 July) and `flagPattern(kind, state, W, H, { date })` draws that many stars (35 as 5 x 7, plausible-procedural; no date draws the 34-star pattern of the battle days, unchanged hashes). Test: `tests/figures3d-evidence.test.mjs`. **Still owed by the figures owner**: the page does not choose a flag texture by scene date (the shipped textures `data/figures3d/textures/flag_us_national_intact.png` are 34 stars); a 35-star texture and the choice by scene time belong in `tools/figures3d-build.mjs` and the figure system.

## 1. `Q03/Q03.2/validity-census` (EG-0958): 248 of 249 kit items have no `valid_from` and `valid_to` (K.9)
Change wanted in `kit/kit_specs.json` and `kit/weapons.json` through `tools/bt/build_kit_data.py`: for every item, weapon and artillery piece a window with `validity_source_keys` and a tier. The repository already holds some first dates (for example the Springfield armory output from January 1861 in `weapons.json`), but a production start is not a window of use by a unit, and no item states an end. A date is written only where a non-lead source supports exactly that claim; an item whose window no source gives stays without one and the census stays FAIL. **Owner decision**: may an item whose end no source gives carry an open end marked plausible-procedural?

## 2. `Q03/Q03.2/date/<day>` (19 items, EG-0950): `badge_CAV_crossed_sabers` is "UNSOURCED, memory only" and the validator refuses it for the default Union cavalry (WRONG_BADGE_CORPS)
Wanted: a source for a Cavalry Corps badge of July 1863, or the owner's decision to drop the unsourced option from the default kit (the same two spec entries fail on every day). The validator (`tools/bt/check_kit.py`) is not changed.

## 3. `Q03/Q03.2/date/1863-11-18` and `1863-11-19` (2 BLOCKED-INPUT, EG-0953): no civilian dress class and no Lincoln record
Wanted: dated sources for the dedication day (the crowd, Lincoln's dress) and a kit class recorded with evidence rows; or the owner's decision that the epilogue figures are out of scope of this build.

## 4. `Q03/Q03.7/<vehicle>/<army>` (8 items, EG-0966): `app/data/artillery-train.json` `vehicles.*` carry no `valid_from`, `valid_to` or `army`
What the repository holds: the printed Union manual `FIELDART-1863` (the 1863 printing of the 1860 text; limber and caisson rules) and, for the battery wagon and forge, forum quotes (weak). A print date shows the types were in the Union's book by 1863, not a first or last date of use, and it says nothing of the Confederate army. Wanted: the ordnance manuals of both armies (or equivalents) with the pattern and date of the limber, caisson, battery wagon and forge, and a source for the Confederate types that is not a forum. **Owner decision**: may a type documented for the Union only be drawn for the Confederate army, marked inferred, until a Confederate source is read?
