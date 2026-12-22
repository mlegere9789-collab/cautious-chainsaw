# FP1 fixes, lane B (group us-2c-2d3d): applied

Lane: B (`LANELOWER` b), group `us-2c-2d3d` (580 lines: 546 evidence, 15 gap, 19 source). Inputs: `fp1/confirmed.json` (81 confirmed_defect, 37 confirmed_borderline, 3 unreadable ids of the group), the second readers' rulings (`fp1/second/s??.verdicts.jsonl`, `qc28/second/s?.verdicts.jsonl`), the first readings (`fp1/verdicts`, `qc28/verdicts`) and the lines. Record: this file, `CHANGED-IDS-B.json` (126 changed lines), `APPLIED-B-VERIFY.jsonl` (one row per changed line), `FAMILIES-OTHER-B.json`, the fixture `tests/governance/fixtures/fp1b_defect_lines.json` (13 lines as HEAD held them), tool `tools/bt/kit_evidence_fp1b.py`, tests `tests/governance/test_kit_evidence_fp1b.py`, 6 selftest checks. Decisions: DEC-FP1B-OTHERUNIT, -FOXLABEL, -ANCHORMISPRINT, -DIVCLAUSE, -KINDS, -TIERUNIT, -ROLLDAY, -DIVCOMMAND, -SCANGAP, -VERIFY (`decision_log.md`).

## Found / fixed / kept / unreadable
| Class | found | fixed | kept as the line stood | unreadable |
|---|---|---|---|---|
| confirmed_defect | 81 | 80 | 1 (0237: two held rolls print July 2 and July 3, the span stays, the note now names the passages) | 0 |
| confirmed_borderline | 37 | 36 | 1 (0297: span 2-5 July kept, the note says why the p. 434 sentence does not narrow it) | 0 |
| unreadable | 3 | 1 note sentence (0259) | 0 | 3 (0259, 0405, 0575: the scans of Willson, Ward and Scharf are not held; the day digits stay the layer's reading, never guessed) |
| family hits (not on the second readers' lists) | | 7 | | |

## Families probed across all 580 lines (and the 26 groups where a check can see them)
| Family | lines of the group | fixed |
|---|---|---|
| Banes's sentence on the organization of the 106th Pennsylvania ('between the 14th of August and the 31st of September, 1861', p. 15) used as the dating bound of the 69th, 71st and 72d | 0392-0401 (10) | 10 (the 72d's own days: recruiting began 3 August, departure Sunday 15 September; 71st 'rebel gray uniform' on 1 July 1861; the arms sentence 17-30 September; the regulation dress from a declared 1 December 1861) |
| the false 'no day printed' note where the same sentence or paragraph prints the day | 0158, 0186, 0430, 0542 (waiver) | 4 (0540 and 0542 waiver text: 'Official Records' and 'monument' claims corrected) |
| a held roll prints the day of an officer's death but the note says no held text gives it | 0232, 0233, 0234, 0262, 0269, 0273 | 6 (0237 kept: two rolls disagree) |
| the 39th New York 'on its own errand to retake the guns' sentence on four lines | 0363-0366 | 4 |
| Fox called 'the <State> volume' | 0521, 0523, 0529 | 3 |
| Fox cited by the section span instead of the page | 0533, 0536, 0538, 0539 | 4 |
| anchor that copies the layer's WILLAKD'S | 0183, 0318 | 2 |
| the Hays (Third Division) arrival clause on a Second Division table line | 0015, 0065 | 2 |
| a note that cites another line's id (strict PROCESS_WORDING) introduced while fixing | none left | |
| 'scan not held' waiver where the volume is held | 0 hits (the eleven notes that say 'no scan' are of volumes that are not held: MA-SSM, Ohio roster, Bates, Michigan registers, Ward, Seville, Scharf, Willson) | 0 |
| 'evening' for 'afternoon' | 0 hits (0359, 0362 read: 'About dark', 'JULY 2, AT DUSK' are printed) | 0 |
| a documented line without the unit in quote or anchor | the checker's TIER_UNIT stood: 0094, 0097 corrected by image reading, 0336 inferred | |
| Lockwood's 'July 3' for 'July 2', name-letter misprints I./J., dpi/page errors | 0 hits among the 7th West Virginia and the other lines (NOTE_DPI_RECORD and the page rules stood) | 0 |

## Method and what the reading caught
1. Every ruling was checked against the source: the text layer by offset, and the scan at 300 dpi wherever a digit, ordinal, day, name letter or heading decided the claim (viewed by lane B: OR27-1 pp. 158, 159, 426 and OR27-3 p. 797 (also at 600 dpi), Cowtan pp. 25 and 202, Smith's 19th Maine p. 124, the 19th Maine monument photograph, the history of the First Minnesota p. 178). The second readers' scan readings that lane B did not re-view are marked in `APPLIED-B-VERIFY.jsonl` ('not re-read by lane B').
2. Edits were made on a scratch copy by line id (`apply.py` in the lane's work directory, never a bulk replace); the checker (plain and --strict, --coverage --require-complete) ran on it.
3. The strict checker overruled five rulings: the Willard commanders' quote is corrected by image reading (0094, 0097) because a damaged surname fails TIER_UNIT; a given name that no quote prints is not carried in the value (0063 uses an image_read of the row); a combined casualty entry needs two or three kinds (0511 carries the total 69 with no kinds and a digit record); a note may not cite another line's id; a day anchor needs the year in its context (0171 became the second option of its ruling: one day, 2 July, inferred).
4. Two proposed corrections were not taken as written: 0326 keeps as_of 3 July with no change date (the strict ASOF rules want day tokens for a span), 0336 moves the provost guard to the First Brigade and is inferred (the anchor names the brigade, not Colonel Carroll).
5. Pre-existing strict error at the snapshot: 0336 carried a stale waiver ASOF_BEFORE_LEDGER_ARRIVAL; deleted.

## Conflict carried
Who commanded the Second Division in the assault of 3 July (Gibbon until wounded, Harrow's and Gibbon's reports; Harrow until 1 o'clock, the First Minnesota's history; Harrow at the formation, Hussey and Todd): conflict key `us-2c-2d|commander|division-command-on-3-july`, alt A 0187, B 0554, C 0576, no default (the owner decides).

## Rules (fp1b)
NOTE_OTHER_UNIT_SENTENCE (10 hits at the snapshot, 0 after), NOTE_FOX_STATE_VOLUME (3, 0), ANCHOR_LAYER_MISPRINT (2, 0), ORGTABLE_DIVISION_CLAUSE (1 undetected by the second readers: 0015, 0), all four errors; COMBINED_KINDS_UNPRINTED (1 hit in the group, 0511, fixed; 6 hits in other groups: cs-hood:0152, cs-pickett:0064, us-2c-1d:0346, us-3c-1d:0126, 0127, us-3c-2d:0119) is ADVISORY (a warning) in lane B and listed in `FAMILIES-OTHER-B.json` for the coordinator to promote after those lanes land.

## Known state outside the lane
`kit_evidence_selftest.py` has one failure at the snapshot before and after this lane (QC-27 ASOF_BEFORE_LEDGER_ARRIVAL: 'a flag line of the Fifth Corps that begins on 1 July'): 456 checks 1 failed on origin/main-2hmypf, 462 checks 1 failed with lane B's six; not touched.
