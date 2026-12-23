# FP3 fixes, lane V (group us-2c-2d3d): applied

Ids: 41 of `fp3/fix/IDS-V.json` (16 confirmed_defect, 23 confirmed_borderline, 2 unreadable). Record: this file, `APPLIED-V-VERIFY.jsonl` (62 re-read rows, one per changed line), `APPLIED-V-KEPT.jsonl` (values kept and why, and the sibling lines probed and kept), `CHANGED-IDS-V.json` (62 changed lines against origin bce5329c; no line added or deleted), `UNREADABLE-V.json`, `FAMILIES-OTHER-V.json`. Decisions: DEC-FP3V-LISTDAY, DEC-FP3V-TIERDAY, DEC-FP3V-COMPANY, DEC-FP3V-SHARE, DEC-FP3V-SCANREAD, DEC-FP3V-RULES.

## Result (the ids of IDS-V.json)
| the second readers' ruling | ids | corrected | kept as they were | unreadable (gap declared) |
|---|---|---|---|---|
| confirmed_defect | 16 | 16 | 0 | 0 |
| confirmed_borderline | 23 | 23 (0509 and 0513 keep their value: the note now says what the value rests on) | 0 | 0 |
| unreadable | 2 | 1 (0575: the note marks the layer's year and day as an open gap) | 1 (0565: it already carried the open gap) | 2 |

Defects: 0169 (tier inferred: the day is reckoned from 'evening of July 1' and 'next day' in the second report), 0225 (the anchor now names Sherrill with the 126th, Bull p. 472), 0251, 0267, 0268, 0270 (3 July from the held histories; 0267 quote completed 'Capt. William H. Dull' with image_read), 0271 (2 July, Banes p. 184 and Ward), 0283 (R103 is p. 426; the first action is dated by no printed day), 0291 (3 July: the Massachusetts roll prints 'wounded July 3, 1863'), 0349 (22 to 23 August 1862: the scan prints 'By August 22d' and 'August 23d'), 0427 to 0429 (the note names the layer's 'lia<l'; the continuation of p. 83 is an anchor), 0534 (p. 415; the letter prints the unit in full), 0537 (Fox's wounded column includes the mortally wounded), 0569 (share null).
Borderline: every proposed correction was source-verified and taken, except the two kept values named above; 0303 scope battalion; 0432 tier inferred; 0570 basis regimental_history and share null.

## Families probed over all 581 lines of the group (and of the 26 groups for the rules)
| family | hits in the group | fixed | note |
|---|---|---|---|
| a company named in a note beside company null (FP2V_COMPANY_UNDECLARED) | 16 | 16 | 0266: Company I is Duffy's, none is printed for Kelly; 24 lines of four other groups listed |
| officer lines with the span 2 to 3 July read against the held texts of the regiment | 14 | 5 narrowed (0251, 0267, 0268, 0270; 0271 to 2 July) | 0291 (3 July) among the defects; 0230 and 0237 (held texts disagree), 0243, 0245, 0246, 0247 to 0249, 0274, 0283 kept: no held text prints a day; 0204 listed |
| Darrow (82d New York): 'pp. 425-426' and 'the action of 2 July' where the report prints no day | 4 (0283, 0245, 0246, 0510) | 4 | 0510: 'About 6 p. m.' as printed |
| Heath's full name 'where it first names the colonel' | 2 (0553, 0555) | 2 | the full name stands at the anchor, after 0553's passage and before 0555's |
| the boxes of zouave uniforms 'destroyed in June 1862' | 4 (0422 to 0425) | 4 | Cowtan p. 83 prints no month |
| 'the words quoted are intact' on a quote holding the layer's misprint | 3 | 3 | FP2V_NOTE_INTACT_DAMAGED_QUOTE |
| a share majority or most (or few) that the quote does not print | 3 (0564, 0569, 0367) | 3 | 0562: SHARE_NOT_PRINTED waiver (the layer prints 'IMany'); FP2V_SHARE_MAJORITY_NOT_PRINTED |
| '(next lines)' pointers | 1 (0438) | 1 | 4 lines of other groups listed |
| a quote that omits the man's rank and carries the next entry | 1 (0244) | 1 | 2 lines of us-3c-1d listed |
| OR27-1 p. 450: killed 21 on the scan, 31 in the layer (reader b008) | 1 (0301) | 1 | re-read at 300 dpi with image_read; 0206, 0207 and 0361 of the same page carry no figure |
| notes that say 'evening' | 12 read | 2 (0431, 0510) | the others print the evening (MacDougall 'Thursday evening, July 2', Fox, the roll) |
| documented lines whose quote and anchors name no unit | 16 read | 0 | table rows (label_read) and anchors that name the regiment |
| 'scan not held' waivers, 'July 3' for Lockwood's 'July 2', I./J. initials, dpi and page errors | 0 | 0 | WAIVER_SCAN_HELD, NOTE_DPI_RECORD, PAGE_RANGE rules stay quiet; the page-pair probe found only 0283 |

## Method
Each claim of a second reader was checked in the held text (kit_evidence_lib find and cite, the libraries under tmp/) and every digit, ordinal, day, name letter or heading that decides a claim was read on a render of the scan at 300 dpi: OR27-1 pdf 214 (p. 190), 215 (p. 191), 474 (p. 450); Cowtan leaves 121, 169, 171; Page leaves 24, 25; Fox leaf 133. Crops: digit-reads/us-2c-2d3d-0267.png, -0282.png, -0301.png (image_read) and fp3v-cowtan-p82-had.png, fp3v-page-p16-22d.png, fp3v-fox-p121-wounded-footnote.png (note_readings). Volumes held as text only (Bates vol. 2, the Massachusetts roll, Seville, Scharf) are said so in the notes. After each edit the line was re-read against the passage (APPLIED-V-VERIFY.jsonl); the edits went through a scratch copy, plain and `--strict` runs, then the live file.

## Checks on the committed merged tree
See the final report of the lane (exit codes) and QC-SWEEP-4-LOG.md, section 'FP3 fixes, lane V'.
