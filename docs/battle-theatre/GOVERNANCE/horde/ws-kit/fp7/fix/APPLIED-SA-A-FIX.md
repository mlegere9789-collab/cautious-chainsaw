# FP7 scan-apply lane SA, batch A, fix pass (us-1c, Curtis): applied

Input: the second reader's four findings on the lines of APPLIED-SA-A. Every line was re-read on tmp/digits2/pdf/historyoftwentyf00curti.pdf at 300 dpi (pdf leaf = printed page + 10: leaves 165 = p. 155, 166 = p. 156, 170 = p. 160, 152 = p. 142; folio read, page viewed whole). Record: this file, `APPLIED-SA-A-FIX.jsonl` (11 re-read rows), `CHANGED-IDS-SA-A-FIX.json`. Decisions: DEC-SCANAPPLY2-A-FIX-DAYNOTE, -A-FIX-LOWERBOUND, -A-FIX-PRINTED, -A-FIX-HATTRIM. Base: origin/main-2hmypf at 99e5d0fc.

| finding | confirmed on the print | fix |
|---|---|---|
| 0222, 0225, 0228, 0231, 0234, 0750-0753: 'the sentence that opens the chapter' | confirmed: p. 155 opens with chapter IX 'Battle of Gettysburg', 'JUST BEFORE THE BATTLE', 'In the closing week of June, 1863, ...', then June 29 and 'Tuesday, June 30'; 'At an early hour on Wednesday morning, July 1' begins a later paragraph | notes say 'the paragraph beginning ...' and state what opens the chapter (day July 1, page 155, 156, 160 unchanged) |
| 0237: as_of 1863-06-01 'is that day' | confirmed: the print says 'became, after June 1st, 1863' | note says the print puts the change after June 1 and gives no later day, as_of 1863-06-01 is the day the print names and a lower bound. Moving to 06-02 was tried and rejected by the checker (ASOF_SRC_DAY, ASOF_DAY_IN_SUPPORT: June 2 is printed nowhere); the line carries the printed bound, marked |
| 0750-0753: value 'printed' a paraphrase | confirmed: print 'was double-quicked into line, without guns being loaded or bayonets fixed, which was done on the run' | value.weapons[0].printed is now 'without guns being loaded or bayonets fixed, which was done on the run' |
| 0238: no trim caveat on the value item | confirmed: the print says only 'Black Hats' peculiar to the Iron Brigade | the item carries the same caveat as 0222 etc.; quote, page 142, May 27 day and waiver re-checked and unchanged |

Rejected findings: none. Probes: grep of all evidence groups for 'the sentence that opens', 'opens the chapter', 'the guns not yet loaded' and the p. 155 note readings: only these lines (us-1c). Tiers: none changed. No quote token changed: no image_read, no crop-token table entry (qc26/CROPTOKENS.json, qc27/CROPTOKENS2.json untouched).

## Not done
Twelve other us-1c lines (0065, 0244-0248, 0316, 0401, 0412, 0413, 0465, 0765) stand at checker error for null pages or 'scan not held' notes of sources 0218, 0219 and 0749: later batches, not Curtis, untouched here.
