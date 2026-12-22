# QC-15 (repaired): independent read of the QC-14 repair, snapshot 6127ccbf

Reader: one reader (Claude), read-only. Nothing outside this directory was written or edited; checker experiments ran on a scratch copy made with `git archive 6127ccbf` (tools/bt, kit, library, history) with the snapshot's own checker (`kit_evidence_check.py --file ... --strict`). Files here: `sample.json` (seed 20261223, strata, method, populations), `verdicts.jsonl` (300 lines, one JSON verdict per sampled line, appended as the read went; fields stratum, id, verdict, defect_class, evidence, proposed_fix, optional watch and origin), `stats.json`, `checker-tests.json` (the hypothetical edits tried and what the checker said), this summary.

## Result against the target (2 % or lower, clean strata): NOT MET

300 lines read, **43 defective, 14.3 % (Wilson 95 % 10.8 to 18.8 %)**. Every stratum is above 2 %; none is clean. The lowest is stratum 1 (names), 5.0 % (2.0 to 12.2 %); its upper bound is above 2 % too. Where the repair rewrote or left a line the rates are higher than where it restored a name from the scan.

| stratum | population | read | defective | rate | Wilson 95 % |
|---|---|---|---|---|---|
| 1. names, ranks, roles restored or set from the scan | 82 | 80 | 4 | 5.0 % | 2.0 to 12.2 % |
| 2. still inferred after being lowered | 555 | 60 | 8 | 13.3 % | 6.9 to 24.2 % |
| 3. rewritten day sentence | 159 | 60 | 11 | 18.3 % | 10.6 to 29.9 % |
| 4. removed value members (left or moved to notes) | 293 members (247 left, 46 moved by my detector) | 50 | 9 | 18.0 % | 9.8 to 30.8 % |
| 5. anchors >3,000 before or >300 after the quote (watch) | 454 anchors on 375 lines | 50 | 11 | 22.0 % | 12.8 to 35.2 % |
| all (unweighted) | | 300 | 43 | 14.3 % | 10.8 to 18.8 % |

Strata are line-disjoint and drawn in order 1 to 5 (seed 20261223, `random.Random`); the population of each stratum is a detector run on the b65fdb72 and 6127ccbf files (definitions in `sample.json`). Stratum 1 is a near-census (80 of 82); stratum 4 is 50 of 293 members; stratum 2 samples 60 of 555, stratum 3 60 of 159, stratum 5 one anchor on each of 50 of 375 lines. Rates are per stratum; the strata overlap in kind but not in lines, so the all-row is a sample rate, not a population rate. Rough population scale (stratum rate times population, 95 % range): stratum 2 about 74 lines (38 to 134), stratum 3 about 29 (17 to 48), stratum 4 about 53 members (29 to 90), stratum 5 about 82 lines (48 to 132).

## Per class (a line counts once, in its main class; denominator 300)

| class | lines | rate | Wilson 95 % | strata |
|---|---|---|---|---|
| anchor not supporting | 14 | 4.7 % | 2.8 to 7.7 % | s1:2, s3:1, s5:11 |
| false or unsupported day sentence | 9 | 3.0 % | 1.6 to 5.6 % | s2:3, s3:6 |
| tier wrong | 8 | 2.7 % | 1.4 to 5.2 % | s2:4, s3:4 |
| true fact lost | 7 | 2.3 % | 1.1 to 4.7 % | s4:7 |
| garbled text | 3 | 1.0 % | 0.3 to 2.9 % | s1:1, s4:2 |
| other | 1 | 0.3 % | 0.1 to 1.9 % | s1:1 |
| wrong printed form | 1 | 0.3 % | 0.1 to 1.9 % | s2:1 |

Not found: corrupted name, rank or number in a name field (0 of 300: every restored given name I checked reads as the quote, an anchor or the scan prints it; scans read at 300 dpi: Fraser, Motes, Sinex, Sewell, Byrnes, Bentley, McFarland 4.20 p. m., Hood's 2 officers killed, Doubleday 8,200); a process word in a note (0); a quote not at its offset (checked mechanically on all 300 with whitespace, hyphen and punctuation ignored: 300 of 300 found; the one anchor my matcher missed, cs-anderson:0158, starts with a stray apostrophe).

## Where the defects come from (origin, my reading of A = b65fdb72^, B = b65fdb72, C = 6127ccbf)

- **b65fdb72 and left by the repair: 32** (anchors added that carry nothing: 14; tier lowered with the day 35 to 310 characters from the quote: 8; removed true facts the repair listed as left: 7; cut text: 2; digit hidden by the lowering: 1).
- **Introduced by the repair lane itself: 8** (7 rewritten day sentences that name a printed day that is not printed or a different year, month or day; 1 note that says the scan reads the OCR's misreading, cs-art-1c:0022).
- **Existing before b65fdb72: 3** (cs-cav:0263, us-1c:0446, us-2c-1d:0068; cs-cav:0180 also has an October anchor from before).

The two findings that matter most: (1) **the repair's rewritten day sentences are not safe**: 7 of the 120 lines of strata 2 and 3 that carry a repair-written sentence are wrong or unsupported (6 in stratum 3, 1 in stratum 2): five cite a day as printed that is not, two (us-1c:0513, us-3c-1d:0373) lost the basis of their as_of when the old sentence was removed (us-1c:0244 'July 1' is 'July 30'; us-1c:0407 cites 'April 1st' of 1865 for 1862; us-2c-1d:0463 cites 'On the 3d of October' for 3 July; us-1c:0241 cites a heading 66,000 characters away); the DAY_SENTENCE_FALSE rule does not catch them (it reads only 'named elsewhere' and 'span' forms, treats a plain-text volume as one report, and ignores 'the 3d' without a month). (2) **'tier left lowered because the rules refuse' is false for at least 8 of 120 lines read** (stratum 2 and 3 together): on the snapshot checker a longer quote of 35 to 381 characters, with the 'give no day' sentence removed, passes as documented (checker-tests.json); the repair log's 'day within 1,500 characters: none' is contradicted by notes that print the distance (38, 270, 287, 309 characters; us-3c-1d:0142's own sentence start stands 35 characters before the quote though its note says 74).

## Defective lines, with the proposed fix (full evidence and fix text per line in verdicts.jsonl; nothing applied)

| stratum | id | class | proposed fix |
|---|---|---|---|
| s1 | cs-art-1c:0022 | garbled text | set the quote to the scan ('Lieut. C. W. Motes') and correct the note, which says the scan reads 'C. A\'.' |
| s1 | cs-cav:0180 | anchor not supporting | anchor the 8 June review sentence ('On the 8th of June ... The next morning') for 9 June; drop the 'On the 9th of October' anchor |
| s1 | us-2c-1d:0068 | other | as_of end 1863-07-04 is in no quote, anchor or note: set 07-03 or lower and say why |
| s1 | us-2c-1d:0386 | anchor not supporting | drop anchor[1] (a casualty sentence used for 'to 2 July'); carry the end by the Forster sentence of line 0387 |
| s2 | cs-cav:0263 | false or unsupported day sentence | value.note 'taken over on 6 July' -> 'reported on 6 July as turned over by Lieutenant Landry' (the passage says 'had turned over') |
| s2 | cs-hood:0153 | wrong printed form | quote_mode ocr_corrected, image pdf_page 433, quote '... 2 officers and 21 men ...' (the scan prints 2, the text layer 3) |
| s2 | us-1c:0446 | false or unsupported day sentence | replace the circular 'the scope names the day' by the source basis (end of Doubleday's first-day account) |
| s2 | us-1c:0472 | tier wrong | extend the quote 38 chars back to 'the morning reports of February 15th ...', tier documented |
| s2 | us-2c-2d3d:0335 | false or unsupported day sentence | the passage prints 'the night of the 1st of July' (+395) and 'on the 3d' (+447): the sentence 'not printed near' is false |
| s2 | us-2c-2d3d:0350 | tier wrong | extend the quote 81 chars back to 'In December, 1864, ...', tier documented |
| s2 | us-3c-2d:0140 | tier wrong | extend the quote back to 'On tfir aptrrnoon op the 2d of July 1863 ...' (309 chars), tier documented |
| s2 | us-art-reserve-horse:0179 | tier wrong | extend the quote forward to '... about 8 A. M., July 2d', tier documented |
| s3 | us-1c:0241 | false or unsupported day sentence | '2 July printed in the same report' is a heading of another letter 65,981 chars earlier; the start is reckoned from 'for a week' before the letter of July 9th |
| s3 | us-1c:0244 | false or unsupported day sentence | '1 July 1861 (100 chars after)' is 'July 30, 1861' in the text; no July 1 within 4,000 chars |
| s3 | us-1c:0407 | false or unsupported day sentence | '1 April 1862' cited is 'leading it in action on April 1st' of 1865; the quote itself prints 'April i, 1862' |
| s3 | us-1c:0471 | tier wrong | extend the quote 38 chars back, tier documented (same as 0472) |
| s3 | us-1c:0513 | false or unsupported day sentence | say where May 1861 comes from (running head 'May', page head '1861') |
| s3 | us-2c-1d:0463 | false or unsupported day sentence | '3 July (On the 3d of October ...)' is October; change.date 1863-07-03 has no printed day |
| s3 | us-2c-2d3d:0240 | anchor not supporting | replace the return-table row anchor by the state heading 'MINNESOTA.' 90 chars before the quote |
| s3 | us-3c-1d:0142 | tier wrong | extend the quote 35 chars back to 'On the afternoon of the 1st instant, ...', tier documented |
| s3 | us-3c-1d:0373 | false or unsupported day sentence | the note names no basis for 1861-07-30/1862-03-31 since the repair removed the sentence |
| s3 | us-3c-2d:0142 | tier wrong | extend the quote back to 'On the afternoon of the 2d of July 1863 ...' (301 chars), tier documented |
| s3 | us-3c-2d:0145 | tier wrong | extend the quote back to 'On the AFTERNOON OF THE 2D OF JULY, 1863 ...' (301 chars), tier documented |
| s4 | cs-art-2c:0022 | true fact lost | add a line quoting Carter: 'three batteries of the First Virginia Artillery, under Captain Dance, and temporarily in my command' (OR27-2 offset 2241833) |
| s4 | us-11c:0272 | true fact lost | add a flag line for the footnote 'a soldier of the 134th New York ... carried off the national colors of the 154th' |
| s4 | us-12c:0087 | garbled text | value.note reads 'table on p.; the OCR ...': repair the cut text |
| s4 | us-12c:0097 | true fact lost | restore Stevens's spent-ball wound and 'Captain Hayes kept command until about 4.30 p. m.' |
| s4 | us-1c:0564 | true fact lost | restore 'The two last-mentioned officers refused to leave the field' (Gisse, Nash) |
| s4 | us-2c-1d:0079 | true fact lost | restore 'left behind at Frederick, Md., on account of sickness' (extend the quote) |
| s4 | us-2c-1d:0254 | true fact lost | add the four named orderlies of Hancock (McKenzie, Wells, Stearns, Smith, 6th NY Cavalry) |
| s4 | us-2c-2d3d:0286 | garbled text | value.note ends with a bare '(OR27-1-R108).': complete or delete |
| s4 | us-2c-2d3d:0432 | true fact lost | restore the 31 August 1863 roll and 'value I22.60' |
| s5 | cs-cav:0199 | anchor not supporting | remove the 215,443-char-away anchor ('Its gallant Colonel Ferebee ...') |
| s5 | cs-cav:0201 | anchor not supporting | remove the 23,204-char-away anchor ('Sketches of the North Carolina Cavalry Brigade') |
| s5 | cs-pickett:0060 | anchor not supporting | remove the anchor from another battle 374,649 chars before |
| s5 | us-12c:0022 | anchor not supporting | replace the anchor (Webb's brigade of the Second Corps) by the Twelfth Corps' Geary heading |
| s5 | us-1c:0275 | anchor not supporting | replace the anchor about Confederate divisions by the sentence that dates Robinson's division |
| s5 | us-1c:0486 | anchor not supporting | replace the 'Cap Jones' anecdote by the roster entry |
| s5 | us-1c:0505 | anchor not supporting | remove anchor #0 (generic battle sentence 132,154 chars before) |
| s5 | us-2c-2d3d:0401 | anchor not supporting | remove anchor[1] ('31st of September'); say in the note where 31 October comes from |
| s5 | us-art-corps:0136 | anchor not supporting | day anchor is a Second Corps sentence; use the Third Corps dating sentence or lower to inferred |
| s5 | us-art-reserve-horse:0166 | anchor not supporting | same Second Corps day anchor for a Reserve battery |
| s5 | us-art-reserve-horse:0182 | anchor not supporting | same Second Corps day anchor for Ames' battery |

38 further lines are OK but carry a `watch` entry in verdicts.jsonl (an anchor 3,000 to 375,000 characters from the quote that is true but remote, a number in a note a few hundred characters off, a stale clause such as '(it started on 26 June)' in us-12c:0247, `text_figure: 'about'` without the figure in us-6c:0208, 'as_of is 1 July 1863: 1 July.' in us-1c:0580). They are not counted.

## Checks that decided a verdict

- Stratum 2: for each line with a day token within about 700 characters before or 400 after the quote I ran the 6127ccbf checker on a scratch copy with the edit a repairer would make (a longer quote, a heading anchor). Pass: us-1c:0472 and 0471, us-2c-2d3d:0350 (month and year 81 chars before: the whole-month rule accepts it), us-3c-2d:0140, 0142, 0145, us-art-reserve-horse:0179, us-3c-1d:0142. Refused by the rules and therefore left inferred (not counted): the 'July 20 and 31' heading lines (ASOF_NARROW), us-1c:0468 (TIER_UNIT), us-11c:0109 (the anchor must hold name and unit). A mechanical window test over all 558 lines still inferred after lowering finds 102 with the as_of days within -700/+400 characters; about 20 of them are the refused 'July 20 and 31' kind, the rest are candidates the repair did not take (not read by me beyond the sample).
- Stratum 3: every phrase a day sentence quotes was searched in the held text and its distance measured (the repair measures 'after' from the quote start, 'before' from the end of the phrase: differences of 10 to 35 characters are convention, not defects; us-12c:0240/0242/0244 say 420 where 268 is measured, left as a watch).
- Stratum 4: for each member I searched the report for the clause (best 60 % word overlap window) and searched every evidence line of the unit and of the group for its names and numbers before calling it lost. The 'moved' lines (7 drawn) were all carried in the note.
- Stratum 5: each sampled anchor was read in its context and against what the line claims; 11 carry nothing or the wrong unit (us-12c:0022's anchor is a row of Webb's brigade of the Second Corps, the line is Kane's brigade of the Twelfth).

## What I did not read

- The other 2,090 changed lines. The 318 gap lines were not sampled (the strata are of evidence lines). The lines b65fdb72 did not change were not read.
- Scans: only the nine places listed above were read at 300 dpi. The names restored in the other S1 lines were checked against the quote, anchors, the note and (for well-known officers) my own knowledge, not each against the page image; I found no mismatch where I did read one. Volumes without a scan (state volumes, regimental histories) can be read only through the text layer: the given name 'Richard' of us-2c-1d:0413 and the day digit '2Sth' of us-12c:0247 rest on OCR.
- In stratum 4 my 'moved' detector found 46 members, the repair log counts 43 moved plus 28 carried by reading; I sampled from my 46. The 247 'left' members were sampled at 43 of 50; I did not re-read the other 204.
- I did not run `check_governance.py`, the test suites or the selftest, and wrote no file outside this directory. Calls of the snapshot checker used a scratch copy with the library symlinked.
- One reader made every judgement; borderline calls (anchors remote but true, notes with a tautology) are `watch`, not counted, and would move the rates by a few points either way.

