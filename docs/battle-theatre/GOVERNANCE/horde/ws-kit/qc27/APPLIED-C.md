# QC-27 fixes, part C (the printed page of the lines that carried the range of the page model): applied

Lane: family 4 of the QC-27 second reader (qc27/second/s4.families.json): 294 evidence lines of state volumes whose printed_page was the string 'a-b' that the page model of the volume gives where the OCR lost the running heads, although the quote stands on one page that the held scan prints (161 determinable from the text layer and the heads, 3 across a break, 1 with no page found, 129 not located in the layer, 103 of those in the two volumes held as images only). Parts A and B (parallel lanes) own notes, dates, tiers, values and the Meade quotes; where a line was changed by them the page edit was applied to the live file after the merge, by line id. Decisions: DEC-QC27C-RANGE, -CROSSING, -CHAPTERPAGE, -MIFOLIO, -SAMETEXT, -NOTEPAGE, -VERIFY (`decision_log.md`). Record: this file, `CHANGED-IDS-C.json` (294 lines in 16 groups), `APPLIED-C-VERIFY.jsonl` (one re-read per changed line), the fixture `tests/governance/fixtures/qc27c_defect_lines.json` (32 lines as HEAD held them), tool `tools/bt/kit_evidence_qc27c.py`, tests `tests/governance/test_kit_evidence_qc27c.py` (12 tests), 5 selftest checks.

## Found / fixed / left
| Source (volume) | range lines | fixed | left (unreadable, waived) |
|---|---|---|---|
| New York at Gettysburg vol. 2 (NY-GB-1900-v2, image only) | 63 | 63 | 0 |
| Pennsylvania at Gettysburg 1914 vol. 2 (PA-GB-1914-v2) | 49 | 49 | 0 |
| Maine at Gettysburg (ME-GB-1898, image only) | 40 | 40 | 0 |
| Fox, Regimental Losses (FOX-1889) | 37 | 37 | 0 |
| Pennsylvania at Gettysburg 1904 (PA-GB-1904) | 26 | 26 | 0 |
| New York at Gettysburg vol. 3 (NY-GB-1902-v3) | 21 | 21 | 0 |
| Battles and Leaders vol. 3 (BL-3) | 20 | 20 | 0 |
| Pennsylvania at Gettysburg 1914 vol. 1 (PA-GB-1914a) | 15 | 15 | 0 |
| New York at Gettysburg vol. 1 (NY-GB-1900) | 13 | 13 | 0 |
| Michigan at Gettysburg (MI-GB-1889) | 10 | 10 | 0 |
| total | 294 | 294 | 0 |

Seven of the 294 run over a page break and carry printed_page_end (us-12c:0184 1128-1129, us-5c:0202 1064-1065, us-2c-1d:0229 333-334, us-cav:0301 798-799, us-3c-1d:0292, 0293, 0294 151-152). 49 lines changed a note that cited the range (54 edits; the lines are marked 'note' in CHANGED-IDS-C.json). The named examples: us-3c-1d:0236 348, us-2c-1d:0233 531, us-1c:0150 117, us-6c:0219 575 (the note says General Connor's oration), us-2c-2d3d:0166 405, us-2c-2d3d:0177 783, us-2c-2d3d:0536 121 and the 36 other FOX lines with the section span (each read on its own page: 25, 117, 121, 132, 134, 137, 139, 156, 159, 160, 162, 163, 164, 182, 203, 213, 231, 248, 263, 278, 297, 304, 307, 313, 385, 418, 462), us-6c:0207 396, cs-pickett:0124 365 (and the 14 sibling lines), us-3c-1d:0238 348, us-1c:0270 735, us-2c-1d:0236 334, us-1c:0737 11 (the line with no page found).

## The method (and what it caught)
1. Location. The page of each quote was found with a second engine (tesseract) on the page render (the PDF page of the held scan, `tmp/digits2/pdf`): on the text layer's page where the layer places the quote (191 lines), and for the two image-only volumes (103 lines) on pages chosen from the page model's range and the folios read on the scan, OCR'd after a local-contrast normalisation (the Google scans of New York vol. 2 are grey and the engine read nothing on 44 of the pages without it). A quote that the engine could not place was found by its words over the pages of the range and read on the whole page.
2. Reading. Every page was read by eye at 300 dpi on a crop (the running head or folio, and the lines of the quote); a page with its folio at the foot (Michigan, the inscriptions of PA-GB-1914-v2 p. 999) was read there; a page of the Maine volume that opens a chapter prints no folio and is the page between the folios of its two neighbours (8 pages, DEC-QC27C-CHAPTERPAGE).
3. Write. Edits are made on a scratch copy by `printed_page`, `printed_page_end` and the note strings only (the parsed line is compared with the expected line after each edit: any other member changed is an error), the checkers run on the copy, then the files are put in place.
4. Verify after the write. The edited lines were read again against the scan, one row each, in `APPLIED-C-VERIFY.jsonl`: 195 page blocks, 294 rows, 0 mismatches.

What the reading caught: (a) three of the second reader's 161 'determinable by the layer' pages are wrong (army-hq:0193 943 for 942, us-cav:0297 1174 for 1176, us-1c:0685 10 for 12); (b) identical passages on several pages (the Excelsior Brigade's inscriptions: the engine put the 72d and 74th New York on p. 572, where the 70th and 71st print the same words; p. 573 is theirs) and one first estimate of the lane's own that was a page off (us-3c-1d:0316, 876 for 875, fixed before the write); (c) the page model of Michigan at Gettysburg counts the folio at the foot of a page as the head of that page, so eight lines had a true page outside the model's range (DEC-QC27C-MIFOLIO); (d) four more lines across a page break than the three that the probe had found.

## Rule and tests
PAGE_RANGE_DETERMINABLE (error, waivable): `tools/bt/kit_evidence_qc27c.py`, in `RULE_CODES` (kit_evidence_rules.py), in the contract table of `kit_evidence_lib.py`, in the line check of `kit_evidence_check.py` and in `kit_evidence_selftest.py` (qc27c_tests). At the QC-27 snapshot it found 294 lines, 0 after; no waiver is needed because no line is unreadable on a held scan.
