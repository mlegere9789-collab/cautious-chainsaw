# FP3 fix lane Y: cs-rodes, cs-cav, cs-hood, cs-johnson

Ids: fp3/fix/IDS-Y.json (8 confirmed defects, 23 confirmed borderline, 4 unreadable). Every id was checked against the held text and, where a digit, ordinal or punctuation decides the claim, against a 300 dpi render (OR27-2 pdf pages 293 and 735). Re-read rows: APPLIED-Y-VERIFY.jsonl (47 rows, all ok after the edits below).

## Defects (8, all fixed)
- cs-cav:0168 (and sibling 0169): note named 'Stuart's report of 3 July'; R565 is dated 20 August 1863 (offset 2556637).
- cs-cav:0172: as_of 1-3 July for Cochrane contradicted by the sketch (3 July is Bouldin's, no day is printed for Cochrane): as_of and the waiver dropped, note rewritten (DEC-FP3Y-NOSPAN).
- cs-cav:0206: basis taken_into_action -> estimate_in_report, value.note (scan p. 729 read at 300 dpi: 'left camp on the morning of June 9, with 220 men').
- cs-cav:0240: the note said the quote carried a sentence it did not: note rewritten, the opening of the sentence anchored.
- cs-hood:0150: the paragraph order of Hillyer's report stated correctly (two paragraphs stand between the loss sentence and 'On the next day (3d instant)').
- cs-hood:0172: quote extended to 'the remainder, from the character of the rents, by fragments of shell'; value and statement carry 'seem'; hedge field.
- cs-hood:0213: as_of 26 June-4 July 'as the kit reckons it' dropped (DEC-FP3Y-NOSPAN).
- cs-rodes:0049: quote corrected to the scan with image_read (crop, scan-record entry); same for the siblings cs-rodes:0062 and 0063 (DEC-FP3Y-OCRPUNCT).

## Borderline (23)
- cs-cav:0167 note (initials are in the anchor), 0175 rank_printed Colonel, 0176 rank_printed Major, 0195 value.scope with the three brigades named (p. 164 of SHSP vol. 5 prints the list, not p. 165) and the same scope on alt A cs-cav:0194, 0232 note (day printed on p. 154 of the Laurel Brigade; same for 0231).
- cs-johnson:0191 note brought to the army-wide reading of its 38 siblings; 0220-0224 note: the day is printed (p. 297, p. 298).
- cs-rodes:0243-0265 (12 ids) and their 11 identical siblings 0221-0241: the one-half and one-fourth clauses each carry their own days in value.items[0].note and the note; the declared span stays (DEC-FP3Y-DARKESVILLE).

## Unreadable (4): cs-hood:0188, 0189, 0224, 0226 (CMH Alabama and Texas extended editions not held as scans): recorded in UNREADABLE-Y.json, lines unchanged.

## Families probed over all lines of the 26 groups
OCR-corrected glitch (3 hits, all fixed, 0 elsewhere), 'as the kit reckons it' (1, fixed, 0 elsewhere), left-camp basis kind (1 fixed, 1 in us-cav:0187 left to its lane), quote-carries-unquoted (1, fixed), 'not printed beside the passage' / 'report of 3 July' / paragraph-order sentences (table FALSE_SENTENCES, 7 patterns, 0 elsewhere). Probed without a hit in the four groups: scan-not-held claims (one note, cs-hood:0187: no PDF of Norton 1913 is in HELD-INVENTORY.json or under tmp/, so the claim stands), 'evening' notes (not judged: they need a source reading per line), name-letter misprints of initials (16 candidates by a script; their contexts are the layer misprints that notes already declare; none confirmed as a new defect). The OR27-1 p. 450 probe: no line of the four groups cites OR27-1.

## Open
The bayonet line of the 1st Maryland Battalion needs a re-run of the gap search (DEC-FP3Y-1MDBN).
