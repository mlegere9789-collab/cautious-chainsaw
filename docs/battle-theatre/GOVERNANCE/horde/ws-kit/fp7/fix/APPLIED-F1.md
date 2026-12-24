# FP7 fix lane F1 (us-1c, us-2c-2d3d, us-3c-1d, us-art-corps, us-art-reserve-horse, us-cav): applied

Input: fp7/fix/IDS-F1.json (17 confirmed defects, 2 confirmed borderline lines, 0 unreadable), the rulings in fp7/second/s??.verdicts.jsonl and the first readings in fp7/verdicts/b???.jsonl. Record: this file, `CHANGED-IDS-F1.json` (47 lines changed: the 19 ids of the lane and their siblings), `APPLIED-F1-VERIFY.jsonl` (one re-read row per changed id; every changed line was re-read against the held text and, for every digit, ordinal, name letter or heading that decides a claim, against a 300 dpi crop of the scan), `APPLIED-F1-KEPT.jsonl` (what differs from a proposal or is kept, and why), `FAMILIES-OTHER-F1.json`. Decisions: DEC-FP7F1-BIRNEY, -LAYERWORD, -HEADINGTIER, -ALTLETTERS, -ATTRIBUTION, -PAGE, -RULES. Rules: tools/bt/kit_evidence_fp2f1.py (tests/governance/test_kit_evidence_fp2f1.py, fixture fp2f1_defect_lines.json, selftest fp2f1_tests). The 15 new note readings (fp7f1-*, one added to fp6e1-or27p1-p166-3pa-rank) are in digit-scan-record.json with their crops under digit-reads/.

## Found / fixed / kept / unreadable
| Class | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defects of the lane | 17 | 17 | 0 | 0 |
| confirmed borderline lines of the lane | 2 (us-art-corps:0126, 0267) | 2 | 0 | 0 |

## Defects (each claim checked in the held text and, where a digit, name letter or heading decides it, on a 300 dpi crop)
us-1c:0075 (R051 prints 'The following is the report of Lieut. Col. J. MacThomson' with the footnote 'See preceding report'; the 10 July heading is R050's), 0289 (the layer's 'Hof mann.' named; the scan prints 'Hofmann.'), us-2c-2d3d:0054 ('Sylyanus' for 'Sylvanus'), 0518 and 0519 (the conflict letters: A revised return row, B Gibbon, C Harrow, D Walker), us-3c-1d:0290 and 0316 (the 'morning of the 2d' quotation: Birney's R133 text replaces it; 0316 also the edit-history sentence), us-art-corps:0148 ('Dilgerin' and '12-poiinders'), 0151 (tier inferred, the day read from the narrative), 0202 ('men -wounded'), 0205 (only the heading of R186 prints Battery K, Fourth U. S. Artillery: the heading is anchored, as lane P did on 0139 and 0227), 0255 ('suddenly' inside the quotation; the sentence stands on p. 478, the quote on p. 480), us-art-reserve-horse:0142 ('New- York'), 0242 (the state volumes were no source of the sum), us-cav:0080 (the layer's X for the double dagger), 0155 (the heading is printed clean; only the layer prints it damaged), 0160 (waiver: the layer prints 'Gbbgo', the scan 'GREGG'; the next Gregg of the layer is another man).

## Borderline lines
us-art-corps:0126 (quote corrected to '3-inch' with image_read; value.printed 'six 3-inch'), 0267 (the note names the signature 'BENJ. FREEBORN, Second Lieut.' p. 590 and the table's 'Lieut. Benjamin Freeborn.' p. 161; rank_printed 'Second Lieut.').

## Families probed over all 2,908 lines of the six groups (the rules over the 26 groups)
| Family | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| the 'morning of the 2d' quotation that no report prints (all nine lines of us-3c-1d that carry it: 0286, 0290, 0296, 0306, 0316, 0318, 0406, 0407, 0434) | 9 | 9 | 0 | 0 |
| state volumes named as the source of a derived sum that rests on Hunt only (us-art-reserve-horse:0242-0246) | 5 | 5 | 0 | 0 |
| a quote that keeps a layer misprint which the row's other line has read, or whose note is silent (us-1c:0289, us-2c-2d3d:0054, 0066, 0210, 0328 and 0331, us-3c-1d:0153, 0154, 0161, 0385, us-cav:0078, 0080, 0087, 0278, 0279, us-art-corps:0146, 0148, 0202, us-art-reserve-horse:0142) | 20 | 20 (16 with a 300 dpi note reading; us-2c-2d3d:0210 and us-cav:0278, 0279 only name the layer's reading: the scan of the book is not held) | 0 | 0 (the scan of two books is not held: the lines make no scan claim) |
| '3-incli' kept as printed (us-art-corps:0109, 0126) | 2 | 2 (image_read at 300 dpi) | 0 | 0 |
| conflict letters in 'Carried against' sentences (all conflict sets of the six groups) | 2 (us-2c-2d3d:0518, 0519) | 2 | 0 | 0 |
| tier documented where only the heading names the unit, or the day is read from another passage (Lieutenant James's R186 lines 0205, 0139, 0227; 0151) | 4 | 2 (0205 anchored with the heading of R186; 0151 inferred); 0139 and 0227 were anchored by lane P (DEC-FP7P-UNITNAMED) and are not touched | 0 | 0 |
| layer damage put in the print's mouth ('printed damaged', the waiver of 0160) | 2 | 2 | 0 | 0 |
| an 'evening' that no report prints (us-3c-1d:0066: Hancock's assignment to the Third Corps) | 1 | 1 | 0 | 0 |
| printed_page null although the scan is held (us-art-reserve-horse:0288: p. 36, the Maryland report) | 1 | 1 | 0 | 0 |
| OR27-1 p. 450 (31 in the layer for 21 on the scan) | the only line of the six groups that carries the figure, us-2c-2d3d:0301, already reads 21 with image_read | 0 | 1 (0301) | 0 |
| 'no day printed' notes beside a day in the quote | 3 candidates read (us-1c:0542, us-2c-2d3d:0535, us-3c-1d:0304): each sentence is true of its own passage | 0 | 3 | 0 |

## Rules (tools/bt/kit_evidence_fp2f1.py)
Hits in the 26 groups at origin e456efe5 (lines of the six groups and others; the fixture holds the lines as de641a7e held them) -> on the lane's tree: FP2F1_FALSE_SENTENCE 22 -> 0; FP2F1_ALT_LETTER 2 -> 0; FP2F1_SIBLING_ROW_SILENT 12 -> 1; FP2F1_MARK_AS_X_SILENT 3 -> 0; FP2F1_TIER_HEADING_ONLY 1 -> 0. FP2F1_FALSE_SENTENCE, FP2F1_ALT_LETTER, FP2F1_MARK_AS_X_SILENT and FP2F1_TIER_HEADING_ONLY are at error with 0 hits in the 26 groups. FP2F1_SIBLING_ROW_SILENT fires once outside the six groups (us-5c:0008: 'THIED' kept beside a line, us-5c:0007, that has read it on the scan); it is in kit_evidence_rules.ADVISORY (a warning) until the lane of us-5c has read the line, and has no hit in the six groups. The coordinator promotes it after that.

## Not touched
Lines named as siblings but read and found correct are in APPLIED-F1-KEPT.jsonl. us-2c-1d:0223 (named as a possible sibling by the second reader of us-1c:0289) belongs to another lane (FAMILIES-OTHER-F1.json).

## Process
The scratchpad and the bench slots are shared by eight lanes; every heavy run went through tools/horde/bench.sh. The crops were cut from the 300 dpi grey render of the page (pdftoppm) and every crop was viewed against the claim it carries. The edits are scripted by line id and re-applied on the tip of origin/main-2hmypf before the commit, so another lane's edits to the same group files stand. The two crops of the new image_read lines (us-art-corps:0109, 0126) are added to the crop-token tables qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json (the tests of qc26a read every crop from the table).
