# FP7b lane B: applied

Base: origin/main-2hmypf at c6c4ef9b (lane C landed after; merged before the push). Groups: cs-cav, cs-johnson, cs-art-1c, cs-art-2c, cs-art-3c, cs-mclaws, cs-pickett, cs-rodes, cs-heth, cs-anderson, cs-early, cs-hood, cs-pender. Input: fp7b/second/s005, s006, s008, s009 (32 ids of these groups: 28 confirmed defects, 2 borderline kept or fixed, 2 rejected by the second reader) and the first readings of fp7b/verdicts. Record: this file, `CHANGED-IDS-B.json` (73 lines changed, by family), `APPLIED-B-VERIFY.jsonl` (73 rows, one per changed id, each re-read whole against the held text and the scan), `APPLIED-B-KEPT.jsonl` (5 rows), `FAMILIES-OTHER-B.json`. Decisions: DEC-FP7BB-STUARTPAGES, -LAYERDASH, -STAFFROW, -IMAGEREAD, -ANCHORS, -ROWLABELS, -ARTILLERY, -RULES.

## Lines changed per family
| Family | Lines | Result |
|---|---|---|
| Stuart inclosures 'pp. 712-714' (false page range; the return of Gettysburg runs on to p. 715) | cs-cav:0120-0147 (28) | 'pp. 712-715' in all 28 notes; layer heads of pp. 712-715 and the scan of p. 714 read |
| Note says the held text of OR-25-1 has a hyphen (it prints an em dash) | cs-art-1c:0123, 0125 (2) | notes say what the layer prints; the same wording of 27 lines of us-11c is in FAMILIES-OTHER-B.json (rewritten by lane A) |
| Corrected quote of an organization table without the reading apparatus | cs-johnson:0022, cs-anderson:0035, cs-heth:0034, cs-rodes:0044 (4) | image_read + 300 dpi crop + scan-record entry (0022, 0035, 0034); crop of 0044 re-cut to show its row; the narrow space after the initial of 'A. Nadenbousch.' written in the quote and the note; 0034's quote cut to the designation the value states |
| False check sum (General staff row of the Williams return) | cs-johnson:0242-0244 (3) | the print adds with the staff row; notes rewritten; the anchor's 'Ool.' named |
| Anchor copies layer damage, note silent | cs-art-2c:0104-0106 (3), cs-mclaws:0036-0046 (11), 0029, 0092, 0102 (3) | art-2c anchors cut to words the layer prints correctly (waiver of QUOTE_NAMES_UNIT on 0105: the plan's name is not on the page); mclaws notes name 'Oettysburg', 'Geoigia', 'Kershaw^s', 'Barksdale^s' |
| Layer token kept in an image_row quote, note silent | cs-pickett:0117, cs-art-1c:0070, 0071, 0064, 0065, cs-cav:0125, 0128, 0130, 0132, 0137, 0228, cs-mclaws:0067, 0097, cs-hood:0086, cs-anderson:0093, cs-early:0063 (16) | notes name the layer's token and the scan's reading |
| Corrected quote differs from the print in punctuation | cs-mclaws:0053 (1) | '[R. C.]' in the quote, printed_reading, changes and the scan-record entry |
| label_read and waiver say 'Jeff.' where the scan prints 'Jeff Davis Legion' | cs-cav:0152 (1) | label_read and waiver |
| Note misdescribes the quote / value note beyond the quote | cs-cav:0184, 0257 (2) | note clause; value.note |
| False note sentence on paragraph order | cs-rodes:0198 (1) | the second paragraph after the 2,500 opens 'On July 2' |
| rank_printed keeps the layer's space | cs-pickett:0054 (1) | 'Brigadier-General' |
| as_of endpoint and value scope | cs-art-3c:0018 (end 14 July), 0066 (total 17, state engaged) (2) | notes and waivers say why |

Rejected by the second reader and read again: cs-johnson:0021, cs-rodes:0040. Kept with a reason: cs-cav:0095, value.scope of cs-art-2c:0106 (see APPLIED-B-KEPT.jsonl). Unreadable: none (every page needed was held: OR27-2 pdf pp. 289-294, 295, 335-349, 371, 720; OR27-3 pdf p. 1021; OR-25-1 p. 635 crops; Clark vol. 2 p. 98 layer only, no scan: cs-cav:0184 rests on the layer, whose words are clean).

## Probes over the 26 groups (all 13 groups of the lane, then the others)
- Anchors that copy layer damage: 366 anchor lines of the 13 groups hold unknown tokens; about 150 are layer garbles of common words, names or places. Those on which a note relies were fixed (17 lines above); the rest stay exact copies (the contract: the OCR errors stay in anchors; DEC-FP7BB-ANCHORS), among them the 135 and 152 anchors of Early's report ('Eodes'', 'Swell's') of cs-early, cs-johnson, cs-pender and cs-rodes.
- Image_row quotes with a layer token and a silent note: 16 lines fixed; 12 lines of us-1c, us-2c-1d, us-3c-2d, us-6c remain (FAMILIES-OTHER-B.json).
- Notes that claim what the layer prints: read against the layer for the 13 groups (25 raw candidates: fragments of note sentences, the layer's letter spacing or a token farther than the probe window; none false); 57 raw candidates in the other groups are listed unverified.
- 'The quote says only ...' notes: one false in the 13 groups (cs-cav:0184); ten candidates in other groups, unread.
- 'Print does not add' notes of the 13 groups: only the Williams return adds with its staff row.
- Corrected quotes that need image_read: the rule FP7F3_NAME_QUOTE_NO_IMAGE_READ finds no hit; mixed corrections (a stated token beside a word the line does not state) stay plain ocr_corrected with the note naming both (cs-cav:0032, cs-johnson:0019 and 0023, cs-mclaws:0008-0009 and 0020-0021, cs-anderson:0022, ...).
- Paragraph-order claims ('the next sentence says'): 9 read against the layer, all true.

## Rules (DEC-FP7BB-RULES)
tools/bt/kit_evidence_fp7bB.py: FP7BB_FALSE_SENTENCE (error, 0 hits), FP7BB_ANCHOR_MISPRINT_SILENT (error, 0 hits), FP7BB_LAYER_DASH_CLAIM (error: 0 hits after lane A rewrote the 27 lines of us-11c, 6728a63d), FP7BB_ROW_LETTER_SILENT (warning: 12 hits in us-1c, us-2c-1d, us-3c-2d, us-6c). Wired in kit_evidence_check.py, kit_evidence_lib.py (contract), kit_evidence_rules.py (RULE_CODES, ADVISORY for FP7BB_ROW_LETTER_SILENT), kit_evidence_selftest.py (fp7bb_tests); tests/governance/test_kit_evidence_fp7bB.py with fixtures/fp7bb_defect_lines.json (pre-fix lines of c6c4ef9b). The four new 300 dpi crops (cs-johnson-0022, cs-anderson-0035, cs-heth-0034, cs-rodes-0044) are in qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json (added only; old entries untouched).

## Verification (merged tree: lanes C and A landed before the push; one check at a time in the sparse worktree)
- kit_evidence_check.py <group> --coverage --require-complete --verify-images: exit 0 for each of the 13 groups (image_read lines verified, 0 failed); --strict: exit 0 for each.
- kit_evidence_selftest.py: 678 checks, 0 failed. check_governance.py: exit 0 (check_report.json restored). pytest: all 71 tests/governance/test_kit_evidence_*.py files pass (qc26a 22, qc27a 30, fp7bB 8, fp7bC 6, fp7ba 9, fp2f3 8, rules 304).
- Rules over the 26 groups: FP7BB_FALSE_SENTENCE 0, FP7BB_ANCHOR_MISPRINT_SILENT 0, FP7BB_LAYER_DASH_CLAIM 0 (lane A rewrote the 27 lines of us-11c), FP7BB_ROW_LETTER_SILENT 12 (us-1c 3, us-2c-1d 2, us-3c-2d 1, us-6c 6: warning).
