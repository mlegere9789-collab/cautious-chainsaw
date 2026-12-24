# Scan-apply lane, batch B (us-2c-2d3d, us-12c, us-11c): applied

Base: origin/main-2hmypf at f63dd546 (acquisition lane B: 47 scans from the archive.org /cors/ route). Input: horde/ws-kit/qc25/ACQUIRE-2026-12-24-B.md (sections B, E, F), HELD-INVENTORY.json, and a probe of the three groups for every line with a null page or a note that says 'not held', 'no PDF', 'text layer only' or 'archive host is refused'. No volume was downloaded: every scan read lives in tmp/digits2/pdf/ of the main checkout. Record: this file, `CHANGED-IDS-SB-B.json`, `APPLIED-SB-B.jsonl` (one re-read row per changed line: 35 evidence lines and 4 source records), 56 note readings `sb-*` with 300 dpi crops (digit-scan-record.json note_readings, digit-reads/sb-*.png), one image_read crop (digit-reads/us-2c-2d3d-0565.png, entry in digit-scan-record.json lines and in qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json). Decisions DEC-SCANAPPLYB-B-LINES, -NOTEREAD, -FALSE, -PAGE, -STAYS.

## Method
Each line was found on its leaf (pdftotext locator on the text layer where the scan has one, by eye on the folios where it has none), rendered at 300 dpi (pdftoppm), looked at, and compared with the line: the quote word for word, the printed folio (the running head of Howard, Seville and the others is read for the book or the section, the folio under or beside it for the page), every figure, name and ordinal of the quote and of the note, and each sentence of the note that speaks of the print or of the layer. A crop of the page lines that a note states is kept for each statement that names a resolution.

## The 35 evidence lines
| Source (held scan) | Lines | What the page showed |
|---|---|---|
| Seville 1884 (historyoffirstre00sevi) | us-2c-2d3d:0326, 0341, 0342, 0343, 0346, 0565, 0566, 0567, 0568, 0569, 0577, 0581 | pages 82 (0326, 0341-0343, 0346), 18, 30, 49, 28, 41, 93; 0326: 'command' lower case where the layer prints 'Command' (quote keeps the layer's capital); 0341-0343: the sentence begins at the foot of p. 81; 0346: 'Spring-/fields' joined; 0565: the damaged day is the 18th (quote corrected with image_read, open gap closed); 0566, 0581: 'THE FIRST WINTER CAMP' is a sub-head on p. 29 after the landing of p. 28, not a chapter that opens on 21 October (note and ASOF_ENDPOINT waiver rewritten); 0568: the morning of 21 October is the next paragraph; 0569: 'large' (layer 'laree', quote keeps the layer) and 'the 10th' (layer 'loth') read on the page |
| Murphey 1866 (fouryearsinwarhi00murp) | us-2c-2d3d:0383 | p. 79; the title page prints the author as Murphey; the anchors' layer garbles ('AV.', 'bo togotten') named |
| Roster of the Twelfth New Jersey (rosteroftwelfthr00unit) | us-2c-2d3d:0347 | p. 31 of the oration of Colonel William E. Potter, dated 22 February 1875 on its heading leaf (caption title only, no imprint) |
| Simons 1888 (reghistonehun00simorich) | us-2c-2d3d:0434, 0435, 0436 | pp. 20, 49, 113; 0436: 'July 2d, 1863' is the caption of the engraving on p. 111, not a heading of the passage |
| Willson 1870 (disasterstruggle00will) | us-2c-2d3d:0437, 0491, 0557, and the notes of 0256, 0258, 0259, 0284 (OR27-1 quotes, page already set) | pp. 187, 333 (the opening page of the History of the Colors, no folio printed; the next leaf prints 334), 369; the Wheeler, Herendeen, Holmes and Sherman sketches (pp. 377-378, 536, 390, 307, 385) read on the scan: the figure 4th of p. 390 is the page's own |
| Bates, Pennsylvania Volunteers vol. II 1869 (historyofpennsyl02bate) | notes of us-2c-2d3d:0267, 0268, 0269, 0270 | pp. 798, 802, 805 (the day 3 July of the rolls read on crops), 832 (not 832-833) |
| Sawyer pamphlet (eighthohioatget00sawygoog) | us-2c-2d3d:0210, 0352, 0367 | the held scan is the 19-leaf pamphlet 'Ohio's Day at Gettysburg ... Remarks by General Franklin Sawyer' (14 September 1887); pp. 6, 7, 6; the page itself prints 'tre foil' (the notes said the OCR reads it); value.printed of 0367 follows the print; pp. 3, 5, 8 of the address read for the day |
| Scharf 1888 (historyofdelawar11scha) | us-2c-2d3d:0575 | p. 341 in vol. 1 (title page 'Vol. I.', contents of Volume I: The Civil War p. 329), not vol. 2; the year 1862 and the day 8th read on the page; the open gap closed |
| Marvin 1889 (fifthregimentcon1899marv) | us-12c:0199 | p. 97; 'carrying' (layer 'carrjdng', quote keeps the layer); pp. 98 and 99 read for the evening and the diary of 25 May |
| Aldrich 1904 (histbattery00aldrrich) | us-12c:0284 | p. 209 (the command goes on at p. 210); the exclamation marks are tight on the page |
| Howard 1907 vol. 1 (autobiographyofo01howa) | us-11c:0276 | p. 429 (folio at the foot; running head carries the book's title), not p. 408; the dating sentence is on p. 426 |

Source records changed (4): us-2c-2d3d:0003 (Murphey), 0006 (caption title, no imprint, 1875 is the oration's date), 0550 (title now vol. 1), us-11c:0274 (title page and folio convention).

## Probes
- Probe of the three groups for null pages and for 'not held', 'no scan', 'no PDF', 'PDF of', 'text layer only', 'held as a text layer', 'archive host is refused': 27 evidence lines with a null page whose volume is held (the ACQUIRE list, section B), and 13 lines of us-2c-2d3d whose notes say that no scan or PDF is held; 8 of the 35 lines changed are not on the ACQUIRE list: us-2c-2d3d:0256, 0258, 0259 cite Willson and 0267, 0268, 0269, 0270 cite Bates vol. 2 in their notes while their source is OR27-1 (no inventory line names them), and us-2c-2d3d:0284 cites Willson's sketch of Lieutenant Sherman without a page (the quote is OR27-1 p. 191).
- Stay as they are (volumes not held): us-2c-2d3d:0232, 0233, 0234, 0291 (Massachusetts Soldiers, Sailors, and Marines, 1931), 0237 (Michigan in the War, Official Army Register, Michigan), 0262 (Official Roster of the Soldiers of the State of Ohio): DEC-SCANAPPLYB-B-STAYS.
- No line of these groups was unreadable: the ids unreadable (recorded as failed) are none.

## Not changed on purpose
- The quote of every line except us-2c-2d3d:0565 (the contract carries only digits, ordinals, number words and the line's own names; the layer's 'Command', 'laree', 'carrjdng', the spaced marks and the joined line-end hyphens are named in the notes).
- Tier and as_of of every line; the documented tier of us-2c-2d3d:0341-0343 (Seville prints the sentence word for word for the three regiments named in it).
- The ledger and staged rows of the Horner's Mill passage (p. 408 and p. 413 of Howard, DEC-ACQUIRE-B-2) are not edited here; no line of these groups cites them.

## Verification (sparse worktree, one check at a time)
`kit_evidence_check.py us-2c-2d3d --strict --coverage --require-complete --verify-images`: exit 0, 0 errors (67 image_read lines verified, 0 failed); us-12c and us-11c `--strict --coverage --require-complete`: exit 0, 0 errors; `kit_evidence_selftest.py`: 714 checks, 0 failed; `pytest tests/governance/test_kit_evidence_qc26a.py tests/governance/test_kit_evidence_qc27a.py`: 52 passed. The strict run first found 12 errors in the first wording of the notes (a 12-word stretch repeated within a note, and quotation marks round words that no held text prints), all fixed before the lines were committed.
