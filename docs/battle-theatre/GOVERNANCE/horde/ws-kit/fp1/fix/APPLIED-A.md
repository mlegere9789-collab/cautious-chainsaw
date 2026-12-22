# FP1 fix lane A (group us-1c): applied

Input: fp1/confirmed.json for group us-1c: 82 confirmed defects, 65 confirmed borderline lines, 1 unreadable (us-1c:0401). Every defect was checked by the lane against the held text and, where a digit, a name letter, a day or a heading decides the claim, on the scan at 300 dpi (OR27-1 pp. 151, 153, 156, 173, 174, 187, 251, 265, 334; NY at Gettysburg vol. 1 p. 12 and vol. 2 pp. 722, 723, 729; Cook pp. 22 and 155; Dawes p. 14 and the letter of 9 July; BL-3 p. 142). Where the second reader's claim rests on a scan page that the lane did not re-render, the row in APPLIED-A-VERIFY.jsonl says so ("second reader's scan reading"; the quotation is then re-matched in the held text). Decisions: DEC-FP1A-LABELROW, -4JULY, -NAMELETTER, -CROPS, -DAYPRINTED, -SCANHELD, -FRAGMENT, -KILLEDROW, -LISTDAY, -WRONGUNIT, -BLFOLIO, -LAYERDAYHEAD, -SUPERSEDE, -UNREAD (decision_log.md); section 'FP1 fixes, lane A' of QC-SWEEP-4-LOG.md.

## Counts
| | found | fixed | kept as is | unreadable |
|---|---|---|---|---|
| confirmed_defect | 82 | 82 (us-1c:0760 withdrawn) | 0 | 0 |
| confirmed_borderline | 65 | 65 (some by a note instead of the second reader's larger change, see below) | 0 | 0 |
| unreadable | 1 | 0 | us-1c:0401 | 1 |
| siblings of the same families | 6 | 6 (us-1c:0074, 0098, 0099, 0252, 0316, 0442) | | |

Changed lines: 153 (CHANGED-IDS-A.json); verify rows: 154 (APPLIED-A-VERIFY.jsonl: one per changed id and one for us-1c:0401).

## Families (probed over all 886 lines of the group; hits in other groups are in FAMILIES-OTHER-A.json)
| family | hits in us-1c | fixed | other groups |
|---|---|---|---|
| officer list line whose span is wider than the day a held text of the man's regiment prints (Russell, Baldwin, Corbin, Brankstone, Johnston, Mace, Taylor, Van Dusen, Schenck, McAssy, Gordon, Lawton, Hamilton, Grace) | 14 | 14 | not probed outside us-1c |
| 'scan not held' where a PDF is held | 1 (us-1c:0407) | 1 | 4 (us-12c:0266, us-2c-2d3d:0432, us-3c-2d:0191, us-5c:0231) |
| value.note that ends with ';' | 3 | 3 | 0 |
| label_read of several corps | 3 | 3 | 0 |
| killed-officer row with the 'service after 3 July' template | 1 | 1 | 0 |
| 'old smooth-bore rifles replaced' (the men's home arms) | 2 (0255, 0722) | 2 | 0 |
| consolidation of the 94th/105th New York dated 19 March (the history prints 17 March) | 2 (0252, 0269) | 2 | 0 |
| Vautier 'at Camp Moore' for the muskets of 15 October | 2 (0503, 0692) | 2 | |
| 'evening' not printed (Dawes, Warren, Bates) | 4 (0277, 0278, 0498, 0711) | 4 | |
| page cited for the neighbour of the passage (p. 346 for 347; p. 351 for 352; p. 37-38 for 38; p. 764-765 for 764; pdf 215 for 216) | 8 | 8 | |

## What was not done as the second reader proposed (and why)
- us-1c:0827 and 0858: the roll-read file that holds the row (bates3-90pa.txt, wis1886-7wi.txt) is hashed by its source line; the omitted term figure '3' and the abbreviation "Cross'ng" are said in the note, the quote is unchanged.
- us-1c:0127, 0128: the dagger footnote is anchored; the 13th->12th correction was not re-made as image_read (the page prints 12th, read on the scan; the line's ocr_corrected mode at 150 dpi stays).
- us-1c:0241: the as_of_basis item cites the second letter's heading (the first heading's layer token 'gth' cannot be a basis text); the note says what the scan prints (DEC-FP1A-LAYERDAYHEAD).
- us-1c:0766: the quote 'twentyfirst' stays the layer's; its note names the layer's word and what the scan prints.
- us-1c:0352 and 0386 (Vermont roster): narrowed to 3 July on the layer's digit, the roster's scan not held, as the second reader proposed; flagged in the notes.
- us-1c:0496 carries a reasoned waiver of ASOF_NOTE_DAY_UNPROVEN: the page's day 'July 1st' is another corps' diary and the year of the running head cannot be a basis context.

## Rules and tests
`tools/bt/kit_evidence_fp1a.py` (LABEL_READ_MULTI_ROW, VALUE_NOTE_FRAGMENT, KILLED_ROW_SERVICE_AFTER: errors; SCAN_HELD_CLAIMED_UNHELD: warning in lane A, its 4 hits stand in groups lane A does not own, the coordinator promotes it), wired in kit_evidence_check.py, kit_evidence_lib.py (ERRORS), kit_evidence_rules.py (RULE_CODES, ADVISORY) and kit_evidence_selftest.py (fp1a_tests, 5 checks); tests `tests/governance/test_kit_evidence_fp1a.py` (7 tests), fixture `tests/governance/fixtures/fp1a_defect_lines.json` (10 lines as origin/main-2hmypf held them). At the snapshot the three error rules found 7 lines (0138, 0139, 0140, 0316, 0467, 0550, 0821), 0 after; no waiver is needed.

## Shared files touched (merged by key before the push)
digit-scan-record.json (entries us-1c:0076, 0098-0101, 0269, 0407; page of 0266), qc26/CROPTOKENS.json (4 crop shas), library/statevol_index.json (BL3 anchors 638023 -> 142, 645095 -> 143), digit-reads/ crops (us-1c-0076, 0098-0101, 0269, 0407), kit_evidence_lib.py, kit_evidence_check.py, kit_evidence_rules.py, kit_evidence_selftest.py, decision_log.md, QC-SWEEP-4-LOG.md.
