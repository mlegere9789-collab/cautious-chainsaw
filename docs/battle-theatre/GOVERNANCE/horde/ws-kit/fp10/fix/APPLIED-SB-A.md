# FP10 scan-apply lane B, batch A (army-hq): applied

Base: origin/main-2hmypf at f63dd546 (acquisition lane B: 47 scans from the archive.org /cors/ route, DEC-ACQUIRE-CORS-1, DEC-ACQUIRE-B-1 to 3). Input: `horde/ws-kit/qc25/ACQUIRE-2026-12-24-B.md` (sections B, E, F) and `qc25/HELD-INVENTORY.json`. Method: `fp9/fix/APPLIED.md` and `fp8/fix/APPLIED-R3.md`. Group: army-hq. Record: this file, `APPLIED-SB-A.jsonl` (one re-read row per changed line, 34 rows), 14 note readings `sbA-army-hq-*` in `digit-scan-record.json` note_readings (300 dpi crops in `digit-reads/`). Decisions DEC-SCANAPPLYB-A-FAMILIES, -NOTEREAD, -MINNIGH, -UNPRINTED, -PAGES, -OPEN.

## Ids
The ACQUIRE-B lists name 53 army-hq ids: 34 evidence lines (section B), the source records that carry them and the newspaper items (section D, below). A probe over all 161 evidence lines of the group (page null, or a note sentence 'not held' / 'no scan' / 'layer only', with a source in `HELD-INVENTORY.json`) found the same 34 lines and no other: army-hq:0084, 0094-0098, 0099, 0100, 0101-0107, 0114-0116, 0118, 0138-0141, 0148, 0169, 0201, 0203, 0208, 0212, 0213, 0218-0220, 0230.

Every one was found on the scan, the cited page rendered at 300 dpi and looked at, the printed folio read (not the leaf number), the quote and the note sentences compared with the print. Three volumes have no text layer (Ross, Bates, Brainard): the leaf of a passage was found by tesseract at 150 dpi over candidate leaves (headless, one page at a time), and the passage was then read by eye on a 300 dpi render.

## What the scans showed
| Source | Lines | Result |
|---|---|---|
| Revised Report 1867 (Weaver, report of 19 March 1864) p. 163 | 0101-0104, 0118 | printed_page 163. 'sometime^' of the layer is 'sometimes' with a raised speck (0101; the quote keeps the layer's characters); 0104: 'ebel' and 'whic h' are the print's own (the note said the OCR misprinted 'ebel'); the quote ends with 'he' on p. 163, 'belonged' is on p. 164; 'blue;' set close and the line-end hyphens named |
| Dickert, Kershaw's Brigade p. 493, p. 249 | 0105, 0106, 0148 | pages; p. 249's folio is blotted and read from the sequence of the running heads (pdf pages 253, 256 print 247, 250); the quote of 0105/0106 crosses a paragraph break |
| Minnigh, What They Did Here, 'The Gettysburg Knapsack' p. 139 | 0107 | the note named a different book title ('What They Fought For and What They Did There') and an 1892 date: the title leaf reads 'Gettysburg: What They Did Here', p. 117 prints 'TO DATE 1900', a hand note gives 'This edition printed 1900'; note rewritten; 'different' is the print's word (layer 'difierent') |
| SHSP 12 p. 29 | 0114-0116 | the passage is a speech printed under the running head 'Flag Presentation to the Washington Artillery.' |
| Medical and Surgical History p. 242 | 0138 | item CXCI by Surgeon J. J. Craven (heading on p. 241); the '11th' is printed in the sentence before the quoted one, not in it (the note said it was in the sentence); 'and' for the layer's 'aiul' |
| Chisolm, Manual of Military Surgery pp. 135, 136, 139 | 0141, 0140, 0139 | pages; 'the' for the layer's 'tin*'; 'water-proof' hyphen; line-end hyphens named |
| Seville p. 92-93 | 0201 | the quote is the first line of p. 93, the anchor sentence begins on p. 92 |
| Cook p. 269; Willson pp. 410, 572, 442; Simons p. 102 | 0203; 0208, 0213, 0230; 0212 | pages and the men named from the print; 0230: the printed designation '3d Brigade, 1st Division, 2d Army Corps' is the print's, no longer 'as the text layer gives it'; 0212: the day sentence is on the same page |
| Norton p. 285 | 0218 | 'July 1' printed with the book's stroke-like figure 1 (also in 'April, 1861'); the day is read on the page |
| Stryker, New Jersey, pdf page 73 | 0219 | the page (opening page of the section) prints no folio; printed_page stays null with a FP4C3_PAGE_NULL_HELD waiver (the convention of us-1c:0765), 67 by the sequence named in the note; 'Bands' for the layer's 'Hands', 'No. 91' for the layer's 'No. 01', 'July 29th, 1862' |
| Vermont Revised Roster, pdf page 758 | 0220 | the article stands on an unnumbered inserted page after p. 739; printed_page null with the waiver |
| Ross p. 155 (and p. 156) | 0084 | page; the breech-loader sentence is on p. 156, the running heads are 'Small-Arms' and 'Telescopic Rifles' (the note said 'the chapter on the army's organization and arms'); the Duke copy has no title leaf, the preface supports the 1865 Blackwood volume |
| Bates p. 32 | 0094-0098 | the Gall passage begins at the foot of p. 31; 'poor;' set close (0096) |
| Brainard pp. 95, 76 | 0099, 0100, 0169 | pages; pp. 92, 93, 97 carry the dating sentences; the Durkee sash passage is note 2 at the foot of p. 76 and opens 'An interesting story is told' |

No quote was corrected (no digit, ordinal, number word or stated name differed), so no image_read, no CROPTOKENS entry; the 14 crops are note readings. No tier, as_of or value changed.

## Unreadable (recorded as failed, not in the 34)
army-hq:0143, army-hq:0144, army-hq:0191 (Evening Star, Chronicling America pages of 26 and 29 June 1863; sources army-hq:0081, 0083, 0170): ACQUIRE-B section D, no copy in the archive.org catalogue and chroniclingamerica.loc.gov under the 429 of the first acquisition lane. army-hq:0143 keeps its note 'no scan of this page is held'; 0144 and 0191 keep their notes (they name the layer's misprints only).

## Verification (sparse worktree, one check at a time)
`kit_evidence_check.py army-hq --coverage --require-complete`: exit 0; `--strict --coverage --require-complete`: exit 0, 0 errors (the first strict run found NOTE_DPI_RECORD on 0099/0100, NOTE_LEAF_LOCATOR on 0148, SENTENCE_REPEATED on 0201: fixed); `kit_evidence_selftest.py`: 714 checks, 0 failed; `check_governance.py`: exit 0; `pytest tests/governance/test_kit_evidence_qc26a.py test_kit_evidence_qc27a.py`: 52 passed.
