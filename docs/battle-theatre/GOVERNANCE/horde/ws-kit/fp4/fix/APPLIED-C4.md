# FP4 fixes, lane C4 (army-hq, us-12c, us-art-corps, us-cav, us-11c, us-art-reserve-horse)

Scope: fp4/fix/IDS-C4.json (9 confirmed defects, 33 confirmed borderline, 0 unreadable) and the families the second readers named. Every changed line was re-read against the source after the edit
(APPLIED-C4-VERIFY.jsonl, one row per changed id: 167 lines, one of them new); the two ids kept as they are and the seven generic notes that stay are in APPLIED-C4-KEPT.jsonl.
Worktree: `tools/horde/mkwt.sh` (sparse, full index), `tmp` linked; the heavy runs went through `tools/horde/bench.sh`.

## The 42 ids
- Defects (9): army-hq:0032 (layer word im,pedimenta named and the scan reading recorded; the sentences that the trains were parked at Westminster during the battle and stayed there dropped), 0069 (page 179; the flags paragraph is a new paragraph),
  0087 (as_of dropped: the remark is hearsay of the early war; page 225), 0108 (value.statement cut to the quote), 0109, 0110 (page 293, type sentence, item note), 0149 (page 293), us-11c:0110 (unit named by an anchor; duplicate sentence dropped),
  us-art-reserve-horse:0279 (pages 631-632, day sentence).
- Borderline (33): 31 changed as the second readers proposed (anchors, pages, notes naming the layer's word with a 300 dpi crop in digit-reads/, two image_read blocks: us-cav:0070, us-art-corps:0278);
  kept: army-hq:0123 (declared window, DEC-FP2R-ASOFEND, DEC-QC24C-WINDOWBOUNDS) and us-art-corps:0251 (declared window). army-hq:0036 and 0037 (Lee): the p. 283 table heading that prints July 1-3 is in another report, so the anchor was refused
  by the checker and both lines became inferred (the second reader's other remedy). us-cav:0251: distinct_basis and a new line us-cav:0309 for the second figure of p. 152 ('a little more than three hundred men').
- us-art-corps:0278: the name change Eeed -> Reed cannot be an image_read change (the line does not state the name), so the quote now stops before the lieutenant's name (the value does not carry it) and the image_read carries 13 -> 12.

## Families probed over all lines of the six groups (and the 26 groups)
| family | found | fixed | kept | note |
|---|---|---|---|---|
| printed_page null on a held scan (DEC-FP3Z-PAGES) | 69 (army-hq 59, us-12c 9, us-cav 1) | 69 | 0 | page from the running head of the scan, neighbours' heads consistent; 14 pages viewed; 205 lines of held declared volumes that already carry a page were compared with the scan: no wrong page, one crossing (us-art-reserve-horse:0279) |
| damaged quote with a silent note (layer word kept in exact mode) | 10 + the 4 named (army-hq:0032, 0107; us-11c:0278; us-12c:0180, 0299; us-art-corps:0110, 0152, 0204, 0232, 0297) | 10 | 0 | scan reading recorded for 8 (note_readings fp4c4-*); two words (difierent, conmiissioned) have no scan reading: the volumes are not held as scans with a text layer |
| generic sentence 'The OCR misprints part of the line' of an ocr_corrected line | 47 | 40 | 7 | the layer's words are named; the 7 differ from the scan only by punctuation or a symbol |
| NAME_TOKEN_MISREAD waiver beside a silent note | 8 | 8 | 0 | note names the layer word, waiver removed (stale once the note says it) |
| 'the unit is named only by the report heading' beside an anchor | 4 (us-11c:0108-0110, us-12c:0097) | 4 | 0 | |
| 'the nearest legible heading of the block' beside a damaged heading | 10 (us-cav) | 10 | 0 | |
| first-person documented line without an anchor that names the unit | 2 (us-12c:0163, us-art-reserve-horse:0131) | 2 | 0 | heading anchors added; the 13 other lines the second reader listed are in FAMILIES-OTHER-C4.json |
| 'evening'/'afternoon' swaps, 'no day printed' where a day is printed, I./J. initials, 'July 3' for 'July 2', scan 'not held' waivers, OR27-1 p. 450 (21 vs 31) | 0 | | | probed, no hit in the six groups |

## Rules (tools/bt/kit_evidence_fp2c4.py, tests/governance/test_kit_evidence_fp2c4.py, fixture fp2c4_defect_lines.json, selftest fp2c4_tests)
FP2C4_PAGE_NULL_SCAN_HELD, FP2C4_NOTE_FULLNAME_TWICE, FP2C4_FALSE_SENTENCE, FP2C4_LEGIBLE_HEADING_DAMAGED at error (0 hits in the 26 groups);
FP2C4_QUOTE_GLITCH_NOTE_SILENT (10 lines of other groups), FP2C4_UNIT_ONLY_BY_HEADING (16), FP2C4_NAME_MISREAD_NOTE_SILENT (35) at warning (FP2C4_WARNING_CODES, ADVISORY in kit_evidence_rules.py): the hits are in FAMILIES-OTHER-C4.json;
the coordinator promotes them by emptying FP2C4_WARNING_CODES and the ADVISORY entry. Hits in the six groups before the fixes: 105 lines; after: 0.

## Record
CHANGED-IDS-C4.json, APPLIED-C4-VERIFY.jsonl, APPLIED-C4-KEPT.jsonl, FAMILIES-OTHER-C4.json; decisions DEC-FP4C4-PAGES, -DAMAGE, -NOTES, -LEE, -FIRSTPERSON, -ARMYHQ, -RULES in decision_log.md; the section 'FP4 fixes, lane C4' in QC-SWEEP-4-LOG.md;
17 crops fp4c4-* and the two image_read crops (us-art-corps-0278.png, us-cav-0070.png) under digit-reads/ with entries in digit-scan-record.json (note_readings fp4c4-*, lines us-art-corps:0278 and us-cav:0070).
