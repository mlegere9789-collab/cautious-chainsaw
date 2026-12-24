# Scan apply lane SB-D, fix pass (cs-hood, cs-mclaws)

Input: four defects of the second reader on lines the first reader of batch D changed (cs-mclaws:0056, cs-hood:0208, cs-hood:0228, cs-hood:0188 / 0189). Each line was re-read on the scan (300 dpi renders of pdf page 541 of the CMH Mississippi volume, pdf page 50 of the NPS study, pdf page 57 of Warren, pdf page 80 of the CMH extended edition, Alabama). All four defects are confirmed by the print; none is rejected. Record: this file, `APPLIED-SB-D-FIX-VERIFY.jsonl` (one re-read row per changed line), `CHANGED-IDS-SB-D-FIX.json`, decisions DEC-SCANAPPLYB-D-FIX-QUOTE and -NOTE.

| id | class | the print | change |
|---|---|---|---|
| cs-mclaws:0056 | fidelity | p. 260: 'Eighteenth' ends a line, 'and Twenty-first regiments' begins the next; no comma after 'and' (a speck below the line), no space after the hyphen | quote is now the print's text ('and Twenty-first'), quote_mode ocr_corrected, image_read (kind numberword: 'and, Twenty- first' -> 'and Twenty-first'), crop fp10sbdfix-cs-mclaws-0056-p260.png, scan record entry, CROPTOKENS (qc26, qc27); note rewritten |
| cs-hood:0208 | fidelity | Appendix A, Confederate table: '20th Georgia  c. 350  23 k, 77 w, 4 m' | quote is now '20th Georgia', quote_mode image_row -> ocr_corrected, image_read ('20.tb' -> '20th', digit), crop fp10sbdfix-cs-hood-0208-row.png, scan record entry, CROPTOKENS; note rewritten; value (c. 350 engaged, 23 k, 77 w, 4 m, label_read) unchanged; FP4C3_PAGE_NULL_HELD waiver unchanged (the page prints no folio) |
| cs-hood:0228 | fidelity | Warren p. 56: 'seedi-' ends a line, 'ness of our garments' begins the next | quote and value.items[0].printed read 'the seediness of our garments'; note says the page breaks the word and the quote gives it as spelled |
| cs-hood:0188, 0189 | fidelity (note) | p. 64: 'Vol. XIX, Part 2—(719) Inspection report ...' (em dash) | note heading quoted with the em dash; quote, page, figures and date unchanged (they equal the print) |

Tier, as_of, share, conflict and the other value fields were not changed; no gap was opened. No unreadable line.

## Verification (sparse worktree, one check at a time)
`kit_evidence_check.py cs-hood` and `cs-mclaws`: `--coverage --require-complete` and `--strict` exit 0, 0 errors; `--verify-images`: 32 image_read lines verified in cs-hood and cs-mclaws, 0 failed. `kit_evidence_selftest.py`: 714 checks, 0 failed. `check_governance.py`: exit 0. `pytest tests/governance/test_kit_evidence_qc26a.py test_kit_evidence_qc27a.py`: 52 passed. CROPTOKENS (qc26) and CROPTOKENS2 (qc27) each gained the two crops, and only those.
