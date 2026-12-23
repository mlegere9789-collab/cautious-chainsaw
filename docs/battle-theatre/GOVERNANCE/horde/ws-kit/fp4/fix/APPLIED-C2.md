# FP4 fix lane C2 (us-2c-2d3d, us-2c-1d)

Input: fp4/fix/IDS-C2.json (16 confirmed defects, 15 confirmed borderline, 0 unreadable). Every second-reader claim was checked against the held text and, for each digit, ordinal, day, name letter or heading that decides a claim,
against a render of the scan (300 dpi crops of OR27-1 pdf 212-216 and 181, 200 dpi renders of Stewart pdf 167-177, 100-110 dpi strips for the folios of the volumes of the page family). Result: 135 lines changed
(CHANGED-IDS-C2.json: 96 in us-2c-2d3d, 39 in us-2c-1d), one verify row per changed id (APPLIED-C2-VERIFY.jsonl), eight lines kept in part with the reason (APPLIED-C2-KEPT.jsonl).

## The 31 ids
- Defects 16 of 16: us-2c-1d:0371 (the roster key of its page), us-2c-2d3d:0126 (blot cells said), 0155 (page 346; the circular day sentence replaced by the printed ordinal basis; tier inferred), 0156 (page 363; "ordered into
  position about 3 o'clock"), 0240, 0241, 0266, 0268, 0272 (image_read at 300 dpi; 0266 quote with the printed space; 0272 quote_mode ocr_corrected 1st), 0427-0429 (page 82), 0553 (337), 0555 (356), 0562 (44), 0564 (232).
- Borderline 15 of 15 (parts kept: see KEPT): us-2c-1d:0051 (documented), 0054 (crop re-cut, dpi), 0177, 0329, 0377, 0379, 0451 (page 14); us-2c-2d3d:0064, 0066, 0207, 0230, 0291 (open-gap stamp), 0386 (page 33), 0513, 0539.

## Families probed over every line of the two groups (found / fixed / kept)
- Roster key under each page ("a double dagger captured" template of Stewart's roster, us-2c-1d:0350-0376): 27 found, 27 fixed; the key differs by page (Captured at Gettysburg pp. 133, 139, 140, 142, 143; Captured or missing 134-137;
  Captured in subsequent battle and died in prison 138; Missing at Gettysburg 141); the three events "captured" (0350, 0367, 0376) stand on pages whose key says Captured.
- Officer lines of OR27-1-R013 with ocr_corrected and no image_read: 14 found in the two groups (5 ruled defects + 9 siblings: us-2c-2d3d:0227, 0236, 0237, 0258, 0281, 0287; us-2c-1d:0180, 0194, 0296), 14 fixed; 7 more in other
  groups (FAMILIES-OTHER-C2.json). The layer joins "In-fantry"/"Infan-try" at the line break: the ocr_reading is the layer's joined form.
- printed_page null on lines of held volumes: the 50 lines that the page lanes PG3 and PG4 hold, and 63 lines of held volumes (Banes, Page, McDermott, Cowtan, Walker, Kepler, Sawyer's 8th Ohio, the 19th Maine and 15th Massachusetts
  histories) that the FP3 probe missed because its stem match failed: 63 found, 63 fixed (APPLIED-C2-VERIFY.jsonl; folio read on the page image of every leaf; Kepler leaf 281 is a chapter opening without a number, p. 126 between the heads 125 and 127;
  the Banes quote 0392-0396 crosses pp. 11-12). 11 further null pages of the ids above. 0 left.
- "evening" where the source prints no evening: 4 found (us-2c-2d3d:0359, 0362, 0194; us-2c-1d:0177), 4 fixed; the other 70 mentions quote or paraphrase a printed "evening".
- Circular day basis "the scope of this line names the day": 1 (us-2c-2d3d:0155), fixed.
- Layer letter errors kept in a quote with a silent note: 3 found (us-2c-2d3d:0207, us-2c-1d:0177, 0379), 3 fixed; 2 in other groups.
- Image block dpi unequal to the scan record: 2 siblings of 0054 (us-2c-1d:0052, 0053) fixed with their crops re-cut.
- The p. 450 probe (OR27-1, 7th Michigan, killed 21 on the scan, 31 in the layer): lines of the two groups from that page are 0206, 0207, 0301, 0361; only 0301 holds the figure and it carries 21 (image_read). 0 true hits.
- "scan not held" sentences (13 lines): all concern volumes that are not held (Ford, the Massachusetts rolls, Seville, Bates vol. 2, Michigan in the War); none concerns a held volume. 0 hits.
- Name-letter misprints I./J. and H./II.: 0 hits. 'no day printed' notes whose waiver prints the ordinal basis: 1 (us-2c-2d3d:0539), fixed.

## Rules (tools/bt/kit_evidence_fp2c2.py, tests/governance/test_kit_evidence_fp2c2.py)
FP2C2_FALSE_SENTENCE (11 rewritten sentences) at error, 0 hits in the 26 groups. Three rules stand at warning because other groups or other lanes' lines hold hits: FP2C2_OCR_NO_IMAGE_READ (7 hits in us-1c, us-3c-1d, us-6c),
FP2C2_LAYER_LETTER_SILENT (2 hits: cs-pender:0125, us-11c:0099), FP2C2_PAGE_NULL_HELD (the 50 lines of the page lanes PG3 and PG4 in the two groups). The coordinator promotes them by emptying FP2C2_WARNING_CODES and the ADVISORY entry
of kit_evidence_rules.py after the other lanes have landed.

## Process notes
The first draft of 0451 (as_of 15 December to 13 January) and of the 0291 note (Devereux puts Rice's wound on 3 July) were rejected by the checker (ASOF_WIDE; NOTE_DAYHOUR_UNPRINTED) and replaced; the first image_read of 0236, 0258, 0180, 0194,
0296 had the layer's line-break hyphen in the wrong form (IMAGE_READ), and four crops needed a CROP_TOKEN_ABSENT waiver because the page splits "Infan-/try." across two lines. The strict runs after the final edit are in the report.
