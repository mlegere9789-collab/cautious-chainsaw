# FP4 fix lane C3 (us-3c-1d, us-3c-2d, us-6c, us-5c): applied

Input: fp4/fix/IDS-C3.json (22 confirmed defects, 24 confirmed borderline lines, 0 unreadable), the rulings in fp4/second/s??.verdicts.jsonl and the first readings in fp4/verdicts/b???.jsonl. Record: this file, `CHANGED-IDS-C3.json` (140 lines changed: us-5c 53, us-3c-2d 15, us-6c 25, us-3c-1d 47), `APPLIED-C3-VERIFY.jsonl` (one row per changed id, every line re-read after the edit), `FAMILIES-OTHER-C3.json`. Decisions: DEC-FP4C3-AGGREGATE, -IMAGEREAD, -HEADINGS, -DAYS, -ZOUAVECOAT, -PAGES, -WORDING. Rules: tools/bt/kit_evidence_fp2c3.py (tests/governance/test_kit_evidence_fp2c3.py, fixture fp2c3_defect_lines.json, selftest fp2c3_tests).

## Found / fixed / kept / unreadable
| Class | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defects | 22 | 21 | 1 (us-5c:0239: the share is dropped and the item is a regiment-name statement; the withdrawal needs a stamped gap, DEC-FP4C3-ZOUAVECOAT, PENDING COORDINATOR) | 0 |
| confirmed borderline | 24 | 24 | 0 | 0 |

Defects: us-3c-1d:0108, 0109, 0110 (the OCR 'lost' the row labels: it prints them), 0148 (image_read 368 to 268), 0227 (day 2 July from Michigan in the War), 0285 (page 100), 0370 (day window), 0372 (page 204, anchor); us-3c-2d:0072 (the 5 p. m. is the order, not the fall), 0159 (23 July); us-5c:0114 (heading), 0162 (unit sentence), 0228 (printed_page_end), 0239 (kept, escalated), 0242, 0243, 0244 (edit-history sentence), 0278 (citation); us-6c:0189 (open gap: the last digit 3 or 8 is not settled, no figure chosen), 0211, 0212, 0213 (page 72). Borderline: us-3c-1d:0089, 0094, 0098, 0101, 0102, 0107, 0111 (heading and label notes), 0158 (day source Bates), 0198 (anchor, no day), 0304 (the layer's 'oflficers'), 0350 (page, quoted sentence), 0391 (note); us-3c-2d:0015, 0035, 0044, 0057, 0059 (image_read, kind name); us-5c:0065, 0091 (tokens named), 0095 (image_read, colon), 0138 (label), 0156 (rank_printed); us-6c:0188 (600 dpi sentence), 0214 (page). Where the second reader's proposal was not the one applied: us-6c:0189 (the reader's first option, the eye's reading with a stamped gap, was replaced by both candidates as low and high and in the row, because the lane instruction is to choose no figure); us-5c:0239 (see above).

## Families probed over every line of the four groups (and the 26 groups; hits of other groups in FAMILIES-OTHER-C3.json)
| Family | Found in the four groups | Fixed | Other groups | Rule |
|---|---|---|---|---|
| a corrected quote of OR27 that corrects a name, figure, ordinal or number word the line states, without image_read at 300 dpi | 50 lines (98 corrected quotes of the groups at 130-400 dpi re-read) | 55 lines now carry image_read (42 crops, 55 scan-record entries); 43 keep the plain mode with tokens named | 129 | FP4C3_NAME_QUOTE_NO_IMAGE_READ (warning) |
| note 'The OCR misprints part of the line' naming no token | 28 (us-5c) + 4 'several misprints' (us-3c-1d:0169-0172) | 32 | 91 | FP4C3_NOTE_OCR_MISPRINTS_UNNAMED (warning) |
| a heading quote with the layer's misprinted names and a silent note | 35 | 35 | 0 | FP4C3_HEADING_NAMES_SILENT (error) |
| 'The OCR lost the row label X' where the layer prints it | 5 (+ 2 damaged labels called lost: us-3c-1d:0107, 0111) | 7 | 0 | FP4C3_ROW_LABEL_LOST_FALSE (error) |
| 'the unit is named only by the report heading' with an anchor that names it | 1 | 1 | 12 | FP4C3_UNIT_ONLY_HEADING_FALSE (warning) |
| edit-history sentence in a note | 3 | 3 | 0 | FP4C3_NOTE_EDIT_HISTORY (error) |
| a quote that runs over a page break without printed_page_end | 1 | 1 | 0 | FP4C3_PAGE_END_MISSING (error) |
| printed_page null although the scan is held, lines not on the lists of the page lanes | 11 | 11 | PG lanes | FP4C3_PAGE_NULL_HELD (warning) |
| sentences found false (600 dpi, 5 p. m., 22 July, 'no source prints the day', pp. 602 and 604, scan not held, quoted next sentence) | 8 | 8 | 0 | FP4C3_FALSE_SENTENCE (error) |
| I./J. initials (value.name with an initial I.) | 2 read on the scan (us-3c-1d:0194 'Capt. I. C. Smith', us-6c:0096 'Maj. John I. Nevin'): both print I | 0 | not probed | |
| 'evening' for 'afternoon', 'July 3' for Lockwood's 'July 2' | 1 candidate (us-3c-1d:0191: read, no fault); the Lockwood lines us-3c-2d:0130, 0146 read: 'afternoon of July 2' is printed | 0 | not probed | |
| OR27-1 p. 450 killed 31 against 21 | no line of the four groups quotes p. 450 | 0 | 4 lines of us-2c-2d3d (FAMILIES-OTHER-C3.json) | |

Families not probed to the end for lack of a mechanical test: 'documented tier with no unit name in quote or anchor', 'as_of wider than the unit's own report', 'notes copying another unit's span or dateline': the existing rules TIER_UNIT, QUOTE_NAMES_UNIT_DESIG, ASOF_WIDE, ASOF_REPORT_DAY and the strict checker found no error in the four groups on the final files.

## Method
Every edited line was re-read after the edit (APPLIED-C3-VERIFY.jsonl): the scan pages were viewed at 100 to 300 dpi (OR27-1 pdf 176, 186, 187, 201, 202, 203, 204, 535, 537, 543, 545; Toombs pdf 94, 95; Stevens pdf 262, 417, 426, 429; Indiana at Gettysburg pdf 116; Powell pdf 300-301; Bates vol. 3 pdf 835 and vol. 4 pdf 826-830) and the 42 crops of the new image_read lines on contact sheets against their quotes; the text layer was searched with the finder for every citation. The crops are cut from the word boxes of the text layer of the PDF (pdftotext -bbox-layout) at 300 dpi, grey, as the checker's re-render does.
- Disk and processes: worktree /home/user/wt-c3 made by tools/horde/mkwt.sh (25,921 files), removed at the end; heavy runs through tools/horde/bench.sh.
