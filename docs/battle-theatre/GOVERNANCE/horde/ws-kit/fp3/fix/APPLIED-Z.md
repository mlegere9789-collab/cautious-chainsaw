# FP3 fix lane Z (us-cav, us-5c, us-11c, us-6c, us-art-corps, us-art-reserve-horse): applied

Input: fp3/fix/IDS-Z.json (15 confirmed defects, 20 confirmed borderline lines, 2 unreadable), the rulings in fp3/second/s??.verdicts.jsonl and the first readings in fp3/verdicts/b???.jsonl. Record: this file, `CHANGED-IDS-Z.json` (110 lines changed: us-cav 28, us-5c 22, us-11c 21, us-6c 20, us-art-corps 11, us-art-reserve-horse 8), `APPLIED-Z-VERIFY.jsonl` (110 rows, one per changed id, all re-read after the edit), `UNREADABLE-Z.json`, `FAMILIES-OTHER-Z.json`. Decisions: DEC-FP3Z-DEDICATION, -PAGES, -FAIRFIELD, -AGGREGATE, -QUOTES, -TIERS, -UNREADABLE. Rules: tools/bt/kit_evidence_fp2z.py.

## Found / fixed / kept / unreadable
| Class | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defects | 15 | 15 | 0 | 0 |
| confirmed borderline | 20 | 20 | 0 | 0 |
| unreadable | 2 | 0 | 0 | 2 (us-11c:0276, us-cav:0283: the scan of Howard's Autobiography and of the Vermont roster is not held) |

The defects: us-11c:0111, 0179, 0213, 0215; us-5c:0229, 0236, 0251, 0287; us-6c:0247; us-art-corps:0203, 0251; us-cav:0128, 0150, 0245, 0278. The borderline lines: us-11c:0169, 0207; us-5c:0113, 0134, 0186, 0249, 0278; us-6c:0100, 0103, 0188, 0211, 0289; us-art-corps:0371; us-art-reserve-horse:0234, 0289; us-cav:0076, 0199, 0206, 0284, 0286. Where a second reader's proposed correction was not the one applied: us-art-corps:0203 and 0251 (tier inferred, the reader's first option), us-11c:0169 (inferred), us-6c:0289 (inferred), us-cav:0206 (the reader's second option: value.printed cut to the words of the quote, because a quote of a declared source cannot cross a running head), us-cav:0284 (the span ends on 1 September, the day the page prints 'about the 1st of September', not 31 August), us-5c:0150 (named as a sibling of the blot cells by the second reader of us-5c:0134 but it is the Pennsylvania Reserves' Third Brigade total, whose cells are not blots: not changed).

## What each claim was checked against
Every second-reader claim was read against the source before the edit: the held text layer by offset, and a crop of the scan at 300 dpi (600 dpi for the one cell of us-6c:0188) for every digit, name letter, heading, footnote and margin note that decides a claim: NY at Gettysburg vol. 2 leaves 496 and 500 (pp. 912, 917); OR27-1 pp. 152 (aggregate of the Sixth Corps), 162, 163 (Collier), 166 (Jones), 179 and 180 (blotted cells), 185 (Fairfield footnote), 899 (Schenkl and Hotchkiss); Pennsylvania at Gettysburg vol. 2 p. 1148 ('Seventeeth'); Crowninshield pp. 125 (margin note) and 462; the Fifth Massachusetts Battery p. 5; the Ohio dedication volume pp. 9 and 11. Twelve crops are kept in digit-reads (fp3z-*.png, us-6c-0100.png, us-cav-0076.png re-cut) and recorded in digit-scan-record.json (note_readings fp3z-*, the entry of us-6c:0100, the new crop hash of us-cav:0076). The second readers' reading was confirmed in every case; two claims were refined: us-6c:0188 (the aggregate 15,513 stands; the first reader's 15,518 is not supported, and the aggregate column of the block does not close on its printed total, which the note now says) and us-5c:0150 (above).

## Families (probe over every line of the six groups; other groups in FAMILIES-OTHER-Z.json)
| Family | Found | Fixed | Other groups |
|---|---|---|---|
| note says a sketch was 'read at' or 'written for' the dedication (+ the oration/sketch mix-up of us-5c:0236) | 5 (us-11c:0111, 0215, 0216; us-art-corps:0275; us-5c:0236) | 5 | 0 |
| printed_page null although the scan of the source is held | 56 (us-cav 19, us-5c 10, us-11c 14, us-art-corps 6, us-art-reserve-horse 7) | 56 | 631 lines (listed, not edited) |
| 'twelve years after the war' (Rodenbough 1875) | 2 (us-cav:0278, 0279) | 2 | 0 |
| totals of the cavalry return that include the 6th United States at Fairfield | 3 (us-cav:0149, 0150, 0173) | 3 | 0 |
| blotted cells not said (sibling rows) | 3 (us-5c:0114, 0135, 0138) + the two named | 5 | 0 |
| 'checked against the columns of the printed totals' on the Sixth Corps rows of the abstracts | 12 (us-6c:0178-0189) | 12 | 0 |
| Toombs badge lines whose as_of opens on 1 June | 4 (us-6c:0211-0214) | 4 | 1 (us-12c:0210, fixed by lane X2) |
| name letter II. kept in a quote for the H. of the stated name | 1 (us-6c:0100) | 1 | 0 |
| crop narrower than its quote | 1 (us-cav:0076) of 33 locatable; 16 not locatable | 1 | not probed |
| empty quotation marks in a waiver | 1 (us-5c:0186) | 1 | 0 |
| note says the quote prints 'killed' | 1 (us-art-corps:0203) | 1 | 0 |
| type_id null where the print names the type | 1 (us-art-corps:0298, sibling of 0371) | 1 | not probed |
| OR27-1 p. 450 killed count 21 (the layer prints 31) | 0 lines in the six groups cite that page | 0 | us-2c-2d3d:0206, 0207, 0301, 0361 cite it; 0301 already carries 21 |
| false 'scan not held' waivers, 'evening' for 'afternoon', 'July 3' for Lockwood's 'July 2' (us-12c only), 'documented' with no unit name, as_of wider than the report, dpi and page errors | probed by the existing rules (WAIVER_SCAN_HELD, TIME_OF_DAY_NOTE_VS_BASIS, TIER_UNIT, ASOF_WIDE, NOTE_DPI_RECORD, PAGE_RANGE): 0 hits after the edits | - | - |

## Rules (tools/bt/kit_evidence_fp2z.py)
- New at error, 0 hits in the 26 groups: FP2Z_DEDICATION_READ, FP2Z_EMPTY_QUOTED_WAIVER, FP2Z_NOTE_QUOTE_PRINTS_KILLED, FP2Z_BADGE_ASOF_START, FP2Z_TOTAL_FAIRFIELD_CAVEAT, FP2Z_NAME_LETTER_QUOTE, FP2Z_PAGE_NULL_SCAN_HELD (the ten (group, source) pairs of HELD_PAGE_SOURCES), FP2Z_FALSE_SENTENCE (14 sentences).
- FP2Z_BADGE_ASOF_START was written at warning because us-12c:0210 (another lane's group) held a hit; lane X2 fixed that line in the same way and landed first, the probe of the merged tree found 0 hits, so the rule stands at error (FP2Z_WARNING_CODES is empty, no entry in RU.ADVISORY).
- Each rule fires on its pre-fix line (tests/governance/fixtures/fp2z_defect_lines.json, 20 lines: 7 rule lines and 13 false-sentence lines taken from origin/main-2hmypf bce5329c); tests/governance/test_kit_evidence_fp2z.py (7 tests) and the selftest check function fp2z_tests.

## What the checker caught in the first versions of the edits
The scope text of the Fairfield totals (CLAIM_TOKENS_IN_SUPPORT: waived with the reason that the footnote stands outside the quoted row label), a sentence pasted twice (us-cav:0286), a quote that cannot cross a running head of a declared source (us-cav:0206), a stale waiver (us-art-reserve-horse:0234, us-art-corps:0251), the as_of endpoint of the Toombs lines (5 June: waived with the title page), a bare ordinal day without a month context (us-art-corps:0251: the two sentences are anchors instead), a note without a closing mark (us-6c:0100), a crop and a record that did not yet exist when the first check ran (us-6c:0100, NOTE_DPI_RECORD of us-6c:0188).

## Not done / open
- us-11c:0276 and us-cav:0283 stay unreadable (no scan held).
- The digits of us-cav:0278-0280 (225, 68, 73 and the day) rest on the text layer only.
- 16 image_read crops of the six groups could not be compared with the bounding boxes of the scan (their last words are not found by the text layer of the page); they were not enumerated.
- 631 lines of other groups carry a null printed_page on a held scan (FAMILIES-OTHER-Z.json).

## Checks (committed merged trees; origin/main-2hmypf with lanes T, U, W, X2, Y, AA merged into lane Z)
- The six groups one at a time under `kit_evidence_check.py <group> --coverage --require-complete` (plain) and under `--strict --coverage --require-complete`: all exit 0, 0 errors, 0 open (unit, field) pairs. Plain: 12 runs before the last merges (trees 4f4a30b9 and 2cf7add0) and again 6 runs on the pushed tree e0e41e46; strict: 6 runs on 4f4a30b9, 6 on 5900f305 (lanes T, U, W, X2) and 6 on c8ab9478 (lanes Y and AA); the merge that followed (a7b92535: lane U's crop-token table entries and merge commits) touched no rule.
- `kit_evidence_selftest.py` on c8ab9478: 567 checks, 0 failed (fp2z_tests: 8 checks). `check_governance.py` on e0e41e46: exit 0.
- `pytest tests/governance/test_kit_evidence_*.py`, one file at a time, on e0e41e46: 52 files, every file exit 0.
- Pushed to origin main-2hmypf (e0e41e46); `git ls-tree -r --name-only origin/main-2hmypf | wc -l` = 25,823.
