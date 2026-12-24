# FP7 scan-apply lane SA, batch G, fix pass (us-12c, us-6c, cs-art-1c, us-3c-2d): applied

Input: the second reader's seven findings on lines of APPLIED-SA-G (8 lines). Every line was re-read on the held scans at 300 dpi and looked at (campfieldsketche00hinm.pdf pdf pages 316 and 171, narrativeofforma00hutc.pdf pdf page 28, historyoffirstre00cudwo.pdf pdf page 425, historyofsixtiet01eddy.pdf pdf page 193). Record: this file, `APPLIED-SA-G-FIX.jsonl` (8 re-read rows), `CHANGED-IDS-SA-G-FIX.json`, one new note reading (digit-scan-record.json `note_readings.fp7sa-g-fix-cudw-p396`, crop digit-reads/fp7sa-g-fix-cudw-p396.png) and four sentences appended to existing note readings. Decisions: DEC-SCANAPPLY2-G-FIX-QUOTESPACE, -DROPCAP, -ANCHORS, -PRINTEDCASE. Base: origin/main-2hmypf at 03f7b136.

| finding | confirmed on the print | fix |
|---|---|---|
| cs-art-1c:0158: the quote keeps the layer's space after the opening mark of "W. A." | confirmed: p. 296 prints the mark and the W with no word space | the quote stops at 'the initials'; a new first anchor begins at the W and carries 'W. A."'; note says why (ocr_corrected is refused by the checker for a spacing difference) |
| us-6c:0281-0284: as_of_basis context '. jURING the winter of 1863 ...' | confirmed: p. 157 opens with an ornamental drop cap and prints 'DURING' | context text cut after the cap ('the winter of 1863 there was organized', offset 389689); note names the layer's reading and the print's |
| us-3c-2d:0189: anchor keeps 'VOLUiNTEERS' | confirmed: the running head of p. 22 prints 'VOLUNTEERS.' | anchor '22 ELEVENTH MASSACHUSETTS' (offset 36905), before the misprint |
| us-3c-2d:0091: anchor keeps 'oOG' | confirmed: p. 396 prints the folio '396' and the running head | anchor 'THE FIRST MASSACHUSETTS REGIMENT. out of' (offset 750273); new note reading with a crop of the head and the quoted sentence |
| us-12c:0198: printed 'Enfield rifles' | confirmed: 'Enfield Rifles' (capital R) in the speech | printed field and note follow the print |

Rejected: none; all seven findings were confirmed.

Probe (same defect elsewhere): the 17 lines of batch G, every anchor, as_of_basis text and context, read for layer misprints: no further hit (us-12c:0193 and 0194 carry the layer's straight quotation marks around "Minnie" where the print has curly marks, which the checker folds; not a misprint). Grep for 'jURING', 'VOLUiNTEERS' and 'oOG THE FIRST' over all evidence files: only the eight lines above held them, none now does. No other line of the four groups cites Hinman, Hutchinson, Cudworth or Eddy.

Crop tables: no image_read crop changed (us-3c-2d:0091 keeps its crop and its entries in qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json), so no entry was added.

Checks: kit_evidence_check.py --strict and --coverage --require-complete on us-12c, us-6c, cs-art-1c, us-3c-2d: 0 errors; --verify-images on us-3c-2d: 24 verified, 0 failed; kit_evidence_selftest.py 666 checks, 0 failed; check_governance.py ok (check_report.json restored); test_kit_evidence_qc26a.py (22 tests) and test_kit_evidence_qc27a.py (30 tests) OK.
