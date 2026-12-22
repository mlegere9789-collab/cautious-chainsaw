# QC-26 fixes, part B (days, tiers, values, conflict keys, the verify-after-fix pass): applied

Lane: the day, tier, value and conflict-key lines of the QC-26 readers (qc26/confirmed.json, the first-reader verdicts qc26/verdicts/b0?.jsonl, the second-reader rulings qc26/second/s?.verdicts.jsonl and s4.families.json, each verified against the held text or the scan before it was applied), the 103 changed lines that the QC-26 sample did not read, and three families a check can see. Part A (another lane, parallel) owns notes, page locators, crops, anchors, the Bigelow source index and the 'leaf N' locators; its lines were not touched except as a day, tier or value change needed. Decisions: DEC-QC26B-VERIFY, -LISTDAY, -DECLAREDBOUND, -OWNDAY, -ADDENDAFOOTNOTE, -NULLASOF, -ANCHORROW, -VALUES, -RETURNKEY2, -CHECKS (`decision_log.md`). Record: this file, `CHANGED-IDS-B.json` (79 lines in 19 groups), `APPLIED-B-VERIFY.jsonl` (one re-read per changed line), `VERIFY-UNREAD.jsonl` (the 103 lines), the fixture `tests/governance/fixtures/qc26b_defect_lines.json` (46 lines as HEAD held them), tools `tools/bt/kit_evidence_qc26b.py`, tests `tests/governance/test_kit_evidence_qc26b.py` (15 tests), 7 selftest checks.

## The protocol that this part used (QC-26: 10% of freshly fixed lines were still wrong)
Edit on a scratch copy; both checkers exit 0 on the copy (plain and --strict, --coverage --require-complete, one group at a time); the live hash is re-read before the replace; after the write every changed line is re-read against its source as a first reader would (a row of APPLIED-B-VERIFY.jsonl: id, what changed, passage, page or offset, what was checked, result); a mechanical pass compares every quotation of a note with the held texts. The re-read found three errors in this lane's own first drafts (cs-rodes:0283, cs-johnson:0117, cs-cav:0205), fixed before the commit.

## Task 1: the lines
| line(s) | finding | applied |
|---|---|---|
| us-2c-2d3d:0242 | Toombs p. 299 (scan read): Townsend fell 'in the height of the fight' of the repulse of 3 July; roster p. 305 Company C; Hill: Company C was not in the barn attack of the 2d | as_of 1863-07-03, inferred, note |
| us-2c-2d3d:0259 | Willson p. 390 prints 'July 4th' (text layer only; no scan held) | as_of 1863-07-04, inferred; the layer-only reading and the book's other sketches (3 July) said in the note |
| us-2c-2d3d:0562 | the narrative runs from 'next morning, Sunday, July 21' (p. 43) to the Ricketts passage (p. 44) | as_of 1861-07-21, inferred, as_of_basis with the year of the chapter |
| us-2c-2d3d:0318 | Fox 'second day' against the regiment's reports (part of the loss 3 July) | 2-3 July, inferred, ASOF_WIDE waiver, Fox's day quoted in the note |
| us-2c-2d3d:0254, 0270 | Wood: wounded 3 July, died 4 July, list-day convention; Jones: Hesser 'engagements of both days' | kept (no change of mine); crops are part A's |
| us-3c-2d:0193 | Marbaker pp. 8-11: camp near Fort Marcy after the 29th, exchange before the departure of 7 September | 1862-08-31/1862-09-07, inferred, declared start |
| us-3c-2d:0075, 0076 | 0076's note was a pasted double sentence | note rewritten (two spells in command), 0075 read, unchanged |
| cs-cav:0171, 0205 | 0171: 'next morning (22d)' to the battle, not 1-3 July; 0205: Beale's 'middle of May', no 8 June | 0171 1863-06-22/1863-07-01 inferred; 0205 1863-04-01/1863-05-15, note |
| us-1c:0444, 0445 | the detail followed Chancellorsville 'at once'; 24 May is the death of Captain Leppien; the waiver cites p. 84, the scan is p. 82 | 1863-05-01/1863-07-01, declared bound, waiver corrected |
| us-art-reserve-horse:0274 | Robertson p. 1021: the joining is on the afternoon march of the 29th | 1863-06-29/1863-07-03 |
| us-12c:0140, 0141, 0142 | the footnote of Ruger's report (brigade totals) and Colgrove's: no action of 1 July | 2-3 July, inferred (0142 documented to inferred); report id by position said |
| cs-rodes:0127, 0128, 0283, 0285 + the Addenda family | see DEC-QC26B-ADDENDAFOOTNOTE | 10 footnote lines inferred on the days of the regiments' reports; 0285 1-3 July |
| army-hq:0123-0125, 0196, 0143, 0144, 0221, us-2c-1d:0332 | null as_of with a dated note | 0123-0125 29 April-24 May 1863; 0196 1 July; the others say why undated |
| cs-johnson:0154 (+0153) | the quote names no brigade | inferred, note |
| cs-hood:0010 and the 13 commander lines of family 4 | the note said the designation was not in the anchor | 9 documented; 4 stay inferred (the layer damages the man's name in the anchor), reason corrected |
| us-3c-1d:0211 | the adjutant's signature | keeps 27 July, note says it is the day of signing |
| us-3c-1d:0328-0331 | one sentence, four lines | 2-3 July kept together, 3 July a declared bound in the note |
| us-2c-1d:0345 | the quote prints the three kinds | killed 3+50, wounded 8+120, missing 3+59, total 241 as printed (the kinds add to 243; waiver and note) |
| us-3c-2d:0140 | scan: 32 killed, 81 wounded, 4 missing, 117 | quote corrected with image_read, three kinds entered (part A made the same change in the same lines; its crop and note are kept) |
| cs-art-1c:0127 | two of the four howitzers dismounted | pieces note |
| us-11c:0198 | scan: '1 killed and 2 wounded' earlier; the return's kinds differ | conflict key with us-11c:0144, quote extended to the printed fifteen minutes |
| us-1c:0480 | hour and 'casualty list' not printed | value.note and note |
| us-art-corps:0204 | Bucklyn names Battery E | left (rejected) |
| also (second-reader value lines): us-2c-2d3d:0456 (total 102, image_read), us-cav:0037/0040 (no company letters), us-3c-2d:0088 (wound not in the quote), cs-heth:0156 (place), cs-heth:0146 (part A anchored the day: stays documented), us-2c-1d:0376 (company K), cs-johnson:0159 (key; 0158, 0160, 0062, 0089), us-6c:0215/0219/0228 (one tier), us-6c:0207/0208 (text_figure) | | all applied |

## Task 2: the verify-after-fix pass over the 103 lines the sample did not read
103 lines read (qc26/VERIFY-UNREAD.jsonl): 2 defects (us-6c:0207, 0208: text_figure 'about'), fixed; 2 of the 103 are also lines of task 1 (us-2c-2d3d:0318, us-3c-2d:0076), edited there. Limit: the scan was opened for us-1c:0198 (p. 173) and us-2c-2d3d:0525 (p. 466) and for the lines that carry an image reading; the others were read on the text layer around the offset against the earlier scan readings their notes cite.

## Task 3: the rules (tools/bt/kit_evidence_qc26b.py; error; in RULE_CODES, the contract table of kit_evidence_lib.py, hooked in kit_evidence_check.py)
- NULL_ASOF_DATED_NOTE: 7 hits at the snapshot, all true; 0 unwaived after.
- TIER_COMMANDER_ANCHORED: 9 hits at the snapshot, all true; 0 after (the four whose anchor misprints the man's name are no hit).
- ADDENDA_FOOTNOTE_OWN_REPORT: 10 hits at the snapshot, all true; 0 after.

## Merge with part A (commit 5778b5ad, pushed while this part ran)
Part A changed 41 of the 79 lines of this part as well (the same family of defects: the 13 commander lines, us-6c:0215/0219/0228, cs-johnson:0158-0160 and the two return rows, us-11c:0198, us-2c-1d:0345 and 0376, us-3c-2d:0140, us-2c-2d3d:0456, cs-heth:0156, cs-art-1c:0127, ...). The merge is by line id and field: a field that only one side changed is taken; a field that both changed is part A's (its wording of notes, values, anchors, waivers, image readings and crops); the fields of this part that part A did not touch (tier, as_of, as_of_basis, conflict keys, derived_from, quote and offset of us-11c:0198) stay. Two changes of this part were dropped because part A anchored the support instead (cs-heth:0146 stays documented; us-3c-2d:0088 keeps its detail); the four notes of the Kearny-patch sentence (us-3c-1d:0328-0331) carry part A's wording of 0330. The lists are in `CHANGED-IDS-B.json` under merged_with_part_A, one 'merge' member per row of `APPLIED-B-VERIFY.jsonl`. This part's scan record keeps its two note readings; the image readings of us-3c-2d:0140 and us-2c-2d3d:0456 are part A's.
