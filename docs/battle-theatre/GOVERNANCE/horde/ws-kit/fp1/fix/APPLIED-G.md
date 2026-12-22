# FP1 fixes, lane G (cs-art-1c, cs-art-2c, cs-art-3c, cs-cav, cs-anderson, cs-early): applied

Lane: the 62 confirmed defects, 100 confirmed borderline lines and 6 unreadable lines of the six groups (`fp1/confirmed.json`), the second-reader rulings (`fp1/second/s??.verdicts.jsonl`, `qc28/second/`), the first readings, each checked against the held text and, where a digit, a name letter or a day decides, against the scan at 300 dpi (crops in `digit-reads/`, `digit-scan-record.json`: 12 new `lines` entries, 4 new `note_readings`). Record: this file, `CHANGED-IDS-G.json` (177 lines), `APPLIED-G-VERIFY.jsonl` (182 rows: one per changed line and one per unreadable line, written after the re-read), `FAMILIES-OTHER-G.json`. Decisions: DEC-FP1G-* (`decision_log.md`). Rules: `tools/bt/kit_evidence_fp1g.py`.

## Counts
| class | ids | fixed | kept as is | unreadable |
|---|---|---|---|---|
| confirmed_defect | 62 | 62 | 0 | 0 |
| confirmed_borderline | 100 | 100 | 0 | 0 |
| unreadable (scan not held) | 6 | 1 (cs-anderson:0229, note wording only) | 0 | 6 (figures or day token stay unread) |
| lines changed in all | 177 (175 edited, 2 new: cs-cav:0300, 0301) | | | |

Of the 177, 14 lines are family hits outside the confirmed lists: cs-art-2c:0117, cs-art-3c:0100, 0103, cs-anderson:0078, 0079, 0081, 0083, 0106, 0107, 0111, cs-early:0095, 0152, and the two new lines.

## Families (found / fixed / kept) across the six groups
| family | found | fixed | kept |
|---|---|---|---|
| note gives the 30 July order's dateline to the inspection report (Owen p. 262) | 12 (cs-art-1c:0140-0151; no other line carries it) | 12 | 0 |
| note says 'corrected quote read from the scan' where the quote is the layer | 2 (cs-art-3c:0046, 0047) | 2 | 0 |
| quote keeps layer damage and the note is silent (rule DAMAGED_QUOTE_NOTE_SILENT) | 6 + the confirmed 0013, 0015, 0099, 0104, 0105/0106 variants | all | 0 |
| label_read 2nd/3rd for the printed 2d/3d (rule LABEL_READ_ORDINAL) | 8 (cs-anderson) | 8 | 0 |
| value.printed carries lO for 10 (rule VALUE_PRINTED_LAYER_MISPRINT) | 1 (cs-art-1c:0095) | 1 | 0 |
| anchor of another unit or row | 6 (cs-cav:0025, 0028, 0029, 0074; cs-art-2c:0086, 0100) | 6 | 0 |
| blot cell not declared (p. 343 of OR27-2) | 6 (cs-art-3c:0078, 0079, 0081; cs-anderson:0105, 0109, 0112; cs-art-2c:0104 re-done) | 7 | 0 |
| ASOF_WIDE waiver 'the only day near it is 11 June' (Early shoes and bayonets) | 17 (cs-early:0137-0185 every third line) | 17 | 0 |
| 'FIELD RETURN FOR JULY 20' heading sentence | 8 (cs-early) | 8 | 0 |
| first-day sentence of a late unit (Andrews' battalion rows) | 4 confirmed | 4 | rows elsewhere: reported, not changed (hundreds; DEC-FP1G-ROWS) |
| false 'scan not held' waivers | 0 found (the 13 'not held' notes are true: Owen 1885 and SHSP vol. 6) | | |
| 'evening' for 'afternoon' | 21 notes read against the windows: 0 wrong | | |
| digit-bearing lines whose scan is not held | 6 | | 6 left open |

## Own first drafts refused by the checkers or the re-read
See DEC-FP1G-VERIFY (about thirty corrections before the write).

## Limits
- The Owen (1885) and SHSP vol. 6 and CMH Alabama volumes are not held as scans: cs-art-1c:0152, 0153, 0155, 0156, cs-early:0216, cs-anderson:0229 stay open (their decisive day token or figures are not read).
- cs-art-3c:0076: the initials [W. E.] are carried by a note reading (crop fp1g-cs-art-3c-0076.png), not by an image_read, because an image_read can only change tokens that the line itself states.
- cs-art-3c:0077's two day bounds (13 and 28 July) are worn faces on the scan; note readings and waivers say so.
- cs-cav:0224 / 0300: the page prints 'jr.,' in lower case; the quote stops before it and the layer's nr.. is said in the note.

## Tool and worktree
The lane's sparse worktree includes docs/battle-theatre/history (the arrival ledger): without it ASOF_BEFORE_LEDGER_ARRIVAL reads no gate and its waivers look stale (DEC-FP1G-SPARSE).
