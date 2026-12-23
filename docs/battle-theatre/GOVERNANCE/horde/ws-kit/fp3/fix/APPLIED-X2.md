# FP3 fixes, lane X2 (army-hq, us-3c-2d, us-12c)

Scope: the 38 ids of `fp3/fix/IDS-X2.json` (17 confirmed defects, 19 confirmed borderline lines, 2 unreadable lines) and the families that the second readers named as siblings, probed over every line of the three groups. Record: this file, `APPLIED-X2-VERIFY.jsonl` (one row per changed id, each re-read against its source after the write), `APPLIED-X2-KEPT.jsonl`, `CHANGED-IDS-X2.json`, `UNREADABLE-X2.json`, `FAMILIES-OTHER-X2.json`, decisions DEC-FP3X2-*, three new lines of us-12c (0299, 0300, 0301), one withdrawn line (us-12c:0263), 300 dpi crops `digit-reads/us-3c-2d-0036/0037/0040/0041/0042.png` with their digit-scan-record entries, rules `tools/bt/kit_evidence_fp2x2.py`.

| family | found | fixed | kept | unreadable | note |
|---|---|---|---|---|---|
| confirmed defects of the id list | 17 | 17 | 0 | 0 | army-hq:0032, 0099, 0100, 0102, 0125, 0193; us-12c:0181, 0263 (withdrawn, us-12c:0299 new), 0283 (+0300), 0284 (+0301); us-3c-2d:0119, 0177, 0179, 0183, 0186, 0187, 0194 |
| confirmed borderline lines of the id list | 19 | 16 | 3 | 0 | kept with a reason: us-3c-2d:0162 as_of (standing waiver), us-12c:0198 weapon_id, us-12c:0140 span (the note and page fixed in all three) |
| unreadable | 2 | 0 | 2 | 2 | us-12c:0268 (583), 0269 (739): no scan of the Maryland Monument Commission report is held; layer reading kept (DEC-FP3X2-SCANLESS); army-hq:0125's 30 pounds is also the layer's reading and the note says so |
| false 'march into Pennsylvania' waiver on the entries of 9 July | 4 | 4 | 0 | 0 | army-hq:0108, 0109, 0110, 0149 (the 25 June entries 0111, 0112 are true and kept) |
| a layer reading put in the scan's mouth ('The OCR text of the row is garbled (read from the scan ...)') | 16 | 16 | 0 | 0 | us-3c-2d:0032 to 0037, 0040 to 0044, 0056 to 0060; five carry a corrected digit: image_read added to 0037, 0040, 0041, 0042; 0036 cut to its label with image_read |
| share 'most' with no word of quantity | 2 | 2 | 0 | 0 | army-hq:0102, us-3c-2d:0184 (us-12c:0284 share null by its ruling); shares from printed counts of companies kept |
| notes that name another day for the same sentence | 3 | 3 | 0 | 0 | the 22-23 July window of us-3c-2d:0159, the 4 to 11 June window of army-hq:0099/0100 |
| window bounds not read from printed days | 3 | 3 | 0 | 0 | us-3c-2d:0183, 0186, 0187 (Haynes) |
| 'no upper bound printed' on a point value | 1 | 1 | 0 | 0 | us-3c-2d:0179 |
| initial for a printed name | 1 | 1 | 0 | 0 | us-3c-2d:0083 |
| OR27-1 p. 450 (killed 21 on the scan, 31 in the layer) | 0 in the three groups | 0 | 0 | 0 | no line of army-hq, us-3c-2d or us-12c is on p. 450; the four lines of us-2c-2d3d on that page are listed in FAMILIES-OTHER-X2.json |
| 'no day printed' notes where a day is printed (probe over 16 candidate lines) | 0 | 0 | 0 | 0 | the printed days near the quote are those the notes already name |
| Lockwood's 'July 2' misprinted 'July 3' | 0 | 0 | 0 | 0 | every note that cites it says the layer misprints it |

Rules (tools/bt/kit_evidence_fp2x2.py, DEC-FP3X2-RULES): FP2X2_FALSE_SENTENCE (11 hits at the snapshot in the three groups: 0 after), FP2X2_MARCH_WAIVER_AFTER_BATTLE (4: 0), FP2X2_NAME_INITIAL_FOR_FULL (1: 0), FP2X2_POINT_VALUE_OPEN_NOTE (1: 0), FP2X2_SHARE_MOST_UNPRINTED (1 in us-3c-2d: 0; hits in other groups: us-5c:0242, 0243, 0244, us-6c:0254, so it stands at warning in this lane for the coordinator to promote). Selftest checks and `tests/governance/test_kit_evidence_fp2x2.py` with a fixture of the pre-fix lines.

Ids left: none of the 38 is left open. The (137th New York, flag_or_instrument) kit-field pair has no line and no stamped gap after the withdrawal of us-12c:0263 (the gap tools were not run; coverage at the (unit, field) level is unchanged: 204 of 204).
