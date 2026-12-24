# FP10 scan-apply lane B, batch H (group us-cav): applied

Base: origin/main-2hmypf at 28d8fa89 (acquisition lane B, 47 scans from the archive.org /cors/ route). Input: qc25/ACQUIRE-2026-12-24-B.md sections B, E, F; qc25/HELD-INVENTORY.json (318 PDFs); the group file docs/battle-theatre/kit/evidence/us-cav.jsonl. Method of fp9/fix/APPLIED.md and fp8/fix/APPLIED-R3.md. No download was made: every scan was read from tmp/digits2/pdf/ (and tmp/kit-plan/or27-pdf/ for the Official Records). Record: this file, `CHANGED-IDS-SB-H.json`, `APPLIED-SB-H.jsonl` (one re-read row per changed line, one for the line read and left), 18 note readings fp10sbh-us-cav-* (digit-scan-record.json note_readings, 300 dpi crops in digit-reads/). Decisions DEC-SCANAPPLYB-H-LINES, -NOTEREAD, -SOURCE, -TAYLOR.

## Lines changed (9 evidence lines and 1 source record)
| id | volume (held scan) | change |
|---|---|---|
| us-cav:0273, 0274 | Gracey, Annals of the Sixth Pennsylvania Cavalry (annalsofsixthpen00grac) | printed_page 167 (running head BRANDY STATION. 167); note: edition year 1868 (the note said 1886), the head of the paragraph ('PHILADELPHIA EVENING BULLETIN, June 13th:'), the long s of 'ſabres' (the quote keeps the layer's f) |
| us-cav:0277 | Rodenbough, From Everglade to Canon (fromevergladetoc00rode) | printed_page 294; note: page, the day 21 June printed on the same page, the subject of 'suffered' |
| us-cav:0278, 0279, 0280 | same | the 'scan of the book is not held' sentences rewritten as read on p. 290: the figures 225, 68 and 73, the dateline 'CULPEPER, June 9, 1863.' of footnote 5 (the layer prints 1S63), the folio of the running head (the note said it rested on the layer); the last word of footnote 6 is 'wounded' with a speck under the w (layer y/ounded): the quote keeps the layer's word because image_read carries no plain word |
| us-cav:0283 | Revised Roster of Vermont Volunteers (cu31924080774148) | printed_page 215; note: the sentence runs from the foot of the left column to the right column; the layer's 'oneof' and 'Flint-with' named; 22, 82 and 95 read |
| us-cav:0298 | Lang, Loyal West Virginia (loyalwestvirgini00lang) | printed_page 164 |
| us-cav:0299 | Rodenbough | printed_page 288; the 'no scan is held' sentence replaced: the page prints no day beside the passage, the day is printed on p. 285 ('ready to move at daybreak on the 9th') and in the dispatch on p. 290; the platoon sentence is on p. 287; the line-end joins named |
| us-cav:0266 (source) | Gracey | title 'Grace, 1886' -> 'Gracey, 1868' (title page of the scan: By Rev. S. L. Gracey ... MDCCCLXVIII) |

Probe over the group: every evidence line with a null printed page (0273, 0274, 0277, 0283, 0298, 0299: all fixed) and every note matching 'not held', 'no scan', 'text layer only', 'page image', 'running head', 'layer's' outside the OR27 volumes (0278-0280, 0299: fixed; the others name a layer word already read on a held scan). The OR27 lines carry their page from the scan already. No line was unreadable.

## Found, not applied
- us-cav:0219 (gap, horses): its note says that the report of Colonel Taylor of the First Pennsylvania (OR27-1 p. 969) is not entered because the day is damaged in the layer ('33d') and 'the scan was not read'. Read now (pdf page 993 of tmp/kit-plan/or27-pdf/cu31924077699761.pdf, 300 dpi): 'On the 22d, my regiment was the principal regiment covering the retreat from Upperville to Aldie ... Three horses were lost in action.' (Report No. 350, Hdqrs. First Pennsylvania Reserve Cavalry, August 31, 1863). The line and the change of the gap are new content, outside this batch's line sets, and a gap is changed only through tools/bt/kit_gap_open.py: left for the next lane (DEC-SCANAPPLYB-H-TAYLOR).
- us-cav:0299: no as_of_basis could be added for the day of p. 285 (AS_OF_BASIS: the text must lie within 6,000 characters of the quote; it lies 7,315 characters before it). The note names both printings of the day.

## Verification (sparse worktree, one check at a time)
`kit_evidence_check.py us-cav --coverage --require-complete`: exit 0, 0 errors; `--strict --coverage --require-complete`: exit 0, 0 errors. `--verify-images` not run: no image_read line changed. qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json take no entry (no image_read crop; the 18 crops are note readings). `kit_evidence_selftest.py`: 714 checks, 0 failed. `check_governance.py`: exit 0. `pytest tests/governance/test_kit_evidence_qc26a.py test_kit_evidence_qc27a.py`: 52 passed; the full test_kit_evidence_*.py run: see the commit message.
