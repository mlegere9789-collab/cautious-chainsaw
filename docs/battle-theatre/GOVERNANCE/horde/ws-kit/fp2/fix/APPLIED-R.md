# FP2 fixes, lane R (us-art-corps, us-art-reserve-horse, army-hq, us-5c, us-6c, us-cav): applied

Base: origin/main-2hmypf 50236b68. Owner order: 100% completion, no scope reduction; nothing claimed that was not read; gates never lowered. Record: this file, `CHANGED-IDS-R.json`, `APPLIED-R-VERIFY.jsonl` (one re-read row per changed line, 79 rows), `APPLIED-R-KEPT.jsonl`, `FAMILIES-OTHER-R.json`, fixture `tests/governance/fixtures/fp2r_defect_lines.json`, tool `tools/bt/kit_evidence_fp2r.py`, tests `tests/governance/test_kit_evidence_fp2r.py`, selftest `fp2r_tests`, decisions DEC-FP2R-* (`decision_log.md`), log section 'FP2 fixes, lane R' (`QC-SWEEP-4-LOG.md`).

## Found / fixed / kept
| Class | Lane R ids | Fixed | Kept | Open (unreadable) |
|---|---|---|---|---|
| confirmed defect | 15 (army-hq 3, us-5c 5, us-6c 3, us-art-corps 3, us-cav 1) | 15 | 0 | 0 |
| confirmed borderline | 26 (army-hq 8, us-5c 4, us-6c 4, us-art-corps 1, us-art-reserve-horse 6, us-cav 3) | 23 | 2 (us-5c:0014, army-hq:0204) | 1 (army-hq:0131, and its sibling army-hq:0132: the day token of ORSER3 vol. 2 p. 779, scan not held) |
| unreadable of the groups (confirmed.json) | 0 | | | |

Changed lines: 79 (76 edited, 1 withdrawn: us-5c:0233, 2 new: us-5c:0291 the stamped gap of the 91st Pennsylvania's arms, us-cav:0308 the condemned carbine of the 18th Pennsylvania Cavalry). Every second-reader claim was checked against the held text at the stated offset and, for every digit, ordinal, day, name letter or heading that decides a claim, on the scan (300 dpi crops kept in `digit-reads/`, entries in `digit-scan-record.json`: 2 image_read blocks, 5 note_readings).

## Kept, with the reason (APPLIED-R-KEPT.jsonl)
- us-5c:0014: the grouping and the heading words of a brigade row are the table's printed structure (DEC-QC24C-TABLEHEADING (1)); the line declares that the regiments are read from the entries that follow. The same form in the other groups (about 70 lines named by the second reader) is listed in FAMILIES-OTHER-R.json.
- army-hq:0204: the second reader's own second option (keep 15 July, declared in the note: the dateline is the day of the dispatch, DEC-QC26B-NULLASOF).
- army-hq:0131 and 0132: no reading is claimed; the open gap on the day token is carried in the note and in `checks` (the scan of series III vol. 2 is not held and the archive host is refused).

## The wrong-unit line us-5c:0233 and the gap of the 91st Pennsylvania (arms)
us-5c:0233 (the 93d Pennsylvania's address, PA-GB-1904 p. 504, filed under the 91st) is withdrawn and the pair (91st Pennsylvania, arms) is a stamped not_found gap, us-5c:0291, made through `tools/bt/kit_gap_open.py` (the engine, not by hand). The corpus scan it needs was rebuilt (`kit_gap_search2.py scan`: 2,399 held texts, 825,610,613 bytes, 412 s, 159,529 designation and 45,607 name mentions, scan 98d3c603ddfb) and the search run for the pair (`search --group us-5c`): 0 cards to read, 43 mentions set aside by the measured rules X2_ITEM (25), X1_ARM (9) and X5_CONTEXT (9) (miss rate under 0.92% at 95%), recall of the declared test recall-616161 (arms 90.9%, 95% interval 75.7% to 98.1%). The 91st's own address (PA-GB-1904 pp. 496-503) was read for arms words (musketry, 'under arms', 'receive the arms of the enemy' only). us-5c:0273's note no longer lists the 91st among the regiments with an arms line; `proposed-register/us-5c-02-arms.md` says seven regiments with an arms statement and 28 without. Both checkers exit 0 on the scratch copy and on the live file; the record file was replaced after its hash was re-read. kit/verified_oob.json, GOVERNANCE/claim_ledger.json and history/units.json still name us-5c:0233: the rebuild chain regenerates them (as for us-11c:0175, DEC-GAP23-WRONGUNIT); PLAN.md, INVENTORY.md and groups.json were not regenerated.

## Families probed over all lines of the six groups
| Family | lines found in the six groups, fixed | other groups (FAMILIES-OTHER-R.json) |
|---|---|---|
| wrong report named for the cemetery volume ('Select Committee') | 5 (army-hq:0101, 0102, 0103, 0104, 0118) | 0 |
| OR vol. 25 'part 1' for the held file OR-25-1 (part 2) | 1 (us-5c:0251) | 0 |
| a note that points at another line by id | 3 (us-6c:0114, us-art-reserve-horse:0243, a waiver of us-cav:0130) | us-1c:0276 (note); 41 waivers of other groups name ids (not notes) |
| share some/few where the quote prints no word of quantity | 10 (army-hq:0105, 0106, 0108-0111, 0141, 0142, 0145, 0146: share null) | 8 lines (rule advisory) |
| an anchor sentence of another battery's paragraph | 3 (us-art-corps:0208, 0230, and 0286 found by the new rule, named by no reader) | 0 |
| a window end 'the last day of <month>' | 3 (us-5c:0242-0244, with the scan reading of 'the 28th') | 0 |
| a documented line whose note reads the day from the sequence | 3 (us-art-corps:0142 note; us-art-reserve-horse:0211, 0212 tier inferred) | 0 |
| a shoulder arm on a sidearm_sword line | 1 (us-cav:0269 split; new line us-cav:0308) | 0 |
| the template sentence 'N and M are the span the statement describes' where the statement describes no span (named by lane P, FAMILIES-OTHER-P.json) | 4 (us-6c:0211, 0247, 0255, us-art-reserve-horse:0274: the sentence now says the bounds are the line's); us-5c:0238 kept (the address prints 'In 1863': the statement does describe the year) | the other 64 lines of other groups are lane P's list |
| a strength line whose basis kind may not be named (named by lane P: us-5c:0177, 0189, 0191) | 0 (read: 0177 'upon entering the engagement', 0189 and 0191 'numbering ... was engaged in the battle ... on July 2' name an action; taken_into_action stands) | |
| the template sentence 'it is read from the report heading' that names no passage | 4 (army-hq:0021, 0023, 0025, 0032); the other 63 lines of the six groups were not read one by one (convention DEC-QC21-TIERSENTENCE: the checker reads the sentence as the declaration that the quote does not print the name); the quotes of 10 of them (us-art-corps:0214, 0237; us-art-reserve-horse:0127, 0144; us-6c:0117, 0157; us-cav:0143, 0173; us-5c:0159, 0192) were read: none names its unit | counts per group in the file |
| layer damage in a quote not said in the note (advisory rule of lane G) | 4 (army-hq:0029, 0101, 0111, us-art-corps:0077) | |
| the same figure on two unit ids not said to be one count (lane E) | 4 (us-6c:0161, 0162, us-cav:0141, 0142) | |
| 'the heading of its part of the report' leftover (lane E) | 2 (us-6c:0108, us-cav:0291) | |
| documented history line without the year (lane E) | 1 (us-5c:0278, now inferred) | |
| value printed carries lO for 10 (lane G) | 1 (us-art-corps:0298, image_read) | |
| 'the OCR prints the day as ...' unread tokens where the scan is held | 3 (us-5c:0242-0244; army-hq:0217 and us-5c:0155 were read already) | 12 lines, not read |

## Rules (kit_evidence_fp2r.py, wired like kit_evidence_fp1h.py)
Errors, 0 unwaived hits in the 26 groups: NOTE_REPORT_TITLE_WRONG (snapshot hits 2, after 0), NOTE_OR_PART_WRONG (1, 0), SIDEARM_LONG_ARM (1, 0), ANCHOR_OTHER_BATTERY (3, 0), ASOF_END_CALENDAR (3, 0), DOC_NOTE_SEQUENCE_DAY (1, 0). Advisory (warnings, because they fire in groups lane R does not own): NOTE_LINE_ID_POINTER (us-1c:0276), SHARE_NOT_PRINTED (cs-hood:0211, us-12c:0275, 0285, us-1c:0253, us-2c-2d3d:0367, 0562, us-3c-1d:0255, us-3c-2d:0183): the coordinator promotes them when those lines are fixed. The tests use pre-fix lines of the snapshot (14 lines, one per code and more).

## Promotion of the advisory rules of the FP1 lanes
Probe: every group of the 26 under `--strict` with kit_evidence_fp1f.ENFORCE_ALL set, one group at a time, the warnings of every advisory code counted (DEC-FP2R-PROMOTE; run on the tree that holds lane P). Promoted to error (no hit in the 26 groups): SCAN_HELD_CLAIMED_UNHELD (FP1 lane A), SCAN_HELD_WAIVER_FALSE and TIME_OF_DAY_NOTE_VS_BASIS (lane C), VALUE_PRINTED_LAYER_MISPRINT (lane G; its last hit, us-art-corps:0298, is fixed here), FP1H_EARLY_WAIVER_ONLY_DAY (lane H), and, with lane P's `promote_advisory.py`, FP1H_ORDINAL_LABEL_ND, LABEL_READ_ORDINAL, OCR_CORRECTED_IS_LAYER: kit_evidence_rules.ADVISORY, the modules' ADVISORY_CODES / FP1H_WARNING_CODES, the test of lane A and the selftest checks of lanes A, C, E, G. Not promoted, because lines of groups of other lanes still hit them: kit_evidence_fp1f ENFORCE_ALL (WAIVER_SCAN_HELD: us-1c, us-2c-2d3d), COMBINED_KINDS_UNPRINTED, DAMAGED_QUOTE_NOTE_SILENT, DOC_HISTORY_YEAR_UNPRINTED, FP1H_ALEXANDER_PAGE_ADDS, NOTE_HEADING_OF_PART, NOTE_LINE_POINTER, SAME_FIGURE_TWO_UNITS, BASIS_KIND_NOT_NAMED (the groups and counts are in DEC-FP2R-PROMOTE). None of them hits a line of the six groups of lane R.

## Left (LEFT-R.json) and open
- 174 lines of the six groups (army-hq 7, us-5c 22, us-6c 33, us-art-corps 31, us-art-reserve-horse 36, us-cav 45) carry quote_mode ocr_corrected with a bare image block and no image_read (92 of them officer or commander lines, the population that the second reader of us-2c-1d:0283 named and lane Q counted). No second reader confirmed a defect in them; DEC-FP1A-NAMELETTER and DEC-OCR-NAME ask for an image_read with a 300 dpi crop where the value states a name that the quote corrects. Making 174 crops and records is a mass re-read that lane R did not do: the owner or the coordinator decides the convention. Not claimed as read.
- army-hq:0131 and army-hq:0132: the day token of ORSER3 vol. 2 p. 779 (UNREADABLE-R.json).
- The 63 lines of the six groups that carry the heading-template sentence and were not read one by one (convention DEC-QC21-TIERSENTENCE).
- Lane P's families for the six groups: us-5c:0177, 0189, 0191 read (taken_into_action stands) and the 'span the statement describes' sentence fixed on four lines (us-5c:0238 kept: the statement does describe the year).

## Method, and what was read
Scans viewed: OR27-1 pp. 155 (heading and footnote of the Engineer Brigade), 161 (the Second Division heading, 300 dpi), 162 (Provost Guard., 300 dpi), 163 (Capt. Richard Waterman), 168 (footnote and dagger of Battery K), 185 (the 8th Illinois row, 300 dpi), 478 (10-pounder, 300 dpi), 661 ('On the 3d instant', 300 dpi), 889 ('the 2d instant', 300 dpi); Judson p. 22 ('On the 28th', 300 dpi); Fremantle p. 234 ('Vermont, New Jersey', 300 dpi). Text layers read at the stated offsets for the rest. The sparse worktree of the lane first lacked docs/battle-theatre/history (the arrival ledger): a first pass dropped two waivers of us-6c:0259 and 0260 that the full-tree strict run then needed; they were restored (the verify rows say so).
