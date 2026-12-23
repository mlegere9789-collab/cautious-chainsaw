# FP5 fix lane D3: applied

Groups: cs-art-3c, cs-cav, cs-early, cs-heth, cs-rodes, cs-anderson, cs-art-2c, cs-hood, cs-johnson, cs-mclaws, cs-pender, cs-pickett. Input: fp5/fix/IDS-D3.json (7 confirmed defects, 50 confirmed borderline, 0 unreadable).
Base: origin/main-2hmypf at 48b1fc57. Result: 286 lines changed (CHANGED-IDS-D3.json), one verify row per changed id (APPLIED-D3-VERIFY.jsonl, re-read after every edit, 286 rows, none 'REVIEW').

## The 57 ids
All 57 were changed. Defects: cs-art-3c:0068, cs-cav:0161, 0175, 0233, cs-early:0222, cs-heth:0133 (with 0127, 0134), cs-rodes:0126. Borderline: every id of IDS-D3 was corrected; the cases where the second reader offered two routes took these: cs-art-2c:0023 and cs-art-3c:0102 (quote cut, heading as anchor, image_read), cs-art-3c:0101 (roster quote cut to the heading words), cs-anderson:0187 (quote ends at the figure, image_read digit, image.dpi 300), cs-mclaws:0006 (note names both readings; the heading apostrophes cannot be carried), cs-hood:0058 (note route: a roster line states no name). The reading of the scan for each word that decides a claim is in the verify rows (300 dpi renders of the held volume pages: OR27-2 pdf 289-296, 336-352, 568, 647, 651, 658, 720; McClellan pdf 392).

## Families (probed over all 26 groups; hits outside the twelve groups: cs-art-1c:0070 only, FAMILIES-OTHER-D3.json)
| family | lines fixed | rule |
|---|---|---|
| bare template note 'The OCR of this page is corrected from the scan.' on a corrected quote without image_read | 114 (2 quotes were wrong against the scan: cs-johnson:0033/0034 comma after Louisiana, cs-pender:0040/0041 comma after Barbour; 2 kept layer artifacts: cs-mclaws:0010/0011) | FP2D3_NOTE_GENERIC_OCR (error) |
| corrected name or digit without image_read (organization table, OR27-2) | 20 (cs-anderson 3, cs-art-2c 6, cs-art-3c 10, cs-hood 1) | covered by FP4C3_NAME_QUOTE_NO_IMAGE_READ (OR27-1) and the new image_read checks |
| the layer prints the label Total but the note says the label is lacking | 14 | FP2D3_TOTAL_LABEL_PRINTED (warning: cs-art-1c:0070) |
| heading misprint of the layer kept as the quote, note silent | 59 | FP2D3_HEADING_MISPRINT_SILENT (error, table HEADINGS) |
| 'The period covers the fights at Brandy Station, Aldie ...' unattributed | 28 (cs-cav:0120-0147) | FP2D3_FALSE_SENTENCE |
| 'the report has the brigade move at 4 o'clock' (Kershaw) | 7 (cs-mclaws:0047-0053) | FP2D3_FALSE_SENTENCE |
| 'is the figure supplied by the brigade' (Addenda totals) | 8 (cs-hood 4, cs-anderson 4) | FP2D3_FALSE_SENTENCE |
| 'pp. 1058-1063' for the organization table of 31 July | 11 | FP2D3_ORG31_RANGE |
| 'Colonel Young's letter' waiver | 3 (cs-heth) | FP2D3_WAIVER_YOUNG_RANK |
| other rewritten sentences (Carter's/Poague's battalion unprinted; 'first day'; 'original omits the artillery'; Harmon; 'no day for Fairfield'; 'the word Total after the last row label'; 'autumn of 1862'; the Stonewall waiver; the 2d Louisiana label) | 13 patterns | FP2D3_FALSE_SENTENCE |

- Lane D1's warning rule FP5D1_ROLE_BATTALION_UNPRINTED listed cs-art-2c:0016 for this lane: value.role no longer calls the unit a battalion (the table prints 'Artillery. Maj. J. W. Latimer.' without a name); the line is the 286th changed id.

## Not done / limits
- Kept: see APPLIED-D3-KEPT.jsonl (cs-art-2c:0022, whose stray marks its note declares).
- The crop-token tables (qc26/CROPTOKENS.json, qc27/CROPTOKENS2.json) were extended by the 20 new crops (by key, nothing else touched).
- cs-pender:0145: the page walk of the second reader (Clark vol. 2 pdf 85 to 98) was not re-rendered; the wording follows it.
- The heading clean readings of OR27-2 pp. 330-345 were read on 0.45-scale page views of the 300 dpi render (the headings are large print); the quotes of the 114 table lines on 0.6-scale views plus a second engine; punctuation differences that the engine flagged were read at 300 dpi.
