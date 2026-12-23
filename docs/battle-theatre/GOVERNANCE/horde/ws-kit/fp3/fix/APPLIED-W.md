# FP3 fixes, lane W (groups us-2c-1d, us-3c-1d): applied

Ids: 43 of `fp3/fix/IDS-W.json` (12 confirmed_defect, 29 confirmed_borderline, 2 unreadable). Record: this file, `APPLIED-W-VERIFY.jsonl` (77 re-read rows, one per changed line), `CHANGED-IDS-W.json` (77 changed lines against origin bce5329c: 33 in us-2c-1d, 44 in us-3c-1d; no line added or deleted), `UNREADABLE-W.json`, `FAMILIES-OTHER-W.json`, the rules of `tools/bt/kit_evidence_fp2w.py`, the fixture `tests/governance/fixtures/fp2w_defect_lines.json`, the test `tests/governance/test_kit_evidence_fp2w.py`, decisions DEC-FP3W-NAMEQUOTE, -SPLITTOKEN, -ARMSDATE, -SUPERSEDE, -MOMENT, -SPANS, -BLOTCELLS, -SCANNOTHELD.

## Result (the ids of IDS-W.json)
| the second readers' ruling | ids | corrected | kept as they were | unreadable (gap declared) |
|---|---|---|---|---|
| confirmed_defect | 12 | 12 | 0 | 0 |
| confirmed_borderline | 29 | 29 | 0 | 0 |
| unreadable | 2 | 1 (us-3c-1d:0391: note says the scan is not held) | 1 (us-3c-1d:0393: the open gap it already carried) | 2 |

Defects: us-2c-1d:0154 (a 1900 volume: the title page prints 1902), 0331 (July 1864, not June: Mulholland p. 279 prints 11 July and two weeks), 0336 (the day 18 January read on the scan, the layer's '1 8th'; 'give no day' deleted), 0386 (supersession of another printed fact removed), 0451 (false OCR sentence deleted, Bailey, the newspaper's date named as the upper bound), 0471 (the printed dash, printed_page_end 377); us-3c-1d:0084 (tier inferred), 0226 (the regiment and company from Stevens, not from the report heading), 0227 (2 to 3 July, 'no loss of the 3d' dropped), 0326 (Berdan read on the scan, no day printed), 0433 (the address of 11 September 1889, p. 356), 0435 (p. 352).
Borderline: every proposed correction was source-verified and taken (the one judgement call, us-2c-1d:0379/0380, is carried as a conflict set: DEC-FP3W-ARMSDATE).

## Families probed over all lines of the two groups (and of the 26 groups for the rules)
| family | hits in the two groups | fixed | note |
|---|---|---|---|
| layer misprint of a name or rank word that the value states, kept in the quote (FP3W_NAME_QUOTE_LAYER) | 15 lines (us-2c-1d:0041, 0051, 0188, 0217; us-3c-1d:0023, 0055, 0056, 0157, 0158, 0173, 0177, 0198, 0225, 0259, 0326) | 15, each with an image_read (300 dpi crop, entry in digit-scan-record.json, crop viewed after the write) | us-2c-1d:0215, 0216, 0218 share 0217's quote but do not state George W.: the layer stays, the note names the scan's word; 11 probe hits in other groups (FAMILIES-OTHER-W.json) |
| a figure split by the layer in a quote (FP3W_SPLIT_DIGIT_TOKEN) | 2 (us-2c-1d:0336, 0337) | 2 | the quote is cut at the page break, the p. 32 part is an anchor |
| smeared cells of the casualty-return rows not named (DEC-QC23-BLOTCELL) | 20 (pp. 175, 177, 178) | 20 | read on the 300 dpi renders of pdf 199, 201, 202; every row and column sum computed from the stored rows |
| waiver 'day printed only in the sentence that names the three days' (FP3W_FALSE_SENTENCE) | 3 (us-2c-1d:0158, 0235, 0460) | 3 | the address prints the 2d beside the quote and the 3d assault |
| 'a 1900 volume' | 1 (us-2c-1d:0154) | 1 | sources.json NY-GB-1900-v2 title and cite say 1900 for vol. 2: listed for the coordinator |
| a supersession that drops another printed fact (FP3W_SUPERSEDE_OTHER_EVENT) | 1 (us-2c-1d:0386) | 1 | cs-anderson:0230 in another group, unread |
| 'took into action' / 'engaged' with an ASOF_REPORT_DAY waiver | 2 (us-2c-1d:0149, 0470) | 1 (0149: Kelly dates the going in to 2 July); 0470 kept (inscription naming both days) | four more in other groups read and kept |
| notes that say no day is printed where the quote prints one | 2 true hits (us-2c-1d:0336, 0337) | 2 | us-2c-1d:0377 and us-3c-1d:0304 speak of the count, not the quote: true |
| 'scan not held' waivers, 'July 3' for Lockwood's 'July 2', 'evening' for 'afternoon', documented tier without a unit name, as_of wider than the unit's own report, I./J. initials, OR27-1 p. 450 killed count 21 against the layer's 31 | 0 | 0 | the existing rules (SCAN_HELD_*, TIER_UNIT, ONEDAY_REPORT_WIDE) have no hit; no Lockwood line, no printed_page 450, no line near the Curtis report in the two groups |

## Method
Each claim of a second reader was checked in the held text (kit_evidence_lib find, the libraries under tmp/) and every digit, ordinal, day, name letter or heading that decides a claim was read on a render of the scan: OR27-1 pdf 181, 183, 184, 199, 201, 202, 212, 213, 214, 400, 401, 405, 538, 540, 545; Final Report on the Battlefield of Gettysburg vol. II pdf 10 and 448; Stewart pdf 53 and 175; Mulholland pdf 380 and 381; Smith pdf 26; Child pdf 637; Pennsylvania at Gettysburg vol. 4 pdf 711. Crops are cut from the located words of the page and viewed before and after the write. After the edits both checkers (plain with --coverage --require-complete, and --strict) exit 0 on the scratch copy of each group, and the live files were replaced from the copies; the checks were repeated on the merged tree (final report).

## Open (named, not hidden)
- us-3c-1d:0391, 0393: scan of Craft not held (UNREADABLE-W.json).
- Return rows of OR27-1 pp. 173-183 in other groups were not probed for smeared cells (a scan is needed).
- The Stevens pages 233, 303, 514 cited in us-3c-1d:0226 are the second reader's (the held text has no page model for that volume).
- us-2c-1d:0177: p. 707 of Pennsylvania at Gettysburg vol. 2 is unreadable in the held scan (colour bands), as the two readers found.
