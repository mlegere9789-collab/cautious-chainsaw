# FP4 fix lane C1 (us-1c): applied

Input: fp4/fix/IDS-C1.json: 5 confirmed defects, 14 confirmed borderline lines, 0 unreadable (rulings in fp4/second/s??.verdicts.jsonl, first readings in fp4/verdicts/b???.jsonl). Lane C1 owns the evidence file of us-1c alone; the page lane PG3 also read the printed page of 67 us-1c lines (all in lane C1's 180 page lines; the values were compared at the merge). Record: this file, `CHANGED-IDS-C1.json` (225 lines changed: 19 of the lane's list and 206 family lines), `APPLIED-C1-VERIFY.jsonl` (225 rows, one per changed id, each written after the final line was re-read), `APPLIED-C1-KEPT.jsonl`, `FAMILIES-OTHER-C1.json`, `UNREADABLE-C1.json`. Decisions: DEC-FP4C1-NAMETOKENS, -SCANNOTE, -PAGES, -DITTO, -CROSSING, -STAFFTIER, -KEPT, -RULES (decision_log.md). Rule module `tools/bt/kit_evidence_fp2c1.py`, tests `tests/governance/test_kit_evidence_fp2c1.py`, fixture `tests/governance/fixtures/fp2c1_defect_lines.json`.

## Found / fixed / kept / unreadable
| Class | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defects | 5 (us-1c:0003, 0084, 0474, 0486, 0759) | 5 | 0 | 0 |
| confirmed borderline | 14 (0013, 0155, 0209, 0277, 0287, 0482, 0511, 0605, 0606, 0623, 0633, 0670, 0754, 0791) | 14 (each changed in the second reader's form or in the alternative that it names) | tier of 0623, the layer's quote of 0482 and 0759, option (a) of 0277: reason in APPLIED-C1-KEPT.jsonl | 0 |
| unreadable | 0 | 0 | 0 | 0 |

## Families (probed over every line of us-1c; hits in other groups are in FAMILIES-OTHER-C1.json)
| Family | Found | Fixed | Kept | Note |
|---|---|---|---|---|
| printed_page null although the scan is held (DEC-FP4C1-PAGES) | 180 lines of 18 volumes | 180 (172 by folio or roll marker, 8 inside the lane's own ids) | 0 | 82 distinct scan pages: every running head read in the text layer and checked against the neighbouring heads; 23 pages opened on the image (every fifth page, the chapter-opening leaves without a folio, the leaves with a damaged head): 229, 109, 125, 289, 268, 287, 302, 166, 174, 467, 539, 554, 572, 22, 418, 102, 110, 152, 680, 22, 101 agree; chapter-opening leaves of Dawes (pp. 164 and 185) carry the folio of the neighbours (DEC-QC27C-CHAPTERPAGE) |
| damaged quote, silent note: the brackets and hyphens of the staff lists of OR27-1 pp. 256 and 308, the rank 'Gten.'/'Gren.' | 0002, 0003, 0014, 0538, 0539, 0604-0614, 0623-0629 (24 lines) | 24 | 0 | each note names the layer's word and the scan's with a 300 dpi note reading (fp4c1-or27p1-*.png) |
| rank cell is a ditto, note says 'prints him as' (DEC-FP4C1-DITTO) | 32 lines of the roll of the 11th and 90th Pennsylvania | 32 | 0 | value.note: 'the rank cell prints a ditto, given as [X] in the quote'; 0790, 0791, 0819, 0820 also in the note |
| bare image block with a name, ordinal or digit corrected (DEC-FP4C1-NAMETOKENS) | 17 lines of OR27-1 pp. 155, 156, 188, 244, 261 | 9 with image_read (0003, 0013, 0022, 0039, 0042, 0073, 0128, 0317, 0486), 7 with a note and a 300 dpi note reading (0069, 0072, 0096, 0097, 0127, 0130, 0132: image_read refuses a word that the line does not state) | 0061/0062 (a joined word), 0080/0081 ('CoL' for 'Col.'), 0131 (command.ing), 0152 (300 dpi record exists), 0696, 0699 (plain mode declared) change no name, digit or ordinal token | |
| state that the passage ends by an undated event (0605) | 0605, 0622 | 2 | 0 | note: the release or the end of the occupation is not dated; as_of is the battle window |
| row label of another row (0209) | 0209, 0210 | 2 | 0 | note says whose label the quote opens with |
| share 'all' for a bayonet charge | 0754 | 1 (share null) | 0 | no other line of the 26 groups |
| source caveat dropped / conflict member (0287, 0277) | 2 | 2 | 0 | see APPLIED-C1-KEPT.jsonl |
| 'scan not held' waivers where the scan is held | 5 lines read (0065, 0700, 0771, 0773, 0774) | 0 | 5 true: the volumes are not held | |
| OR27-1 p. 450 killed 31 vs 21 (reader b008) | 0 lines of us-1c cite the page | 0 | 0 | four lines of us-2c-2d3d cite it (0206, 0207, 0301, 0361): listed in FAMILIES-OTHER-C1.json |
| 'July 3' for 'July 2' (Lockwood), I./J. initials, 'evening' for 'afternoon' | probed by the existing rules (NOTE_DAYTOKEN_MISREAD, NOTE_TIME_OF_DAY_UNPRINTED, NAME_TOKEN_MISREAD) and by FP4C1_BRACKET_MISREAD_SILENT | no new hit in us-1c | | |

## New rules (tools/bt/kit_evidence_fp2c1.py)
FP4C1_PAGE_NULL_SCAN_HELD (180 hits before, 0 now), FP4C1_RANK_ABBR_LAYER_SILENT (3 -> 0), FP4C1_DITTO_PRINTED_AS_RANK (32 -> 0), FP4C1_LABEL_OF_OTHER_ROW (2 -> 0), FP4C1_SHARE_ALL_BAYONET_CHARGE (1 -> 0), FP4C1_FALSE_SENTENCE (5 sentences, 0 now) at error with 0 hits in the 26 groups; FP4C1_BRACKET_MISREAD_SILENT (20 -> 0 in us-1c) at warning: cs-cav:0236-0238 and cs-rodes:0210 hold a hit (FAMILIES-OTHER-C1.json).

## Process notes
- image_read (kit_imageread_make.py) is refused for a token that the line does not state; the readings of such tokens are note_readings of digit-scan-record.json with the 300 dpi crop (fp4c1-*.png), as DEC-FP2Q-NAMEQUOTE and DEC-FP3V-SCANREAD provide.
- The positions of words in the text layer of the OR27 volumes are not those of the page (a bounding-box search put a quote 300 px off): every crop box was set by eye and every crop opened before it was entered.
- An unrounded run of the strict checker on us-1c takes about four minutes while other lanes run: the final runs were made on the merged tree.
