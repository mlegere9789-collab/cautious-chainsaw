# FP6 fix lane E1 (us-1c, us-2c-2d3d, us-art-corps, us-cav, us-art-reserve-horse, us-11c): applied

Input: fp6/fix/IDS-E1.json (15 confirmed defects, 17 confirmed borderline lines, 0 unreadable), the rulings in fp6/second/s??.verdicts.jsonl and the first readings in fp6/verdicts/b???.jsonl. Record: this file, `CHANGED-IDS-E1.json` (114 lines changed: the 32 ids of the lane and 82 siblings), `APPLIED-E1-VERIFY.jsonl` (one re-read row per changed id; every changed line was re-read against the source after the edit, and the checker's first pass found 10 faults of my own edits that were repaired before the commit, named in the rows), `APPLIED-E1-KEPT.jsonl` (what stays or differs from the proposal, and why), `FAMILIES-OTHER-E1.json`. Decisions: DEC-FP6E1-LAYERWORD, -HEADINGS, -HUNTDAY, -BLOT, -FOURCOS, -RULES. Rules: tools/bt/kit_evidence_fp2e1.py (tests/governance/test_kit_evidence_fp2e1.py, fixture fp2e1_defect_lines.json, selftest fp2e1_tests).

## Found / fixed / kept / unreadable
| Class | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defects of the lane | 15 | 15 | 0 | 0 |
| confirmed borderline lines of the lane | 17 | 17 | 0 (the points where a line differs from the proposal are in APPLIED-E1-KEPT.jsonl) | 0 |

## Defects (each claim checked in the held layer and, for every digit, ordinal, name letter, label or heading that decides it, on a 300 dpi render of the scan)
us-11c:0226 ('fully equipped' is the order's word, not the quote's: value.items[0].printed is now 'without blankets and knapsacks'; NY at Gettysburg vol. 1 p. 308 read on the scan, pdf p. 366), us-1c:0012, 0021, 0080, 0181 (the layer's 'Lysandbr', 'Heney', 'CoL', 'Cctler' named, note readings; 0080 and 0081 take the 300 dpi crop), us-2c-2d3d:0025 (image_read CoL to Col.), 0095 and 0107 (image_read; the quote is cut before the name that the value does not state), 0439 (the wounded-men cell of the 69th Pennsylvania reads 61 on the 400 dpi scan, the layer prints 64, the printed total 137 requires 64), 0528 (Kepler cited whole), us-art-corps:0091 ('Cajit.' named), 0164 ('Watnwrioiit'; the scan's name is in small capitals with a blotted ending, the organization table p. 157 prints it clean), 0264 (two stale sentences removed), us-art-reserve-horse:0119 (the anchor was the row of the cavalry 1st New Jersey, 2,700 characters before; removed), us-cav:0023 ('(fourcos.)' is in no source: the quote is the layer's '(fourco:;.)' with the scan's '(four co:.)' in the note).

## Borderline lines
us-11c:0200 ('jnen'), us-2c-2d3d:0022 ('lieut.'), 0104 ('CoL'), 0141 (27,047 characters after the end of the quotation, 27,101 from its start: counted on the layer), 0304 ('EUegood'), 0440 (the 69th's sentence replaced by this row's own reading: layer 331 and 01, scan 331 and 51), us-art-corps:0047 (the battery heading named, note reading; see KEPT), 0129 ('about 6 p. m.' after the Third Corps fell back, not 'evening'), 0135 (inferred), 0279 ('nap's', 'imder', '5 p. "in.'), us-art-reserve-horse:0147, 0168 (inferred; 'afternoon' removed), 0264 (the Brandy Station template: 'the only figures' and the unsourced monument sentence), us-cav:0022 (role: four companies of the 12th Illinois), 0077 (the dagger), 0093 ('C!ol.'), 0170 (the unsettled glyph of the 7th Michigan's killed-enlisted cell said in value.note, the checks and the note).

## Families probed over all 2,434 lines of the six groups (and the rules over the 26 groups)
| Family | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| a word that the layer misprints kept in a quote (or an anchor) with a silent or partial note, incl. headings and row labels of the return of casualties pp. 173-187 | 86 lines (names the layer's word and the scan's; 47 note readings with 300 dpi crops in digit-scan-record.json) | 86 | 0 | 0 |
| a corrected quote whose corrected token the line states, without image_read | 6 (us-1c:0081, 0302; us-2c-2d3d:0025, 0095, 0096, 0107) | 6 (300 dpi crops, scan-record entries, crop-token tables) | 0 | 0 |
| sentence false, stale or copied from another row (Brandy Station template 5; 69th Pennsylvania 4; 'dates the change from the report' 4; 'afternoon' and 'evening' 5; cut citation 1; waiver count 1; 'fully equipped' 1; '(fourcos.)' 5) | 26 | 26 | 0 | 0 |
| tier documented on a day that is read from an anchor 3,587 to 5,487 characters after the quote (Hunt p. 235) | 8 | 8 (inferred, DEC-FP6E1-HUNTDAY) | 0 | 0 |
| wrong-unit anchor | 1 (us-art-reserve-horse:0119) | 1 | 0 | 0 |
| blot or unsettled digit not said in the line | 2 (us-2c-2d3d:0439, us-cav:0170) | 2 | 0 | 0 |
| OR27-1 p. 450 (31 in the layer for 21 on the scan) | the only line that carries the figure is us-2c-2d3d:0301 | already 21 with image_read: no change | 0 | 0 |
| 'scan not held' sentences (23 lines) and 'evening' (50 lines) | read against the held volumes and the source windows | 0 false (an earlier lane's rule tests the first against the held volumes; each 'evening' stands in the source window or in a quoted report) | 0 | 0 |

## Rules (tools/bt/kit_evidence_fp2e1.py), all at error, 0 hits in the 26 groups after the edits
FP2E1_LAYER_WORD_SILENT (35 layer words), FP2E1_FALSE_SENTENCE (9 sentences and 3 template conditions), FP2E1_NOTE_READING_KEY, FP2E1_HUNT_DAY_AFTER. The fixture holds 30 pre-fix lines; 85 lines of the six groups hit a rule at origin c024faa3. None fires outside the six groups, so none stands at warning (FP2E1_WARNING_CODES is empty).

## Process
Crops are cut from the 300 dpi grey render of the page by the scripts of the lane (kit_imageread_make.py for image_read, a note-reading cutter for the rest; 400 dpi for the Pennsylvania table) and every crop was viewed against its quote. The tesseract run of the machine was not used for page OCR (the load was 13 on 4 cpus): the crop-token tables were extended by key for the six new image_read crops with the tables' own functions.
