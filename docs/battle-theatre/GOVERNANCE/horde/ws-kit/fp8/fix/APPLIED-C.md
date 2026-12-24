# FP8 fix lane C: applied

Base: origin/main-2hmypf at f88b09cd. Groups: us-2c-1d, us-2c-2d3d, us-3c-1d, us-3c-2d, us-6c, us-cav. Input: the rulings of fp8/second/s000-s014 and the first readings of fp8/verdicts/b000-b014 for these groups (8 confirmed defects, 12 confirmed borderline lines, 2 rejected, 3 unreadable). Record: this file, `CHANGED-IDS-C.json` (60 lines changed), `APPLIED-C-VERIFY.jsonl` (65 rows: one per changed line, one per line read and left alone), `FAMILIES-OTHER-C.json` (hits in other lanes' groups). Decisions DEC-FP8C-COLUMNSTOCK, -NEGATIVES, -RANK, -PAGE6, -NOTEREAD, -RULES.

## The cs-cav cluster (11 of the 19 substantive defects)
The shared false claim is the note sentence 'The OCR of this page misprints some names and the order of its two columns; the scan was read for each line.' (s009, s010). On OR27-2 p. 291 the layer reads the two columns of the top of the page (Jones' and W. H. F. Lee's brigades) in the printed order; the order is misprinted on p. 290 only. The probe over the 26 groups (all notes and waivers) finds the sentence on 90 lines, all in cs-cav: 47 on p. 290 (true) and 43 on p. 291 (false, the ids of the cluster among them). No other group carries it, and the other stock layer sentences of lane C's groups (the OCR scrambles the table, 25 pages of OR27-1 returns) were measured on the layer of each of the 23 cited pages (every table page is dominated by one-figure lines, i.e. columns printed as separate runs, and no line holds a label with its figures; pp. 176, 382 and 386 were also read in full): the claim holds on each. cs-cav is not a group of this lane: the 43 ids are in FAMILIES-OTHER-C.json; lane B rewrote them in parallel (origin a9115eb0) and the rule FP8C_COLUMN_ORDER_STOCK finds 0 hits on the merged tree and stands at error.

## Lines changed
| Ruling | Lines | Result |
|---|---|---|
| Confirmed defects | us-3c-1d:0295 (waiver put words in quotation marks that the address does not print), 0321 (p. 869 -> 870), 0214 (Captain Dyer -> Lieutenant Dyer, note and waiver), 0386 (the page prints Thursday evening, August 28), 0411 (no embarkation of 13-14 March; 17 March); us-cav:0129 (the quote prints no name; the heading prints Nathaniel), 0265 (Mcintosh, layer and scan); us-2c-2d3d:0464 (lire/fire, Saber and Bayonet) | each line re-read against the source (300 dpi crops where a letter or a heading decides) |
| Confirmed borderline | us-6c:0259, us-3c-1d:0313, 0104 (and the 18 p. 177 rows of its family), 0350, us-2c-1d:0219, 0220, 0309, 0333, 0338, 0463; us-2c-2d3d:0369; us-2c-2d3d:0210 kept with a null page (DEC-FP8C-PAGE6) | rulings applied or kept with the reason |
| Rejected, kept | us-6c:0214 (NAME_TOKEN_MISREAD_HELD declared in note and waiver), us-2c-1d:0142 (DEC-QC22-UNREADCELL) | no change |
| Unreadable, left | us-2c-2d3d:0565, us-cav:0279, us-cav:0283 (scan not held) | no change |

## Families probed in all 26 groups (substantive first)
| Family | Hits in lane C groups (fixed) | Hits elsewhere |
|---|---|---|
| Note or waiver asserts something false about the layer/page (stock column-order sentence) | none | cs-cav 43 (p. 291), rewritten by lane B |
| Absence on 1 July stated without a source | 17 lines (us-2c-1d 15, us-6c 2) attributed (Caldwell R077 p. 379, Meade R006 p. 116) | cs-cav:0117, 0118, 0119, 0239 |
| Waiver phrase in quotation marks not printed (probe: the quote machinery applied to waivers) | us-2c-2d3d:0421, 0514 (the layer misprints dayliglit; named) | cs-art-2c:0022, 0023, 0034, 0035, 0082 |
| Note says 'the quote prints the name' where the heading does | us-2c-2d3d:0557 | none |
| Wrong rank of a third person in a note (Captain/Lieutenant X) | none (38 candidates read: other men of the same surname) | none |
| Cross-source page citations with a quoted phrase (probe over 26 groups) | none (1 false positive read) | none |
| 'prints weekday names, not day numbers' | none other than us-3c-1d:0386 | none |
| 'the quote prints the surname' without the surname | none (2 candidates read: a suffix and a heading) | none |
| Layer space-split word kept, note silent | us-2c-2d3d:0318, us-3c-1d:0264, us-2c-1d:0387 (hyphen printed; note readings) | 12 candidates (FAMILIES-OTHER-C.json) |
| Layer misprint of Mc names | us-cav:0265 | cs-art-3c:0024, 0054, cs-anderson:0141 |
| value.state engaged at tier documented without an engagement word | none in lane C groups | candidates cs-art-2c:0075, cs-art-3c:0075, cs-art-1c:0095 |

Not changed: us-2c-1d:0406 ('oftdecimated') and us-6c:0206 ('seventyfive') join a line-end hyphen as the layer does, the declared convention of the 'inspectorgeneral' quotes.

## Rules (tools/bt/kit_evidence_fp8c.py, tests/governance/test_kit_evidence_fp8c.py with fixtures/fp8c_defect_lines.json, selftest fp8c_tests)
Errors (0 hits in the 26 groups on the merged tree): FP8C_FALSE_SENTENCE (11 sentences), FP8C_COLUMN_ORDER_STOCK. Warnings: FP8C_NEGATIVE_UNSOURCED (4: cs-cav), FP8C_WAIVER_QUOTE_UNPRINTED (5: cs-art-2c).

## Not done
Nothing unreadable was guessed. The 43 cs-cav lines and the other lanes' hits are listed, not edited.
