# FP10 scan-apply lane B, batch C: fix pass (second reader)

Input: eleven defects of the second reader on batch C (us-1c:0682, 0721, 0772, 0775, 0776, 0778, six note readings of digit-scan-record.json). Record: this file, `APPLIED-SB-C-FIX.jsonl` (17 re-read rows), the six crops re-cut in digit-reads/. Decisions DEC-SCANAPPLYB-C-FIX-1 to -3. Scans re-read at 300 dpi: Official Army Register part VI pdf page 50 (p. 38), Revised Roster of Vermont Volunteers pdf page 567 (p. 549), Smith 76th New York pdf pages 80 (p. 76) and 258 (p. 254), Aldrich pdf pages 250 (p. 204) and 266 (p. 218).

## Confirmed and fixed
| Line or record | Defect | Print | Fix |
|---|---|---|---|
| us-1c:0775, 0776 | the quote keeps the layer's comma before 'James F. Vaughan' and the note does not name it | p. 38 prints no comma there: a short vertical speck at the left edge of the Vaughan row, no footnote mark | note names the comma, as the note of 0774 does; quote unchanged (layer text) |
| us-1c:0772 | note says each dotted leader read as a space; the quote keeps '..' in 'Pattison ..30 Apr.' | the leader of that row is two dots (the name runs to the date column) | note says so and that the quote keeps the two dots |
| us-1c:0778 | rank_printed 'Lieut-Colonel' (layer) | the heading is 'Lieut.-Colonel.' | rank_printed 'Lieut.-Colonel'; the note says the quote keeps the layer's 'Lieut-Colonel.' (punctuation only) |
| note reading scanapplyb-c-us-1c-0778-p549-roster | crop started at the column rule | the heading, the muster line and 'Field and Staff.' stand above it | crop re-cut from y 400 (heading to the last row) |
| note reading scanapplyb-c-us-1c-0771-p38-footnotes (and the notes of 0769 to 0776) | crop cut the NOTE line; notes wrote a hyphen | the print has an em dash after NOTE. | crop re-cut to y 3000; the eight notes and the reading write the em dash |
| note readings 0253-p76-anchor, 0254-p254, art-corps 0299-p204, 0364-p218 | the crop ended before words the reading states | the words are on the page | the four crops re-cut so that each stated word is inside; descriptions mention the line breaks |
| gaps us-1c:0682, 0721 | the list of Seventh Indiana rows set aside is incomplete | p. 38: Watson '3 Aug.,', Robertson '10 July,', King '10 July,' print no year (with the seven named, ten rows); Hall '10 July, 64'; Atwater '17 Nov., 63'; Anderson '11 July, 64'; Jewell '25 Aug., 63'; Burlingame, Miller, Duffield and Linigar print 'a. w. m.' | the sentence names all of them with the reason (edited through tools/bt/kit_gap_open.py); the sentence on the Sixteenth Vermont checked and stands (p. 549: ten rows, two adjutants, two assistant surgeons, 'Must. out Aug. 10, '63'; Bridgman 'Resgd. Jan. 12, '63') |

No quote, page, tier or as_of changed. Rejected: none.

## Checks
`kit_evidence_check.py us-1c` and `us-art-corps` with `--coverage --require-complete` then `--strict`: exit 0. `--verify-images` not run: no image_read line and no crop of an image_read changed (the six crops are note readings; qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json take no entry). `kit_evidence_selftest.py`: 714 checks, 0 failed. `check_governance.py`: exit 0 (check_report.json unchanged). pytest test_kit_evidence_qc26a.py and test_kit_evidence_qc27a.py: 52 passed; test_kit_evidence_digitread.py: 34 passed.
