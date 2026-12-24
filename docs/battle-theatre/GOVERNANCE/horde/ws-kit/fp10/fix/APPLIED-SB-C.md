# FP10 scan-apply lane B, batch C: groups us-1c and us-art-corps

Base: origin/main-2hmypf at f63dd546 (acquisition lane B). Input: qc25/ACQUIRE-2026-12-24-B.md (sections B, E, F), qc25/HELD-INVENTORY.json, library/acquired-scans.json. Method of fp9/fix/APPLIED.md and fp8/fix/APPLIED-R3.md: each cited page rendered at 300 dpi (pdftoppm), looked at, and compared with the line's quote, printed page, attribution, ordinals, names, numbers and every note sentence. Record: this file, `APPLIED-SB-C.jsonl` (30 rows: one per changed line, source record and gap), 14 note readings scanapplyb-c-* (digit-scan-record.json, crops in digit-reads/), decisions DEC-SCANAPPLYB-C-PAGES, -NOTEREAD, -REGISTER, -GAP.

## Lines changed (30)
| Id | Volume and page read | Change |
|---|---|---|
| us-1c:0769-0776 | Official Army Register part VI p. 38 (pdf page 50) | printed_page 38; the scan sentences added; 0771, 0773, 0774: the 'scan not held' sentences replaced (0771 '*' and its footnote 'March 6, 1865'; 0773 the mark is a dagger, footnote 'January 20, 1865', the double dagger is Hadley's 'January 21, 1865'; 0774 no footnote mark, a vertical speck); 0776 names the row of William Davis ('31 Nov.,' with no year) |
| us-1c:0778-0782 | Revised Roster of Vermont Volunteers p. 549 (pdf page 567); engagements p. 548 | printed_page 549; the layer's commas as full stops or slashes, 'Must, out', the heading 'Lieut.-Colonel.' and a stray '1' (0778, where the page has the column rule) named; the engagements list 'Gettysburg, Pa., July 1, 2 and 3, 1863' is on p. 548 |
| us-1c:0253, 0254 | Smith, 76th New York p. 213 (and the foot of p. 212, anchor p. 76), p. 254 | printed_page 213 and 254; the quotes are the page's words |
| us-1c:0519, 0520 | Williams, Life in Camp p. 26, p. 133 (entry opens on p. 132) | printed_page 26 and 133; no year beside either entry (as the notes say) |
| us-1c:0700 | Bates vol. 2 p. 219 | printed_page 219; the day 28 April is printed ('2Sth' is the layer); the 'scan not held' sentence removed; 'ofiBcers' and the spaced hyphens named |
| us-1c:0764 | Lossing vol. 3 p. 60 | printed_page 60; the layer's 'Hag' is 'flag' on the page; comma for the layer's full stop |
| us-art-corps:0299, 0364 | Aldrich p. 204, p. 218 | printed_page 204 and 218 |
| source records us-1c:0768, 0777, 0220, 0518, 0687, 0748, us-art-corps:0001 | title pages | us-1c:0768 title: 1867 -> 'Washington, 31 August 1865' (the title page); the notes say that the scan is held |
| gaps us-1c:0682, 0721 | Register p. 38; Vermont roster | the sentences 'the scan of the roster is not held' and 'ditto mark / month misread / name damaged' rewritten against the scans (tools/bt/kit_gap_open.py) |

Read and left unchanged: us-1c:0765 (Miller, a plate page with no folio; waiver already states that the scan was read), us-1c:0244-0247 (Davis, front matter, roman folios).

## Not changed, with reasons
- No quote was corrected: every difference between the layer and the print is punctuation, spacing or a letter of a word that no image_read can carry (the contract: digits, ordinals, number words and names the line states); each is named in the note and the quote keeps the layer's text.
- The first anchor of us-1c:0700 (p. 216) was located on the text layer, not read on the image; the note says so.

## OPEN WORK (recorded in DEC-SCANAPPLYB-C-GAP, not decided)
Lines for Abrams, Robbins and George W. New of the Seventh Indiana (names legible on the scan, damaged in the layer; image_read crops needed) and the company officers of the Sixteenth Vermont (roster p. 550 onward) are not entered in this pass.

## Verification (sparse worktree, one check at a time)
`kit_evidence_check.py us-1c` and `us-art-corps` with `--coverage --require-complete`, then with `--strict`: exit 0 for both, 0 errors (the us-1c runs on the final file are those of tools/bt/kit_gap_open.py, which runs both on the final content before replacing it). `--verify-images` not run: no image_read line and no crop of an image_read changed (the 14 crops are note readings; qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json take no entry). `kit_evidence_selftest.py`: 714 checks, 0 failed. `check_governance.py`: exit 0 (check_report.json unchanged). `pytest tests/governance/test_kit_evidence_qc26a.py test_kit_evidence_qc27a.py`: 52 passed.
