# Day-resolution re-read: us-art-corps, us-art-reserve-horse, us-cav, cs-cav, cs-art-2c, cs-art-3c

Scope: every line of the six kit evidence files (`docs/battle-theatre/kit/evidence/<group>.jsonl`) whose `as_of` is a range, or whose scope or note names a day, was re-read against the quote and the report text around it in the source (several thousand characters before and after, the report heading and dateline, the sibling lines of the same report). Table and return lines (organization table, casualty return, corrected return) were judged by the document heading (OR27-1-R009 organization table 'at the battle'; OR27-1-R013 return July 1-3 with the heading footnote on 4 July skirmishes; OR27-2-R424 table; OR27-2-R427 Guild's return and addenda; the Guild cavalry sub-return 9 June to 1 August; OR27-2-R565 Inclosure No. 3, 3 July) and kept.

Rules applied: a day comes only from the source text of this unit's own report (not a neighbouring report or regiment); an undated sentence stays a range with an honest basis; sibling lines of one report must agree; the checker holds `as_of` to what the quote itself says, so an event date narrower than the quote stays in the value (`change.date`). The per-line verdicts (id, kept/changed, old, new, reason) are in `tmp/dayread/us-art-corps-verdicts.jsonl` (scratch, not shipped); this file lists every changed id.

## Counts

| group | lines judged | as_of changed | note/waiver-only fixed | kept |
|---|---|---|---|---|
| us-art-corps | 281 | 13 | 0 | 268 |
| us-art-reserve-horse | 275 | 17 | 0 | 258 |
| us-cav | 196 | 0 | 1 | 195 |
| cs-cav | 231 | 6 | 3 | 222 |
| cs-art-2c | 112 | 3 | 0 | 109 |
| cs-art-3c | 89 | 2 | 3 | 84 |
| total | 1184 | 41 | 7 | 1136 |

Checker status after the changes: for each of the six groups `python3 -I tools/bt/kit_evidence_check.py <group> --coverage --require-complete` and the same with `--strict` exit 0.

## Changed lines

### us-art-corps

- `us-art-corps:0151` (as_of) `1863-07-01/1863-07-03` -> `1863-07-01`: Osborn's paragraph is the first-day narrative: Heckman 'not ordered in until the corps had begun to fall back', retire through the town; the lost gun is of the first day (the second and third days are named only after, 'losing the benefit of it during the fight of the second and third days'). The note's 'quote does not state the day / battle span' was narrowable.
- `us-art-corps:0202` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02`: Winslow R183: battery left at Emmitsburg 1 July, rejoined and fought 2 July; 'moved to the front next morning, but was not engaged in the action of that day' (3 July), so the casualties are those of 2 July only; range 1-3 July was narrowable
- `us-art-corps:0207` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Martin R221: 'The artillery entered the field between 4 and 5 p. m. on the 2d instant' so nothing of Fifth Corps artillery is from 1 July; the 1-3 July range was wider than the source. Same range as sibling lines 0206, 0209
- `us-art-corps:0208` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Martin R221: 'The artillery entered the field between 4 and 5 p. m. on the 2d instant' so nothing of Fifth Corps artillery is from 1 July; the 1-3 July range was wider than the source. Same range as sibling lines 0206, 0209
- `us-art-corps:0220` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02`: Cooper R075: 'The casualties of this day's engagement were: ... 1 horse killed, 2 horses disabled' follows the 2 July narrative (9.30 a.m. to 7 p.m. July 2); the 3 July narrative starts after the quote ('On the afternoon of the 3d'). The old note itself said 'the second day'.
- `us-art-corps:0228` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Martin R221: artillery entered the field 4-5 p.m. on the 2d; no 1 July events for Fifth Corps artillery; same range as sibling lines 0206, 0209, 0229
- `us-art-corps:0230` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Martin R221: artillery entered the field 4-5 p.m. on the 2d; no 1 July events for Fifth Corps artillery; same range as sibling lines 0206, 0209, 0229
- `us-art-corps:0231` (as_of) `1863-07-01/1863-07-03` -> `1863-07-03`: Cowan R239: left Manchester 9 p.m. 1 July, arrived near the field 10 p.m. the 2d, reported the morning of the 3d and fought only on 3 July; the loss sentence follows his 3 July account. Sibling 0210 already says 3 July
- `us-art-corps:0251` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Harn's battery 'arrived on the battlefield of Gettysburg about noon of the second day' per the sketch (NY3-S025); the figure is stated for 'the Gettysburg campaign' with no day, so the battle-span reading is 2-3 July (it was not on the field on 1 July); 1-3 July was wider than the source
- `us-art-corps:0260` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Hazard R132: the quote itself names 'the action of July 2 and 3' (the checker holds as_of to what the quote says: 2-3 July); 1 July is not in the quote or the report's battle ('the battle of July 2 and 3'). The mortal wounding is 3 July by the preceding narrative, which stays in value.change.date
- `us-art-corps:0262` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Hazard R132: quote says 'during the battle' and the report is of 'the battle of July 2 and 3', so 2-3 July (1 July not in the report's battle); Cushing's and Milne's falls are in the 3 July narrative, kept in value.change.date
- `us-art-corps:0270` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Martin R221: the artillery entered the field 4-5 p.m. on the 2d; Battery I taken to the Third Corps front afterwards; Peeples reported to Battery D on the 3d after Battery I was disabled. The wounding day is not stated (2 or 3 July) so range 2-3 July, not 1-3
- `us-art-corps:0271` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Martin R221: the artillery entered the field 4-5 p.m. on the 2d; Battery I taken to the Third Corps front afterwards; Peeples reported to Battery D on the 3d after Battery I was disabled. The wounding day is not stated (2 or 3 July) so range 2-3 July, not 1-3

### us-art-reserve-horse

- `us-art-reserve-horse:0064` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02`: Ricketts R328: the sentence reads 'On July 2, my battery moved from Taneytown to Gettysburg with Captain Huntington's brigade, to which it was attached, arriving on the field about noon'; the day is stated in the quote's own sentence; the old note ('quote does not state the day') was untrue
- `us-art-reserve-horse:0127` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Phillips R319: report 'of the action of July [2] and 3' (OCR 'July 3 and 3'); 'On the morning of the 2d, I marched from Taneytown'; 'At daylight on the 3d'; the 'two days' of the quote are 2 and 3 July, not a battle-span guess; period set the same
- `us-art-reserve-horse:0132` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Edgell R326 ends 'my battery was placed during the action of the 2d and 3d' and the value period already says 2-3 July; as_of 1-3 July was wider than period and than the report
- `us-art-reserve-horse:0138` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-05`: Rigby R332: placed in position on the morning of July 2, fired 2 July and at daylight of the 3d, 'remained in this position until Sunday afternoon, July 5'; the sentence ('no casualties whatever' / 'During the whole time I only fired 211 rounds') covers that whole stay, 2-5 July; 1 July is not in the report, so 1-3 July was wrong at both ends
- `us-art-reserve-horse:0214` (as_of) `1863-07-03` -> `1863-07-02/1863-07-03`: Edgell R326: 'I also lost 3 horses killed' directly follows 'The casualties in my battery were 3 men wounded' (0132, 2-3 July) in the closing summary of both days; the 1 horse of 2 July is a separate earlier line (0213). The old note 'Edgell's report for 3 July' was wrong; sibling lines of the same report must agree
- `us-art-reserve-horse:0222` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Ames R334: 'My loss in the two days' fighting' with July 2 and the 3d narrative, 3 p.m. July 4 withdrawal; battery fought 2 and 3 July, nothing of 1 July (Reserve arrived 2 July); 1-3 was wider than the source
- `us-art-reserve-horse:0225` (as_of) `1863-07-01/1863-07-03` -> `1863-07-01`: Calef R374: the sentence 'In this engagement, which was a very severe one, the battery lost 12 men badly wounded and 13 horses killed' closes the 1 July narrative ('July 1.' entry, bivouac that night); the 2d begins after 'All behaved nobly...'. Sibling 0144 (same sentence) already says 1 July
- `us-art-reserve-horse:0227` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Phillips R319: 'During the two days I fired 690 rounds' = the action of 2 and 3 July (marched on the morning of the 2d, daylight of the 3d); same sentence as 0127 which is changed to 2-3
- `us-art-reserve-horse:0228` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Taft R325: 'marched from Taneytown on the morning of the 2d', position 5 p.m. 2 July, firing 3 July; the list of ammunition expended during the engagement closes the report, so 2-3 July; nothing of 1 July (Reserve on the march)
- `us-art-reserve-horse:0229` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Edgell R326: the note itself says 105 rounds on 2 July and 248 on 3 July make the 353; as_of 1-3 contradicted the note and the report (2d and 3d only)
- `us-art-reserve-horse:0230` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Norton R327 'during the two days' fight': position taken 'on the 2d instant, about 4 p. m.'; same period (2-3 July) as his lines 0133 and 0215
- `us-art-reserve-horse:0234` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-05`: Rigby R332: placed in position on the morning of July 2, fired 2 July and at daylight of the 3d, 'remained in this position until Sunday afternoon, July 5'; the sentence ('no casualties whatever' / 'During the whole time I only fired 211 rounds') covers that whole stay, 2-5 July; 1 July is not in the report, so 1-3 July was wrong at both ends
- `us-art-reserve-horse:0255` (as_of) `1863-06-05/1864-02-28` -> `1863-06-05/1864-02-29`: NY3-S026: 'On June 5, 1863, Captain Taft was assigned to the command of the Second Brigade ... until February, 1864, during which time the battery was commanded by First Lieut. J. P. Denike': the source prints no February day, so the end 28 February cut off 29 February 1864 (a leap year); the end of the span is the last day of February
- `us-art-reserve-horse:0261` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: PA2-S036 tablet of Hampton's battery: 'served as a consolidated battery July 2d ... July 3d'; Battery H, First Ohio, came into position on Cemetery Hill on 2 July (Norton R327), the Reserve was not on the field on 1 July; same 2-3 July as the other lines of the same tablet source (0200-0203)
- `us-art-reserve-horse:0275` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Phillips R319 'During the two days I fired 690 rounds; ... 40 horses killed' = 2 and 3 July (sibling lines 0127, 0227)
- `us-art-reserve-horse:0277` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02`: History of the Fifth Massachusetts Battery: the sentences close Scott's notes headed 'SCOTT ON THE FIGHT OF JULY 2d' ('Camp of the Artillery Reserve July 2, 1863', the author wounded and out of the fight on 2 July); 'Seven men ... killed or died from wounds on the field. Twelve were wounded, and the loss of horses was about fifty' is the loss of that fight; 1-3 July was wider than the source
- `us-art-reserve-horse:0279` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02`: Same notes as 0277: 'Seven men of the Battery were killed or died from wounds on the field. Twelve were wounded' within Scott's 2 July notes; value.period set to 2 July. Phillips's report (both days) is the separate line

### us-cav

- `us-cav:0199` (waiver reason only) : range 1-3 July kept; the old reason said the day token 'belongs to other matter'; the sentence is the regiment's own statement of the arms it used at Gettysburg, made inside the 1 July narrative but about the battle as a whole (first use of carbines at Gettysburg), a state that holds through the three days; waiver reason rewritten

### cs-cav

- `cs-cav:0168` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02`: Stuart's report of the 3 July fight: 'that officer was wounded the day previous', so the day before the day narrated, 2 July; the old 1-3 July span is not what the sentence says (change.date set)
- `cs-cav:0177` (note only) : 9 June kept; the report's dateline prints July 12 and the text says 'the engagement of the 9th instant'; note rewritten to say the month is read from the engagement named in the heading (Brandy Station), not from this report's dateline
- `cs-cav:0182` (as_of) `1863-06-10` -> `1863-06-20`: White's signature closes the third of his reports in R586, the one headed 'June 20, 1863. General: ... on the morning of the 17th instant'; the old 10 June is the date of his first report (Brandy Station), not of this signature
- `cs-cav:0195` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: the same article says the three brigades (Hampton, Fitz. Lee, W. H. F. Lee) accompanied Stuart 'reaching Gettysburg on the 2nd of July'; 'at Gettysburg numbered' is therefore 2-3 July; the old waiver (2 July dates other matter) was untrue, removed
- `cs-cav:0266` (as_of) `1863-06-17` -> `1863-06-09`: the quote is in Munford's account of Brandy Station ('on the morning of the 9th ... orders of June 9'), not of Aldie; the old note and 17 June were wrong
- `cs-cav:0267` (as_of) `1863-06-20/1863-06-25` -> `1863-06-15/1863-06-30`: Goldsborough gives no day for Shippensburg; the only dates before it are the 13th of June (move to Winchester), 'the next afternoon' (the battle, 14 June) and the garbled '[8th of June' for the Potomac crossing; the old 20-25 June is not in the text; the march follows the day after the battle (15 June) and precedes the 1 July battle
- `cs-cav:0214` (note only) : range 15 June to 3 July kept; Early's article gives no day for Jenkins; 15 June is the day Ewell's report (OR27-2-R467) puts Jenkins' cavalry on the Potomac; note says so
- `cs-cav:0223` (as_of) `1863-06-15/1863-07-03` -> `1863-06-22/1863-07-03`: White's battalion was 'with my division'; the same article puts Early's own crossing of the Potomac two days after the 20 June return, 22 June (also in Early's report); the 15 June start was Jenkins' day, not the division's
- `cs-cav:0227` (note only) : range 10 June to 31 July kept: start is the day after Fleetwood (heading); the recapitulation prints no end; 31 July is an inference from Guild's return of the same division (to 1 August), and the note now says it is not printed

### cs-art-2c

- `cs-art-2c:0116` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Dance's report: 'The regiment arrived on the ground on the evening of July 1, too late to participate in the engagement of that day'; engaged 2 and 3 July; the 1 July start was the battle span, not this report's (value.period to match)
- `cs-art-2c:0117` (as_of) `1863-07-01/1863-07-03` -> `1863-07-02/1863-07-03`: Dance's report: 'The regiment arrived on the ground on the evening of July 1, too late to participate in the engagement of that day'; engaged 2 and 3 July; the 1 July start was the battle span, not this report's (value.period to match)
- `cs-art-2c:0118` (as_of) `1863-07-01/1863-07-14` -> `1863-07-01/1863-07-03`: Carter's report: intro says 'operations of my battalion in the battle of Gettysburg', starts 1 July; no day later than 3 July is named (Falling Waters and Manassas Gap undated); the 14 July end of the old range is not in the report

### cs-art-3c

- `cs-art-3c:0015` (as_of) `1863-06-15` -> `1863-06-15/1863-06-16`: Walker's report: span starts 'leaving the camps ... on June 15' but the assignment of battalions is undated in the sentence and Walker 'left camp on the morning of the 16th'; the single day 15 June stated a day the sentence does not
- `cs-art-3c:0018` (note only) : as_of 07-07/07-13 kept; Garnett's report dates neither the arrival at Hagerstown nor the crossing; the days are Walker's report on the corps artillery ('the corps arrived on the 7th', 'night of the 13th the corps left Hagerstown'); note corrected to say so
- `cs-art-3c:0063` (note only) : 2 July kept: 'On the morning of the second day ... dispatched Major Richardson'; value.note said 'on 2 and 3 July', reworded to the dispatch of 2 July
- `cs-art-3c:0071` (note only) : 13 July kept; the day is not in Garnett's report (only 'the night of the retreat from Maryland'): it is Walker's sentence 'On the night of the 13th, the corps left Hagerstown'; note corrected
- `cs-art-3c:0074` (as_of) `1863-07-02` -> `1863-07-01/1863-07-02`: McIntosh's report: 'first day's action' is used in the report's 1 July paragraph for 1 July ('during the first day's action'); here it follows the 2 July paragraph; the sentence is undated between the two days, so not 2 July alone (note rewritten)

## Pattern of the errors found

- Ranges widened to the battle span (1-3 July) where the report itself bounds the unit's presence: Fifth Corps artillery entered the field on the afternoon of 2 July; Cowan reached the field at 10 p.m. 2 July; Winslow, Rigby, Ames, Taft, Norton, Edgell, Phillips and Harn arrived on 2 July; the Reserve was not at Gettysburg on 1 July.
- Notes that said 'the quote does not state the day; as_of is the span of the battle' where the quote's own sentence or the text just before it names the day (us-art-reserve-horse:0064, us-art-corps:0151, 0220, 0225).
- as_of wider than the same line's own period or note (us-art-reserve-horse:0132, 0229).
- Days imported from a different report or a different matter: cs-cav (Aldie vs Brandy Station, the signature of a later report, a date range end taken from nowhere in the text).
- One untrue waiver reason (cs-cav:0195: the day token 'belongs to other matter') replaced by a true one.
- An invented end day: us-art-reserve-horse:0255 'until February, 1864' was cut to 28 February; the text prints no day and 1864 is a leap year, so the span now ends 29 February.

## Proposed rules (kit_evidence_rules.py was not edited)

1. ASOF_NOTE: flag a line whose note names days (or says 'the second day', 'on 2 July and ... on 3 July') that all lie in a narrower sub-range of as_of; the cases us-art-corps:0220, us-art-reserve-horse:0132 and 0229 were detectable that way.
2. Waiver truth: for an ASOF_REPORT_DAY waiver that says the day token 'dates other matter', require that the token is not in the same report paragraph as the quote (cs-cav:0195 had a waiver that was untrue).
3. Arrival cap: when the same report (or its heading) states the day the unit entered the field, an as_of range starting earlier should be flagged (Martin R221, Cowan R239, Rigby R332).
