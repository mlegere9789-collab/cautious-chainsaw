# FP7b fix lane A: applied

Base: origin/main-2hmypf at c6c4ef9b. Groups: us-11c, army-hq, us-12c, us-1c, us-5c. Input: the 38 ids of these groups in fp7b/second/s*.verdicts.jsonl (34 confirmed defects, 4 confirmed borderline lines, 0 rejected; us-5c holds none), the first readings in fp7b/verdicts/b000-b010. Record: this file, `CHANGED-IDS-A.json` (41 lines changed: the 38 ids and three family hits), `APPLIED-A-VERIFY.jsonl` (41 rows, one per changed id, each line re-read whole after the edit), `FAMILIES-OTHER-A.json` (hits outside the five groups). Decisions DEC-FP7BA-LAYERDASH, -NEGATIVES, -DETACHMENT, -FOOTNOTE, -RULES.

## Lines changed per family
| Family | Lines | What the source shows and what changed |
|---|---|---|
| Note false about the text layer (hyphen where the OR-25-1 layer prints an em dash) | us-11c:0227, 0229-0254 (27) | The held layer (offset 409639) prints U+2014 after 'crescent'; 'crescent-First' with a hyphen occurs 0 times. Note sentence now 'The dash after 'crescent' is the page's em dash, and the held text prints the same mark'; image_read.ocr_reading carries the layer's em dash. Crop sa-h-or25-p152-eleventh.png viewed again. |
| Note names the wrong kind of document | army-hq:0136 (1) | The 24 March 1862 order is General Orders No. 102 of the Army of the Potomac (History of the Fifth Massachusetts Battery p. 19), not a circular; cited by source, not by line id (NOTE_LINE_ID_POINTER). |
| Note says another report prints the same words | army-hq:0151 (1) | The division report (Engelhard, OR27-2 p. 658) quotes only Perrin's later sentences on Haskell's death; the quoted sentence is in Perrin's report p. 663 alone. |
| Quote keeps layer misprints, note names one | us-12c:0011 (1) | Quote, image_read and note as the sibling 0012 (Third Brigade, Ruger); the crop of 0012 holds the italic heading that the old crop of 0011 cut off; scan-record entry written. |
| Value place rests on a footnote that neither quote nor anchor carries | us-12c:0014, army-hq:0011, 0013 (3) | Footnotes anchored (us-12c:0014 at layer offset 563548, army-hq at 537140); 0014's note adds that the layer orders the brigade after the Second Division heading while the scan sets it in the First Division column. us-1c:0085 (same shape) kept: the footnote prints 'July 1' with no year and rule ANCHOR refuses the anchor. |
| Note says the report names the unit 'only in its heading' | us-12c:0296, 0297 (2) | The first sentence of R297 (p. 842) names the regiment; sentence replaced by the mechanical form of DEC-QC21-TIERSENTENCE. 0297 was not in the ruling's list (the second reader named it as sibling). |
| Note states a negative that the held history contradicts | us-1c:0245, 0246, 0247 (3) | Davis p. 9 prints the State's hats and uniform coats reaching the regiment at Sandy Hook (23 August 1861). Each note says so and that the line is the dress of 30 to 31 July; 0246 says p. 9 names no trousers. |
| Note wording | us-1c:0187, 0599 (2) | 'the aggregate of the Total row's sixth cell' -> 'the sixth cell of the Total row (missing enlisted)'; value note 'on the brigade's left' -> 'on our left (the regiment's) and some 30 rods in advance of us' (Gates p. 320). |
| Boolean value not printed in the quote | us-1c:0288 (1) | strength_includes_detachment set to null; note gives Fox's 417 (p. 304). us-11c:0213 (the other boolean with a quote that lacks a figure) read and kept: its anchor prints 'about 160' in the sentence of the quote. |

Total 41 lines. Rejected: none (all 38 rulings were checked against the source and confirmed; two proposals were adapted, see DEC-FP7BA-DETACHMENT and DEC-FP7BA-NEGATIVES). Unreadable: none.

## Probes over the 26 groups
- Layer dash claims: hits outside the five groups cs-art-1c:0123, 0125, us-6c:0166 (OR27-1 p. 688: the layer prints em dashes with a space, the note says hyphen and a space); FAMILIES-OTHER-A.json. cs-hood and us-2c-2d3d notes on hyphens are about other things and read as true.
- Wrong document kind ('circular'): army-hq:0188 and 0189 (OR27-3 pp. 151, 198) print 'Circular'; army-hq:0127 and 0129 cite Rhodes's printing of the circular of 21 March 1863; no other hit.
- 'Report prints the same words': no hit in the 26 groups beyond army-hq:0151.
- 'Only in the heading' with an anchor that is the first sentence: us-2c-1d:0090 (certain), us-3c-1d:0082, 0085, 0225 (to read); the five groups hold no hit (us-1c:0546, 0604-0614, 0619-0621, us-11c:0096, 0103, 0104 have anchors that name no unit).
- Negatives 'no later change': us-1c:0242 and 0244 (arms) probed against the held Davis text by pattern, no contradiction found, not a full reading; us-11c and us-12c badge sentences ('no later change of badge is named') are statements of the line's reasoning, not contradicted by a held text that was found.
- Footnote value without anchor: army-hq:0011, 0013 fixed; us-1c:0085 kept; hits in cs-cav, cs-mclaws, us-cav, us-art-reserve-horse, us-2c-1d, us-2c-2d3d listed.
- Layer garbles kept in an image_read printed reading (Tliird, Bi-ig, tlie ...): us-3c-1d:0143 ('tlie') only; listed.
- 'aggregate of the ... cell', 'on the brigade's left': no other hit.

## Verification (this tree, one check at a time, kit_evidence_check.py <group> --coverage --require-complete, plain and --strict)
All 26 groups exit 0 with --strict (0 errors); us-11c and us-12c also --verify-images exit 0; kit_evidence_selftest.py 670 checks, 0 failed; pytest test_kit_evidence_qc26a.py 22 passed, test_kit_evidence_qc27a.py 30 passed, test_kit_evidence_fp7p.py and test_kit_evidence_fp7ba.py 18 passed; check_governance.py exit 0. No crop entry was added to qc26/CROPTOKENS.json or qc27/CROPTOKENS2.json: no new crop (us-12c:0011 now uses the crop of 0012, whose words the tables hold).

## Rules added (DEC-FP7BA-RULES), tools/bt/kit_evidence_fp7ba.py
FP7BA_FALSE_SENTENCE (error, 0 hits in the 26 groups), FP7BA_LAYER_DASH_HYPHEN (warning: cs-art-1c:0125, us-6c:0166), FP7BA_ONLY_HEADING_FIRST_SENTENCE (warning: us-2c-1d:0090); tests/governance/test_kit_evidence_fp7ba.py with the fixture tests/governance/fixtures/fp7ba_defect_lines.json (pre-fix lines of c6c4ef9b); selftest function fp7ba_tests.
