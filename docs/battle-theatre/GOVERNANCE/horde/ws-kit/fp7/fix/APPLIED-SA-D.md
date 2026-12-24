# Scan-applying lane SA, batch D: applied

Lines: the 13 evidence lines whose source became held on 2026-12-24 (qc25/ACQUIRE-2026-12-24.md): us-art-corps:0292-0296 and 0365-0367 (Lewis, History of Battery E, 1892, source us-art-corps:0003), us-cav:0300 (Hard, 8th Illinois Cavalry, 1868), us-cav:0250 and 0255 and army-hq:0168 (Kidd, Personal Recollections, 1908), us-cav:0296 (Robertson, Michigan in the War, 1882). They are all the lines of their groups that cite those four sources (probed by source id over the three groups). Record: this file, APPLIED-SA-D.jsonl (one re-read row per changed id), CHANGED-IDS-SA-D.json, decisions DEC-SCANAPPLY2-D-*.

Method: every cited leaf was rendered at 300 dpi (pdftoppm) and viewed whole; the printed folio and running head were read from the image, not from the layer; the quote, attribution, every number and name and every sentence of the note were compared with the print; the neighbouring pages named by a note (Lewis pp. 150, 221; Kidd p. 178; Hard pp. 242, 267) were read too.

## Result
- printed_page set (was null): Lewis 0292-0296 p. 179 (leaf 211); 0367 p. 151 (leaf 181; the letter's date is on p. 150, leaf 180); 0365 and 0366 p. 224 (leaf 256); Kidd us-cav:0250 p. 210 (leaf 266); us-cav:0255 p. 179 (leaf 231); army-hq:0168 p. 59 (leaf 91); Robertson us-cav:0296 p. 585 (leaf 597); Hard us-cav:0300 p. 243 (leaf 235).
- Every quote equals the print (hyphenated line ends joined by the convention): no quote needed a corrected token, so no image_read was added and the crop word tables (qc26/CROPTOKENS.json, qc27/CROPTOKENS2.json) did not need new entries.
- Notes corrected: us-art-corps:0365 and 0366 said the loss of the Second Rhode Island was a '[figure unreadable in the text]' (the layer's reading): the print says 'losing but 7 men' (note reading sa2d-lewis-p224). us-cav:0296 said that the text layers of two scans print the same figures: replaced by the scan's figures 80, 11, 300 (note reading sa2d-michigan-p585). us-cav:0250: 'rejoined the regiment' is not printed: the page says he and Storrs rode into the regiment's camp on an October morning. us-cav:0255: the day, the dismounted fight and the month are on p. 178 (the 7th at Boonsborough, the Fourth of July rain storm, 'the morning of the 8th'); the note says so. us-cav:0300: the squadron of the Eighth New York 'moved rapidly' to the barricade (not 'charged'), and the day 9 June is printed on p. 267. army-hq:0168: the word breaks after 'green-' at the line end.
- Tiers and values: unchanged (0367 stays documented: the print gives the order and the date of the letter, the unit is Battery E by the page's context; the other twelve stay inferred).
- No line was unreadable; no gap was opened.

## Checks (one at a time, on the worktree)
kit_evidence_check.py us-art-corps, us-cav, army-hq with --coverage --require-complete: 0 errors each. --strict: none of the 13 lines is named; the remaining strict errors are FP4C3_PAGE_NULL_HELD on lines of other batches whose sources became held the same day (us-art-corps:0319-0354 and others of OR-25-1, us-cav:0275, army-hq:0135, 0136, 0142, 0167, 0204, 0206, 0216, 0227), which other lanes own. --verify-images: exit 0 on all three. kit_evidence_selftest.py: 666 checks, 0 failed. pytest test_kit_evidence_qc26a.py (22) and test_kit_evidence_qc27a.py (30): pass. check_governance.py: exit 0 (check_report.json restored).

## Not done / limits
- The PAGE_UNCHECKED warning stays: the page model of these four sources is not built, so the new printed_page values are recorded from the scan, not enforced by a rule.
- The Lewis offsets point into the text of another digitisation (historybatterye00lewigoog) of the same 1892 book; the anchors and quotes match its page 151 and 221 and the scan.
