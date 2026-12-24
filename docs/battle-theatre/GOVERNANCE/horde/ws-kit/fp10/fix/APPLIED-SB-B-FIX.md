# Scan apply lane SB-B, fix pass (us-2c-2d3d, us-12c)

Input: six defects of the second reader on lines the first reader of batch B changed (us-2c-2d3d:0569, us-12c:0199, us-2c-2d3d:0284, 0342 and 0343, 0367, source record 0003). Each was re-read on the scan (300 dpi renders of pdf page 47 and 88 of Seville, pdf page 113 of Marvin, pdf page 215 of OR27-1, pdf page 9 of the Sawyer pamphlet, pdf page 5 of Murphey). All six are confirmed by the print; none is rejected. Record: this file, `APPLIED-SB-B-FIX.jsonl` (one re-read row per changed line), `CHANGED-IDS-SB-B-FIX.json`, decisions DEC-SCANAPPLYB-B-FIX-QUOTE, -TIER and -NOTE.

| id | class | the print | change |
|---|---|---|---|
| us-2c-2d3d:0569 | fidelity | Seville p. 41: 'a large number of overcoats and blankets were left scattered by the way' | quote 'large' (layer 'laree'); quote_mode ocr_corrected (plain mode: 'large' is neither a digit, a name nor a number word, so image_read cannot carry it), image {pdf_page 47, dpi 300}; the crop of note reading sb-us-2c-2d3d-0569-p41-large is the record of the word; note rewritten |
| us-12c:0199 | fidelity | Marvin p. 97: 'a military man carrying sixty rounds of prepared ammunition about him' | quote 'carrying' (layer 'carrjdng'); ocr_corrected, image {113, 300}; note reading sb-us-12c-0199-p97-springfield; note rewritten |
| us-2c-2d3d:0284 | fidelity | OR27-1 p. 191: 'Lieut. Jacob Sherman, 126th Infantry.' | quote 'Jacob Sherman, 126th Infantry.' (layer 'Infantiy.'); ocr_corrected with image_read (kind name: 'Infantry' is a designation word), crop fp10sbbfix-us-2c-2d3d-0284-p191.png, scan-record entry, CROPTOKENS (qc26, qc27); note names the print and the layer |
| us-2c-2d3d:0342, 0343 | substantive (tier) | Seville p. 82: running head '82 FIRST DELAWARE REGIMENT. [1863' above the quoted words; the day is the anchor 'On the morning of the 3d' | tier stays documented: the running head of the page of the quote is added as an anchor (the anchor of 0341), so 0341 to 0343 agree; notes say where year and day are printed |
| us-2c-2d3d:0346 | substantive (reconsidered) | same page and running head | the running head is added as an anchor; the note no longer says the year is unprinted; the line stays inferred for a stated reason that is not the year: the quote prints 'smooth-bore Springfields' with no calibre, so the value's pattern id is the kit's reading |
| us-2c-2d3d:0367 | fidelity (note) | Sawyer p. 6: 'tre foil' | the note's second quotation reads 'tre foil' |
| us-2c-2d3d:0003 | fidelity (source note) | Murphey title leaf: 'THE FIRST REGIMENT OF DELAWARE VETERAN VOLUNTEERS, (INFANTRY.)' | 'of' restored in the quotation; author, imprint and year unchanged |

Family sibling fixed on the same ground: us-2c-2d3d:0326 (Seville p. 82 prints 'took command,' in lower case where the layer prints 'Command'; the first reader had kept the layer's capital): quote now the print's text, ocr_corrected with image {88, 300}. Lines whose quote keeps only a layer spacing or punctuation mark (us-2c-2d3d:0491, 0568, us-12c:0284) stay as they are (the contract allows it; the note names the difference).

Tier, as_of, share, conflict and value fields were not changed except the anchors named above; no gap was opened. No unreadable line.

## Verification (sparse worktree, one check at a time)
`kit_evidence_check.py us-2c-2d3d`, `us-12c`, `us-11c`: `--coverage --require-complete` and `--strict` exit 0, 0 errors; `us-2c-2d3d --verify-images`: 68 image_read lines verified, 0 failed. See the final lines of this file for selftest, check_governance and pytest.

`kit_evidence_selftest.py`: 714 checks, 0 failed. `check_governance.py`: exit 0 (check_report.json restored). `pytest tests/governance/test_kit_evidence_qc26a.py test_kit_evidence_qc27a.py`: 52 passed. CROPTOKENS (qc26) and CROPTOKENS2 (qc27) each gained the one crop of 0284.
