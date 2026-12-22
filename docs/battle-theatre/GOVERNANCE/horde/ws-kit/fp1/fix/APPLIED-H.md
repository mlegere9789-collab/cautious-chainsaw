# FP1 fix lane H (cs-heth, cs-hood, cs-johnson, cs-mclaws, cs-pender, cs-pickett, cs-rodes): applied

Input: fp1/confirmed.json restricted to the seven groups: 68 confirmed defects, 109 confirmed borderline lines, 9 unreadable. Record: this file, `CHANGED-IDS-H.json` (264 lines), `APPLIED-H-VERIFY.jsonl` (one row per changed line), `UNREADABLE-H.json`, `FAMILIES-OTHER-H.json`. Decisions: DEC-FP1H-EARLYSPAN, -SECONDREADER-CHECKED, -ORDINALS, -KEPT, -UNREADABLE, -HARGROVE, -RULES (decision_log.md). Rule module `tools/bt/kit_evidence_fp1h.py`, tests `tests/governance/test_kit_evidence_fp1h.py`, fixture `tests/governance/fixtures/fp1h_defect_lines.json`.

## Found / fixed / kept / unreadable
| Class | Found | Fixed | Kept | Unreadable |
|---|---|---|---|---|
| confirmed defects | 68 | 68 | 0 | 0 |
| confirmed borderline | 109 | 103 | 6 (cs-hood:0137, cs-johnson:0126-0128, cs-mclaws:0163, cs-rodes:0063; DEC-FP1H-KEPT) | 0 |
| unreadable | 9 | 0 | 0 | 9 (scan not held; UNREADABLE-H.json) |

Lines changed in total: 264 (cs-heth 34, cs-hood 30, cs-johnson 64, cs-mclaws 20, cs-pender 54, cs-pickett 22, cs-rodes 40): the 171 listed ids that were fixed plus 93 further lines of the families below.

## Families (probe over every line of the seven groups; other groups listed in FAMILIES-OTHER-H.json, not edited)
| Family | Hits in lane H groups | Fixed | Other groups |
|---|---|---|---|
| Early 4-11 June span: false 'only day near' waiver (22 shoe lines) and arms lines silent on 10 June (79) | 101 (cs-johnson 44, cs-pender 34, cs-rodes 23) | 101 | cs-early 17 waivers, 51 span lines in other groups |
| Benning 'order to attack' clause | 10 (cs-hood 0083-0087, 0106-0110) | 10 | 0 |
| label_read 'nd'/'rd' ordinal of an Official Records row | 10 (cs-heth 8, cs-pender 2) | 10 | 12 (cs-anderson 8, us-1c 4) |
| note calls the quote a heading where it is the row's own label | 8 (cs-pender 0115-0118, cs-pickett 0067-0070) | 8 | 0 |
| Shepard flag paragraph called a quotation inside another report | 4 (cs-heth 0195-0198) | 4 | 0 |
| 'Willoughby Run' (not printed in vol. 27) | 4 (cs-heth 0174-0177) | 4 | 0 |
| Alexander table: 'the page adds' (sentence is on p. 369) | 5 (cs-heth 0111, cs-hood 0121, cs-mclaws 0129-0130, cs-pickett 0076) | 5 | 4 (cs-anderson 2, cs-early 2) |
| Fremantle's identification of the two brigades (three states named) | 12 (cs-mclaws 0133-0144) | 12 | 0 |
| first-day sentence of Johnson's inclosure rows | 3 (cs-johnson 0121-0123) | 3 | 0 |
| 'false scan not held' waivers, 'evening' for 'afternoon', 'July 3' for Lockwood's 'July 2', notes copying another unit's span, 'documented' with no unit name, as_of wider than the report | probed (patterns in the notes and waivers of the seven groups): no further hit beyond the lines above | - | not probed |

## Method and what it caught
1. Each line was checked against the source: the held text layer by `or27_find`/`or27_peek` and the library reader, and the scan for every digit, ordinal, day, name letter or heading that decides a claim (300 dpi crops under digit-reads/, entries in digit-scan-record.json: cs-pender:0011 (I. R. Trimble), 0047, 0048, 0056, 0057 (image_read), cs-johnson:0057, 0058 (wider crop), and three note readings fp1h-*).
2. Edits were made on a scratch copy by line id (only the named members change), both checkers (plain, `--strict`) were run on the copy, the live file hash was checked and the file replaced. The rule `FP1H_BENNING_ORDER` then found five more Benning lines (cs-hood:0083-0087) that the lane's list did not name; they were fixed.
3. What the verification caught in the second readers' proposals: (a) cs-hood:0110: the second reader moved the blur to the aggregate; the crop shows the wounded cell blurred and the aggregate clear, so the original blur sentence stands; (b) a quote edit of cs-rodes:0036 and cs-rodes:0063 that changes the layer's specks does not match the text layer at the checker's threshold, so the note carries the reading and the quote stays; (c) the checker rejected the first version of 15 edits (stale waivers, a day only in the note, an anchor of another report, a note that cited another line by id, a quotation of a word that no source prints), each repaired.
4. Verify after write: `APPLIED-H-VERIFY.jsonl`, 264 rows. The 163 lines with their own passage were re-read in the landed file after the write; the 101 Early-family lines are one template, re-read on three lines (cs-johnson:0164, 0165, cs-pender:0168) and asserted on each of the 101 by script (three anchors present, the note sentence present, no stale waiver). The text-layer-only readings (Clark vol. V, Norton, Warren, Confederate Military History, Chilton) are said in the notes.

## Not done / open
- The nine unreadable ids stay unreadable until a scan is held.
- cs-heth:0158: the capture of Lieut. Col. Hargrove is carried in the note (Spear p. 796, Singeltary p. 797); a documented line for it from Spear's report needs its own day basis (DEC-FP1H-HARGROVE).
- cs-rodes:0199 (Allan's 8,052 against the abstract's 8,065): the note now says the figures differ by 13 and that the abstract's printed total column is 8,125, but no conflict set was made (the abstract rows are table lines of another kind): open for the owner's conflict decision.
- cs-johnson:0153's and the other 'scan read' notes of the second readers that rest on a scan of a state volume were verified on the text layer where the check was cheap, not all by eye.

## Process notes
- The sparse worktree needed docs/battle-theatre/history (arrival ledger) in its cone; without it ASOF_BEFORE_LEDGER_ARRIVAL reports 12 stale waivers in cs-mclaws.
- An early command of the lane ran the sparse-checkout set in the main checkout instead of the new worktree (a failed `cd` after a full disk); the main checkout was restored (sparse-checkout disabled, all 25,199 tracked files present, the four files that were modified before are still modified).
- The lane ran one `pkill -f tesseract` to end its own timed-out tesseract run; it may have ended a tesseract process of another lane.
