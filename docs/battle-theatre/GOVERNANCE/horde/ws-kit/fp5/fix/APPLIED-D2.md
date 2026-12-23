# FP5 fix lane D2: us-2c-1d, us-3c-1d, us-3c-2d, us-5c, us-6c, us-11c, us-12c, army-hq

Ids: fp5/fix/IDS-D2.json (15 confirmed defects, 38 confirmed borderline, 0 unreadable). Record: this file, `CHANGED-IDS-D2.json` (83 lines changed, none added or withdrawn), `APPLIED-D2-VERIFY.jsonl` (83 rows, one per changed id, each re-read against the source after the edit), `APPLIED-D2-KEPT.jsonl` (1 line kept), `FAMILIES-OTHER-D2.json`. Decisions: DEC-FP5D2-BLOT, -NUMBERWORD, -ROSTER, -LABELS, -KEEP, -RULES. Rules: tools/bt/kit_evidence_fp2d2.py. Crops: digit-reads/us-3c-1d-0394.png (image_read) and digit-reads/fp5d2-or27p1-p152-jul31-aggregate.png (note_readings); both recorded in digit-scan-record.json; the image_read crop is in the crop-word tables qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json (one entry each, by sha256).

## Defects (15, all fixed)
- army-hq:0093: as_of 1863-07-03 (chapter XLIV 'THE THIRD DAY'S BATTLE' as anchor; the sentence follows the cannonade of one o'clock and precedes 'Then the grey columns moved').
- us-12c:0188: Selfridge's sentences are on p. 803, not 802.
- us-2c-1d:0121: waiver says Third Brigade of the First Division. 0177: the wheat-field sentence is on p. 414 (R096 runs from p. 413 to the signature on p. 415). 0234: conflict alt C of the loss-of-the-battle key (0114 alt A, 0134 alt B), distinct_basis and the edit-history remark removed. 0366: span 2 to 3 July with both passages named (Personal Sketches p. 387 'July 3'; roster of Company G p. 481 'July 2'), no day chosen.
- us-3c-1d:0119 (the opening sentence prints July 2, 3 and 4; the 5th is in the paragraph before the quoted sentence), 0128 (5,900 characters), 0209 (p. 613 for the company commanders), 0357 (value.note: the passage prints no caliber; 0356 the same), 0394 (image_read numberword 'seventy-five', quote cut before 'duty'; crop and scan record).
- us-3c-2d:0146: the front face of the monument prints regiment, brigade, division, corps and 'the second day of July, 1863' (scan p. 813); the layer lost the lines. Tier stays inferred (the day of the casualties rests on Lockwood's report).
- us-5c:0158: anchors are the first report's own narrative ('the night of July 1 and 2', 'Round Top'); the false ANCHOR_AFTER_SIGNATURE sentence is gone, ASOF_NARROW waived with the true reason. 0162: the report prints 'Capt. S. A. McKee'; the given name Samuel is the table's.
- us-6c:0254: the note quotes the whole sentence, the layer's 'inarches' is named, the quote is cut after 'Maryland'.

## Borderline (38)
Applied (37): army-hq:0032 (engaged not_stated), 0221 and 0224 (scope sentence, the letter's day, the rank gloss); us-11c:0105 (quote extended; the layer's 'oflBcer' named); us-12c:0052/0053 ('hrigade' named, the dagger footnote), 0264/0265 (span 24 to 25 June); us-2c-1d:0029 (role '(two companies)'), 0068 (inferred), 0129 (inferred, day sentence), 0291 (quote extended, three battalions), 0308, 0353 to 0375 (the 140th Pennsylvania roster family below), 0379, 0447 (open gap), 0462 (the layer's stop for the page's comma), 0472 (given name Charles); us-3c-2d:0096; us-5c:0112, 0126, 0243, 0292; us-6c:0006, 0188 (cell left empty).
Kept (1): us-5c:0038 (APPLIED-D2-KEPT.jsonl, DEC-FP5D2-KEEP).

## Families probed over all lines of the eight groups
| family | found in the eight groups | fixed | kept | other groups |
|---|---|---|---|---|
| 140th Pennsylvania roster rows: 'the roster prints no day' while the company roster prints it (marked rows) | 8 (0350, 0353, 0356, 0357, 0360, 0364, 0367, 0368; 0371 and 0376 already named it) | 8 | 0 | none (the source is the group's) |
| same roster, unmarked rows: as_of begins 1 July and the note says the heading's 1 July 'holds no service' | 16 (0351, 0352, 0354, 0355, 0358, 0359, 0361 to 0363, 0365, 0369, 0370, 0372 to 0375) | 16 | 0 | none |
| aggregate cell of the July 31 abstract stored although a blot (3 or 8) | 4 lines (us-6c:0188, us-2c-1d:0445, 0447, 0448) and the notes of us-6c:0189 | 4 + 1 | 0 | none (rule: 0 hits in the 18 other groups) |
| layer's damaged word kept in an exact quote, note silent | 4 ('hrigade' x2, 'inarches', 'tbe'; us-11c:0105 'oflBcer' named by the new quote) | 5 | 0 | none |
| ocr_corrected quote whose note names no token of the correction (rule FP5D1_OCR_CORRECTION_UNNAMED of lane D1, FAMILIES-OTHER-D1.json) | 1 (army-hq:0009) | 1 | 0 | - |
| 'OCR lost the row label' where the layer prints a label (damaged or unassignable) | 60 lines read in 24 blocks: 7 false (us-3c-2d:0096; us-3c-1d:0104, found with lane D1; us-5c:0122 to 0126) | 7 | 53 (the layer prints no label for the row: e.g. 99th Pennsylvania, 3d and 4th Maine, 10th and 11th United States in Burbank's block) | 159 lines carry the wording in other groups (listed, not read) |
| 'about the middle of April' for the exchange that follows the paymaster's visit by a few days (Muffly p. 760) | 5 (us-2c-1d:0379 to 0383) | 5 | 0 | none |
| 'battalion' in a role where the table prints '(two companies)' | 2 (us-2c-1d:0029, 0032) | 2 | 0 | 7 lines of other groups (listed, not read) |
| Birney's 'about 7,000 characters' (OR27-1 p. 484) | 4 (us-3c-1d:0076, 0128, 0145, 0180); 0065, 0069 (7,204) and 0071 (5,100) are right | 4 | 3 | none |
| page cites to a page that does not print the sentence | 2 (us-12c:0188 p. 802; us-3c-1d:0208 and 0209 p. 615/616 for the p. 613 list) | 3 | 0 | none |
| OR27-1 p. 450 killed 21 against the layer's 31 | 0 (no line of the eight groups is from p. 450) | - | - | us-2c-2d3d:0206, 0207, 0301, 0361 |
| false 'scan not held' waivers | 0: 13 notes read, every volume named is not held under tmp/ | - | - | - |
| 'evening' for 'afternoon' (72 notes that say 'evening', each source window read by a script, 2 candidates read by hand) | 0 | - | - | - |
| Lockwood's 'July 3' for 'July 2' (us-12c) | 0 (us-12c:0115 already says the page prints July 2) | - | - | - |
| NY monument faces: 'does not name the unit by itself' where the scan prints it | 1 (us-3c-2d:0146); the seven siblings named by the reader are address passages, not faces | 1 | 0 | 11 lines of other groups (listed, not read) |
| ellipsis inside quotation marks in the notes of ME-S026 (us-6c:0207, 0215, 0219, 0228) | 0: the quoted words are the page's (the layer prints 'Mfdta' for 'Malta' in the quoted words of 0215, 0219, 0228) | - | 4 | - |

## New rules (tools/bt/kit_evidence_fp2d2.py)
FP2D2_FALSE_SENTENCE (38 hits at the snapshot, 0 after), FP2D2_QUOTE_LAYER_WORD_SILENT (4, 0), FP2D2_AGGREGATE_CELL_BLOT (4, 0), FP2D2_ROSTER_ROW_DAY_UNNAMED (9, 0): all error, none hits a group of another lane (probed over the 26 groups); fixture tests/governance/fixtures/fp2d2_defect_lines.json (lines as origin/main-2hmypf 48b1fc57 held them), tests/governance/test_kit_evidence_fp2d2.py, selftest function fp2d2_tests.

## What the scans showed (not changed by the lane)
- OR27-1 p. 152 (pdf 176, 300 dpi, cells enlarged 6x): Second Army Corps aggregate 8,9?3 and Sixth Army Corps 15,51? are halftone blots (closed upper-left bowl, 3 or 8); the cells around them are legible; neither is settled and no figure is chosen. The layer prints 8,983 and 15,513 and, for the column total, 100,162 where the scan prints 100,152.
- OR27-1 p. 165: the capital B of 'Brigade' in '1st Maryland. Potomac Home Brigade' is damaged in the print (a thorn-like glyph, 'ri-/gade').
