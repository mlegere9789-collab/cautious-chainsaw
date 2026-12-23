# FP3 fix lane U (us-1c, ids 0400 and above): applied

Input: fp3/fix/IDS-U.json: 8 confirmed defects, 28 confirmed borderline lines, 0 unreadable (rulings in fp3/second/s??.verdicts.jsonl, first readings in fp3/verdicts/b???.jsonl). Lane T edited us-1c ids 0000 to 0399 in the same file; only lane U's lines were changed and they were merged by line id into the live file. Record: this file, `CHANGED-IDS-U.json` (52 lines changed: 36 of the lane's list and 16 family lines), `APPLIED-U-VERIFY.jsonl` (52 rows, one per changed id, each written after the final line was re-read against the source), `FAMILIES-OTHER-U.json`. Decisions: DEC-FP3U-DAYBASIS, -NAMETOKENS, -IMAGEREAD, -SUPERSEDE, -TWOKINDS, -KEPT, -RULES (decision_log.md). Rule module `tools/bt/kit_evidence_fp2u.py`, tests `tests/governance/test_kit_evidence_fp2u.py`, fixture `tests/governance/fixtures/fp2u_defect_lines.json`.

## Found / fixed / kept / unreadable
| Class | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defects | 8 (us-1c:0410, 0482, 0486, 0504, 0511, 0599, 0606, 0759) | 8 | 0 | 0 |
| confirmed borderline | 28 | 28 (each changed in the second reader's form, or in the second reader's alternative: 0633, 0460) | 0 whole; the span of 0638-0640, the tier of 0467 and the anchor of 0460 are kept with the reason in the note (DEC-FP3U-KEPT) | 0 |
| unreadable | 0 | 0 | 0 | 0 |

## Families (probed over every line of us-1c ids 0400 and above; hits in other lines are in FAMILIES-OTHER-U.json)
| Family | Hits in lane U's lines | Fixed | Other hits (not edited) |
|---|---|---|---|
| 'the scope of this line names the day' as the day basis | 9 (0402, 0447, 0450, 0459, 0494, 0495, 0497, 0499, 0713) | 9, each against its own passage | 1 (us-2c-2d3d:0155); the nine of lane T's range of us-1c (0134, 0135, 0136, 0151, 0153, 0274, 0277, 0278, 0361) held it when probed and lane T has rewritten them |
| NAME_TOKEN_MISREAD waiver 'prints john' | 3 (0634, 0636, 0637) and the record entries | 3 | 0 |
| file-order pointer ('the line before in the file') | 1 (0709) | 1 | 0 (cs-heth:0160-0162 and us-2c-2d3d:0576 say 'the line before Suffolk' / 'the line before Pickett's charge', a place) |
| 'monument' for the 16th Maine position marker | 1 (0410) | 1 | 0 (us-1c:0398, superseded, held it when probed; lane T rewrote it) |
| ocr_corrected quote without image_read | 7 (0449, 0451, 0633, 0696, 0699, 0742, 0743) | 4 completed, 1 declared in the note (0633), 2 kept (0696, 0699 declare the plain mode) | 549 lines (FAMILIES-OTHER-U.json) |
| Bates lines with printed_page null whose page is read on the scan | 6 (0691, 0693, 0695, 0702, 0709, 0710) | 6 | listed, optional member |
| Stannard staff paragraph (R069 p. 350) | 5 (0638-0642) | 5 (0641 and 0642 gained the as_of_basis items) | 0 |
| 'OR27-1-R029 pp. 245-257' | 1 (0606) | 1 | 0 |
| quote or figure from OR27-1 p. 450 (the layer's 31 killed, scan 21) | 0 (p. 450 is Curtis of the Twelfth Corps; no line of us-1c cites it) | 0 | 0 |
| false 'scan not held' waiver | 0 (us-1c:0700 says the volume 2 of Bates is not held: tmp/digits2/pdf holds volumes 1, 3 and 4 only, true) | 0 | 0 |
| 'evening' for 'afternoon', 'July 3' for Lockwood's 'July 2', I./J. initials | 0 (the 15 'evening' lines quote the print; no Lockwood line in the group; the initials probe found no I/J mismatch) | 0 | 0 |

## New rules (tools/bt/kit_evidence_fp2u.py)
FP2U_NOTE_LINE_ORDER, FP2U_NAME_WAIVER_JOHN, FP2U_MARKER_CALLED_MONUMENT and FP2U_FALSE_SENTENCE (eight sentences) at error, 0 hits in the 26 groups; FP2U_SCOPE_NAMES_DAY at warning (1 hit, us-2c-2d3d:0155, a line of another lane) so that the coordinator can promote it once that line is fixed.

## Gate runs (on the committed merged tree)
RESULTS_PLACEHOLDER
