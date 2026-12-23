# FP2 fixes, lane Q (groups us-2c-1d, us-2c-2d3d, us-3c-1d, us-3c-2d): applied

Ids: 59 of `fp2/confirmed.json` in the four groups (27 confirmed_defect, 31 confirmed_borderline, 1 unreadable). Record: this file, `APPLIED-Q-VERIFY.jsonl` (119 rows: one re-read row per changed line, 116, and one row each for the kept us-2c-2d3d:0034 and 0035 and the unreadable 0565), `CHANGED-IDS-Q.json` (116 changed lines against origin 50236b68: 1 deleted, 1 new), `FAMILIES-OTHER-Q.json`, the rules of `tools/bt/kit_evidence_fp2q.py`, the fixture `tests/governance/fixtures/fp2q_defect_lines.json`, the test `tests/governance/test_kit_evidence_fp2q.py`, decisions DEC-FP2Q-WITHDRAW, -NAMEQUOTE, -TIERDAY, -DECLAREDBOUND, -SPLIT, -ADVISORY, -OPEN.

## Result (confirmed ids of the four groups)
| the second readers' ruling | ids | corrected | withdrawn | kept | unreadable (gap declared) |
|---|---|---|---|---|---|
| confirmed_defect | 27 | 26 | 1 (us-2c-1d:0071) | 0 | 0 |
| confirmed_borderline | 31 | 30 | 0 | 1 (us-2c-2d3d:0034) | 0 |
| unreadable | 1 | 0 | 0 | 0 | 1 (us-2c-2d3d:0565) |
| total | 59 | 56 | 1 | 1 | 1 |

The fixes by kind: notes that state what the source does not print or cite the wrong page, author or passage; day, tier or span read from the source; names or digits read on the 300 dpi scan (us-2c-1d:0203, 0211, 0283; us-3c-1d:0150, 0152, 0299; us-3c-2d:0049, and the notes that now state the layer's word and the scan's: us-2c-1d:0120, us-2c-2d3d:0572, us-3c-1d:0115); value or support of a documented line (us-3c-1d:0084, us-2c-2d3d:0342, 0341, 0343, 0516, 0513, 0566); crops re-cut (us-3c-1d:0171, 0172 and their siblings 0169, 0170); share words not printed (us-2c-2d3d:0432, us-3c-1d:0255, 0372); traceability (us-3c-1d:0442 and its seven siblings: derived_from lists the roster line).

Every borderline id was corrected except us-2c-2d3d:0034 (kept: the note names the layer's 'Brigcule' and the scan's 'Brigade'; image_read records digit, ordinal and name-token corrections and 'Brigade' is none of them) and its sibling 0035.

## Families probed over all lines of the four groups (and over the 26 for the rules)
| family | hits in the four groups | fixed | note |
|---|---|---|---|
| 140th Pennsylvania roster: the double dagger glossed 'captured or missing' (the key prints 'Captured at Gettysburg') | 27 (us-2c-1d:0350-0376) | 27 | rule FP2Q_KEY_CAPTURED_OR_MISSING |
| 140th roster lines on the span 1-3 July without the arrival sentence (the brigade 'did not arrive on the scene of action until the morning of July 2', Chapman R090 p. 396) | 13 + 0375 | 14 | |
| 'The quote does not print <name>' where the row prints the name damaged by the layer | 5 (us-2c-1d:0203, 0211; us-3c-1d:0150, 0152, 0326) | 5 | rule FP2Q_NAME_PRINTED_AND_DENIED; the other 4 hits of the template (0064, 0069, 0070, 0076 of us-2c-1d, us-3c-1d:0066, 0067, 0069, us-3c-2d:0068) are true (the quote does not hold the name) |
| 'The unit was not engaged on 1 July (below).' duplicate and the stale closing sentence of a one-day as_of | 5 (us-3c-1d:0166, 0171, 0172, 0176, 0179) | 5 | rule FP2Q_STALE_UNIT_SENTENCE |
| share word on a line whose note says no share is printed | 1 (us-2c-2d3d:0432) plus 0255, 0372 of us-3c-1d (read by the second readers) | 3 | rule FP2Q_SHARE_DENIED_BY_NOTE |
| advisory rules of the FP1 lanes (COMBINED_KINDS_UNPRINTED 4, DAMAGED_QUOTE_NOTE_SILENT 2, NOTE_LINE_POINTER 3, SAME_FIGURE_TWO_UNITS 3, NOTE_HEADING_OF_PART 1, DOC_HISTORY_YEAR_UNPRINTED 5) | 18 lines | 18 | the four groups hold no hit of any advisory rule |
| 'scan not held' where the volume is held (SCAN_HELD_CLAIMED_UNHELD, SCAN_HELD_WAIVER_FALSE) | 0 found in the groups after the earlier lanes (0432 and 3c-2d:0191 already read the scan) | 0 | 8 'no scan held' notes (us-2c-2d3d:0232, 0233, 0234, 0237, 0262, 0269, 0551, 0565; us-3c-1d:0393) name volumes that are not held (Massachusetts roster, Michigan roster, Ohio roster, Bates vol. 2, Seville, Craft) |
| 'evening' for 'afternoon' (9 notes with 'evening of 2 July') | 9 | 0 | read in context: the sources print 'evening' (MacDougall 'Thursday evening, July 2', Coons, Lochren, Reynolds); none false |
| Lockwood's 'July 3' for 'July 2' | 0 | 0 | no such line in the four groups |

## Method
Each claim of the second reader was checked in the held text (or27_find, the libraries under tmp/kit-*) and every digit, ordinal, day, name letter or heading that decides a claim was read on a render of the scan (crops under `digit-reads/`; the crop is cut from the located words of the page and viewed before use; `digit-scan-record.json` has the `lines` entries of the seven image_read lines and the re-cut crop of us-3c-1d:0169-0172, and 10 `note_readings` for the readings that notes state). Where the proposed correction was not possible or not taken: us-2c-2d3d:0572 as a name image_read is impossible ('Ian' for 'lan' is not a name token; the waiver cites the scan instead); us-2c-2d3d:0513 chose the 'But' reading for the 47 missing and kept alternative C open; us-3c-1d:0383 stands beside us-3c-1d:0470 (same sentence, same day 7 September 1862, same share).

## Open (named, not hidden)
- us-2c-2d3d:0565 (Seville p. 18, 'i8th of June'): scan not held, archive host refused; unreadable; the gap is declared and nothing is read in its place.
- 64 officer or commander lines of the four groups keep a bare image block (quote_mode ocr_corrected, no image_read): the second reader of us-2c-1d:0283 called it a population convention gap (301 lines in the 26 groups, `FAMILIES-OTHER-Q.json`); not corrected.
- 52 lines of the four groups carry the template 'are the span the statement describes' (FAMILIES-OTHER-D.json): read in a table, none found false, none re-read against its page.
- us-3c-1d:0442 and its seven siblings now list the roster line as derived_from; 0255 of us-2c-1d's Walker pages (213, 259) are those of the sibling line 0254 and were not re-read.
- The advisory rules are not promoted by lane Q (the other lanes land in parallel): see the final report.
