# FP1 fixes, lane D (us-3c-1d, us-3c-2d, us-2c-1d): applied

Lane: the confirmed ids of `fp1/confirmed.json` in the groups us-3c-1d (41 defects, 43 borderlines, 4 unreadable), us-3c-2d (24, 24, 0) and us-2c-1d (35, 55, 2): 100 defects, 122 borderlines, 6 unreadable. Record: this file, `CHANGED-IDS-D.json` (264 lines changed or added: 111 in us-3c-1d, 55 in us-3c-2d, 98 in us-2c-1d), `APPLIED-D-VERIFY.jsonl` (one row per changed id), `FAMILIES-OTHER-D.json`, the fixture `tests/governance/fixtures/fp1d_defect_lines.json` (6 lines as HEAD held them), tool `tools/bt/kit_evidence_fp1d.py`, tests `tests/governance/test_kit_evidence_fp1d.py`, one selftest block. Decisions: DEC-FP1D-VERIFY, -ONEDAY, -NOTEPOINTER, -RETURNKEY, -SCANGAP, -CROPWAIVER, -HQROW (`decision_log.md`).

## Found / fixed / kept / unreadable
| class | ids | fixed (line changed) | kept as is | unreadable |
|---|---|---|---|---|
| confirmed defects | 100 | 100 | 0 | 0 |
| confirmed borderlines | 122 | 122 (the second reader's correction applied where the source confirmed it; 0 lines kept unchanged) | 0 | 0 |
| unreadable | 6 | 0 (us-3c-1d:0388 had a pointer phrase cut; us-2c-1d:0407 and 0408 carry a conflict key) | | 6: us-3c-1d:0388, 0390, 0392, 0393 (Craft, no scan held), us-2c-1d:0407, 0409 (Corby, no scan held) |
| new lines | | 3: us-3c-2d:0226 (Toombs p. 353, missing 13), us-2c-1d:0476 (Story of the 116th p. 415, 165 officers and men), us-2c-1d:0477 (Story of the 116th p. 300, Nowlen's rank) | | |
| family lines (same fault, not in the ids) | | 37 | | |

## What the readings changed (the larger groups)
Days narrowed or explained against the unit's own report (DEC-FP1D-ONEDAY): us-3c-1d:0074, 0080, 0116, 0171, 0172, 0176, 0224 (the wound day, 23 July, from Stevens p. 352), 0228, 0327, 0349; us-3c-2d:0188 (the passage is Williamsburg, 5 May 1862, not Bull Run), 0190; us-2c-1d:0128, 0169, 0194, 0296, 0203, 0207 (widened to 1-3 July), 0380, 0382, 0383. Tier changed: us-3c-1d:0309 and us-3c-2d:0088, 0226 (new) to inferred, us-2c-1d:0449, 0450 to inferred. Figures carried that the line dropped: us-3c-2d:0120, 0122, 0132 (kinds of the Total rows; 0120 and 0132 corrected on the scan, 78 to 72 and a3 to 33). Conflict members added: DEC-FP1D-RETURNKEY.

## Limits (said plainly)
- Verify-after-write. `APPLIED-D-VERIFY.jsonl` has one row per changed id. The passages were read while each edit was drafted (text layer of the held source at the offset; the scan, rendered at 130 to 300 dpi, where a digit, an ordinal, a day or a letter decides and the row says so: us-3c-1d:0116, 0132, 0134, 0171, 0172, 0295, 0327; us-3c-2d:0120, 0122, 0132, 0190, 0191, 0226; us-2c-1d:0477); where the lane did not itself see the scan the row says 'scan readings cited from the second reader'. There was no separate first-reader pass over the written lines: the 264 written lines were compared with HEAD and passed both checkers (every quoted phrase of a note is re-matched against the held text by NOTE_QUOTE_UNPRINTED and its siblings). About 10% of freshly edited lines have been wrong in every round; this lane's own first drafts that the checkers refused are listed in QC-SWEEP-4-LOG.md.
- us-2c-1d:0328: the second reader proposed a new line for the 225 men present for duty on 25 February 1863 (p. 142, a blotted last digit); the note now carries the figure and its page, the line is not added (needs an image_read crop).
- The corps and division return rows of the Second Corps (us-2c-1d:0116, 0117) carry the sentence 'The unit was not on the field on 1 July' that the two headquarters rows lost; they were not ruled on.
- The 'strength 190 less' type notes that say a report 'is of one day' were probed only for the templates named in `FAMILIES-OTHER-D.json`.

## Rules (tools/bt/kit_evidence_fp1d.py)
NOTE_LINE_POINTER (warning in this lane: 25 hits in the three groups at the snapshot, 0 after; 7 hits in us-11c, us-1c, us-2c-2d3d, listed in `FAMILIES-OTHER-D.json`, so the coordinator promotes it to error when they are fixed), NOTE_REANCHORED (4 hits, 0 after, error), NOTE_TITLE_CUT (7 hits, 0 after, error). The measure over the 26 groups is in QC-SWEEP-4-LOG.md ('FP1 fixes, lane D').
