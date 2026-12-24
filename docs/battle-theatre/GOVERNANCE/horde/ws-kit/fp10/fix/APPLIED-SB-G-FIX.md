# FP10 scan-apply lane, batch G: fix pass (second reader)

Input: eleven defects of the second reader on batch G (us-3c-1d:0417-0426, us-5c:0241, digit-scan-record.json). Record: this file, `APPLIED-SB-G-FIX.jsonl` (11 re-read rows), note reading fp10sbgfix-us-3c-1d-0417-p16-29th (300 dpi crop in digit-reads/). Decisions DEC-SCANAPPLYB-G-FIX-1 to -3. Scans re-read at 300 dpi: Rauscher pdf pages 33 (p. 12), 35 (p. 13), 41 (p. 16); Macnamara pdf pages 56 (p. 35), 57 (p. 36).

## Confirmed and fixed
| Line(s) | Defect | Print | Fix |
|---|---|---|---|
| us-5c:0241 | note: the quoted sentence 'runs on at brought together at to p. 36' | p. 35 ends the sentence at 'that time.'; 'So that our new army, so hurriedly brought together at' is the next sentence and runs over to p. 36 | note rewritten; it also says the next sentence names Bull Run but no day |
| us-3c-1d:0422-0426 | note says 'inferred for 1 to 3 July', as_of is 2 to 3 July | the print has no July date; the note's own basis is 2 to 3 July | 'inferred for 2 to 3 July 1863' |
| us-3c-1d:0418-0421 | as_of end 1862-09-30 unsupported, inconsistent with 0417 | p. 16: 'Early on the 29th of August ... broke camp'; p. 12: Camp Banks; no 30 September anywhere in the anchors | as_of 1862-08-01/1862-08-29, note sentence of 0417; 'Germantown camp' (the print of p. 16) named, Camp Banks as the p. 12 camp (0417's note adjusted to the same wording, as_of unchanged) |
| digit-scan-record.json, fp10sbg-us-3c-1d-0422-p13-preserve | said 'close of the war.' is on the crop's next line | the crop ends at 'until the' | description limited to the crop |
| digit-scan-record.json, fp10sbg-us-5c-0249-p11-22nd-23rd | listed '6 A. M.' | below the crop box; crop ends at 'breakfast was served at' | description limited to the crop (the line-end mus-/ter stated) |

New crop: fp10sbgfix-us-3c-1d-0417-p16-29th (the p. 16 line 'Early on / the 29th of August ... broke camp').
No quote, printed page, tier or value changed. Rejected: none.

## Checks
See the verification block of the commit.
