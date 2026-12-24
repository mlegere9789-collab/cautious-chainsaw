# Scan-apply lane B, batch F: cs-cav, cs-heth, cs-rodes

Base: origin/main-2hmypf at f63dd546 (acquisition lane B: 47 scans from the archive.org /cors/ route). Input: qc25/ACQUIRE-2026-12-24-B.md (sections B, E, F), HELD-INVENTORY.json, the scans in tmp/digits2/pdf (nothing downloaded by this lane). Record: this file, `APPLIED-SB-F.jsonl` (19 rows: 16 lines changed or re-read and changed, 3 read and left), 17 note readings `scanapplyb-f-*` (digit-scan-record.json note_readings, 300 dpi crops in digit-reads/), decisions DEC-SCANAPPLYB-F-* in decision_log.md.

## Lines changed (16: 13 of cs-cav, 1 of cs-heth plus its source record, 1 of cs-rodes)
| id | scan | change |
|---|---|---|
| cs-cav:0166, 0167 | Clark vol. 1 p. 425 (leaf 489) | printed_page 425; line-end join Lieutenant-Col-/onel named; the note had put 'the afternoon of the 2d' on the Hampton Brigade's fight, the page puts it on the small force's coming out 'successful ... at Gettysburg', and the sentence of the Hampton fight has no day |
| cs-cav:0175, 0180 | Clark vol. 1 p. 424 (leaf 488) | printed_page 424; the page prints Harmon (the 'scan not held' sentences replaced; the Official Records' Harman stays as the value.name and the conflict stays named); the 2,900-characters measure of 0180 became 'the page before (p. 423)' |
| cs-cav:0183 | Clark vol. 1 p. 424; p. 606 and p. 609 (Twelfth Regiment) | printed_page 424; the two identification anchors read |
| cs-cav:0186 | p. 424 | printed_page 424 |
| cs-cav:0191 | p. 423 | printed_page 423; the one dash is an unspaced em dash |
| cs-cav:0194 | p. 425 (anchor p. 424 confirmed) | printed_page 425 |
| cs-cav:0205 | Beale p. 60 | printed_page 60; the layer's 'ist' is the old-style 1 of 1st |
| cs-cav:0255 | Beale p. [15] | printed_page 15 (folio in brackets at the foot of the chapter's first page); year 1862 read from the chapter heading, not the page |
| cs-cav:0267 | Goldsborough p. 284 | printed_page 284; **as_of 15 to 30 June -> 18 to 30 June 1863** (the page prints 'The battery crossed the Potomac on the 18th of June, and that day joined Jenkins'; the layer printed '[8th' and the old note said the day was not used); 'range' (layer 'rantje') named, the quote keeps the layer's word |
| cs-cav:0268 | Goldsborough p. 285 | printed_page 285 |
| cs-cav:0296 | SHSP vol. 6 p. 21 (leaf 29); SHSP vol. 5 p. 166 re-read | the 'scan of vol. 6 is not held' parenthesis replaced by the reading |
| cs-heth:0199 | Clark vol. V p. 120 (leaf 166; held copy differs from the Emory layer of the offset) | printed_page 120; figures 549, 800, 250, 550 read on the worn print; the article's title leaf read; source record cs-heth:0192 names the held scan |
| cs-rodes:0288 | Thomas p. 96 (leaf 140) and p. 154 (leaf 206) | printed_page 96 (found: the roll leaf, not the Doles biography); the layer's '1803' of Freeman's entry is 1863 on the page; unread details of other roll entries and 'from the spring of 1861' removed from the note |

No quote was corrected (no correction qualifies for image_read: the only differing word, range for rantje, is not a digit, ordinal, number word or name), so no crop enters qc26/CROPTOKENS.json or qc27/CROPTOKENS2.json.

## Read and left
cs-rodes:0286 (Evening Star, 7 July 1863 p. 2: the Chronicling America page is not held; the acquisition lane's lookup failed and is recorded: unreadable), cs-cav:0212 and cs-cav:0239 (derived lines, no source scan).

## Probe
Every line of the three groups was probed by script for a null printed_page or a note that says a scan is not held, against the sources held in HELD-INVENTORY.json: the 13 + 1 + 1 lines above plus cs-rodes:0286, 0212, 0239 are all of them (cs-cav:0296 is the only line that carries a 'not held' sentence about a volume that is a different source than the line's own).

## Verification (sparse worktree, one check at a time)
`kit_evidence_check.py <group> --coverage --require-complete`: cs-cav, cs-heth, cs-rodes exit 0; the same with `--strict`: exit 0, 0 errors. `kit_evidence_selftest.py`: 714 checks, 0 failed. `check_governance.py`: exit 0 (check_report.json restored). `pytest tests/governance/test_kit_evidence_qc26a.py test_kit_evidence_qc27a.py`: 52 passed.
