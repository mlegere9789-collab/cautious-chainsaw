# FP7b fix lane C: applied

Base: origin/main-2hmypf at c6c4ef9b. Groups: us-2c-1d, us-2c-2d3d, us-3c-1d, us-3c-2d, us-6c, us-art-corps, us-art-reserve-horse, us-cav. Input: fp7b/second/s000-s011.verdicts.jsonl (29 rulings of the lane's groups: 28 confirmed, 1 rejected by the second reader, us-3c-1d:0387) and fp7b/verdicts. Record: this file, `APPLIED-C-VERIFY.jsonl` (39 rows, one per changed line), `CHANGED-IDS-C.json`, `FAMILIES-OTHER-C.json`. Decisions: DEC-FP7BC-*. Every scan passage that decides a claim was rendered and read again (OR27-1 pp. 166, 175, 688, 869; NY at Gettysburg vol. 2 p. 507; Ward p. 182; History of the 57th p. 90); no crop and no image_read changed, so qc26/CROPTOKENS.json, qc27/CROPTOKENS2.json and digit-scan-record.json are untouched.

| Family | Lines | Result |
|---|---|---|
| note names the wrong regiment section | us-2c-1d:0248, 0249, 0250 | the sentence on the Irish Brigade's boxwood stands in the 69th New York's sketch (p. 507 text: 'numerical designation assigned to the Sixty-ninth', 'joined by the Eighty-eighth ... later by the Sixty-third'); notes say so, per regiment |
| check sentence miscount | us-2c-1d:0094 | 'five figures' -> 'four figures' (1, 26, 4, 49 = 80 on p. 175); probe of every check of the 26 groups: no other miscount |
| note false sentence | us-2c-2d3d:0551 (lines 3-4), us-6c:0166 (the layer prints em dashes), us-art-corps:0252 (next heading is July 2), us-art-reserve-horse:0263-0267 (p. 1298 caption, p. 1299 inscriptions) | rewritten against the source |
| tier / day | us-3c-1d:0306 (documented -> inferred), us-3c-1d:0434 (as_of and period 2 July), us-art-reserve-horse:0277 (reason for 2 July from the paragraph; documented kept), us-2c-2d3d:0403 and 0388 (span endpoints declared) | |
| rank | us-art-corps:0264 (First Lieutenant read from R186 p. 590, named in the note), 0265, 0258, 0259, 0261, 0268 (rank_printed carries the quote's ordinal) | |
| note wording | us-art-corps:0194, 0193, 0195, 0196 (the distance of the First Division's batteries, 1 1/2 miles, p. 869), 0279; us-3c-1d:0163; us-art-reserve-horse:0147, 0148 (not additive); us-2c-1d:0316 (source of 'two companies') | |
| anchor | us-cav:0077, 0078 (footnote anchored), us-2c-2d3d:0442 (table heading) | |
| printed_page null, layer only | us-cav:0278, 0279, 0280 (page 290 read from the layer's running heads, said so), us-cav:0299 ('the page prints' -> text layer) | |

Rejected by the lane: none. Kept as they were: us-3c-1d:0387 (second reader rejected). Known family (notes that say the held OR-25-1 layer has a hyphen after 'crescent'): the layer prints U+2014 (read by code point at the offsets of us-11c:0227 and cs-art-1c:0125); no line of lane C's groups carries the sentence (the us-art-corps badge lines quote only up to the word 'crescent'); the 27 us-11c lines and cs-art-1c:0125 are listed in FAMILIES-OTHER-C.json.

Rules: tools/bt/kit_evidence_fp7bC.py, FP7BC_CHECK_FIGURE_COUNT, FP7BC_RANK_PRINTED_ORDINAL, FP7BC_FALSE_SENTENCE; 0 hits in the 26 groups after the fixes, so error level; fixture tests/governance/fixtures/fp7bc_defect_lines.json (pre-fix lines), tests/governance/test_kit_evidence_fp7bC.py, selftest fp7bc_tests (4 checks).
