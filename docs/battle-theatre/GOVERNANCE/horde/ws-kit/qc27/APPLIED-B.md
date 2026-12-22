# QC-27 fixes, part B (days, tiers, values, conflict keys, the verify-after-fix pass): applied

Lane: the day, tier, value and conflict-key lines of the QC-27 readers (`confirmed.json`: main 7.0% (21 of 300), changed lines 9.9% (14 of 141), image-read 8.3% (5 of 60); target 2%), the first-reader verdicts `verdicts/b0?.jsonl`, the second-reader rulings `second/s?.verdicts.jsonl` and `second/s4.families.json`, each checked against the held text and, where a digit, a day, a name letter or a heading decides, against the scan at 300 dpi (crops in `digit-reads/qc27b-*.png`, `digit-scan-record.json` `note_readings`: Walker p. 301, Kepler pp. 106 and 213, Seeley p. 476, Walker OR27-2 p. 610, Bates vol. 3 p. 67, Tyler p. 876). Part A (another lane) owns notes, page locators, anchors by reference, crops and dpi records and the Meade-quote misread in the notes of us-6c; part C owns the printed_page range lines: none of those was changed except where a day, tier or value change needed it. Decisions: DEC-QC27B-VERIFY, -ARRIVALLEDGER, -VALUES, -BASISKIND, -CAVEAT, -ANCHORSIGNATURE, -OWNREPORTSPAN, -RETURNKEY, -BADGE, -ARGUABLE, -CHECKS (`decision_log.md`). Record: this file, `CHANGED-IDS-B.json` (115 lines in 23 groups, one of them new), `APPLIED-B-VERIFY.jsonl` (one re-read row per changed line), `VERIFY-UNREAD.jsonl`, the fixture `tests/governance/fixtures/qc27b_defect_lines.json` (25 lines as HEAD held them), tool `tools/bt/kit_evidence_qc27b.py`, tests `tests/governance/test_kit_evidence_qc27b.py` (17 tests), 9 selftest checks.

## Protocol (DEC-QC27B-VERIFY)
Lines were changed by id in a private checkout of HEAD (the lines keep their own serialization), both checkers were run on every group touched, and every changed line was read again against its source (passage, page or offset, what was checked, result in `APPLIED-B-VERIFY.jsonl`). Errors of this lane's own first drafts, found by the checkers and the re-read and corrected before the commit: us-2c-2d3d:0458 and 0466 (a start on 5 March that BADGE_BEFORE_CIRCULAR refuses), two members of one alt label (us-1c:0696, the 111th New York), ASOF_NARROW on the 140th Pennsylvania event lines, a note that said a sentence twice and pointed at a line id (us-1c:0695), the anchor of us-1c:0691 (year 1802 in the layer), us-art-reserve-horse:0241, cs-art-1c:0002 (made inferred, put back), cs-art-1c:0130 and 0131 (a start the page does not print), the first reading of the new rule ANCHOR_AFTER_SIGNATURE (the first reading, any signature between anchor and quote, rejected about twenty lines in us-2c-2d3d, us-3c-1d and us-5c that are no defect; it was narrowed to an anchor after the quote with a signature and the next dateline between them). Limit: scans that are not held (Bates vol. 2, Lossing vol. 3) are said in the rows; the pages of McKim's article (cs-johnson:0153) are cited as the second reader read them.

## Task 1: values (found / fixed / left)
| line(s) | finding | applied |
|---|---|---|
| us-2c-1d:0404 | Walker p. 301 (scan read): 'only 368 were among the missing' | value.missing {total 368}; waiver and note say that killed and wounded are not printed apart |
| us-cav:0268 + us-2c-2d3d:0418, us-5c:0248, us-12c:0193 (+ us-5c:0247, us-3c-1d:0352, us-3c-2d:0190) | companies printed in the quote, none carried | companies on the item (rule WEAPONS_COMPANIES_UNCARRIED: 8 lines at the snapshot, 6 fixed, 2 waived: us-3c-1d:0388 a prize, us-cav:0196 the Sixth's company; the item of us-3c-1d:0352 that the rule does not read was filled as well) |
| cs-art-3c:0115 | Lieutenant Chamberlayne is the officer taken with the 4 men; the note had Walker 'joining' the corps artillery | missing {officers 1, enlisted 4}; note: Walker left camp on the 16th, arrived 30 June, took the artillery on 1 July (scan read) |
| us-1c:0463 (0398 unchanged) | the p. 58 caveat of Maine at Gettysburg lost on supersession | caveat in value.note (300 characters), note, text_figure |
| us-3c-1d:0124, us-6c:0161, 0162, us-art-reserve-horse:0142 | kinds with no printed rank split carried as enlisted | {total n}; waive_numbers |
| us-3c-1d:0284, 0080 | 'shot through the head at the head of his regiment' is Ward's and Birney's | 0284 detail 'fell in the Peach orchard' (anchored), note corrected (67 and 427 characters, the name is printed); 0080 detail cut to Ward's words |
| cs-hood:0216-0219 | shoes item held the clothing clause | 'the bare-footed shod'; statement the whole sentence |
| cs-rodes:0060, 0062, 0064, 0067, 0069 | place alias '(Rodes' brigade)' not printed | place as the table prints it, alias sentence with R523 p. 591 and R506 p. 560 in the note |
| us-art-corps:0046, 0040 | designation gloss from Hunt / unsourced | table's words; the gloss in the note (0046) or gone (0040) |
| cs-art-3c:0064 | scope 'section' for six guns | 'other' |
| us-1c:0700, 0401, us-3c-1d:0142, us-2c-2d3d:0186 | basis present_for_duty not printed | estimate_in_report, value.note; 0700's note states the anchor's day |
| cs-rodes:0190, 0191 | rejected as convention | left |

Families by probe over the 26 groups (found / fixed / left): companies uncarried 8 / 6 / 0 (2 waived; one more item filled by reading); kinds with no rank split 4 / 4 / 0; a datum dropped beside 'only N were among the missing' 1 / 1 / 0; officer with men captured, only the men carried 1 / 1 / 0 (a second probe found 0); caveat lost on supersession 1 / 1 / 0; place alias 5 / 5 / 0; designation gloss no anchor prints 39 / 2 / 37 (19 with a note that names the source, 18 generic words, counts or nicknames); shoes item with a clothing clause 4 + 4 / 4 / 4 (cs-hood:0224-0226 'badly clothed and shod', us-11c:0217 'shoes so ragged': one clause that names the footwear); basis kind present_for_duty not printed in a statement 4 / 4 / 0 (tables that print 'for duty' in a heading or column: left).

## Task 2: days and tiers
| line(s) | finding | applied |
|---|---|---|
| us-5c:0279 | the 20th Maine reached the field at about 7 a.m. on 2 July (Chamberlain p. 622) | as_of 2 July, inferred |
| us-2c-1d:0376, 0350, 0353, 0356, 0357, 0360, 0364, 0367, 0368, 0371 | the 140th's one fight (Fraser p. 395) | 2 July, inferred, note; ASOF_NARROW waiver where the roster heading names 1, 2, 3 July; the eight roster rows without an event carry the printed heading as an anchor |
| us-2c-2d3d:0466, 0458 | end bound Kepler p. 213 '24. Th.' (24 March 1864), 'the 5th of March' p. 106 | 21 March 1863 to 24 March 1864; Kepler's 5 March in the note as a disagreement (DEC-QC27B-BADGE) |
| cs-johnson:0153 | a figure 'before the battle': the day the brigade went in | 2 July, inferred; the footnote's 9 P.M. to 10 A.M. is the time the works were held |
| cs-pender:0131, 0135 | Perrin p. 663: 'Early next morning (the 3d)' | as_of and change.date 3 July, notes; the other wounded-officer lines of cs-pender stand |
| cs-pender:0137 | the page prints 'the 1st and 2d' and 'For casualties July 1-3' | note says what the page prints (scan read); stays documented (DEC-QC27B-OWNREPORTSPAN); cs-rodes:0186, 0192, 0194 stay |
| cs-heth:0148, 0145 | anchor of Davis's second report | anchor 'Early on the morning of the 1st' of the same report |
| cs-art-1c:0021, 0019 | neither quote nor anchor prints the battery | inferred; cs-art-1c:0002 read and left (the battalion is named for its commander; the row on the same quote is documented) |
| us-6c:0207, us-1c:0691, cs-cav:0213, 0263, cs-anderson:0208, us-1c:0764, us-2c-2d3d:0177, 0558, 0560, army-hq:0152, 0100, 0099 | notes and bounds per the rulings | us-6c:0207 note (4 July on the page); us-1c:0691 end bound in the note with the scan's year (the layer's 1802 refuses an anchor); cs-cav:0213 23-24 June inferred; 0263 statement day; cs-anderson:0208 declared reading; us-1c:0764 value.printed to the quote; us-2c-2d3d:0177 window of the tablet, the 113 named; 0558/0560 declared choice of the day; army-hq:0152 says why undated; 0100/0099 3 to 11 June (declared bounds, as_of_basis) |
| us-1c:0766, us-art-reserve-horse:0190-0192 | arguable days / row label (part A) | read and left |

Arrival ledger (PDF B.2.4), the second reader's probe and the new rule ASOF_BEFORE_LEDGER_ARRIVAL: 1,417 lines begin before their unit's gate day; 1,338 are table or return rows; 79 are not, and 44 of those do not print their first day: 9 re-dated, 8 anchored, 27 waived with a printed reason (DEC-QC27B-ARRIVALLEDGER); 0 unwaived hits in the 26 groups.

## Task 3: conflict keys and new lines
us-2c-2d3d:0580 (new): Seeley OR27-1 p. 476, killed 57, wounded and missing 171, keyed with 0143 (A) and 0318 (B) as C; us-1c:0696 shares the Biddle key as B2; us-1c:0695 and 0702 say one rule for the strength and the loss of one sentence; cs-johnson:0143-0147 read (no defect); us-6c:0161 and 0162 read and fixed (no rank printed).

## Task 4: the verify-after-fix pass
The QC-27 changed-lines sample drew the whole population of 141 changed lines (`sample.json`), so there is no changed line that it did not read: `VERIFY-UNREAD.jsonl` records the computation. This lane's own 115 changed lines were each read again (`APPLIED-B-VERIFY.jsonl`).

## Rules (tools/bt/kit_evidence_qc27b.py; error, waivable)
ASOF_BEFORE_LEDGER_ARRIVAL (44 hits at the snapshot, 0 unwaived after), WEAPONS_COMPANIES_UNCARRIED (8, 0), SUPERSEDE_CAVEAT_LOST (1, 0), ANCHOR_AFTER_SIGNATURE (5, 0). The checks of the committed merged tree are in `QC-SWEEP-4-LOG.md`, 'QC-27 fixes, part B'.
