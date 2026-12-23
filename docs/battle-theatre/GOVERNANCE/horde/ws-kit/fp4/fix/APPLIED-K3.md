# FP4 clean-up lane K3 (army-hq, us-cav, us-art-corps, cs-art-2c, cs-cav, cs-art-3c, cs-pender): applied

Input: fp4/fix/IDS-K3.json (99 lines that hold an advisory-rule hit). Record: this file, `CHANGED-IDS-K3.json` (the 99 lines), `APPLIED-K3-VERIFY.jsonl` (one row per changed id, every line re-read against its source after the edit), `FALSE-POSITIVES-K3.json` (none). No rule file and no promotion list was edited.

## Found / fixed / false positive, by code
| Code | Lines | Fixed | False positive |
|---|---|---|---|
| FP4C3_NAME_QUOTE_NO_IMAGE_READ | 46 (army-hq 1, us-art-corps 21, us-cav 24) | 46: image_read with a 300 dpi crop (40 distinct crops; us-art-corps:0226 at 400 dpi as its note says), a scan-record entry and the crop-token table entries; image block of the line set to the same dpi | 0 |
| FP4C3_NOTE_OCR_MISPRINTS_UNNAMED | 45 (cs-art-2c 17, cs-art-3c 27, us-art-corps 1) | 45: the template sentence replaced by the tokens the text layer prints and the scan prints | 0 |
| FP4C1_BRACKET_MISREAD_SILENT | 3 (cs-cav:0236-0238) | 3: note names the layer's '[A. E.J' and the scan's '[A. E.]' | 0 |
| FP2V_SHARE_MAJORITY_NOT_PRINTED | 1 (army-hq:0122) | 1: the carbine item carries no share | 0 |
| FP2V_NOTE_NEXT_LINE_POINTER | 1 (cs-art-2c:0108) | 1: the pointer is replaced by the footnote's place and words | 0 |
| FP2AA_ROW_ORDINAL_UNDISCLOSED | 1 (cs-cav:0161) | 1: note names '2d' (the layer's label, the first row of the brigade) and '10th' (the row of the line) | 0 |
| FP2C2_LAYER_LETTER_SILENT | 1 (cs-pender:0125) | 1: note names 'tlie' and 'the' | 0 |
| FP2Y_BASIS_KIND_LEFT_CAMP | 1 (us-cav:0187) | 1: basis estimate_in_report with value.note (the report names no kind of figure) | 0 |

## Faults found beyond the rule's claim (read on the 300 dpi scans)
- The scan of the artillery table of OR27-2 pp. 286-290 prints a comma after the battery name ('Artillery, Capt.'); eight corrected quotes had kept the layer's full stop there (cs-art-2c:0018 twice, 0030, 0031, 0042, 0043, 0044, 0045): the quotes now carry the comma. cs-art-3c:0020 kept the layer's lower-case i in 'WiLLIAM' (small capitals on the scan): the quote reads WILLIAM.
- us-art-corps:0025 and 0033 dropped the asterisk that the scan prints after the battery letter ('L:*', 'B:*'): the quotes carry it (as us-art-corps:0369 does).
- us-cav:0063 needed kind numberword for 'Mrst' -> 'First' (the value states no ordinal).
- cs-cav:0161: the quote's label ('2d North Carolina') belongs to another row; the note now says so.
- Not touched (outside the 99 ids, no rule hit): cs-art-2c:0013, 0015, 0028, 0029, 0034, 0035, 0052, 0053, 0056, 0057 quote the text layer's full stop after 'Artillery' / 'Battery' in plain mode (the scan prints a comma, read on 0030 and 0042's rows); they claim no correction.

## Method
Pages rendered at 300 dpi (pdftoppm, grey) from tmp/kit-plan/or27-pdf (OR27-1 cu31924077699761.pdf, OR27-2 cu31924077728255.pdf); crops cut from the word boxes of the text layer (pdftotext -bbox) with tools/bt/kit_imageread_make.py; each crop viewed against its quote on a contact sheet; marks (comma or full stop) read at 6x. The crop-token tables (qc26/CROPTOKENS.json, qc27/CROPTOKENS2.json) were extended for the 35 new crops by merge. DEC-FP4C3-IMAGEREAD, DEC-OCR-NAME, DEC-FP1A-NAMELETTER, DEC-QC24A-SCANNOTE, DEC-FP1D-NOTEPOINTER, DEC-QC27B-BASISKIND, DEC-FP2R-SHARE, DEC-QC21-ROWLABEL.
