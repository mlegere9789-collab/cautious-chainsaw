# FP8 fix lane B: applied

Base: origin/main-2hmypf at f88b09cd. Groups: cs-cav, cs-johnson, cs-art-1c, cs-art-2c, cs-art-3c, cs-mclaws, cs-pickett, cs-rodes, cs-heth, cs-anderson, cs-early, cs-hood, cs-pender. Input: the 60 second rulings of fp8/second/s*.verdicts.jsonl (this lane's ids: 20 confirmed defects, 2 confirmed borderline lines, 5 rejected; fp8/fix/IDS-B.json does not exist, the ids were taken from the rulings). Record: this file, `CHANGED-IDS-B.json` (121 lines changed, by family), `APPLIED-B-VERIFY.jsonl` (127 rows), `FAMILIES-OTHER-B.json`. Decisions DEC-FP8B-COLUMNORDER, -ORGROWMARKS, -ENGAGED, -NOTEREAD, -KEPT, -RULES.

## The shared false claim of the cs-cav cluster
The stock sentence 'The OCR of this page misprints some names and the order of its two columns' stood in the note of 90 lines of the cavalry table (OR27-2-R424, pp. 290-291). The layer of p. 291 reads its two columns (Jones' | W. H. F. Lee's) in the printed order, then the Stuart Horse Artillery and Imboden's Command; only names are misprinted. On p. 290 the columns also run in order (Hampton, Robertson | Fitz. Lee, Jenkins); what the layer misplaces is the end of the heading of Stuart's Division ('division.', 'E. B. Stuart.' stand after the left-hand column). p. 291 lines (43) now say 'misprints some names'; p. 290 lines (47) say what the layer does. The probe of all notes of the 26 groups for column-order claims found no other hit of the sentence; the layer claims of cs-johnson:0031, cs-art-2c:0022 and 0024 about interleaved columns were read against the layer and hold.

## Lines changed per family (121 lines)
| Family | Lines |
|---|---|
| Column-order sentence (substantive) | 90 lines of cs-cav (all p. 290/291 lines of the table, including the eleven of the sample) |
| Documented guns line whose state engaged is carried by neither quote nor anchor (substantive) | cs-cav:0262 (anchor of the sentence that Moore's and Hart's batteries engaged), cs-art-2c:0075 (anchor: the table's title 'of guns engaged ...'), cs-art-3c:0075 (quote extended to 'opened on a piece of woods') |
| False scan-mark claim or a quote that is not the scan (substantive) | cs-art-2c:0056, 0057 (the scan prints a full stop after Artillery in the Amherst row: exact quote, false sentence and image block dropped), cs-anderson:0052, 0053 (the scan prints a full stop after '5th Florida': image_read now carries the mark, DEC-FP3Y-OCRPUNCT) |
| Quote ends on the layer's comma where the row ends on a full stop | cut before the mark: cs-rodes:0045, 0046, cs-anderson:0050, 0051, cs-heth:0022, 0023, 0044, 0045, cs-johnson:0035, 0036 |
| Layer mark kept and named (note reading with a 300 dpi crop) | cs-rodes:0067, 0068 (comma after Alabama), cs-art-2c:0050, 0051 (comma after Artillery), cs-johnson:0009, 0010 (comma after Carolina) |
| Layer glyph or footnote marks kept in the quote, now named | cs-art-1c:0048, 0049 ('•-' for the colon), cs-johnson:0225, 0226 ('+', '{', '$', '||' for dagger, double dagger, section mark, parallels) |
| Layer word kept, now named | cs-cav:0030, 0031, 0218, 0219 ('Brg.' for the damaged 'Br'g.'), cs-cav:0061, 0062 ('Maj.C.' spacing), cs-cav:0210, 0211 ('II.' for 'H.'; image_read cannot carry it because value.scope is not a field that the name rule reads; 0211's note also says McClellan calls the estimate probably an over-estimate, anchor lengthened) |
| Engaged basis named | cs-art-1c:0096, 0097 |
Also cs-cav:0019 (its note said the layer 'reads the columns in the wrong order').

## Kept / rejected
cs-art-1c:0094 kept (DEC-QC25A-FORMALISE exception; cutting the quote would drop the eight Napoleons); rejected: cs-anderson:0054, 0055 (re-read by zoom: a tailed comma, quote and note true), cs-art-2c:0111, cs-hood:0174, cs-art-3c:0066 (declared conventions; rulings accepted, scans of those not re-read by this lane).

## Probes over the 26 groups
Column-order claims in all notes; value.state engaged with no engagement word in quote or anchors (53 lines, 1 documented hit outside the lane: us-art-corps:0278); value.engaged 'no' lines (read, true); odd glyphs in quotes whose note does not carry them; 'Brg.', 'II.' initial, 'Maj.C.', 'jr..', 'Ist' tokens; exact table quotes ending on a comma (list of 40, the 6 exact ones of the lane fixed, the others are scan readings, a comma the scan prints, or note-named); notes that claim 'the layer prints a full stop where the scan prints a comma' (83 mark claims): the art-2c, art-3c, johnson, art-1c claims were read on the scan and hold (Courtney, Charlottesville, King William, Rockbridge, Louisiana Guard, Huger, 3d Richmond, 10th Virginia, Manly). Not decided: the layer prints a full stop after a state name in the rows cs-johnson:0015/0016, 0039/0040, 0060/0061, cs-pickett:0011/0012, cs-rodes:0015/0016, 0027, cs-hood:0012; the marks are at the limit of a 300 ppi scan (some look like commas), they stay as they are and no claim is made (the quote is the layer's, the note says nothing about the mark).

## Rules (tools/bt/kit_evidence_fp8b.py)
FP8B_STOCK_COLUMN_ORDER (error, 0 hits), FP8B_ORGROW_END_COMMA (error, 0 hits), FP8B_ENGAGED_NOT_CARRIED (warning: us-art-corps:0278, a line of another lane). tests/governance/test_kit_evidence_fp8b.py with tests/governance/fixtures/fp8b_defect_lines.json; selftest function fp8b_tests.

## Not done
No image_read crop was added or changed (cs-anderson:0052/0053 keep their crops): qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json take no entry.
