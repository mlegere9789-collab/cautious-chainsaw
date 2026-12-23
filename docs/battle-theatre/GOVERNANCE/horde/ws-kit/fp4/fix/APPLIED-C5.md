# FP4 fix lane C5: cs-cav, cs-johnson, cs-pender, cs-anderson, cs-early, cs-pickett, cs-hood, cs-art-1c, cs-art-2c, cs-rodes, cs-mclaws, cs-heth

Ids: fp4/fix/IDS-C5.json (7 confirmed defects, 19 confirmed borderline, 0 unreadable). Record: this file, `CHANGED-IDS-C5.json` (418 lines changed or added), `APPLIED-C5-VERIFY.jsonl` (418 rows, one per changed id, each re-read against the source after the edit), `APPLIED-C5-KEPT.jsonl`, `FAMILIES-OTHER-C5.json`. Decisions: DEC-FP4C5-PAGES, -IMAGEREAD, -SUPERSEDE, -PENDLETON, -DAMAGED, -DAYBASIS, -1MDBN, -RULES. Rules: tools/bt/kit_evidence_fp2c5.py.

## Defects (7, all fixed)
- cs-pickett:0050 and its sibling 0049; cs-johnson:0013 and its sibling 0014: image_read at 300 dpi (ordinal 53d / 10th, comma after the state); cs-johnson:0013 stops before the surname (the layer's 'AVarren' is not a word of its value).
- cs-johnson:0157: printed_page 300; the day basis is the diary entry of 4 July printed in the sentence before the quote; the waiver cites p. 300, not the footnote of p. 297.
- cs-anderson:0194: tier inferred, the chapter's ordinals are not a calendar count, anchors from Lang's letter (p. 152), printed_page 155.
- cs-anderson:0230: 'supersedes' removed (both lines stay active as two moments of 23 July).
- cs-cav:0176: printed_page 261 and value.change assumed_command.
- cs-cav:0267: the waiver no longer cites 'at early dawn of the 15th' (15 September 1862).

## Borderline (19)
cs-anderson:0158 and 0182 (inferred, sequence), 0161 (two sentences later), 0229 (Wright's movements as printed); cs-art-1c:0092 and its table (DEC-FP4C5-PENDLETON); cs-cav:0124 (label lost), 0169 (change.detail), 0175 (day from p. 423), 0194 (inferred, anchor), 0217 and 0068 (image_read, kind name); cs-early:0083 (the layer's Total row); cs-hood:0131, 0172 (damaged words named); cs-johnson:0147 (4 p. m., report words) and its siblings 0142, 0144 to 0146, 0230 and 14 siblings ('Ool.'); cs-mclaws:0035 and 0034; cs-pender:0088, 0124, 0142 (scope of two brigades, anchor); cs-rodes:0172 to 0176 (O'Neal's brigade).

## Further
- cs-johnson:0246 (new): bayonet order of the charge for the 1st Maryland Battalion, the 'Second Maryland' of McKim; the unit left the gap cs-johnson:0209 (scope.sig and unit_terms recomputed, record entry updated, search re-run): DEC-FP4C5-1MDBN.
- 331 printed pages read on the scans of held volumes (DEC-FP4C5-PAGES); 25 lines carry image_read; 29 notes name a damaged word of the layer.

## Families probed over all lines of the 26 groups
| family | found in the twelve groups | fixed | other groups |
|---|---|---|---|
| printed_page null on a held scan | 331 | 331 | listed in FAMILIES-OTHER-C5.json (see there) |
| ordinal or digit corrected in plain ocr_corrected without image_read | 36 | 25 | 11 kept (damaged word beside the figure; APPLIED-C5-KEPT.jsonl) |
| exact quote keeps a damaged layer word, note silent | 29 lines | 29 | us-12c:0299, us-1c:0155 (warning) |
| false day or span sentences (7 patterns) | 10 lines | 10 | none |
| Pendleton table tier | 6 | 6 | cs-art-3c:0053 to 0057 |
| 'lacks this row label' template (114 lines) | 1 false (cs-early:0083) | 1 | kept: arguable (second reader) |
| OR27-1 p. 450 killed 21 against the layer's 31 | 0 | - | us-2c-2d3d:0206, 0207, 0301, 0361 |
| false 'scan not held' waivers, 'evening' for 'afternoon', 'July 3' for Lockwood's 'July 2' (us-12c only), name-letter I./J., dpi errors | 0 further | - | the existing rules have no hit |

## New rules
FP2C5_PAGE_NULL_SCAN_HELD (error, 0 hits), FP2C5_FALSE_SENTENCE (error, 0 hits), FP2C5_QUOTE_DAMAGED_WORD_SILENT (warning: 2 hits in groups of other lanes).
