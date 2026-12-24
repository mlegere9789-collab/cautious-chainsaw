# FP9 fix lane: applied

Base: origin/main-2hmypf at dde2e198 (FP9 measurement), merged with origin/main-2hmypf at 0d3cf389 (DEC-CIN16-VISUAL-9) before the push. Input: fp9/second/s000-s014.verdicts.jsonl (54 rulings: 16 confirmed defects, 16 confirmed borderline lines, 22 rejected) and fp9/verdicts/b000-b014.jsonl (the first readers: 1000 lines, 946 ok, 15 defects, 39 borderline). The id list is computed from the rulings that are neither 'reject' nor 'unreadable': 32 ids (16 defects: 3 substantive, 13 fidelity; 16 borderline: 5 substantive, 11 fidelity). Record: this file, `CHANGED-IDS.json` (104 lines changed, by family), `APPLIED-VERIFY.jsonl` (one re-read row per changed line and one per line read and left alone), `PROBE-PLAN.json` and `PROBE-CANDIDATES.json` (the page probe), 41 note readings fp9fix-* with their 300 dpi crops (digit-scan-record.json, digit-reads/), decisions DEC-FP9FIX-FAMILIES, -NOTEREAD, -SCANS, -TIER, -SHARE, -PLACE, -BASIS, -SAMEWORDS, -INITIALS, -REJECTED, -PROBES, -RULES.

## The 32 ids
| id | ruling | class | what the source shows | change |
|---|---|---|---|---|
| army-hq:0211 | defect | substantive (page of the order) | scan: General Orders No. 126 begins on p. 518, the sentence stands under the head of p. 519, the order ends on p. 520 | note p. 519 with the span; printed_page 519 (scan acquired) |
| us-art-reserve-horse:0201 | defect | substantive (note asserts 'the same words') | scan pp. 1157 and 1159: numerals '5 officers and 100 men - 105' against 'Five officers and 100 men - 105' | note says what each prints; 0200 likewise |
| cs-cav:0190 | defect | substantive (basis kind) | scan SHSP vol. 5 p. 241: 10,292 stands in 'Effective Total'; Present for Duty heads only the two columns | basis effective_total; note names the columns |
| us-2c-2d3d:0447 | defect | fidelity | scan p. 780: THIS, 1ST, JULY in small capitals; the layer prints thts, ist, july | note names them, note reading |
| us-5c:0014 | defect | fidelity | scan p. 161: a full stop after VINCENT, each name on its own line | note names the colon; 0015, 0016, 0153 |
| us-6c:0094 | defect | fidelity | scan p. 163: a raised speck after Nevin., no quotation mark | note names the speck; 0092, 0093 |
| us-11c:0030 | defect | fidelity | scan p. 164: a full stop after Harris | note; 0031, 0032 |
| us-art-reserve-horse:0028 | defect | fidelity | scan p. 167: Mason (layer Ma.son) | image_read, 300 dpi crop |
| us-1c:0724 | defect | fidelity | scan p. 258: I resumed ... of the same day (layer: 1, ot) | note names both; 0008 cites the reading |
| us-1c:0587 | defect | fidelity | scan p. 323: a raised dot between and and Funk | note names the hyphen; 0586, 0588, 0589 |
| us-1c:0595 | defect | fidelity | scan p. 343: a speck, no comma, after until | note names the comma |
| cs-heth:0001 | defect | fidelity | scan p. 289: HETH'S | note; cs-pickett:0004, 0005 (PICKETT'S, p. 284) |
| cs-art-1c:0068 | defect | fidelity | scan p. 338: Manly's tight | note; 0067 |
| cs-rodes:0210 | defect | fidelity | scan p. 582: a full stop after fell (a dot with no tail, unlike the comma after July 1) | note; 0209 |
| army-hq:0044 | defect | fidelity | scan p. 295: no mark after were | note names the double apostrophe |
| us-5c:0269 | defect | fidelity | scan p. 62 (Parker, acquired): of | note names oi; printed_page 62; 0270 |
| us-2c-2d3d:0327 | borderline | substantive (place of 1862) | the quote prints no brigade, division or corps | the place string stays (one place per unit), the note names the grouping and its date (DEC-FP9FIX-PLACE); 0328 |
| us-2c-2d3d:0376 | borderline | substantive (phrase on the wrong sentence) | the words 'before it left New York' belong to the flags sentence | note rewritten |
| us-2c-1d:0138 | borderline | substantive (tier) | quote 'the corps', anchors print no corps | documented -> inferred; 0137, us-1c:0131 likewise |
| cs-rodes:0044 | borderline | substantive (tier reason) | the quote names regiment and man in one printed entry | inferred -> documented, false reason removed |
| cs-mclaws:0060 | borderline | substantive (initials) | scan CMH vol. 6 p. 134 (acquired): L. N.; B&L p. 752 (scan): N. L. | note carries both, no default; printed_page 134; 0059 |
| army-hq:0190 | borderline | fidelity | scan (acquired): p. 40; the layer's DPA ATO is Rappahannock | printed_page 40, note |
| us-12c:0135 | borderline | fidelity | scan p. 153: 531 (layer 631) | note names it |
| us-3c-1d:0002 | borderline | fidelity | scan p. 159 | image_read (the crop of 0003); 0001 likewise |
| us-art-corps:0195 | borderline | fidelity | Muhlenberg p. 870: hours for Knap's guns only | note reworded |
| us-1c:0756 | borderline | fidelity | the quote prints no word of quantity | share null; 0757-0759, 0764, 0765 and 20 more flag lines |
| us-12c:0146 | borderline | fidelity | the footnote stands under Fesler's report | note says why report_id is R287; 0142-0145, 0147 |
| cs-art-1c:0041 | borderline | fidelity | scan p. 285: Company, J. B. | quote -> the scan's entry, ocr_corrected, image_read; 0042 |
| cs-art-3c:0020 | borderline | fidelity | scan p. 290: WILLIAM in small capitals | note reading with the crop (image_read cannot carry a small-capital name) |
| cs-cav:0048 | borderline | fidelity | scan p. 290: 5th Virginia | note names \irgiuia; 0040, 0046, 0047, 0049 |
| cs-mclaws:0049 | borderline | fidelity | OR27-2 p. 369: the bracket is the editors' | note |
| cs-johnson:0125 | borderline | fidelity | Johnson pp. 503-504 | the day-1 sentence and its waiver of the siblings |

## Lines changed per family (104)
| Family | Lines | Ids |
|---|---|---|
| SUBSTANTIVE-adjacent: layer-only page | 3 | army-hq:0126, army-hq:0195, army-hq:0225 |
| SUBSTANTIVE: basis column | 1 | cs-cav:0190 |
| SUBSTANTIVE: day of the dateline (byproduct of the scan acquisition) | 2 | army-hq:0131, army-hq:0132 |
| SUBSTANTIVE: initials / page (CMH Georgia scan acquired) | 2 | cs-mclaws:0059, cs-mclaws:0060 |
| SUBSTANTIVE: note asserts the same words | 2 | us-art-reserve-horse:0200, us-art-reserve-horse:0201 |
| SUBSTANTIVE: note attributes a phrase to the wrong sentence | 1 | us-2c-2d3d:0376 |
| SUBSTANTIVE: page of the order | 1 | army-hq:0211 |
| SUBSTANTIVE: place of another date | 2 | us-2c-2d3d:0327, us-2c-2d3d:0328 |
| SUBSTANTIVE: tier (unit read from the heading) | 3 | us-1c:0131, us-2c-1d:0137, us-2c-1d:0138 |
| SUBSTANTIVE: tier reason | 1 | cs-rodes:0044 |
| fidelity (citation gap) + scan acquired | 1 | army-hq:0190 |
| fidelity: colon for full stop | 4 | us-5c:0014, us-5c:0015, us-5c:0016, us-5c:0153 |
| fidelity: comma for full stop | 5 | cs-rodes:0209, cs-rodes:0210, us-11c:0030, us-11c:0031, us-11c:0032 |
| fidelity: comma that is a speck | 1 | us-1c:0595 |
| fidelity: corrected name | 1 | cs-art-3c:0020 |
| fidelity: corrected name without image_read | 1 | us-art-reserve-horse:0028 |
| fidelity: corrected rank token without image_read | 2 | us-3c-1d:0001, us-3c-1d:0002 |
| fidelity: editors' bracket attributed to the report | 1 | cs-mclaws:0049 |
| fidelity: hyphen for raised dot | 4 | us-1c:0586, us-1c:0587, us-1c:0588, us-1c:0589 |
| fidelity: layer characters named | 2 | us-1c:0008, us-1c:0724 |
| fidelity: layer figure kept in image_row quote | 1 | us-12c:0135 |
| fidelity: layer garble named, quote corrected | 2 | cs-art-1c:0041, cs-art-1c:0042 |
| fidelity: layer letters kept silently | 1 | us-2c-2d3d:0447 |
| fidelity: layer words kept silently (page probe of the held volumes) | 3 | us-11c:0292, us-1c:0701, us-2c-2d3d:0489 |
| fidelity: layer words named | 1 | us-12c:0292 |
| fidelity: lost apostrophe | 3 | cs-heth:0001, cs-pickett:0004, cs-pickett:0005 |
| fidelity: oi for of (Parker scan acquired) | 2 | us-5c:0269, us-5c:0270 |
| fidelity: spaced apostrophe | 2 | cs-art-1c:0067, cs-art-1c:0068 |
| fidelity: stray layer mark | 1 | army-hq:0044 |
| fidelity: stray quotation mark | 3 | us-6c:0092, us-6c:0093, us-6c:0094 |
| note gap: report_id | 6 | us-12c:0142, us-12c:0143, us-12c:0144, us-12c:0145, us-12c:0146, us-12c:0147 |
| note wording | 1 | us-art-corps:0195 |
| note wording: the template sentence | 5 | cs-cav:0040, cs-cav:0046, cs-cav:0047, cs-cav:0048, cs-cav:0049 |
| note: day-1 sentence of the convention | 1 | cs-johnson:0125 |
| page null with scan held (inventory refresh) | 1 | army-hq:0221 |
| scan acquired: pages and layer words | 4 | us-5c:0229, us-5c:0271, us-5c:0286, us-5c:0287 |
| share null (flag item, no quantity word) | 26 | army-hq:0093, army-hq:0138, army-hq:0139, army-hq:0147, cs-pender:0197, cs-pender:0198, cs-pender:0199, cs-rodes:0286, cs-rodes:0288, us-12c:0283, us-12c:0287, us-12c:0288 ... (26) |
| tier support: unit named | 1 | cs-anderson:0176 |

## Found by the scans acquired for the lane (not in the rulings)
- army-hq:0131 and 0132: the dateline of the telegram to the Governor of Indiana prints November 13, 1862 where the layer printed 18 (the lines said that the day was open and the scan not held): as_of 1862-11-13.
- us-5c:0287 keeps the layer's 'nurse' for the page's 'curse' (named); us-5c:0229, 0271, 0286, army-hq:0126, 0195, 0221, 0225, cs-mclaws:0059 carry printed_page read on the scan; us-12c:0292 names 'wav' and 'Ihe rnen'.
- Volumes fetched by the route https://archive.org/cors/<identifier>/<identifier>.pdf (a plain GET through the agent proxy; the data hosts stay refused): Parker 1887 (davidhkimblediar00mich), ORSER3-v2 (warofrebellionof0000unse), OR Series I vol. 29 part 2 (warofrebellionco0029unit_v5r6), CMH vol. 6 (confederatemilit0000unse_e9j7), and, for the coordinator, Howard's Autobiography vol. 1 and 2 (autobiographyofo01howa, autobiographyofo02howa; no evidence line names them yet). All registered in library/acquired-scans.json; qc25/HELD-INVENTORY.json rebuilt (269 PDFs).

## Probes over the 26 groups
- Full --json warning lists of the 26 groups (--strict --coverage --require-complete, one group at a time; 6,798 warnings in 14 codes): ASOF_NOTE_DAY_ONLY 1,541, PAGE_UNCHECKED 1,361, OFF_FIELD 1,151, RULE_WAIVED 1,023, OCR_DIGIT_CORRECTED 743, PAGE_RANGE 328, NO_IDENTITY 246, OCR_CORRECTED 213, LONG_QUOTE 84, NUMBERS_WAIVED 35, HYPHEN 33, CONTEXT_FIGURE_MISREAD 23, CONTEXT_DAYTOKEN_MISREAD 13, REPORT_EDGE 3, AUDIT_QUOTE 1. The waived rules (RULE_WAIVED) were read by code: TIER_UNIT 65 and QUOTE_NAMES_UNIT 39 (every documented line prints its unit's own designation; none names a unit read from a heading), NAME_TOKEN_MISREAD_HELD 28, FIGURE_TOKEN_MISREAD 8 and NAME_TOKEN_MISREAD 3 (each waiver names the layer's token). The first reading of the error-level runs also showed what the refreshed inventory demands (FP4C3_PAGE_NULL_HELD, SCAN_HELD_*): army-hq:0221, cs-mclaws:0059, us-5c:0229, 0271, 0286, 0287 (fixed above).
- Same-words claims in notes ('in the same words', 'gives the same words'): 2 lines (us-art-reserve-horse:0200, 0201); the other notes that say 'the same words' speak of the quote itself or of another held text and were checked (us-3c-1d:0229: PA-GB-1904 and 1914a print the sentence alike; us-2c-2d3d:0316: Page p. 164 prints 'met with no loss').
- Strength lines at basis present_for_duty whose value is the sum of the two figures of a bare table row: 1 (cs-cav:0190); the other 12 lines with a sum say 'present for duty' in the quote.
- Roster lines dated outside 1863 with a numbered place and a source that is no table: 1 (us-2c-2d3d:0327; 0328 is dated 1863).
- Lost or spaced apostrophes in quotes ('X S DIVISION', "Manly 's"): 4 lines (cs-heth:0001, cs-pickett:0004, 0005, cs-art-1c:0067, 0068; cs-mclaws:0006 and 0007 already named theirs). A colon or a semicolon between two names of a table row: 3 lines (us-5c:0014-0016); the commas between two names that the probe found (us-1c:0119, us-2c-2d3d:0015, 0017) are printed (read on the scan). Stray quotation marks and double apostrophes inside a quote: 4 lines (us-6c:0092-0094, army-hq:0044). Hyphen for a raised dot (and- Capital): 4 lines (us-1c:0586-0589, one passage).
- Layer words kept silently: the dictionary probe found oi (us-5c:0269, 0270), ot (us-1c:0724), Ihe (us-12c:0292), thts/ist (us-2c-2d3d:0447); the page probe of the held volumes that are not OR27 (tools/bt/fp9_probe_layer_held.py, PROBE-PLAN.json, PROBE-CANDIDATES.json): 1,251 of the 1,659 lines of those sources located, 626 pages read (tesseract, 300 dpi, psm 3) and aligned with the quotes: 46 candidates, each read on a 300 dpi crop: 3 true hits (us-1c:0701 'fiom', us-11c:0292 'oS', us-2c-2d3d:0489 'jin'), 9 already named by their lines, 34 the engine's own errors. us-5c:0287 ('nurse' for 'curse') was found by reading the pages of the newly held Parker volume, not by a probe (a layer word that is a real word is invisible to the dictionary probe and to the alignment when the engine misreads the same place).
- Flag items with share 'all' and no word of quantity in the quote: 26 lines (all set to null). Documented lines of a corps whose quote says 'the corps' with no designation: 3 (us-2c-1d:0137, 0138, us-1c:0131). The sentence 'the name is read from the scan and the line is inferred': 1 (cs-rodes:0044). Lines of Series III vol. 2 and Series I vol. 29 part 2 whose note named no page: 5 (army-hq:0126, 0190, 0195, 0225 and 0211's span).
- Same fault in the group of the ruling: us-12c:0142-0147 (report_id), cs-cav:0040, 0046-0049 (template sentence), the Battery C/F pair, the four 0586-0589 lines, the pairs of cs-art-1c, us-6c:0092-0094, us-5c:0014-0016 and 0153, us-11c:0030-0032, us-3c-1d:0001-0002.

## Rules
tools/bt/kit_evidence_fp9.py: FP9_SAME_WORDS_CLAIM, FP9_BASIS_TABLE_TOTAL, FP9_PLACE_OTHER_DATE, FP9_APOSTROPHE_SILENT, FP9_ORGROW_COLON_SILENT, FP9_STRAY_QUOTEMARK_SILENT, FP9_OCR_TOKEN_SILENT, FP9_HYPHEN_FOR_DOT_SILENT, FP9_SHARE_FLAG_UNPRINTED, FP9_GENERIC_CORPS_DOCUMENTED, FP9_TIER_REASON_SCAN, FP9_LAYER_ONLY_PAGE_UNSTATED, all at error (0 hits in the 26 groups). Tests: tests/governance/test_kit_evidence_fp9.py (9 tests) with the fixture tests/governance/fixtures/fp9_defect_lines.json (pre-fix lines of dde2e198; every rule has at least one); selftest function fp9_tests (13 checks).
Not rule-catchable: the page of a multi-page order (army-hq:0211: the existing page rules need a page model), a phrase put on the wrong sentence (us-2c-2d3d:0376), initials that two sources print in two orders (cs-mclaws:0060), a speck read as a comma and a layer word that is a real word ('nurse' for 'curse'): only the scan shows them.

## Verification (merged tree, sparse worktree, one check at a time)
`kit_evidence_check.py <group> --coverage --require-complete`, one group at a time, on the merged tree (c3330b70 = the lane's commit merged with origin/main-2hmypf at 0d3cf389): exit 0 for all 26 groups; the same with `--strict`: exit 0 for all 26 groups (0 errors in each; the full `--json` warning lists of an earlier strict run on the pre-merge tree are summarised above); `--strict --coverage --require-complete --verify-images` for us-3c-1d (17 image_read lines verified), us-art-reserve-horse (35), cs-art-1c (11), cs-art-3c (53), us-12c (25) and army-hq: exit 0, 0 failed. All of these ran after the last edit of an evidence file and after the merge (the merge touched no evidence file, rule file or test). `kit_evidence_selftest.py`: 714 checks, 0 failed, exit 0 (701 before + 13). `check_governance.py`: exit 0 (check_report.json unchanged). `pytest tests/governance/test_kit_evidence_*.py` in three batches over all 79 files: 229, 285 and 797 passed, 0 failed, exit 0 each (the new file test_kit_evidence_fp9.py: 9 tests). `python3 -I tools/bt/copy_audit.py --pack` in the main checkout with the lane's evidence and governance files applied temporarily (then reverted): 287 files scanned, 0 blocking hits, 233 allowed, exit 0. Crops: the two new image_read crops (us-art-reserve-horse-0028.png, cs-art-1c-0042.png) are in qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json (the table was rebuilt by `kit_evidence_qc26a.py --crops` and `kit_evidence_qc27a.py --crops`: no changed word in the old crops, 2 added, 3 stale shas gone: 570 to 569).

## Not done / open
- The lines of the other volumes whose notes say 'scan not held' (about 25 sentences in 12 groups) were not re-read: the item route works for them too (identifiers in each source record); they stay marked text-layer-only.
- us-12c:0135-0139, us-3c-1d:0001-0003 and the other image_row / table lines were read at the places named; the 213 corrected quotes without image_read whose notes say what the scan prints (image dpi 130-200) keep the convention of their lanes (rule FP4C3_NAME_QUOTE_NO_IMAGE_READ sees none that image_read can carry).
- The page probe reads the lines that the PDFs' own text layers locate (1,251 of 1,659); the 408 lines that it did not locate are listed in PROBE-PLAN.json ('missing').
