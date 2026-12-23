# FP3 fix lane AA (cs-art-1c, cs-art-2c, cs-pender, cs-pickett, cs-anderson, cs-early, cs-mclaws, cs-heth): applied

Input: fp3/fix/IDS-AA.json (7 confirmed defects, 8 confirmed borderline lines, 7 unreadable), the rulings of fp3/second and the first readings of fp3/verdicts. Record: this file, `CHANGED-IDS-AA.json` (37 lines changed, 1 added), `APPLIED-AA-VERIFY.jsonl` (37 rows, one per changed id and the added line), `APPLIED-AA-KEPT.jsonl`, `UNREADABLE-AA.json`, `FAMILIES-OTHER-AA.json`. Decisions: DEC-FP3AA-ROWLABEL, -ANDREWSDAY, -LANGDAY, -ARCHERFLAGS, -18NCARMS, -KEPT, -UNREADABLE, -RULES (decision_log.md). Rule module `tools/bt/kit_evidence_fp2aa.py`, tests `tests/governance/test_kit_evidence_fp2aa.py`, fixture `tests/governance/fixtures/fp2aa_defect_lines.json`.

## Found / fixed / kept / unreadable
| Class | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defects | 7 (cs-anderson:0229, cs-art-2c:0062, cs-early:0200, cs-heth:0197, cs-mclaws:0105, cs-pender:0142, cs-pender:0145) | 7 | 0 | 0 |
| confirmed borderline | 8 | 7 (cs-anderson:0173, cs-art-2c:0128, 0129, cs-early:0064, cs-mclaws:0090, cs-pickett:0110, 0146) | 1 (cs-pickett:0055, DEC-FP3AA-KEPT) | 0 |
| unreadable | 7 | 0 | 0 | 7 (cs-art-1c:0124, 0152, 0153, 0154, 0155, 0156; cs-pender:0193: no scan held) |

Every defect was checked against the source before the fix (the scans at 300 dpi: OR27-2 pp. 288, 329-331, 338-340, 544, 647, 672; Clark vol. 2 pp. 32 and 71; the held texts of Confederate Military History vol. XI p. 152 and of Clark vol. I p. 358) and every changed line was read again against the source after the edit (APPLIED-AA-VERIFY.jsonl). Two re-reads changed the first edit: the statement of cs-heth:0197 may not name Captain Norris (the layer's 'ISTorris' is in the quote and the rule on the value's claims refuses a name the quote does not carry), and cs-art-2c:0062 needed the image_read of the quote ('2d' must be in the quote for the designation) instead of a note.

## Families (probe over every line of the eight groups; other groups in FAMILIES-OTHER-AA.json)
| Family | Found | Fixed | Kept | Unreadable | Other groups |
|---|---|---|---|---|---|
| damaged own-label quote, note silent (DEC-QC21-ROWLABEL) | 19 lines (cs-mclaws 11, cs-early 5, cs-pickett 3; 4 sampled) | 19 | 0 | 0 | 80 lines by the narrow probe (not read) |
| casualty list of Andrews' report without a day reasoning | 5 (2 sampled) | 5 | 0 | 0 | 0 |
| color-bearer statements 'shot down at the works' | 4 (1 sampled) | 4 | 0 | 0 | 0 |
| Moore's wound beside Gardner's (the held text of Lang's letter) | 1 (cs-anderson:0172) | 1 | 0 | 0 | 0 |
| false 'scan not held' waivers | 0 of 15 claims (all true by qc25/HELD-INVENTORY.json: Owen 1885, OR vol. 25, CMH Alabama, Clark vol. V, the Company K pamphlet) | 0 | 0 | the 7 and the 12 Owen lines | 0 |
| 'evening' for 'afternoon', 'no day printed' over a printed day, I./J. initials, another unit's ordinal in a note | 0 | 0 | 0 | 0 | 0 |
| OR27-1 p. 450 killed count (21 on the scan, 31 on the layer) | 0 lines of the eight groups rest on that page | 0 | 0 | 0 | us-2c-2d3d:0206, 0207, 0236, 0301, 0361 |
| second figure of a strength sentence not carried | 1 (cs-anderson:0229) | 1 | 0 | 0 | us-12c:0165 |
| misread ordinal of a row label undisclosed | 2 (cs-mclaws:0062, 0105) | 2 | 0 | 0 | 9 lines |

## New rules (tools/bt/kit_evidence_fp2aa.py; wired in kit_evidence_lib.py, kit_evidence_rules.py, kit_evidence_check.py, kit_evidence_selftest.py)
FP2AA_FALSE_SENTENCE (four sentences), FP2AA_DESIGNATION_ORDINAL, FP2AA_ANDREWS_LIST_DAY: error, 0 hits in the 26 groups. FP2AA_FIGURE_DROPPED (1 hit: us-12c:0165) and FP2AA_ROW_ORDINAL_UNDISCLOSED (9 hits: cs-cav:0161, us-1c:0175, 0190, 0199, 0204, 0214, us-2c-2d3d:0113, 0126, 0127): warning (FP2AA_WARNING_CODES and ADVISORY), for the coordinator to promote when the lines of the other lanes are fixed. The fixture holds the pre-fix lines of bce5329c.
