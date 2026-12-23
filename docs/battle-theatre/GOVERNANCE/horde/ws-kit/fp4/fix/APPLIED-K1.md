# FP4 clean-up lane K1 (us-1c, us-3c-1d, us-6c, us-5c, us-12c, cs-pickett, us-3c-2d, cs-art-1c): applied

Input: fp4/fix/IDS-K1.json (key warning_hits: 100 lines, 15 advisory codes). Record: this file, `CHANGED-IDS-K1.json` (99 lines changed), `APPLIED-K1-VERIFY.jsonl` (one row per changed id, re-read after the write), `FALSE-POSITIVES-K1.json` (1 line). Rules, promotion lists and other lanes' lines untouched.

| Code | Hits | True faults fixed | False positive | How |
|---|---|---|---|---|
| FP2C4_NAME_MISREAD_NOTE_SILENT | 21 | 21 | 0 | the note names the layer's word and the page's word (crops of qc25b read again on a contact sheet); the NAME_TOKEN_MISREAD waiver, now stale (the note acknowledges the word), deleted |
| FP2V_COMPANY_UNDECLARED | 23 | 23 | 0 | the note says that the company stays out of value.company (neither quote nor anchor prints it) |
| FP2C4_UNIT_ONLY_BY_HEADING (+ FP4C3_UNIT_ONLY_HEADING_FALSE on us-1c:0020) | 15 (+1) | 15 | 0 | the false sentence replaced by one that names the heading that names the unit and says what the anchor is (Coulter p. 293, Biddle p. 314/316, Doubleday p. 243/256) |
| FP4C3_NAME_QUOTE_NO_IMAGE_READ | 7 | 7 | 0 | image_read with a 300 dpi crop, scan-record entry and crop-token entry (cs-pickett 0170-0172 share one crop; us-12c 0064, 0066; us-1c 0062, 0097) |
| FP3W_NAME_QUOTE_LAYER | 5 | 4 | 1 (us-1c:0626) | image_read (us-12c:0012, us-3c-2d:0053, us-6c:0077, 0115); us-1c:0626: 'Clinton' is paired with 'Carrington' by the similarity test, the quote is right |
| FP2AA_ROW_ORDINAL_UNDISCLOSED | 5 | 5 | 0 | the note names the layer's ordinal and the page's (24th, 94th, 88th/11th, 121st, Vermont rows) |
| FP2C4_QUOTE_GLITCH_NOTE_SILENT | 5 | 5 | 0 | the note names 'oflSicers', 'gaUant', 'ofiBcers' with the page's word |
| FP3T_DATELINE_LAYER_13 | 5 | 5 | 0 | as_of_basis context holds the year only; scan p. 341 prints 'September 12, 1863' |
| FP2C2_OCR_NO_IMAGE_READ | 4 | 4 | 0 | the four-entry quote of us-3c-1d:0169-0172 narrowed to each man's own entry (each value states only its own name); image_read on 0169, 0170, 0172; 0171 prints as the layer (exact) |
| FP2V_SHARE_MAJORITY_NOT_PRINTED + FP2X2_SHARE_MOST_UNPRINTED | 4 + 4 (same lines) | 4 | 0 | us-5c:0242-0244: the quote now begins at 'nearly all the companies' (the share is printed in the quote); us-6c:0254: share null (the book prints no share word) |
| FP2V_NOTE_NEXT_LINE_POINTER | 3 | 3 | 0 | the passage and its page are stated in the note (Bowen p. 503, Stevens p. 5, Mozart Regiment pp. 152 and 197) |
| FP2V_QUOTE_OTHER_ENTRY | 2 | 2 | 0 | us-3c-1d:0164, 0165: the quote is the man's own entry, 'Ldeut.' corrected to 'Lieut.' by image_read (the first version of the fix without image_read made FP3W_NAME_QUOTE_LAYER fire) |
| FP2AA_FIGURE_DROPPED | 1 | 1 | 0 | us-12c:0165 value.note carries the 247 who came out |

Method and checks: every scan was read at 130 to 300 dpi (OR27-1 pdf pages 179, 180, 184, 187, 189, 197, 198, 212, 213, 214, 468; p. 282, 314, 341, 188 at 130-200 dpi); the 11 crops (digit-reads/*.png, cut from the word boxes of the text layer, 300 dpi, grey) were viewed on contact sheets against the final quotes; `kit_evidence_check.py <group> --verify-images` re-rendered them (cs-pickett 9, us-12c 8, us-3c-2d 23, us-6c 21 image_read lines, 0 failed). The re-read of every changed line found one fault of mine (us-3c-1d:0171 kept the OCR sentence of the old four-entry quote), repaired.
Things the owner or coordinator should know: (1) us-12c:0012 carries value.role 'commanding the Third Brigade' (the quote prints it) because image_read may only restore words that the line itself states. (2) The old crops us-3c-1d-0169.png (overwritten) and 0170/0172.png (orphan) and the 'agree' scan-record entry of us-3c-1d:0171 belong to the former four-entry quote. (3) FP3W_NAME_QUOTE_LAYER keeps one hit, us-1c:0626, a false positive (the coordinator can narrow the rule: skip a token that the scan side of the same sentence repeats).
