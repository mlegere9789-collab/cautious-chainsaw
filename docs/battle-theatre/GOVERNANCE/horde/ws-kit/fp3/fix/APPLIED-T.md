# FP3 fix lane T: us-1c ids 0000 to 0399

Scope: `fp3/fix/IDS-T.json` (12 confirmed defects, 8 confirmed borderline lines, 0 unreadable). The second readers' rulings (fp3/second/s00, s02, s03, s04, s06, s07, s10), the first readings (fp3/verdicts/b004, b008, b013 to b016, b022, b024, b025) and the lines were read; each claim was verified against the held text and, where a digit, a day, a name or a heading decides, against the scan (Wister's dateline and opening sentence, OR27-1 pdf p. 355, 130 dpi; Benedict vol. 2 p. 419, 200 dpi; Bates vol. 4 pp. 471, 688, 696, 300 dpi crops; OR27-1 p. 190, 300 dpi crop; Cook p. 101, 130 dpi; Morrow's and Dwight's datelines, OR27-1 pdf pp. 291, 365).

## Found / fixed / kept / unreadable
- Confirmed defects 12, all fixed: 0028, 0349, 0350 (false 'no later day' sentence; layer date in the context), 0150 (engaged figure 'from the rolls'), 0264, 0265 (anchor digit 6th for 5th; waiver), 0272 (after the retreat of 1 July), 0340 (report named wrong), 0341, 0384, 0385 (as_of from Bates's rolls), 0344 (quotation of another regiment's report).
- Confirmed borderline 8, all fixed: 0010 (day basis), 0151, 0153 (tier inferred, day from the narrative), 0155 (misattributed words), 0260 (tier inferred), 0275 (basis of the superseded line as 0450), 0361 (circular basis), 0398 (marker, not monument). None kept as it is; none unreadable.
- Lines changed 30: the 20 ids and 10 lines of the families (0029, 0148 context; 0107 'gives no day' beside 'the second and third days'; 0113 'the text names no other day' beside July 2 and 3; 0134, 0135, 0136, 0274, 0277, 0278 the circular scope sentence). Record: CHANGED-IDS-T.json, APPLIED-T-VERIFY.jsonl (one re-read row per changed id).

## Families (probed over all 378 evidence lines of ids 0000 to 0399, by regex over every text of the line, then read)
| family | probe | found | fixed | kept / note |
|---|---|---|---|---|
| false 'no later / no other day' sentence | negative claims over the held report (14 lines) | 4 (0028, 0349, 0350, 0113) | 4 | 10 read true (0011, 0169, 0266, 0310, 0313, 0353 to 0357) |
| 'compilation from the rolls' on an engaged figure | all strength lines | 1 (0150) | 1 | us-2c-2d3d:0314-0322 are casualty lines and stand |
| circular 'the scope of this line names the day' | regex | 9 of lane T (0134 to 0136, 0151, 0153, 0274, 0277, 0278, 0361) | 9 | 10 in other lanes' ranges: FAMILIES-OTHER-T.json |
| layer dateline 'September 13' in a context | regex | 5 (0028, 0029, 0148, 0349, 0350) | 5 | 5 in us-1c 0591 to 0593, 0670, 0671 (Dwight, scan 12 September) |
| casualty-list officers with a span wider than the roll prints | all officer lines with a span | 3 (0341, 0384, 0385) | 3 | no other officer line of the range has a span |
| 'gives no day' beside a quote that prints days | regex over quote and note | 1 (0107) | 1 | the other hits are regiment ordinals (read) |
| dateline of the report named in a note ('Surname, D Month YYYY') | all 74 notes checked against the first 1,400 characters of the report | 0 wrong | | Wister 12 September and Morrow 22 February are what the scans print (the layer prints 13 and 23) |
| false 'scan not held' waiver | regex | 0 | | us-1c:0065 is true (the scan of Small's 16th Maine is not held) |
| 'evening' for 'afternoon' | regex over the four hits | 0 | | 0065, 0238, 0291, 0377 quote the sources' own 'evening' |
| name-letter I./J. | every value.name and quote with I. or J. | 0 | | names agree with their quotes |
| dpi / page | every note with a dpi, every image_read pdf_page against printed_page + 24 | 0 | | pages agree |
| OR27-1 p. 450 killed 21 against 31 | every line citing p. 450 | 0 | | no line of us-1c cites OR27-1 p. 450 (0490's 'p. 450' is another volume) |
| 'Lockwood' July 3 for July 2 | regex | 0 | | no such line in us-1c |

## Rules (tools/bt/kit_evidence_fp2t.py, tests/governance/test_kit_evidence_fp2t.py, fixture fp2t_defect_lines.json, selftest fp2t_tests)
Errors, 0 hits in the 26 groups: FP3T_FALSE_SENTENCE (five rewritten sentences), FP3T_NEG_DAY_CLAIM, FP3T_NO_DAY_BUT_PRINTED, FP3T_ENGAGED_FROM_ROLLS. Warnings (advisory), hits only in other lanes' lines: FP3T_SCOPE_NAMES_DAY (us-1c 0402, 0447, 0450, 0459, 0494, 0495, 0497, 0499, 0713 and us-2c-2d3d:0155), FP3T_MARKER_NOT_MONUMENT (us-1c:0410), FP3T_DATELINE_LAYER_13 (us-1c 0591 to 0593, 0670, 0671). The coordinator promotes them once those lines are changed.

## Decisions
DEC-FP3T-DAYNEG, DEC-FP3T-ROLLDAY, DEC-FP3T-FOXENGAGED, DEC-FP3T-SCOPE, DEC-FP3T-DATELINE (decision_log.md).

## Process notes
- The first strict run of the edited file found two errors that the lane's own edits had made (an unanchored quotation of Rowley in us-1c:0340's value.note; a quotation of Bates's roll row in us-1c:0385's note that no held text prints): both removed, rows in APPLIED-T-VERIFY.jsonl.
- `tools/horde/mkwt.sh` checks out the full tree before the sparse set is applied and ran out of space on the shared disk; the worktree was made with `git worktree add --no-checkout`, the cone set, then `git checkout` (full index, sparse files only).
