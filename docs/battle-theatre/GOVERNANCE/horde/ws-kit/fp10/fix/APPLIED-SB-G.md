# FP10 acquisition apply lane B, batch G: applied (us-3c-1d, us-5c)

Input: horde/ws-kit/qc25/ACQUIRE-2026-12-24-B.md (sections B, E, F), HELD-INVENTORY.json; method of fp9/fix/APPLIED.md and fp8/fix/APPLIED-R3.md. Scans read: Rauscher 1892 (`musiconmarch186200raus`), Houghton 1866 (`campaignssevent00houggoog`), Nash 1911 (`cu31924030909778`), Macnamara 1899 (`historyninthreg01macngoog`), Brainard 1915 (`campaignsonehun00braigoog`), Thomson 1906 (`historybucktails00thomrich`), all in tmp/digits2/pdf of the main checkout. Record: this file, `APPLIED-SB-G-VERIFY.jsonl` (23 rows), 7 note readings fp10sbg-* (digit-scan-record.json, crops in digit-reads/), decisions DEC-SCANAPPLYB-G-PAGES, -SCANNOTHELD, -NOTEREAD, -RAUSCHER, -PROBE.

## Lines changed (23): 13 in us-3c-1d, 10 in us-5c
| Source (pdf pages read) | Lines | printed_page | What the scan shows |
|---|---|---|---|
| Rauscher (pdf pages 33 = p. 12, 35 = p. 13, 41 = p. 16; pdf page 34 out of focus) | us-3c-1d:0417-0421 / 0422-0426 | 12 / 13 | uniform list on p. 12; supply and 'preserve its identity' sentences on p. 13 (line-end hyphen pre-/serve); the band enlisted 'August 11th, 1862' and the march 'Early on the 29th of August' on p. 16 |
| Houghton (pdf pages 117 = p. 98, 67 = p. 48) | us-3c-1d:0408, 0409 / 0410 | 98 / 48 | 'Bir-/ney' and 'haver-/sacks' at line ends; the sentences around the quotes as the notes say |
| Nash (pdf pages 223 = p. 147, 75 = p. 41) | us-5c:0227 / 0232 | 147 / 41 | the page heads print 'Gettysburg, Second Day. July 2, 1863' and 'Parade at New York ... Oct. 22, 1861' |
| Macnamara (pdf pages 32 = p. 11, 56 = p. 35, 256 = p. 223, 255 = p. 222, 29 = p. 8, 54 = p. 33) | us-5c:0230 / 0241 / 0285 | 11 / 35 / 223 | the 12 May sentence of 0230's note is on p. 8, not p. 11; Corcoran's capture anchor of 0241 on p. 33; 20 September on p. 222 |
| Brainard (pdf pages 99 = p. 62, 133 = p. 92, 129 = p. 88) | us-5c:0237 / 0292 | 62 / (92 kept) | scan prints 'uniforms', 'uniform', 'Duryea' (layer: 'imiforms', 'imiform', 'Dtuyea'); the 'scan was not read' sentence is replaced |
| Thomson (pdf pages 31 = p. 9, 32 = p. 10, 33 = p. 11, 230-232 = pp. 200-202, 309 = p. 271) | us-5c:0246 / 0248 / 0249 | 271 / 201 / 11 | head line '1863 July 3]'; footnote 1 of p. 201 on the 'clothing.' sentence that begins on p. 200; the days 18th (p. 9), 21st (pp. 10-11), 22nd and 23rd (p. 11) in old-style figures; the 'scan not held' sentence is replaced |

No quote, tier, as_of or value was changed (all 23 quotes are the print's; a line-end hyphen that a quote joins is named). Ids unreadable: none.

## Found while reading
- Rauscher: the leaf between pp. 12 and 13 (pdf page 34) is an out-of-focus capture with no readable word; the held text and the sharp leaf 35 give the page.
- Macnamara: the layer's page marker precedes the page text (the marker '11' stands before the 'Muskets' sentence), the 12 May sentence of 0230's note is on p. 8.
- Thomson p. 11 prints the old-style figures that the layer reads as '2ist' (21st) and '1 8th' (18th on p. 9); the days are read on the crops.

## Verification (sparse worktree, one check at a time)
`kit_evidence_check.py <group> --coverage --require-complete` and the same with `--strict`, one group at a time: us-3c-1d and us-5c exit 0 (0 errors; before the edit the strict run of each group had 13 and 12 errors, FP4C3_PAGE_NULL_HELD on 22 lines and the three SCAN_HELD codes on us-5c:0249; no new warning code on any line). `--verify-images` was not run: no image_read changed (no quote was corrected). `kit_evidence_selftest.py`: 714 checks, 0 failed. `check_governance.py`: exit 0 (check_report.json unchanged). `pytest tests/governance/test_kit_evidence_qc26a.py test_kit_evidence_qc27a.py`: 52 passed; test_kit_evidence_fp9.py, fp2e1, digitread, fp2f1 also pass. qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json: unchanged (the crops of this lane are note readings, not image_read crops).
