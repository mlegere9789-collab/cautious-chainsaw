# SCANAPPLY2 batch C: Polley, Hood's Texas Brigade (cs-hood) and Longstreet 1896 (cs-pickett:0077), applied against the held scans

Base: origin/main-2hmypf 56b3b78f (acquisition lane 2026-12-24). Record: this file, `APPLIED-SA-C-VERIFY.jsonl` (one re-read row per changed line, 11 rows), `CHANGED-IDS-SA-C.json`, 16 note readings in `digit-scan-record.json` (keys `scanapply2c-*`, crops `digit-reads/scanapply2c-*.png`, 300 dpi grey renders of the held scans), decisions `DEC-SCANAPPLY2-C-*` in `decision_log.md`.

## Scans and editions
- `hoodstexasbrigad00poll.pdf` (cs-hood:0154): title page (leaf 13) prints 'Hood's Texas Brigade, its marches, its battles, its achievements, by J. B. Polley ... The Neale Publishing Company, New York and Washington, 1910': the book the source names. Leaves of the PDF read (the offset is not constant, the volume has plates): leaf 172 = p. 138, 173 = 139, 174 = 140, 175 = 141, 336 = 288, 339 = 289; leaf 337 is the unnumbered plate facing p. 288, leaf 338 its blank back. The folio of every page was read on the image.
- `frommanassastoap00long.pdf` (LONGSTREET-1896): title page (leaf 7) prints 'J. B. Lippincott Company, Philadelphia, 1896'; leaf 374 = printed p. 314.

## Lines changed (11)
| id | change |
|---|---|
| cs-hood:0190 | printed_page 288; note rewritten from the print: 'Company G' is the caption of the plate leaf facing p. 288 (the text layer behind the second anchor reads the name 'Burkoughs'; the scan prints Burroughs); the sentence 'Burroughs's flag is unrolled while the brigade was forming' is replaced by what pp. 288-289 print (the bearer unrolled the flag while the brigade was forming and a Federal battery fired; the battery was captured 'in less than ten minutes'; 'In another twenty minutes' the regiment was in the Devil's Den); 'before the advance' is marked as read from that order, not printed. Quote, digits (July 2, 1863), tier documented, as_of unchanged: the page prints them as the line has them |
| cs-hood:0215 | printed_page 139; the note's claim that the text 'places' the incident on the 11th and 12th is replaced by what pp. 138-139 print: the 11th and 12th are the days of the account that leads into the incident, the print dates no incident, the 13th is printed as the day the battle began; tier inferred, as_of and waiver unchanged |
| cs-hood:0216-0219 | printed_page 141; 'roused out on the 18th of March' replaced by the print's 'the rest of the brigade was not disturbed until the 18th of March'; the days of the as_of basis (the 15th on p. 140, the 18th on p. 141) and 'Falling Creek, four miles south of Richmond' (p. 140) read on the image |
| cs-hood:0220-0223 | printed_page 141; the quote keeps the layer's capital in 'Inventive' (the page prints 'inventive'): named in the note with its 300 dpi note reading; not corrected, because an image reading may carry only digits, ordinals, number words and names the line states (DEC-SCANAPPLY2-C-1) |
| cs-pickett:0077 | printed_page 314; the note's 'in the chapter comparing the assaults of Fredericksburg and Gettysburg' (a heading of the text layer, not on p. 314) replaced by the paragraph of p. 314 that compares Meade's charge with Pickett's, Pettigrew's and Trimble's; the figure 'four thousand seven hundred' read on the image; tier inferred (the day 3 July is not printed), value unchanged |

## Probes
- Other lines of cs-hood citing cs-hood:0154: none (the ten lines are all of them). Other lines of cs-pickett citing LONGSTREET-1896: none (0077 is the only one; the other matches of the string in those two files are the search records of gap lines). 'scan not held' notes in cs-hood and cs-pickett: none.
- Before the edit `kit_evidence_check.py --strict` reported 10 errors in cs-hood and 1 in cs-pickett (the scan-held rules for the page-null lines); after it, 0 and 0.
- No quote token was corrected, so no image_read, no digit-scan-record `lines` entry and no entry in qc26/CROPTOKENS.json or qc27/CROPTOKENS2.json is needed (those tables hold the crops of image_read lines only); tests/governance/test_kit_evidence_qc26a.py and qc27a.py pass (22 and 30).

## Checks run (one at a time)
`kit_evidence_check.py cs-hood --coverage --require-complete`, `--strict` (0 errors), `--verify-images` (9 image_read lines verified, 0 failed); the same for cs-pickett (0 errors); `kit_evidence_selftest.py` (666 checks, 0 failed); `check_governance.py` (ok, check_report.json unchanged); pytest qc26a and qc27a.

## Not done / limits
- The dashes of the Polley lines (the page joins em dashes to the words; the quote has spaced hyphens, the layer's folded form) are not an image-read token and stay as the layer folds them; the notes of 0215 and 0220-0223 say so.
- cs-hood:0215's window (11-12 December 1862) is kept as the line's; the print gives no day for the incident (see DEC-SCANAPPLY2-C-2).
