# R16-3: schedule rows for the Q03.3 records and objects that have none (Cinema round 16, written 2026-12-23)

> **Freeze rehearsal (2026-12-24, `../FREEZE-REHEARSAL.md`)**: run through `../freeze_apply.py`, NOT with `--d3` (the hashes of `structures3d.json` are written by `build-structures3d.mjs` after every data edit, and five inputs change, not two). The script is idempotent now (a diff already in place is skipped; no `.rej` files). Side effects measured: Q03 453 to 396 FAIL (57 clear, 38 real: DEC-CIN16-SCHED-7), and Q19.3 gets two new FAIL items (`structures.state_schedule`, `structures.structures`: two sources cited, no independence recorded in the Source Manifest). The 11 documented roads and lanes of `existence-roads-fences` still need a record, a link and a row each.


Staged patch for the coordinator's one frozen commit. **Nothing keyed was edited**: `structures/state_schedule.json`, `structures/structures.json`, `app/data/structures3d.json`, `app/tools/build-structures3d.mjs` and `app/src/structures/model.mjs` are read here and only *proposed* changes are written. Governing text: CLAUDE.md "The Law" (cl. 3, 4, 6, 7, 8); decision **DEC-CIN16-SCHED-1** (decision_log.md; delegated under DEC-DELEG-K, reversible); request `horde/requests/bt-q03-structures-schedule-and-existence.md`; gate under test: `tools/bt/gates/q03_structures.py` (`judge_drawn_object` l.144-173, `q033_records` l.289-332).

## Result

| | before | after the patch |
|---|---|---|
| the 83 round-15 Q03.3 items (schedule check the only failing one) | 83 FAIL | **47 PASS, 36 still FAIL** |
| of the 47 | | 37 on the object's own evidence or the record (14 of 24 records, 10 of 12 `building-no-schedule-row`, 4 markers, 6 of 10 roads, 3 of 5 `building-no-record`); RL-006 by a link to the existing record bld-rr-station (existing row S-076, no new row); **9 only by sharing the id** of a covered farm (STR-CODORI-OUTBUILDING1, STR-SLYDER-OUTBUILDING1, STR-ROGERS-OUTBUILDING1/2, STR-MCMILLAN-BARN1/OUTBUILDING1, STR-WARFIELD_SNYDER-OUTBUILDING1/2/3) |
| other items of the simulated set | | none passes before and fails after (0); one object outside the 83 clears: RD-004 (linked to its record) |
| `tools/bt/check_structures.py` on the patched copy | | ALL PASS (with `check_structures.diff`; without it the checker fails only its assertion "schedule ids must be S-001..S-088") |

24 rows (S-089 to S-112), 7 new records (bld-dobbin-house, bld-garlach-house, bld-sheads-house, bld-mcallister-mill, RD-emmitsburg-road, RD-harrisburg-road, RD-york-pike), 17 existing records whose `schedule_rows` list grows, 12 drawn objects linked to a record, 36 evidence entries (38 quote segments).

## What a row says

`from_state = to_state = "Standing (inferred, no transition printed)"`, tier **inferred** (`tier_printed` "inferred (Cinema round 16, R16-3 ...)", mechanical tier rule of `check_structures.py` holds), window = the point 1863-07-01T00:00 with granularity `clock` (an instant that carries no event: the state is the same before, at and after it, so the engine never answers "indeterminate" and the viewer sees no uncertainty marker; `derived` says so). Each row's `notes` give the evidence, the reading, which drawn objects the quotes cover (`covers`), which only share the id (`shares_id_only`, also `flag`), and what is **not** scheduled (damage and use are not a change of existence: `unscheduled`). The state text matches the existing rule for a standing object in `app/src/structures/visual-state.mjs` and no physical-change rule: nothing new is drawn and nothing is hidden; the tier is in the text the viewer reads.

## The rule and the readings (DEC-CIN16-SCHED-1 to -5)

* A row only where a held non-lead source states the object and says nothing of a change in 1-3 July (not burned, not built during the battle, not moved). Everything else: **no row**, an open gap with a dated negative search.
* Two kinds of evidence, marked on every quote: `built_before` (a year, a date-stone, a period advertisement or inventory dated before the battle) and `stood_during` (named standing and in use in the action of 1-3 July, not under construction: read as standing the day before). Ten rows rest on `stood_during` alone (S-089, 095, 096, 097, 098, 099, 101, 102, 105, 111): **owner decision requested** (DEC-CIN16-SCHED-2); strike them if it is refused.
* Source classes (`class_`): `period` (Gettysburg Compiler 1857-1860), `official` (Official Records, checked by `or27_find.py --verify`), `published` (Norton 1913, New York Monuments Commission 1900, Miller 1909, the 1886 county history), `nps` (NPS reports, inventories and one nps.gov page; secondary: the CLIs cite the National Register documentation 2004 and the HSI, which are not held). Wikipedia, Stone Sentinels, forums and the registry's own `built` fields are not used. Every quote is cut from the held text between two anchors and re-read by `build_patch.py verify`; OCR errors are kept (typographic quotes are straightened).
* **Not used although the record says it**: RD-baltimore-pike "chartered 1807 as the Gettysburg and Petersburg Turnpike": no held text equates that turnpike with the Baltimore Pike. The Baltimore Pike row rests on Meade's report (OR27-1-R006 p. 116) alone.
* Records are only written from the quoted sources: bld-garlach-house and bld-sheads-house have **no built year** (the registry's 1862 for the Sheads house is from Wikipedia and is not used).
* **Open (36 items, no row)**: Culp farm (house + 4 symbols), Daniel Lady, Biggs, Burns, Herbst, the Wentz farm (contested barn, post-war house), Trostle summer kitchen (under construction) and hog pen, Rose and Sherfy Warren-plate buildings, John Weikert and Schultz houses (no record, no held text), FEN-mccreary-house / FEN-thompson / FEN-warfield (a change already recorded), RD-other-roads, RD-015, RD-016, RD-022, the eight crossings BR-002 to BR-015, RL-002. Reasons and the dated searches: `register/proposed/cinema16/q03-schedule-rows.md`, `register/search_logs/cinema16-q03-schedule-rows.json`.

## Files

| file | what |
|---|---|
| `schedule_rows.patch.json` | the whole patch: `rows`, `records_added`, `records_schedule_rows`, `d3_links`, `evidence` (id, class, basis, source, locator with the held scan's page marker, verbatim quote segments), `open` |
| `patches/rows/<subject>.json` | one patch per row: the row, the record added (if any), the links, the evidence |
| `patches/objects/<ITEM>.json` | one file per gate item of the 83: `row` / `link only` / `open`, its row id, whether the object's own evidence covers it (`own_evidence`) or it only shares the id, the row text, tier, source, locator, quotes, or the reason it stays open |
| `app_links.diff` | `patch -p1` diff of `app/tools/build-structures3d.mjs` (4 crosswalk entries, a road table, the depot RL-006) and `app/src/structures/model.mjs` (a road takes the `rec` / `state_id` the builder gives it); CRLF kept |
| `check_structures.diff` | `tools/bt/check_structures.py`: keeps "S-001..S-088 are the PDF rows", adds three assertions for the new rows (numbered on, inferred, from = to); lowers nothing |
| `evidence.py`, `subjects.py` | the evidence table (anchors) and the subjects (rows, records, links, open items with their reasons) |
| `build_patch.py` | `build`, `verify`, `check`, `register`, `searches` |
| `apply_patch.py` | applies the patch; dry run by default; tested on a copy |
| `engine_dump.mjs` | asks the application's own state engine (`app/src/structures/state.mjs`) about a set of ids |
| `check_result.json` | the output of `build_patch.py check` (before / after for each of the 83) |

## How to apply (the coordinator's frozen commit)

```
python3 -I apply_patch.py                              # dry run: validates, runs the state engine and the gate's Q03.3 tests on the result, writes nothing
python3 -I apply_patch.py --apply --code --checker     # state_schedule.json, structures.json, app_links.diff, check_structures.diff
node docs/battle-theatre/app/tools/build-structures3d.mjs   # regenerates app/data/structures3d.json (needs the terrain); or, instead:
python3 -I apply_patch.py --apply --d3                 # writes only the links and the two input hashes into structures3d.json
python3 -I build_patch.py verify && python3 -I build_patch.py check
python3 -I tools/bt/check_structures.py && python3 -I tools/bt/gates/q03_anachronism.py    # then item-diff against round 15
python3 -I apply_patch.py --root <copy> [--apply ...]  # to rehearse on a copy of the repository
```
Idempotent: a second run adds nothing. The files are written in their own form (indent 1, no final newline; structures3d.json compact).

## Not done, not claimed

* **Not run**: the node builder (`build-structures3d.mjs` needs the terrain; both patched code files were only parsed with `node --check`), the application tests (`app/tests/structures3d.test.mjs`, which fails a drawn object whose state has an unmapped physical word: the new state text has none, by `visual-state.mjs` `classify`), the full Q03 run (196 s; the gate's `judge_drawn_object` and `q033_records` were called directly on the patched data with the node engine's answers, which is what the round 15 dump holds), Q02 / Q23 on the new rows (their `source_keys` are new keys such as `NPS-CLR-1STDAY` or `GBG-COMPILER-1859-04-04`; whether Q02 wants them registered was not checked).
* `tools/bt/build_structures.py` generates the two keyed files from its data tables; this patch does not change those tables, so a re-run of the generator drops the rows and records: run `apply_patch.py` again after it (or move the rows into `data_*.py`).
* The 36 open items stay FAIL; the 9 shared-id items pass the gate but are open gaps in the register proposal.
* The 11 other R16-9 documented road and lane items (RD-005, 008, 009, 010, 011, 012, 024, 031, LN-001w, LN-001e, LN-004) clear their *start* check by `existence-roads-fences`; their schedule check needs a record, a link and a row like those of RD-001 to RD-014 here (only RD-004 is done: its quotes are in S-107).
