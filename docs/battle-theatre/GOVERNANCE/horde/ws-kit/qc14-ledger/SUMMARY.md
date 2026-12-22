# QC-14: adversarial review of the 2,390 evidence-line changes of commit b65fdb72

Reviewer: one reader (Claude), read-only; no evidence file or code was edited. Files of this review: `sample.json` (seed, method, the 300 sampled units), `verdicts.jsonl` (one JSON verdict per sampled unit, written as the review went), `mechanical-value-diff.jsonl` (all 790 changed value members of the 675 lines with before, after, lost tokens and a reading), `population-checks.json` (mechanical checks over all changed lines), `stats.json` (rates and intervals), this summary.

## 1. What was reviewed and how

- Change set rebuilt independently with `git show b65fdb72^:<file>` against the committed files (evidence files at HEAD equal b65fdb72): 2,390 changed lines = 2,072 evidence lines + 318 gap lines. Path-level changes: 591 `tier` (587 documented->inferred, **4 inferred->documented**), 790 `value.*` members on 675 lines (427 rewritten, 363 removed), 1,273 anchor paths (**1,131 anchors added** on 918 lines, 0 removed), 577 `note`, 106 `waive_rules` path changes on 102 lines (58 waivers removed, 48 added), 318 `scope` blocks on gap lines. **No `as_of` value was changed by the commit** (0 of 2,390); the as_of/day work is in the notes (253 appended day sentences) and in waivers; stratum 5 below samples those.
- Seed **20261220** (python `random.Random`), strata drawn in the order removed, as_of/day, tier, anchor, value, each excluding lines already drawn (line-disjoint). Units: removed clause and value member = (line, value path); anchor = (line, anchor index); tier and as_of/day = line.
- Each sampled unit was read against the held text: the quote at its offset (checked mechanically and read), the 150-500 characters round it, every added anchor with its context, the report/section it lies in, the page scan where a digit decided the claim (read at 300 dpi: OR27-2 pp. 555, 616, 645), and the other lines of the unit (grep) to see whether a removed fact is carried elsewhere.
- Definition of a defect: the changed line, read after the change, is wrong or loses information it should keep, under the classes of the brief. A removed clause that the line's quote/anchor did not support and that another line of the unit carries is **ok**. A removed clause that is true in the held text, not supported by this line's quote, and carried by no line is a **true fact removed** (the commit's own rule allows 'moved to a line of its own that quotes that passage, or dropped'; it dropped). Borderline cases are kept as ok with a `watch` entry in the verdict, not counted.

## 2. Result

Sample of 300: **85 defective units (28.3%, 95% Wilson interval 23.5-33.7%)**. Weighted to the 2,804 change units of the five strata: 24.6% (95% interval 19.8-29.3%), i.e. about 690 defective units. Of the 85, 82 were introduced by the commit; 3 are earlier defects in a changed line that its new rules should have caught (`us-3c-2d:0080`, `cs-heth:0113`, `us-cav:0212`).

| stratum | population | sampled | defective | rate | 95% interval | estimated defective units (95% range) |
|---|---|---|---|---|---|---|
| value-member rewritten | 427 | 100 | 33 | 33.0% | 24.6-42.7% | 141 (105-182) |
| tier documented->inferred | 587 | 60 | 18 | 30.0% | 19.9-42.5% | 176 (117-250) |
| anchor added | 1131 | 70 | 7 | 10.0% | 4.9-19.2% | 113 (56-218) |
| value member removed | 363 | 40 | 10 | 25.0% | 14.2-40.2% | 91 (51-146) |
| as_of/day (note day sentence, waiver) | 296 | 30 | 17 | 56.7% | 39.2-72.6% | 168 (116-215) |

Per class (a unit is counted once per class it carries; `primary` = its first class). Denominator 300, Wilson 95%:

| class | units (any) | rate | 95% interval | primary only |
|---|---|---|---|---|
| a true fact removed (incl. printed given names cut, role aide->staff/other, value emptied) | 40 | 13.3% | 9.9-17.6% | 36 |
| note wrong or stale (as_of/day sentence false, note contradicts an anchor) | 24 | 8.0% | 5.4-11.6% | 20 |
| tier wrongly lowered | 14 | 4.7% | 2.8-7.7% | 14 |
| corrupted name/rank/number | 8 | 2.7% | 1.4-5.2% | 5 |
| anchor not supporting the claim | 6 | 2.0% | 0.9-4.3% | 6 |
| corrupted text (dangling clause, empty parentheses, cut date) | 3 | 1.0% | 0.3-2.9% | 3 |
| unit misattribution (pre-existing) | 1 | 0.3% | 0.1-1.9% | 0 |
| quote/offset mismatch (digits) | 1 | 0.3% | 0.1-1.9% | 1 |

Not found in the sample: a quote whose text is not at its stated offset, an anchor not in the source or in another report, a wrong page or report id (all checked mechanically on all 2,072 changed evidence lines: 2,071/2,072 quotes found at their offsets (1,975 exact, 96 ocr_corrected/image_row within the similarity floor), 2,072/2,072 report ids and every printed page the leaf map can check agree, every one of the 1,131 added anchors is found at its offset inside the line's report; the one 'not found' is an ocr_corrected digit fix my fuzzy matcher scored low); a **tier too high** on a lowered line; a process word beyond those listed in section 5. 0 of 300 is not a clean bill: the interval for 'zero in 300' is 0-1.3%.

## 3. The 85 defective sample units, by class, with the proposed fix

### a true fact removed (incl. printed given names cut, role aide->staff/other, value emptied) - 36 primary

- `cs-anderson:0159` [removed]: Removed 'he returned at 7 a.m. on 2 July' is TRUE: Wright's report (OR27-2-R539, offset 2313194) reads 'on returning to the command at 7 a. m. on July 2'. No other line of cs-3c-anderson-wright carries it (grep of all evidence lines: only a casualty note quotes '7 a. m. on July 2'). The quote does not carry it, so the clause was  
  Fix: Add a commander line (rejoined/assumed_command, date 1863-07-02) quoting 'on returning to the command at 7 a. m. on July 2' at offset 2313194, or restore the clause with that passage as an anchor.
- `cs-cav:0269` [removed] (also: note_wrong_or_stale): Value emptied: detail ('the regiment of Jenkins' brigade that reported to Early ... by order of Ewell and stayed with him until the battle') and attached ('Early's division of the Second Corps, from 22 June to the battle') both removed, leaving a detachment line with companies_absent [] and nulls. The quote itself prints 'Sevent  
  Fix: Restore detail 'Seventeenth Virginia Cavalry (Col. William H. French), of Jenkins' brigade, reported to the reporting general by order of General Ewell and remained until Gettysburg' (all in the quote) and attached 'Early's division' with the report heading as anchor; rewrite the appended note sentence to name 22 June ('on this day' of the preceding sentence of the same report) and 1 July.
- `us-1c:0064` [removed]: Removed 'Small: the colonel on his way to Richmond'. Maine at Gettysburg p.? (offset 138185) prints 'The loved colonel on his way to Richmond, to the prison-pens of the South'; no other line of us-1c-2d-paul-16me carries it. The line keeps change.event 'captured' now resting only on 'Summoned to surrender' in the quote.  
  Fix: Add a line quoting 'The loved colonel on his way to Richmond, to the prison-pens of the South' (offset 138185, ME-GB-1898) as a captured event, or restore the clause with that passage as the line's anchor.
- `us-1c:0083` [removed]: Removed detail 'taken prisoner when the line fell back through the village on 1 July (many being taken prisoners, myself included, Wheelock)' is supported verbatim by the line's own anchor[1] ('the whole line fell back and through the village, many being taken prisoners, myself included', offset 1063652). The event 'captured' st  
  Fix: Restore the detail 'taken prisoner when the line fell back through the village ("many being taken prisoners, myself included")'; day 1 July is not in the anchor: say 'on the first day' only with an anchor that names it.
- `us-2c-1d:0416` [removed]: Value emptied: attached ('Company B served as the provost guard of the division on 3 July') and detail ('Company B formed the Provost Guard of the division and was deployed in rear of the battle line during the cannonade') both removed. The quote says exactly this ('The men of Company B, who formed the Provost Guard of the divis  
  Fix: Restore attached 'Company B, provost guard of the division' and detail 'deployed in rear of the battle line during the cannonade' (both in the quote); keep strength_includes_detachment null as the note says.
- `us-2c-2d3d:0239` [removed]: Removed value.company 'E' and the value.note sentence 'Coates's report names "Captain Muller, of Company E" among the killed (OR27-1-R102)'. The report does say so (R102) and no other line of the unit or any line carries Muller's company (grep). The quote (casualty list) does not carry the company, so the line could not keep it,  
  Fix: Add a line quoting Coates's "Captain Muller, of Company E" (OR27-1-R102) with value.company E, or restore it with that passage as anchor.
- `us-2c-2d3d:0277` [removed]: Removed value.company 'K' and the note 'Coates's report: "Captain Periam, of Company K, mortally wounded"'; no other line carries Periam's company (grep). True per OR27-1 Coates's report as the prior line cited.  
  Fix: Add a line quoting Coates's "Captain Periam, of Company K, mortally wounded" with value.company K.
- `us-1c:0639` [asof]: value.role changed from 'aide' to 'staff' although the quote says 'Lieuts. George W. Hooker and G. G. Benedict, aides-de-camp' (role enum has 'aide'; value.note still says 'aide-de-camp of Stannard's staff'). The OCR joins 'aidesde-camp' in the quote, which is probably why the token rule failed.  
  Fix: Restore value.role 'aide' (supported verbatim by the quote).
- `us-3c-2d:0072` [asof]: Removed detail 'on the wounding of Spinola at Wapping Heights' and role 'commanding the brigade from 23 July'. 'the action at Wapping Heights' is printed in Brewster's lead-in to Farnum's report (offset 1963615: 'The operations of the brigade on July 23, 24, and 25, including the action at Wapping Heights, are detailed in the fo  
  Fix: Anchor the lead-in sentence 'The operations of the brigade on July 23, 24, and 25, including the action at Wapping Heights' (offset 1963615) and restore 'at Wapping Heights' in change.detail.
- `us-art-reserve-horse:0274` [tier] (also: note_wrong_or_stale): Value emptied: attached 'First Brigade, Horse Artillery (from 28 June)' and detail 'the battery was assigned to his brigade on the march of 28 June by order of the general commanding Cavalry Corps' removed. The quote says 'Captain Daniels, commanding Ninth Michigan Battery, who reported to me, and was assigned to my brigade by o  
  Fix: Restore attached 'Robertson's brigade (First Brigade, Horse Artillery)' and detail 'assigned to his brigade by order of the general commanding Cavalry Corps'; anchor the passage that dates the march (28 June).
- `cs-rodes:0036` [value.name] [value]: value.name cut from 'Benjamin Robinson' to 'Robinson', but the quote prints the given name (OCR 'Beujauiin', i.e. Benjamin): 'Capt. Beujauiin Robinson'. A given name that the print carries was removed from a documented line.  
  Fix: Restore value.name 'Benjamin Robinson' and make the quote ocr_corrected ('Capt. Benjamin Robinson') with the scan page image.
- `us-11c:0020` [value.name] [value]: value.name cut from 'Adelbert Ames' to 'Ames' although the line's own note says 'the scan (p. 164) reads "Brig. Gen. Adelbert Ames."' and the quote prints 'Adelbeet Ames' (OCR). The given name is printed.  
  Fix: Restore 'Adelbert Ames'; make the quote ocr_corrected ('Brig. Gen. Adelbert Ames.') with the p.164 scan image.
- `us-11c:0223` [value.statement] [value]: Removed 'three days' rations and 60 rounds (the OCR prints "GO")'. The source sentence continues directly after the quote's '&c.,' with 'carrying three days' rations and GO rounds of ammunition'; the fact is true (scan read, per the removed note), adjacent to the quote, and carried by no other line.  
  Fix: Extend the quote to '... knapsacks, &c., carrying three days' rations and GO rounds of ammunition' (ocr_corrected, 60) and restore the statement.
- `us-1c:0022` [value.name] [value]: value.name cut from 'Henry Baxter' to 'Baxter'; the line's own note says 'The OCR prints the first name as Heney; the scan reads Henry Baxter'. The quote kept is the OCR 'Brig. Gen. Heney Baxter.' although the mode is ocr_corrected. The given name is printed.  
  Fix: Restore 'Henry Baxter' and correct the quote to 'Brig. Gen. Henry Baxter.' (ocr_corrected, scan p.180).
- `us-1c:0117` [value.change.detail] [value]: Removed 'Doubleday: lost his arm'. True: Doubleday's report (OR27-1-R029, offset 838124) says 'Lieutenant-Colonel Huidekoper lost his arm at this point'. No other line of the 150th Pennsylvania or the brigade carries it (grep). The quote (Huidekoper's own report) cannot carry it, so the fact is now in no line.  
  Fix: Add a line quoting 'Lieutenant-Colonel Huidekoper lost his arm at this point' (R029 offset 838124) or restore the clause with that passage as anchor.
- `us-1c:0338` [value.note] [value]: Removed Hofmann's 'Lieutenant Gordon, Company B, has since died' from value.note; the fact (company B, died of wounds) is in Hofmann's report and no other line of the unit mentions Gordon (grep).  
  Fix: Add a line quoting Hofmann's sentence ('Lieutenant Gordon, Company B, has since died') with value.company B and event mortally_wounded, or restore the note with that passage as anchor.
- `us-1c:0541` [value.role] [value]: Role changed from 'aide' to 'staff' although the quote says 'Lieutenant Howe, of the Thirteenth Massachusetts, as aide-de-camp' (the value note keeps 'aide-de-camp').  
  Fix: Restore value.role 'aide'.
- `us-1c:0631` [value.role] [value]: Role changed from 'aide' to 'staff' although the quote says 'Lieut. D. B. Dailey, acting aide-de-camp on the brigade staff'.  
  Fix: Restore value.role 'aide' (the printed role).
- `us-2c-1d:0206` [value.role] [value]: Role changed from 'aide' to 'other' although the quote says 'Maj. W. G. Mitchell, my senior aide-de-camp and acting assistant adjutant-general' (role enum has 'aide').  
  Fix: Restore 'aide'.
- `us-2c-1d:0207` [value.role] [value]: Role changed from 'aide' to 'other' although the quote says 'Capt. I. B. Parker, aide-de-camp, and Capt. W. D. W. Miller, aide-de-camp'; the note still says 'aide-de-camp'.  
  Fix: Restore 'aide'.
- `us-2c-1d:0254` [value.detail] [value]: Removed from detail: 'Hancock names Sergt. Owen McKenzie, Private James Wells (color-bearer) and Privates Alvin Stearns and David Smith, Company D, as his orderlies (OR27-1-R076 p. 376-377)'. Hancock's report does name them (R076, same report, 'Smith', 'Sergt', 'Owen', 'James', 'David' found) and no other line carries these four  
  Fix: Add a line (field officer or detachment, unit 6th New York Cavalry Companies D and K) quoting Hancock's sentence naming his orderlies, or restore the clause with that passage as anchor.
- `us-2c-1d:0296` [value.name] [value]: value.name cut from 'William McClelland' to 'McClelland' but the quote prints the given name, only OCR-damaged: 'Lieut. WiUiam McClelland, 88th Infantry.'  
  Fix: Restore 'William McClelland'; make the quote ocr_corrected ('Lieut. William McClelland') with the scan page.
- `us-2c-1d:0413` [value.name] [value]: value.name cut from 'Richard Byrnes' to 'Byrnes' but the quote prints the given name, OCR-damaged: 'Colonel Eichard Byrnes assumed command of the regiment October 18th'.  
  Fix: Restore 'Richard Byrnes'; make the quote ocr_corrected ('Colonel Richard Byrnes ...').
- `us-2c-2d3d:0061` [value.name] [value]: value.name cut from 'William McFadden' to 'McFadden' but the quote prints the given name, OCR-damaged: 'Capt. WiUiam McFadden.'  
  Fix: Restore 'William McFadden'; ocr_corrected quote.
- `us-2c-2d3d:0107` [value.name] [value]: value.name cut from 'Eliakim Sherrill' to 'Sherrill' but the quote prints the given name, OCR-damaged: '126th New York: Col. EUakim SherriU.'  
  Fix: Restore 'Eliakim Sherrill'; ocr_corrected quote.
- `us-2c-2d3d:0233` [value.note] [value]: The removed value.note sentence 'The scan reads "Lieut. Sherman S. Robinson, 19th Infantry."' was the only support of value.rank 'Lieutenant' / rank_printed 'Lieut.' and 'Infantry': the quote starts after the rank ('Sherman S. Robinson, 19th Infan-'). The rank now rests on nothing the line quotes.  
  Fix: Quote 'Lieut. Sherman S. Robinson, 19th Infantry.' (ocr_corrected with the scan page) or restore the sentence.
- `us-2c-2d3d:0234` [value.note] [value] (also: corrupted_name_rank_number): Same as us-2c-2d3d:0233: the removed sentence 'The scan reads "Lieut. Sumner Paine"' supported rank 'Lieutenant' (the quote begins 'Sumner Paine, 20th Infantry.'); and value.note now ends 'Printed under Massachusetts..' (double period).  
  Fix: Quote 'Lieut. Sumner Paine, 20th Infantry.' with the scan page; fix the double period.
- `us-2c-2d3d:0235` [value.note] [value] (also: corrupted_name_rank_number): Removed from value.note: 'Abbott's report (OR27-1-R111) calls him "First Lieut. Henry Ropes, who was shot dead"'. The quote ('Henry Ropes, 20th Infantry.') carries no rank, so that sentence was the support for value.rank 'Lieutenant' (and 'First Lieut.' / 'shot dead'); no other line carries it (grep). value.note now ends 'Printe  
  Fix: Quote 'Lieut. Henry Ropes, 20th Infantry.' with the scan page, or add a line quoting Abbott's 'First Lieut. Henry Ropes, who was shot dead'; fix the double period.
- `us-2c-2d3d:0276` [value.note] [value] (also: corrupted_name_rank_number): Removed from value.note: 'Coates's report: "Capt. W. B. Farrell, Company C, was mortally wounded, and died on the day following"'. True (Coates, R102); gives Company C and the day of death; no other line of the unit carries Farrell (grep). value.note now ends 'Printed under Minnesota..' (double period).  
  Fix: Add a line quoting Coates's sentence with value.company C and the day after; fix the double period.
- `us-2c-2d3d:0337` [value.detail] [value]: Removed 'five companies (D, C, K, F, A) did so again at 7.30 a.m. on 3 July' from the detail: Hill's report says it (same report, '30' found) and no other line of the 12th New Jersey carries 'five companies' or the barn (grep). The quote is the first half of the sentence.  
  Fix: Add a detachment line quoting Hill's sentence for the second attack on the barn (five companies, 3 July 7.30 a.m.).
- `us-3c-1d:0014` [value.name] [value]: value.name cut from 'P. Regis de Trobriand' to 'Trobriand' although the quote prints 'Third Brigade. CoL P. Regis de Trobbiand.' (given names printed; only the surname is OCR-damaged).  
  Fix: Restore 'P. Regis de Trobriand' (quote ocr_corrected for 'Trobbiand').
- `us-3c-1d:0186` [value.role] [value]: Role changed from 'aide' to 'other' although the quote says 'Lieuts. S. J. Leigh and A. M. Raphall, aides-de-camp.'  
  Fix: Restore 'aide'.
- `us-3c-1d:0341` [value.detail] [value]: Removed 'they stayed all day, advanced toward night and captured 18 prisoners' (Berdan's report, same report; '18' found in it); no other line of the unit carries the 18 prisoners (grep).  
  Fix: Add a line quoting Berdan's 'captured 18 prisoners' sentence for the detachment.
- `us-3c-1d:0394` [value.scope] [value]: scope reduced to 'the book says the number carried into action is not recorded': the removed words 'regiment, "reported for duty" on the rolls at Gettysburg' were what the figure is (the quote says 'twenty officers and two hundred and seventy-five men reported for duty'); the remaining scope names no unit or kind and is a negati  
  Fix: Restore scope 'regiment, officers and men reported for duty on the rolls (the quote); the book says the number carried into action is not recorded'.
- `us-3c-2d:0053` [value.name] [value]: value.name cut from 'William J. Sewell' to 'Sewell' but the quote prints 'Col. WiUiamJ. Sewell' (given names OCR-damaged but printed); full name is in us-3c-2d:0052/0054 lines.  
  Fix: Restore 'William J. Sewell' with an ocr_corrected quote.
- `us-5c:0008` [value.name] [value]: value.name cut from 'Samuel W. Crawford' to 'Crawford' although the quote prints the given names ('Brig. Gen. Samuel W.', the surname on the next printed line, anchored as 'Ceawford. Third Brigade' in anchor[1]). The part that the quote prints was removed and the part that only the anchor prints was kept.  
  Fix: Restore 'Samuel W. Crawford' (quote 'Brig. Gen. Samuel W.' + anchor 'Ceawford').

### note wrong or stale (as_of/day sentence false, note contradicts an anchor) - 20 primary

- `us-3c-1d:0073` [removed] (also: true_fact_removed): Note now says 'The reports differ on this hour: Madill's own report has the brigade under Tippin in the afternoon of the 3d ...', but the hour it refers to was in the removed detail ('about 3 p.m.', Bowen: 'remained until about 3 p. m., when I was ordered to move up ... At this time, Colonel Madill ... assumed command') and is s  
  Fix: Restore detail 'about 3 p.m. (Bowen: "remained until about 3 p. m.")' with that passage (offset ~1754500, R140) as an anchor, so the note's 'this hour' has an antecedent.
- `cs-anderson:0188` [asof]: Appended sentence says the report does not print the days 'near the quotation', but the sentence before the quote prints 'killed while we were retreating from the charge on the 3d instant' (OR27-2 p.633, ~120 characters before the quote). 3 July is printed in the same paragraph.  
  Fix: Replace with: 'The sentence before the quoted one names the 3d instant (the charge); 2 July is not printed.'
- `cs-cav:0203` [asof]: Appended sentence says '1 May 1863 and 8 June 1863 are named elsewhere in the same report'. Clark's text names 8 June 1863 (review at Brandy Station, 8,700 chars before) but no 1 May: a 30,000-character window before the quote holds only 'in May, 1863' and 'Vol. 26 ... 5 May, 1863' (a letter). The start of as_of (1863-05-01) is   
  Fix: Say: '8 June 1863 is named in the same chapter (the review at Brandy Station); the start of the range is the month, May 1863 ("went to Virginia, in May, 1863"), taken as 1 May.'
- `us-12c:0240` [asof]: Appended sentence says the days 13 July 1861 and 31 March 1862 are 'the span the statement describes, not a day the report prints near the quotation'. The sentence before the quote prints 'the last company on July 13th, 1861' (~400 characters before); 31 March 1862 is printed nowhere: it is an editorial upper bound for 'some few  
  Fix: Say: '13 July 1861 is printed in the sentence before (last company mustered in); 31 March 1862 is an editorial bound for "some few months afterwards".'
- `us-1c:0241` [asof]: Appended sentence says '2 July 1863 is named elsewhere in the same report'. Dawes's letter (heading 'BIVOUAC NEAR BOONESBORO, MD., JULY 9th, 1863') does not name 2 July; the start of as_of (2 July) is a reckoning from 'marched barefooted for a week'. The same letter names only '9th July' and 'those three at Gettysburg'.  
  Fix: Say: 'no day is printed for the start; 2 July is reckoned as a week before the letter of 9 July (heading "July 9th, 1863").'
- `us-2c-1d:0380` [asof]: Appended sentence says '15 April 1863 and 30 April 1863 are named elsewhere in the same report'. The history prints 'About the middle of April' (the quote) and 'On April 27th Sergeant Major Muffly was appointed Adjutant' 500 characters later; neither 15 April nor 30 April is printed. as_of is an editorial span.  
  Fix: Say: 'the quote gives "about the middle of April"; as_of 15-30 April is read from that and from "April 27th" a few lines later.'
- `us-2c-1d:0417` [asof]: Appended sentence says '1 March 1863 ... named elsewhere in the same report'. The page prints 'February 28th Captain Peet resigned and Lieutenant Nowlen was soon after promoted' (the quote starts after 'February 28th'); 1 March is not printed; the closing 2 July is the Gettysburg anecdote. The date of the promotion is in the sen  
  Fix: Start the quote at 'February 28th Captain Peet resigned ...' and say as_of starts the day after 28 February.
- `us-2c-2d3d:0161` [asof]: Appended sentence says '31 July 1863 is named elsewhere in the same report'. The history prints 'At the end of July' (in the quote) and no 31 July; a search of the 80,000 characters round the quote finds only 'May 31st' elsewhere in the volume. as_of 1863-07-31 is the editor's reading of 'the end of July'.  
  Fix: Say: 'the quote names the end of July; as_of takes 31 July.'
- `us-2c-2d3d:0172` [asof]: Appended sentence says '2 July 1863 and 3 July 1863 are named elsewhere in the same report'. The 59th New York address (section NY1-S085 from p.440, Rufus Bell, 1880) names neither: the only dates within it are 'July 3, 1880' (the dedication) and the section continues with another regiment's address ('July 2, 1888'; 'night of Ju  
  Fix: Say: 'the address names the battle of Gettysburg, not a day; as_of takes 2-3 July from the 59th's position on those days (cite the passage)'.
- `us-2c-2d3d:0415` [asof]: Appended sentence says '1 August 1861 and 31 August 1861 are named elsewhere in the same report'. Ford prints 'August 4', 'August 8', 'August 7' and 'mustered August 5', and 'August 1' only for another regiment's return; 31 August is not printed. The month bounds are editorial.  
  Fix: Say: 'the quote carries no day; the book places the issue in August 1861 (before "August 4"), as_of is the month.'
- `us-2c-2d3d:0420` [asof]: Appended sentence says '1 May 1861 and 30 June 1861 are named elsewhere in the same report'; Cowtan's text (p.28 of the National Zouaves) prints neither (only 'December 30th, 1860' and a '1st Lieutenant' match a loose search). The span is the month edges of 'May 1861' taken from the line's own note.  
  Fix: Say: 'no day is printed; the book places the issue of arms at Sandy Hook in May-June 1861 (cite the page); as_of takes the two months'.
- `us-3c-1d:0399` [asof]: Appended sentence says '1 September 1861 and 30 September 1861 are named elsewhere in the same report'. Under the Red Patch prints 'It was during this month that we got our uniform' (the month) and no 1 or 30 September within the volume's text round the quote (searched 80,000 characters).  
  Fix: Say: 'the book places the first clothing in September 1861 ("during this month"); as_of takes the month'.
- `us-5c:0249` [asof]: Appended sentence says '1 April 1861 and 31 July 1861 are named elsewhere in the same report'. Thomson's text near the quote prints 'April 1 2th' (12th, Fort Sumter) and 'the afternoon of the 22nd ... the 23rd' (April) but no 1 April and no 31 July; the span 1 April-31 July 1861 is editorial.  
  Fix: Say: 'the book places the recruiting at Smethport in the spring of 1861 (the 22nd and 23rd are April); as_of is April-July 1861 by the editor'.
- `us-1c:0245` [tier]: Appended sentence says '1 July 1861 and 31 July 1861 are named elsewhere in the same report'. The chapter prints 'left New York, Tuesday, July 30, 1861'; neither the 1st nor the 31st is printed (as_of is the month).  
  Fix: Say: 'the newspaper description is of July 1861 (the regiment left New York on July 30, 1861); as_of takes the month'.
- `us-1c:0246` [tier]: Same quote and same false appended sentence as us-1c:0245.  
  Fix: As us-1c:0245.
- `us-2c-2d3d:0396` [tier]: Appended sentence says '3 August 1861 and 30 September 1861 are named elsewhere in the same report'. A search of 80,000 characters round the quote finds neither 'August 3' nor 'September 30', and no month name within 2,000 characters of the quote; the dates are editorial bounds of 'August-September 1861' (note).  
  Fix: Say: 'the book gives the formation of the regiment in August-September 1861 (cite page); as_of takes those months'.
- `us-cav:0212` [tier] (earlier defect, not introduced by b65fdb72): (Pre-existing, in a changed line.) Note and as_of say the sentence is the history's 'entry for Sunday 14 June 1863'. The quoted sentence ('Ten companies of the regiment numbering about 450 men present were now under command of Colonel Sacket') comes before the heading 'Sunday, June 14.' (which follows 222 characters later) and e  
  Fix: Set as_of 1863-06-11/1863-06-13, rewrite the note ('the paragraph before the entry of Sunday, June 14') and keep the line inferred.
- `cs-heth:0123` [anchor]: The new anchor ('Brig. Gen. J. Johnston Pettigrew (now lost to his country)', same report R549, 8,622 characters before) prints the name that the line's note says 'the initials J. J. are not printed in this report'. The note is now wrong; the anchor is sound.  
  Fix: Rewrite the note: 'the initials J. J. are from the same report: Brig. Gen. J. Johnston Pettigrew'.
- `cs-heth:0144` [anchor]: Anchor[1] ('a space of a few hundred yards between the right of Archer's brigade and the left of General Pickett's division when we advanced') names the brigade and the advance, so it is a sound anchor; but the line's note still says 'the person-and-unit rules cannot be met by any anchor', which the line now contradicts (3 ancho  
  Fix: Rewrite the note to say the unit is tied by the anchored passages.
- `cs-pender:0029` [anchor]: Anchor is the table row 'Second Brigade. Brig. Gen. James H. Lane. Col. C. M. Avery ... 33d North Carolina, Col. C. M. Avery' (R424) and does tie Avery to the brigade; the line's note still says 'no passage of the same report ties C. M. Avery to the unit'.  
  Fix: Rewrite the note: 'the table row anchored here prints Col. C. M. Avery under Lane's brigade'.

### tier wrongly lowered - 14 primary

- `us-1c:0472` [asof]: Tier documented->inferred because the quote starts after the date: the same sentence reads 'the morning reports of February 15th gave as present for duty, of the Twelfth, 856; Thirteenth, 831; Fourteenth, 777; Fifteenth, 753' and the quote starts at 'gave as present for duty' (offset 1068341; 'February 15th' is 38 characters bef  
  Fix: Start the quote at 'the morning reports of February 15th gave as present for duty' (<600 chars), restore tier documented and delete the appended sentence.
- `us-2c-2d3d:0350` [asof]: Quote starts at 'it was armed with Sharpe's rifles' but the same sentence opens 'In December, 1864, the regiment had become reduced to 180 men for duty;' (40 characters before). The month is printed in the sentence; extending the quote would keep the line documented. The appended sentence is true as to the day of the month but t  
  Fix: Start the quote at 'In December, 1864, the regiment had become reduced to 180 men for duty; it was armed with Sharpe's rifles' and restore documented.
- `cs-anderson:0167` [tier]: McCurry's signature is on a report whose own date line 'July 17, 1863' is printed 978 characters before the quote (same report, OR27-2 No. 542: 'Report of Capt. B. C. McCurry, Twenty-second Georgia Infantry. July 17, 1863'). The whole claim (commander on the report date) is documented by quote + that heading; the script lowered   
  Fix: Add anchor 'Report of Capt. B. C. McCurry, Twenty-second Georgia Infantry. July 17, 1863' (offset ~2323150) and restore documented.
- `cs-art-1c:0094` [tier]: The heading of the same report reads 'operations of the Washington Artillery Battalion under my command at the battle of Gettysburg, Pa., July 3:' (offset ~1392000, 1,380 characters before the quote) and the line already anchors that heading's first words ('operations of the Washington Artillery Battalion under'), but not the 'J  
  Fix: Extend the anchor to '... at the battle of Gettysburg, Pa., July 3' and keep documented.
- `cs-early:0102` [tier]: as_of 1863-07-20 is printed in the table heading 428 characters before the quote ('July 20' return); heading could be an anchor; tier lowered to inferred only because the quote is the row label.  
  Fix: Anchor the table heading that names 'July 20, 1863' (offset ~2840000-ish; 428 chars before the quote) and keep documented.
- `cs-mclaws:0112` [tier]: The page heading 'FIELD RETURN FOR JULY 20' is printed 181 characters before the quote (it is in the quote's own source window above the corps block); the line's as_of is 1863-07-20. Anchor the heading and keep documented (same fault as tier9 cs-early:0102; population: cs-hood:0112-0115, cs-mclaws:0111-0123, cs-pickett:0067-0070  
  Fix: Add an anchor 'FIELD RETURN FOR JULY 20' (offset ~quote-181) and restore documented.
- `cs-pender:0115` [tier]: as_of 1863-07-20 is printed in the heading of the same abstract ('Abstract from returns ... for July 20 and 31, 1863. FIELD RETURN FOR JULY 20') 1,283 characters before the quote, on the preceding page of the same table; anchoring the heading would keep documented (lower confidence: the heading is on the page before the 'Continu  
  Fix: Anchor the 'FIELD RETURN FOR JULY 20' heading and restore documented.
- `cs-rodes:0145` [tier]: 'FIELD RETURN FOR JULY 20' printed 428 characters before the quote; same fault as cs-mclaws:0112.  
  Fix: Anchor the heading; restore documented.
- `us-11c:0217` [tier] (also: true_fact_removed): The paragraph prints 'On July 7, the heaviest march of the campaign was executed, marching 33 miles from Emmitsburg' 402 characters before the quote: the day (and the route removed with value.statement) are printed in the same paragraph. The claim (men barefooted on that march) is documented; tier lowered only because the quote   
  Fix: Anchor 'On July 7, the heaviest march of the campaign was executed' (offset quote-402) and restore documented and the statement 'march of 7 July from Emmitsburg to Middletown'.
- `us-2c-2d3d:0183` [tier]: The note itself says 'The sentence continues "engaged at Gettysburg on the second day of the battle"': the day is in the same Fox sentence, 25 characters after the quote ends (quote ends at 'engaged at Gettysburg'). Extending the quote by 31 characters makes the line documented; the script lowered the tier.  
  Fix: Extend the quote to '...numbering 390 men, it was engaged at Gettysburg on the second day of the battle' and restore documented.
- `us-2c-2d3d:0489` [tier]: 'April 2 Governor Ramsey paid the Regiment a visit ... He brought a new flag for the Regiment, presented by the ladies of Minnesota' is one passage; the quote starts 125 characters after 'April 2'. The line's as_of is 1863-04-02 and the note is right; extending the quote (under 600 characters) keeps it documented.  
  Fix: Start the quote at 'April 2 Governor Ramsey paid the Regiment a visit' and restore documented.
- `us-5c:0170` [tier]: The table title the quote cuts reads 'Report of commissioned officers and enlisted men present for duty in the Second Brigade, of the regiments engaged, before the action of July 2, and after the action of July 4'; the quote stops after 'present' and the day (4 July) is 197 characters later in the same title. Extending the quote  
  Fix: Quote the whole title through 'after the action of July 4' and restore documented.
- `us-5c:0172` [tier]: Same table title as us-5c:0170.  
  Fix: As us-5c:0170.
- `us-cav:0128` [tier]: Richmond's report prints 'but in the afternoon of July 3, having passed in rear of our forces, then engaged with the enemy near Gettysburg, Pa., General Farnsworth was ordered to charge the enemy's right ... General Farnsworth was killed': the day is in the same paragraph 368 characters before; quote (about 90 characters) can be  
  Fix: Extend the quote back to 'but in the afternoon of July 3 ...' (under 600 characters) and restore documented.

### anchor not supporting the claim - 6 primary

- `us-1c:0133` [removed] (also: note_wrong_or_stale): New anchor 'Two guns are reported captured from the enemy by General Stannard on the evening of the 2d July' (offset 898454, 5,483 characters after the quote, in the report's closing paragraph) is about the capture of guns, not about when Stannard was wounded; it only supplies the tokens '2d July' for change.date 1863-07-02. The  
  Fix: Drop the anchor; keep the quote's 'who was wounded the day before' with the heading of Newton's 3 July paragraph ('on this day', before the quote) as anchor, and restore to the note: 'Newton writes in his paragraph on 3 July that Stannard was wounded the day before.'
- `us-3c-2d:0080` [removed] (also: note_wrong_or_stale) (earlier defect, not introduced by b65fdb72): (Not introduced by b65fdb72.) as_of 1863-08-13 (Hugo writes 'until yesterday, when I assumed command', report headed August 14) is 'supported' by anchor[1] 'On the 13th, marched to near Williamsport', which is 13 July (the march home), not 13 August; the note never says the day is the one before the report date. The removed role  
  Fix: Replace anchor[1] with the report heading 'Camp near Rappahannock Station, Va., August 14, 1863' (offset ~1969560) and say in the note 'yesterday' = 13 August from the heading date.
- `us-1c:0263` [asof] (also: unit_misattribution): Two linked defects. (1) Pre-existing unit misattribution: the quote (Benedict, p.410, offset 1030765) lies in 'THE FOURTEENTH REGIMENT' chapter (heading 4,604 chars before; 'Colonel Nichols', Surgeon Sprague) but the line is for us-1c-3d-stannard-13vt; the 14th has its own arms line us-1c:0264. (2) New anchor (offset 1023990, 'O  
  Fix: Move the line to unit us-1c-3d-stannard-14vt (or drop it as a duplicate of us-1c:0264); anchor 'THE FOURTEENTH REGIMENT. The companies which formed the Fourteenth regiment' (offset ~1026161) instead; remove the 13th-chapter anchor.
- `cs-pender:0129` [anchor]: New anchor[1] ('Col. W. L. J. Lowrance, Thirty-fourth North Carolina, who, although wounded on the 1st, had reported for duty') is 3,749 characters after the quote and is about Lowrance commanding Scales's brigade on the next day, not about Gordon's assumption of command on 1 July; it only supplies the tokens 'the 1st'.  
  Fix: Drop the anchor or anchor the sentence before the quote that dates the fighting of 1 July; leave the line documented only if the day is in a passage about Scales's brigade on 1 July.
- `us-2c-1d:0313` [anchor]: Anchor[0] 'On the 31st the regiment was reviewed by General Devens, and was mustered for pay' (8,785 characters before) is of 31 October 1863 at Long Island, Boston (the next sentence: 'Remained on the Island until Nov. 4'); the line's as_of is 1863-11-14/1863-12-31. The anchor does not date the new rifles; it matches the token   
  Fix: Remove the anchor; anchor 'the regiment landed at Point Lookout ... 14 November' instead and say the end date is an editorial bound.
- `us-art-corps:0287` [anchor]: Anchor[0] 'This battery did not open upon the enemy on the 3d instant, they being out of range of light 12-pounder guns' (R221) is the last sentence about the preceding battery: the next sentences read 'The battery lost 2 men severely wounded; also 1 horse killed and 4 wounded. Battery C, First New York Artillery, Capt. Almont B  
  Fix: Drop the anchor; anchor the Battery C paragraph opening ('Battery C, First New York Artillery, Capt. Almont Barnes, took up position on the right of Battery L ...') and a 2-3 July sentence of that paragraph.

### corrupted name/rank/number - 5 primary

- `cs-heth:0121` [value.change.detail] [value] (also: true_fact_removed): change.detail now reads 'in command of the division by the evening ; the day of assuming command is not stated': the words '2 July' were cut out of 'by the evening of 2 July', leaving a broken sentence with a dangling ' ;'. The quote itself prints 'On the evening of the 2d, this division, under command of Brig. Gen. J. J. Pettig  
  Fix: Restore 'in command of the division by the evening of 2 July; the day of assuming command is not stated (General Heth was wounded in the engagement of the 1st)'.
- `cs-mclaws:0053` [value.name] [value]: value.name 'R. C. Maffett' was replaced by the lower-case 'maffett': the script copied the OCR-matched, case-folded token of the quote ('Maflfett'); the note itself says the name is Maffett in the table and in his own report.  
  Fix: Set value.name to 'R. C. Maffett' (the quote prints '[R. C] Maflfett'; initials are bracketed in the print).
- `us-2c-2d3d:0193` [value.name] [value]: value.name is now 'Colvill,' (trailing comma): the script cut 'William Colvill, jr.' at the word 'jr.' and kept the comma of 'Colvill, jr.'. The quote prints only 'Colonel Colvill,'.  
  Fix: Set value.name to 'Colvill' (surname only, as the quote prints it).
- `us-5c:0155` [value.change.detail] [value]: change.detail now reads 'command fell to Conner when Rice took the brigade; the report heads the engagement , the day is not stated for the change': 'July 3' was cut out of 'heads the engagement July 3', leaving ' ,' and a sentence with no date. The report heading ('July 3') is the day the heading prints.  
  Fix: Restore '... the report heads the engagement July 3, the day is not stated for the change'.
- `us-art-reserve-horse:0271` [value.detail] [value] (also: true_fact_removed): Two faults. value.attached is now 'Third Division, Cavalry Corps ( )': '(from 29 June)' was cut to empty parentheses; the quote says 'left camp at daylight on the 29th, to report for duty with the Third Division, Cavalry Corps'. And the removed detail 'detailed from the First Brigade, Horse Artillery, with Elder's battery' is in  
  Fix: Set attached 'Third Division, Cavalry Corps (from the 29th)' and restore the detail 'detailed from the First Brigade, Horse Artillery, with Elder's battery'.

### corrupted text (dangling clause, empty parentheses, cut date) - 3 primary

- `us-1c:0151` [anchor]: Anchor[0] (the sentence before: 'More than half of those who went into the battle were killed or wounded. In the Second ...') is a fair anchor, but the same commit cut value.note to 'Doubleday, 14 December 1863 (p.' (was 'Doubleday, 14 December 1863 (p. 253): "more than half of those who went into the battle were killed or wound  
  Fix: Restore value.note 'Doubleday, 14 December 1863 (p. 253).' (the quoted words are in the anchor).
- `us-1c:0283` [value.note] [value]: value.note was cut to 'Col. Wister, 13 September 1863 (p. 334): the three figures add to 828, the report prints 838; 174" (853).': the footnote sentence 'footnote: "But see revised statement, p. 174" (853)' lost its first words and the fragment '174" (853)' remains.  
  Fix: Restore 'footnote: "But see revised statement, p. 174" (853)'.
- `us-1c:0452` [value.note] [value]: Same corruption as us-1c:0283: value.note ends '... the OCR text of the volume prints 838; 174" (853).'  
  Fix: Restore 'footnote: "But see revised statement, p. 174" (853)'.

### quote/offset mismatch (digits) - 1 primary

- `cs-heth:0113` [tier] (earlier defect, not introduced by b65fdb72): (Pre-existing, now unchecked because the line left 'documented'.) The quote is the OCR text 'numbers but only ],500 or 1,000 effective men'; the scan of p.645 prints 'only 1,500 or 1,600 effective men' (I read it at 300 dpi). The value 1500-1600 is right but the line is quote_mode exact with no image block and the note does not   
  Fix: Set quote_mode ocr_corrected with image {pdf_page 651, dpi 300}, quote 'Our whole division numbers but only 1,500 or 1,600 effective men, as officially reported', and add to the note that the OCR prints ],500 or 1,000.

## 4. 100% mechanical diff of all 675 changed value lines (790 members)

Every changed member is in `mechanical-value-diff.jsonl` with before, after, lost digits, number words, ranks, capitalised names and unit words, whether the lost tokens are still printed in the line's own quote/anchor, whether other lines of the unit carry them, and my reading. Rows I read one by one: the 140 of the two samples (value and removed strata) and every row the mechanical flags below selected; the other rows carry a rule-based reading (tokens, quote, carried-elsewhere test) and were not each read against the source text.

Findings on the whole set (line ids in `population-checks.json`):

- **Printed given names or initials cut from value.name: 41 lines** of the 153 given-name cutbacks (27%). The quote or anchor prints the name, usually OCR-damaged ('Beujauiin Robinson', 'WiUiam McClelland', 'Eichard Byrnes', 'Col. EUAEIM SHEHRILL', 'Adelbeet Ames', 'Geoeoe L. Willaed', 'Brig. Gen. Samuel W.' ...), and for several the line's own note says the scan reads the full name (`us-11c:0020`, `us-1c:0022`). The other 112 cutbacks are correct: the quote prints the surname only. My fuzzy detector (similarity 0.72-0.78 over a sliding window) missed OCR damage on the first letter and on short names; I read all 113 residual quote windows by eye, so the list is complete for what a reader can see, not for what only the scan shows.
- **Corrupted names: 16 lines**: 10 lower-cased surnames (`maffett`, `fraser`, `caskie`, `motes`, `richardson`, `ferebee`, `harman`, `mcgowan`, `garnett`, `christie`: the script took the case-folded OCR token), 5 with a trailing comma (`Chambliss,` x2, `Burgwyn,`, `Allen,`, `Colvill,`: a cut ', Jr.'), 1 'Corps. MacConnell' (the word before the rank in the anchor 'Corps. Second Lieutenant MacConnell,').
- **Role 'aide' replaced by 'staff' or 'other' although the quote prints 'aide-de-camp' for that man: 22 of 25 aide downgrades** (the other 3: `us-1c:0487`, `us-3c-1d:0187`, `us-3c-1d:0197`, are correct because the quote does not say aide).
- **Detachment lines emptied to {companies_absent: [], nothing else}: 10 lines** (`cs-cav:0269`, `us-11c:0212`, `us-1c:0724`, `us-2c-1d:0229`, `us-2c-1d:0416`, `us-2c-2d3d:0334`, `us-5c:0009`, `us-5c:0272`, `us-art-reserve-horse:0273`, `us-art-reserve-horse:0274`). Most of the removed text was in the line's own quote.
- **Text left corrupted: 24 lines**: cut mid-clause ('(p.', '174" (853).', 'the engagement , the day', 'by the evening ; the day', '( )' for '(from 29 June)', 'Printed under Massachusetts..', 'on the morning' / 'from the morning' / 'nothing is said' / 'General Orders No.' with the rest cut) and the casualty-list officer notes whose 'Company E/F/C', 'Lieut.' or 'First Lieut.' sentences were deleted (`us-2c-2d3d:0232-0235`, `0239`, `0250`, `0272`, `0276`, `0277`): the rank/company then rests on nothing the line quotes.
- Lost digits: 268 members lose digits that are in neither quote nor anchor (dates and counts of the clauses cut), 45 lose digits that the quote or anchor still prints. Whole-number losses that matter: `cs-heth:0121` ('2 July' cut although the quote says 'evening of the 2d'), `us-5c:0155` ('July 3'), `us-art-reserve-horse:0271/0272` ('29 June'), `us-art-corps:0252` ('1 July'), `us-2c-1d:0377`/`us-1c:0283`/`us-1c:0452`/`us-5c:0194` (page and figure fragments).
- Ranks lost: 78 members lose a rank word (clauses such as 'colonel of the 7th Michigan', 'Lieut. Col.' in an attribution); in the officer-list lines the rank sentence was the only support of value.rank (`us-2c-2d3d:0233`, `0234`, `0235`).
- Units lost: 342 members lose a unit word, nearly all inside removed clauses. Candidate list of removed clauses whose distinctive names or numbers appear in no other line of the unit: 113 members (`cand_not_carried`, unverified except the 10 I sampled: 2 real losses, 8 fine), so this detector under-counts; the sample rates in section 2 are the better estimate.

## 5. Other whole-set checks

- **Appended day sentences** ('The quoted passage and its anchors give no day; D is named elsewhere in the same report / is the span the statement describes'): of 125 'named elsewhere' sentences, **34 name a day that I cannot find in the report or an 80,000-character window** (month first/last days such as 1 and 31 August 1861, which are editorial span bounds, presented as printed); of 111 'span, not printed near the quotation' sentences, 6 name a day that is printed within 700 characters of the quote. In the as_of/day sample 12 of 30 had a false or misleading day sentence (rate 40%, 95% 24.6-57.7%). List: `population-checks.json`.
- **Tier wrongly lowered**: 72 of the 587 lowered lines print every as_of day within 400 characters of the quote (+13 by ordinal only): the quote could be extended or the heading anchored and the line kept documented. 12 of 60 sampled tier rows were read as wrongly lowered (20%, 95% 11.8-31.8%), so about 117 (70-186) lines. A second effect: lowering a line to inferred switches off the NUMBERS check (documented-only), which hid the OCR-digit quote of `cs-heth:0113` (quote '1,000', scan and value 1,600).
- **Tier raised, inferred->documented (4 lines, all read)**: `cs-rodes:0062`, `cs-rodes:0063` ok; `cs-mclaws:0027` defective (note runs the engineer's sentence into the footnote quotation and still says the quote does not print '53d Georgia'); `cs-mclaws:0028` defective (as_of 22 June-31 July is from a footnote that is in neither quote nor anchor: tier too high).
- **Anchors**: 1,131 added; mechanically all sound (found at offset, same report). Read: 70 sampled, 7 defective (10%, 95% 4.9-19.2%): an anchor from a neighbouring paragraph about another battery (`us-art-corps:0287`, whose neighbour sentence records losses), an anchor from the Thirteenth Regiment chapter on a line about the Fourteenth (`us-1c:0263`), a 31 October event used for a 31 December end date (`us-2c-1d:0313`), a Lowrance sentence used to date Gordon's command (`cs-pender:0129`), a Stannard guns-captured sentence used to date his wound (`us-1c:0133`), plus three notes that now contradict their new anchor (`cs-heth:0123`, `cs-heth:0144`, `cs-pender:0029`). Of the 63 sampled anchors I kept as ok, 18 carry a `watch` entry in `verdicts.jsonl` (6 of them only supply a day token from a neighbouring sentence about another person, battery or unit, or lie 10,000-160,000 characters from the quote in a plain-text volume that has no report boundary).
- **Process words** in notes that the commit added: all 318 gap notes end 'Searched in all held texts (2143 files): N passages name the unit within 220 characters of a word of the field; M of them carry no statement of the field ...; K remain unread.' (291 say 'remain unread'; 21 add 'on disk', 5 'the local library', 12 'regex'). 'remain unread' and the file count are workflow status, not a source statement; the copy-audit of the same day removed such wording elsewhere.
- Gap lines (318): scope blocks added; not read individually beyond the process-word check and 5 spot reads.

## 6. What this means and what I did not do

- The commit's three mechanical repairs fail in different ways: (a) **'cut what the quote does not print'** also cut what the quote does print whenever the OCR damaged the word (given names, 'aide-de-camp' joined as 'aidesde-camp', numbers read from the scan), and cut dates and clauses mid-sentence; (b) **'name the day in the note'** was written from a template that asserts the day is printed when it is an editorial month edge; (c) **'add an anchor'** picked the nearest sentence that contains the day token, sometimes about another unit or another month. The checker passes because it tests token presence, not sense.
- Information lost: of removed clauses true in the held text and carried by no line, the sample found 18 (e.g. Wright back at 7 a.m. on 2 July, Huidekoper's lost arm, Hancock's four named orderlies, the 5-company second attack on the barn, Wapping Heights, Companies E, K and C of three officers, 18 prisoners). The plan requires every named soldier and every datum; each needs a new line that quotes its passage or its restoration with an anchor.
- Not done: I did not run `check_governance.py` or the evidence checker (it may write files other lanes use); I did not read the 318 gap lines beyond spot reads; the 790-member readings outside the two samples are rule-based, as stated; one reader made all judgements, and the borderline calls (kept as ok with `watch`) would move the rates by a few points either way. The 5 fixes that need a scan page (given names read from the scan, digit fixes) were not made.
