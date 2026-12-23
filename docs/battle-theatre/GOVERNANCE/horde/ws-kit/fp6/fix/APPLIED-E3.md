# FP6 fix lane E3: applied

Groups: cs-anderson, cs-art-1c, cs-art-3c, cs-cav, cs-early, cs-heth, cs-hood, cs-johnson, cs-mclaws, cs-rodes, cs-art-2c. Input: fp6/fix/IDS-E3.json (36 confirmed defects, 30 confirmed borderline, 0 unreadable).
Base: origin/main-2hmypf at c024faa3. Result: 124 lines changed (CHANGED-IDS-E3.json), one verify row per changed id (APPLIED-E3-VERIFY.jsonl, re-read after every edit), kept decisions in APPLIED-E3-KEPT.jsonl, ids of other groups in FAMILIES-OTHER-E3.json.

## The 66 ids
All 66 ids were changed. Every claim was checked in the held text layer of OR27-2 (offsets read back from the stored offset) and, where the correction rests on a digit, a name letter, a label or a mark of the print, on a 300 dpi render of the held scan (cu31924077728255.pdf pdf pages 291, 292, 293, 295, 297, 336, 340, 341, 344, 345, 374, 641, 681, 720, 722; the crops that a line carries are in digit-reads/).
Defects: the false sentence 'the OCR lacks this row label' (cs-anderson:0077/0082/0086, cs-early:0060, cs-heth:0061/0072, cs-johnson:0068, cs-art-1c:0070 as 'the OCR prints 34.<r'), cs-cav:0152/0262/0292/0293, the six cavalry rows of pp. 334-335 (tier), cs-art-3c:0019/0061/0068/0071/0073/0089, cs-hood:0075, cs-johnson:0021/0022/0063/0124, cs-mclaws:0049/0050/0102/0107, cs-rodes:0043/0198.
Borderline: every id was corrected; two routes were chosen where the second reader offered two: cs-art-2c:0070 (the span 1-3 July is kept, the note dates Dance's two rifled guns to 3 July: APPLIED-E3-KEPT.jsonl), cs-rodes:0040/0041 (the layer's marks stay in the quote, the note says so), cs-cav:0180 (value.name Harman, the layer's Harmon kept in the quote and named).

## Families (probed over every line of the eleven groups; rules over the 26 groups)
| family | lines fixed | rule |
|---|---|---|
| Total row, note says the layer lacks the label where the layer prints Total in the block of the brigade | 15 (cs-anderson 4, cs-early 3, cs-heth 4, cs-johnson 3, cs-rodes:0086) + cs-early:0090 (layer prints 'TotaJ' with the figures) | FP6E3_TOTAL_LABEL_IN_BLOCK (error): 16 hits before, 0 after |
| Total row of a corps in the abstract with 'lacks most division labels' | 27 (cs-anderson 9, cs-early 9, cs-mclaws 9) | FP6E3_CORPS_TOTAL_LABEL (error): 27 before, 0 after |
| division row whose own label the layer prints (page-level sentence) | 13 (cs-anderson 0126-0130, cs-early 0093-0096, cs-rodes 0143-0146) | table of the rule FP6E3_FALSE_SENTENCE is not used; see APPLIED-E3-VERIFY.jsonl |
| 'the OCR lacks most row labels' on the cavalry pages 346, 714, 716 | 8 | FP6E3_FALSE_SENTENCE |
| single row label that the layer prints damaged | cs-anderson:0073, cs-heth:0075, cs-heth:0090/0092 (labels of the 11th Mississippi and 55th North Carolina printed), cs-cav:0152/0292/0293 | covered by the rules above |
| layer misprint kept in an exact quote with a silent note | cs-art-3c:0071/0089/0090/0018, cs-art-1c:0011/0012 (brace), cs-art-1c:0050 (glyph) | FP6E3_MISPRINT_QUOTE_SILENT (error): 6 before, 0 after |
| printed words of a guns line not in the quote | cs-art-3c:0068 | FP6E3_PRINTED_NOT_IN_QUOTE (warning: two lines of other groups) |
| rank_printed 'Lt. Col.' printed nowhere | cs-mclaws:0049 | FP6E3_RANK_PRINTED_LT (error) |
| offset in the middle of a word | cs-johnson:0063 | FP6E3_OFFSET_IN_WORD (error) |
| printed total that does not add and a note that is silent | cs-mclaws:0097/0102/0108 (cs-hood:0100 completed with the Staff row) | FP6 rule not added: the existing PRINTED_SUM_NOT_SAID reads the waiver |
| rewritten false or unsupported sentences | cs-cav:0262/0019, cs-hood:0122, cs-rodes:0198, cs-anderson:0181, cs-art-2c:0123, the six cavalry tier sentences | FP6E3_FALSE_SENTENCE (error) |

- Probes with no hit in the eleven groups: 'scan not held' waivers (none), the OR27-1 p. 450 figure (no line cites OR27-1 pp. 449-451), rank_printed forms (one hit), lines whose offset is in a word (one hit), 'evening' in a note against a quote that prints none (42 notes read: 40 quote the report; the two that did not are cs-rodes:0198 and cs-anderson:0181, fixed).
- Image reads: nine lines carry a new image_read with its crop and scan record (cs-art-1c:0011/0012/0050, cs-cav:0082/0096, cs-heth:0021, cs-johnson:0031, cs-mclaws:0053, cs-rodes:0043); four note readings with crops (fp6e3-art-3c-0061, -art-3c-0073, -hood-0075, -johnson-0021); crop word tables qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json extended by key; `--verify-images` passes for the six groups that hold image_read lines.
- cs-rodes:0043 stands at inferred: the quote no longer keeps the layer's marks, the designation is the anchor, and the layer misprints the name in the line after it, so no anchor holds name and unit together (the case of cs-hood:0060/0061).
- cs-cav:0120/0121/0141-0144 stand at documented as the 14 rows of the same return, with the anchor of the printed title and a TIER_UNIT waiver: the plan names these regiments by the surname of their colonel, which the return does not print.

## Not done / limits
- The second readers' optional additions were not made where they rest on a reading that I did not repeat: cs-art-1c:0070 (Henry's report p. 428 prints 4 killed and 2-'i wounded, the second digit smudged; the footnote 'Omitted; but see p. 340' on p. 427) is not entered.
- cs-cav:0291 and cs-cav:0294 and the p. 345 rows keep their sentence: true (APPLIED-E3-KEPT.jsonl).
- FAMILIES-OTHER-E3.json lists the lines of cs-pender, cs-pickett and the Union groups that carry the same sentences; none was edited.
