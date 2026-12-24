# FP7 fix lane F3: applied

Groups: cs-anderson, cs-art-1c, cs-art-2c, cs-art-3c, cs-cav, cs-hood, cs-johnson, cs-pender, cs-pickett, cs-rodes. Input: fp7/fix/IDS-F3.json (16 confirmed defects, 8 confirmed borderline, 0 unreadable).
Base: origin/main-2hmypf at de641a7e (merged with e456efe5, the probe lane P). Result: 95 lines changed (CHANGED-IDS-F3.json: the 24 ids and 71 siblings), one verify row per changed id (APPLIED-F3-VERIFY.jsonl, each line re-read against the source after the edit), the routes chosen where the rulings offered two in APPLIED-F3-KEPT.jsonl, the ids of other groups in FAMILIES-OTHER-F3.json.

## The 24 ids
All 24 were changed; none was left unreadable. Every claim was checked in the held text layer of OR27-2 or OR27-3 (offsets read back from the stored offset) and, where the correction rests on a digit, a name letter, a label, a mark of the print or a printed hour, on a 300 dpi render of the held scan (cu31924077728255.pdf pdf pages 289, 290, 291, 294, 296, 337, 341, 343, 347, 348, 391, 464, 510, 537, 579, 625, 658, 662, 739, 773; cu31924077700262.pdf pdf pages 1070 and 1104); the crops are in digit-reads/.
- Defects: cs-anderson:0174 (the words before the quote, not the sentence before it), cs-art-2c:0024 (the quote is cut to the three batteries of Nelson's battalion in the layer's reading; image_read and its printed_reading that held 'Riclimond', 'Capt,' and 'M>issie' removed), 0081 (the day is reckoned in Green's report: as_of_basis and waiver as on cs-art-2c:0126, the second anchor), 0094 (Carrington's missing row marked), cs-art-3c:0087 (the end 2 August is Garnett's dateline), 0116 (the OR27-3 index prints '(W. G.)'; '(Virginia.)' corrected with image_read), cs-cav:0039 (image_read for 'Ridgely'; the second engine reads it too), 0181 (the layer's 'Colmiel' named), cs-hood:0165 (no hour printed), cs-johnson:0115 (the label of the row was lost by the layer), cs-pender:0136 (the quote ends at 'the latter' with image_read for 'McGowan', the rest an anchor), cs-pickett:0066 (the hours come from the sentence before the quote: second anchor, 14:30 reckoned), cs-rodes:0001 (heading only), 0002 (commander's row with image_read), 0047 (the page's punctuation with image_read), 0214 (the quote names no one).
- Borderline: all eight were corrected: cs-art-1c:0013 (note says the layer's commas stay in the quote, note reading), 0026 and 0040 (image_read for 'Caskie' and 'Squires'; the page prints the opening parenthesis of '(Virginia)' twice), cs-art-2c:0065 (who prints the name Morris Artillery), 0099 (what the Addenda prints), 0106 (the layer prints the figures after the label of Nelson's Total*), cs-johnson:0116 ('about 4 p. m.', not 'evening'), cs-pickett:0054 (the Hanover Junction clause cites Taylor's printed sentence).

## Families (probed over every line of the ten groups; rules over the 26 groups)
| family | lines found | fixed | kept | rule |
|---|---|---|---|---|
| corrected OR27-2 quote without image_read (a name, figure, ordinal or designation word the layer misprints) | 63 (28 correct a token of the line's value, 35 a generic word) | 63 (63 new image_read; 3 more lines carry one for a mark: cs-art-3c:0116, cs-rodes:0002, 0047) | 0 | FP7F3_NAME_QUOTE_NO_IMAGE_READ: 63 before, 0 after in the ten groups; 16 lines of cs-early, cs-heth, cs-mclaws outside: warning |
| a layer token kept in an exact quote with a silent or partial note ('a.nd', 'B.aker', 'de- .volved', '{Cavalry)', 'Colmiel', 'M>issie') | 12 | 12 | 0 | FP7F3_LAYER_TOKEN_SILENT: 13 hits before, 0 after, 0 outside |
| a quote that no source prints (the layer's words beside the page's) | 6 (cs-art-2c:0024, cs-pender:0136, cs-rodes:0001/0002, cs-art-3c:0103/0104) | 6 | 0 | covered by DEC-FP7F3-QUOTECUT and the two rules above |
| false or unsupported note sentences (11 of the ids and cs-johnson:0119) | 12 | 12 | 0 | FP7F3_FALSE_SENTENCE: 12 before, 0 after, 0 outside |
| 'this row's own printed label' on a quote that holds the figures of another row | 93 notes read | 1 (cs-johnson:0115) | 0 | in FP7F3_FALSE_SENTENCE (foreign_figures) |
| a time of day ('evening', 'afternoon') that the report does not print | 53 unquoted statements read | 1 (cs-johnson:0119) | 52 (read against the reports, true) | none |
| 'scan not held' statements | 20 read | 0 false | 20 | none |
| the sentence 'not a day the report prints near the quotation' / 'give no day' | 9 lines | 1 (cs-art-3c:0087) | 8 (APPLIED-F3-KEPT.jsonl) | none |
| a battalion total without the row of one of its batteries | 7 battalion guns lines read | 1 (cs-art-2c:0094) | 6 (every battery has its row) | none |
| 'I.' for 'J.' in a name letter | 0 | 0 | 0 | none |
| a folio spliced into a quote | 2 (cs-rodes:0001, 0002) | 2 | 0 | none |
| OR27-1 p. 450 (killed 21 on the scan, 31 in the layer) | 0 in the ten groups | 0 | 0 | the six lines of us-2c-2d3d on pp. 449-451 are in FAMILIES-OTHER-F3.json |

- Probes with no hit: 'July 3' for Lockwood's 'July 2' (no line of the ten groups cites Lockwood), tier 'documented' with no unit name (rule TIER_UNIT stands at error), as_of wider than the unit's own report (the day rules stand at error), dpi and page claims (NOTE_DPI_RECORD stands at error; the new crops are 300 dpi and carry their record).
- Image reads: 66 lines carry a new image_read with its crop and scan-record entry (cs-anderson 4, cs-art-1c 3, cs-art-2c 5, cs-art-3c 9, cs-cav 2, cs-hood 4, cs-johnson 7, cs-pender 7, cs-pickett 4, cs-rodes 21); 11 note readings with crops (fp7f3-anderson-0152, -art-1c-0013, -art-2c-0024, -art-3c-0116, -cav-0020, -cav-0177, -cav-0181, -johnson-0116, -johnson-0119, -pickett-0066, -rodes-0206); the crop of cs-art-2c:0024 that held both columns is removed.
- cs-art-2c:0024 stands at documented: the quote is the three batteries of Nelson's battalion with the heading and the commander as anchor (the table prints them under that heading), the count three is carried by a CLAIM_TOKENS_IN_SUPPORT waiver.

- cs-art-1c:0100 (lane P's line, a sibling by consequence): lane P replaced the anchor that prints 'Parrott guns' and '12-pounder howitzers' by the heading anchor, which made the FP6 test test_kit_evidence_fp2e3 fail on origin e456efe5; the dropped anchor is back and two adjacent anchors are one (a line holds four at most).
- cs-pender:0141 (listed in FAMILIES-OTHER-F2.json: lane F2's warning FP7F2_QUOTE_MARK_SILENT): the note names the layer's 'tim_e' beside its three other garbles, with a 300 dpi note reading (fp7f3-pender-0141); cs-rodes:0047, the other line of my groups in that file, is corrected with image_read and no longer holds a hit.
- The two crop word tables qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json are extended by the 55 new crop hashes (test_kit_evidence_qc26a asks every crop to be in the table).

## Not done / limits
- The speck before the v of 'volved' on the scan of cs-rodes:0206 and 0207 is named in the note, not interpreted.
- Sixteen lines of cs-early, cs-heth and cs-mclaws carry the OR27-2 crop fault (FAMILIES-OTHER-F3.json); the lane edited none of them.
