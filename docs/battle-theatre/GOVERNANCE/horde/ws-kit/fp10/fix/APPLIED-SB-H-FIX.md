# FP10 scan-apply lane B, batch H (us-cav): fix pass (second reader)

Input: four defects of the second reader on batch H (us-cav:0273-0299 and two records of library/acquired-scans.json). Record: this file, `APPLIED-SB-H-FIX.jsonl` (5 re-read rows), digit-scan-record.json (3 note readings: box, crop and description), library/acquired-scans.json (2 notes). Decisions DEC-SCANAPPLYB-H-FIX-CROPS, -SCANS, -ASOF. Scans re-read at 300 dpi from tmp/digits2/pdf/ (Gracey pdf page 173; Rodenbough pdf pages 311, 312, 318; Lang pdf pages 207, 208 at 130-150 dpi). Nothing downloaded.

## Confirmed and fixed
| Item | Defect | Print | Fix |
|---|---|---|---|
| fp10sbh-us-cav-0273-p167-armed (lines 0273, 0274) | the reading says 'General Buford's Division', the crop (y 795-1265) ends at 'Gen-' | p. 167: 'extreme advance of Gen-' / 'eral Buford's Division' | box widened to y 795-1330, description limited to the crop, line-end break stated |
| fp10sbh-us-cav-0277-p294-sabre (line 0277) | the reading says 'The Regular Brigade ... third in the column. The Sixth ...'; the crop started at 'ported by the First Cavalry' | p. 294 prints that sentence above, 'closely sup-' / 'ported by the First Cavalry' | box 195,835,1600,1462, description rewritten from the crop |
| fp10sbh-us-cav-0299-p287-platoons (line 0299) | the reading goes on to 'obliged to break by fours ... black-thorn shrubs'; the crop (y 2110-2230) ended at 'coming on a fence, was' | p. 287, the five lines 'the enemy's cavalry ... Nothing was im-' | box 100,2105,1710,2400, description rewritten line by line |
| acquired-scans.json, loyalwestvirgini00lang | leaf 208 / p. 164 called 'the Sixth West Virginia Cavalry at Hunterstown and Round Top' | p. 163 (running head 'First active service of the First W. Va. Cavalry', 'Regimental History', Dr. Capehart, surgeon of the First West Virginia Cavalry) and p. 164 are the First West Virginia | note corrected |
| acquired-scans.json, fromevergladetoc00rode | leaf 312 / p. 288 called 'the charge of the Second at Fairfield' and read against 0277 | p. 288 is the Second at Beverly Ford, 9 June; 0277 is on p. 294 (leaf 318); 0299 is on p. 288 | note corrected: 312 = p. 288 for 0299, 314 = p. 290 for 0278-0280, 318 = p. 294 for 0277 |

No evidence line (quote, page, tier, as_of, value, note) changed: every word the lines quote was inside the crops, as the second reader said.

## Not changed
- us-cav:0299, as_of_basis: the day (1863-06-09) is printed on p. 285 ('ready to move at daybreak on the 9th') and in the dispatch of p. 290 ('CULPEPER, June 9, 1863.'). In the text layer the first lies 7,315 and the second 9,448 characters before the quote; AS_OF_BASIS allows 6,000. The note already says where the day is printed and that the page of the passage prints none beside it. A disclosed limitation of the rule, not a wrong value: recorded (DEC-SCANAPPLYB-H-FIX-ASOF), no waiver invented.

## Checks
See the verification block of the commit.
