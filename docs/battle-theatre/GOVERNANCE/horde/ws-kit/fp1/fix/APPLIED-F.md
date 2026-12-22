# FP1 fixes, lane F (us-5c, us-6c, us-cav): applied

Base: origin/main-2hmypf 4359b932. Owner order: 100% completion, nothing claimed that was not read. Record: this file, `CHANGED-IDS-F.json`, `APPLIED-F-VERIFY.jsonl` (one re-read row per changed line, 129 rows), `FAMILIES-OTHER-F.json`, fixture `tests/governance/fixtures/fp1f_defect_lines.json`, tool `tools/bt/kit_evidence_fp1f.py`, tests `tests/governance/test_kit_evidence_fp1f.py`, selftest `fp1f_tests`, decisions DEC-FP1F-* (`decision_log.md`).

## Found / fixed / kept
| Class | Lane F ids | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defect | 57 (us-5c 22, us-6c 18, us-cav 17) | 56 | 1 (us-5c:0233, see below) | 0 |
| confirmed borderline | 43 (15, 14, 14) | 39 | 4 (us-cav:0143, 0155, 0171, us-5c:0198) | 0 |
| unreadable | 1 (us-cav:0280) | note corrected | line stays | 1 |

Changed lines: 129 (124 edited, 5 new: us-6c:0288 and 0289, the 49th and 33d New York roster lines of NY at Gettysburg p. 71; us-cav:0305-0307, the carbine counterparts of the pistol lines of Gamble's sentence).

## Kept, with the reason
- us-5c:0233 (wrong unit: the sentence is the 93d Pennsylvania's address, PA-GB-1904 pp. 503-504, which the section index PA1-S034 runs on from the 91st's). It is the only arms line of the 91st Pennsylvania; withdrawing it opens the pair, and a not_found gap needs the stamp of the gap search (kit_gap_open.py over a rebuilt scan of the held corpus, one verdict per card). Precedent DEC-QC21-WRONGUNIT (us-11c:0175, later withdrawn by the gap lane, DEC-GAP23-WRONGUNIT). The 93d's own pair is covered by us-6c:0249 (the same sentence in PA-GB-1914a p. 508). Owner of the next step: the gap lane. The section index (library/statevol_index.json, built by tools/bt/statevol_index.py) still ends PA1-S034 at the 95th's heading.
- us-cav:0143, 0155, 0171: tier of the return's brigade-total rows (documented 0137, 0166; inferred 0143, 0149, 0155, 0160, 0171): the tier follows whether the quote or an anchor reads the brigade cleanly (TIER_UNIT); inferred is the conservative tier; the second reader rules a change reasonable, not required.
- us-5c:0198: the second reader asks for killed {total: 30} beside the total 136. A kind figure without the other kinds makes the row not add, and the 26 groups hold no row that does not add (tests/governance/test_kit_evidence_rules.py, class RowArithmeticOnTheData; rule ROW_ARITHMETIC): the 30 killed stays in the note and in the value note, the quote stops at 136.
- us-cav:0280 (unreadable): the scan of Rodenbough 1875 is not held, the archive host is refused; the 73 rests on one clean layer token.

## Families probed over all lines of the three groups (and found elsewhere)
| Family | lane F lines found, fixed | other groups (FAMILIES-OTHER-F.json) |
|---|---|---|
| false "scan not held" waiver where the PDF is held | 1 (us-5c:0231) | us-12c:0266, us-3c-2d:0191 |
| quote_mode ocr_corrected + image on a quote equal to the layer | 5 (us-5c:0044, 0045; us-6c:0066, 0067, 0103) | us-1c:0281 |
| badge template sentence on an arms line | 2 (us-6c:0248, 0251) | 0 |
| "N companies present." (the table never says present) | 12 + the gloss of us-5c:0017 | 0 |
| killed {total} where the quote prints "enlisted men killed" | 1 (us-5c:0194) | 0 by the rule's pattern; second reader names us-art-corps:0198, 0203, 0207, 0209 |
| as_of_basis context = a circular's date | 1 (us-6c:0160) | us-1c:0067, 0068, 0158 |
| halftone blot cell not said in the note (p. 185-186 of the return; p. 180; p. 668) | 5 defects + us-cav:0153, 0133, 0135 + us-6c:0120, 0122, 0194, 0195 | us-art-reserve-horse:0106, 0107 |
| row on p. 180 cited with a p. 179 quote and image | 2 (us-5c:0139, 0152) | 0 (the other Fifth Corps rows are on p. 179) |
| table/arrival sentence missing on PA-table cavalry rows (start before arrival) | 5 (us-cav:0259-0262, 0264) | not probed |
| zero loss from a missing return row, against a held text | us-6c:0176 fixed; us-6c:0167-0175, 0177 kept: the brigade total adds without them and no held text of the group names a loss for them | not probed |

## Rules (all error, waivable, in RULE_CODES; enforced on the three groups only)
WAIVER_SCAN_HELD (snapshot hits 1, after 0), QUOTE_MODE_NO_CORRECTION (5, 0), NOTE_BADGE_TEMPLATE_OFF_FIELD (2, 0), DETAIL_COMPANIES_PRESENT (12, 0), KIND_TOTAL_WITH_RANK (1, 0), AS_OF_CONTEXT_CIRCULAR (1, 0). Outside us-5c, us-6c and us-cav the rules are warnings in effect: they read no line (ENFORCED_GROUPS); the probe finds 6 lines there (list above): the coordinator promotes the rules by setting `ENFORCE_ALL = True` in `tools/bt/kit_evidence_fp1f.py` once those lines are fixed.

## Method, and what was read
Every second-reader claim was checked against the held text at the stated offset; the scan was viewed for: OR27-1 p. 180 (rows of us-5c:0139, 0152), p. 600 (4 and 5 o'clock, 7 a.m. 2 July), p. 673 (dateline of Russell; Upton's sentence), pp. 185-186 (the blot cells, 300 dpi crops, 2x), p. 161 (Tilton/Sweitzer columns, Guiney, Ayres) at 100 dpi, Judson p. 24, PA-GB-1914-v2 p. 1135, and the re-cut crop of us-cav:0075. Where a verification row says "second reader's scan reading", the scan was not re-viewed by lane F (p. 629, 638, 649, 668, 1102 and others). The text layer was read for every quoted sentence; the checker's NOTE_QUOTE_UNPRINTED re-matches every quotation of a note against the sources.
