# FP2 fix lane S (cs-anderson, cs-art-1c, cs-art-2c, cs-art-3c, cs-cav, cs-early, cs-heth, cs-hood, cs-johnson, cs-mclaws, cs-pender, cs-pickett, cs-rodes): applied

Input: fp2/confirmed.json restricted to the thirteen groups: 37 confirmed defects, 44 confirmed borderline lines, 2 unreadable; plus the ids of the groups in fp1/fix/FAMILIES-OTHER-B..H.json. Record: this file, `CHANGED-IDS-S.json` (189 lines changed, 1 withdrawn), `APPLIED-S-VERIFY.jsonl` (190 rows, one per changed id), `UNREADABLE-S.json`, `FAMILIES-OTHER-S.json`. Decisions: DEC-FP2S-EARLYPAGES, -WITHDRAWN, -CONFLICTKEYS, -OFFICER, -COMBINED, -SECONDREADER-CHECKED, -KEPT, -UNREADABLE, -RULES (decision_log.md). Rule module `tools/bt/kit_evidence_fp2s.py`, tests `tests/governance/test_kit_evidence_fp2s.py`, fixture `tests/governance/fixtures/fp2s_defect_lines.json`.

## Found / fixed / kept / unreadable
| Class | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defects | 37 | 37 (cs-hood:0133 withdrawn) | 0 | 0 |
| confirmed borderline | 44 | 44 | 0 (the Darkesville span and the 'men' convention are kept as declared, with the note corrected: DEC-FP2S-KEPT) | 0 |
| unreadable | 2 | 0 | 0 | 2 (cs-art-1c:0122, 0126: no scan of OR-25-1 is held) |

## Families (probe over every line of the thirteen groups; other groups in FAMILIES-OTHER-S.json)
| Family | Found | Fixed | Other groups |
|---|---|---|---|
| Early 4-11 June: false waiver page (p. 236 to p. 238) on the shoe lines | 17 | 17 | 0 |
| Early 4-11 June: small-arms, shoe and bayonet lines without the 10 June anchor and sentence | 51 (cs-early 0136-0208) | 51 | 0 |
| note points at 'the gap line' | 33 (cs-pender 17, cs-early 16) | 33 | 0 |
| Rodes' Darkesville shoe statement: arrival after 14 July, 12 June belongs to the one-fourth clause | 23 (cs-rodes 0221-0265 odd) | 23 | 0 |
| FIELD RETURN FOR JULY 20 heading sentence (optional template of FP1 G/H) | 24 (cs-rodes 4, cs-mclaws 8, cs-hood 4, cs-johnson 4, cs-pickett 4) | 24 | 0 |
| Alexander table: 'the page adds' (sentence is on p. 369) | 4 (cs-anderson 2, cs-early 2) | 4 | 0 |
| boilerplate 'it is read from the report heading or the surrounding passage' that names no passage | 4 (cs-anderson:0166, cs-cav:0223, cs-hood:0137, cs-pender:0013) | 4 | 0 |
| 'The quote prints the surname' where it does not | 1 (cs-cav:0168) | 1 | 1 (us-2c-2d3d:0188) |
| template sentence 'are the span the statement describes' on statements that describe none | 7 (cs-cav 1, cs-heth 1, cs-hood 1, cs-johnson 4) | 7 | 0 |
| NOTE_HEADING_OF_PART, SAME_FIGURE_TWO_UNITS, DAMAGED_QUOTE_NOTE_SILENT, COMBINED_KINDS_UNPRINTED hits | 2 + 2 + 2 + 1 | 7 | 0 |
| false 'scan not held' waivers, 'evening' for 'afternoon', 'July 3' for Lockwood's 'July 2' (us-12c only), 'documented' with no unit name, as_of wider than the report, 'no day printed' where a day is printed, dpi and page errors, I./J. name letters | probed by script and by the rules (WAIVER_SCAN_HELD, TIME_OF_DAY_NOTE_VS_BASIS, TIER_UNIT) | 0 further hits in the thirteen groups | - |

## Method and what it caught
1. Each second-reader claim was checked against the source: the held text layer by `kit_evidence_lib.py find` and the offsets, and the 300 dpi scan for every digit, ordinal, day, name letter or heading that decides a claim (crops viewed: cs-art-1c:0017, cs-pickett:0056, cs-heth:0151, 0197, cs-hood:0084/0086 footnote, cs-hood:0152, cs-johnson:0019, cs-rodes:0086, the heading of the field return). Where the scan was the second reader's only and the layer agrees, the VERIFY row says so.
2. Edits were made on a scratch copy by line id (only the named members change), both checkers (plain, `--strict`) and `--coverage --require-complete` were run on the copy, the live file hash was checked and the file replaced.
3. What the checker caught in the first versions of the edits: a name claim in value.scope (cs-anderson:0093), a time of day the layer does not print (cs-anderson:0192), a repeated sentence (cs-anderson:0229), a day without a year in an anchor (cs-cav:0176), 'the whole period' on a one-day line (cs-cav:0231), a page cited for the wrong figure (cs-cav:0231), a claim in value.detail that no quote or anchor carries (cs-art-2c:0062, cs-rodes:0202), the unit numeral that the quote does not print (cs-art-2c:0062), a name word outside the pool of the line (cs-pickett:0056), stale waivers (cs-pickett:0055, cs-art-1c:0017), 'during the battle' on a one-day line (cs-hood:0149), a pointer 'the next line' (cs-johnson:0019); each repaired.
4. What the re-read of the landed lines caught: the sentence 'the return prints no other fight of this regiment' on cs-cav:0231 (a casualty return prints no fights; it now says what the held texts date), and the claim on cs-heth:0112 that Heth's division 'opened the battle' (the letter prints 'opened the ball'; the sentence now quotes it).

## Rules (tools/bt/kit_evidence_fp2s.py) and promotions
- New: FP2S_EARLY_PAGE_SPAN, FP2S_NOTE_GAP_LINE_POINTER, FP2S_COLONEL_RANK_WORD, FP2S_TABLE_CLAUSE_OFF_TABLE, FP2S_PAGE_NOT_GIVEN, FP2S_FIELD_RETURN_HEADING, FP2S_EARLY_SPAN_10_JUNE, FP2S_FALSE_SENTENCE (ten sentences): errors, 0 hits in the 26 groups, each fires on its pre-fix line (fixture of 18 lines). FP2S_SURNAME_NOT_IN_QUOTE: warning (FP2S_WARNING_CODES and RU.ADVISORY), hits in us-2c-2d3d:0188 and us-3c-1d:0326 (groups of other lanes).
- Promoted to error (no hit in the 26 groups, probed on the tree merged with lanes P and Q and again with lane R): FP1H_ALEXANDER_PAGE_ADDS, FP1H_EARLY_WAIVER_ONLY_DAY, SCAN_HELD_CLAIMED_UNHELD, SCAN_HELD_WAIVER_FALSE, TIME_OF_DAY_NOTE_VS_BASIS, FP1H_ORDINAL_LABEL_ND, LABEL_READ_ORDINAL, NOTE_LINE_POINTER, OCR_CORRECTED_IS_LAYER (DEC-FP2S-PROMOTED). Lane R promoted seven of these at the same time (DEC-FP2R-PROMOTE, taken over in the merge); the two that stand on lane S's promotion in the merged tree are FP1H_ALEXANDER_PAGE_ADDS (its hits stood in cs-anderson and cs-early) and NOTE_LINE_POINTER.
- Not promoted (hits in groups of lanes not yet landed; the thirteen groups hold none): BASIS_KIND_NOT_NAMED (us-2c-1d 4, us-2c-2d3d 1), COMBINED_KINDS_UNPRINTED (us-3c-2d 1), DAMAGED_QUOTE_NOTE_SILENT (us-art-corps 1, army-hq 3), DOC_HISTORY_YEAR_UNPRINTED (us-5c 1), NOTE_HEADING_OF_PART (us-cav 1, us-6c 1), SAME_FIGURE_TWO_UNITS (us-cav 2, us-6c 2), VALUE_PRINTED_LAYER_MISPRINT (us-art-corps 1), FP2S_SURNAME_NOT_IN_QUOTE (2); ENFORCE_ALL of kit_evidence_fp1f.py (2 WAIVER_SCAN_HELD hits: us-2c-2d3d:0262, 0269). Promotion: fp2/fix/promote_advisory.py of lane P for the codes of its list; FP2S_WARNING_CODES (kit_evidence_fp2s.py) and its ADVISORY entry by hand.

## Not done / open
- cs-art-1c:0122, 0126 stay unreadable until a scan of OR-25-1 p. 635 is held.
- The digits 1,932 and 613 of cs-anderson:0229 rest on the text layer only (no scan of the Alabama volume of Confederate Military History is held).
- The 'men' as enlisted convention (DEC-QC27B-VALUES) is a question for the owner; five lines of the lane keep their {enlisted} values (DEC-FP2S-KEPT).

## Process notes
- The scratchpad directory shared by the lanes held files of other lanes with the same names (ed.py, show.py): one of the lane's helper files was overwritten mid-run; the lane moved its helpers to a private directory. No evidence file was affected (every write was atomic with a hash check).
- A parallel run of the whole `tests/governance/test_kit_evidence_*.py` was killed by the memory limit of the shared machine; the files were then run one at a time.
