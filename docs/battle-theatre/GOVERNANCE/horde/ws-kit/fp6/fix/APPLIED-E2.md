# FP6 fix lane E2: us-2c-1d, us-3c-1d, us-3c-2d, us-5c, us-6c, us-12c, army-hq

Ids: fp6/fix/IDS-E2.json (9 confirmed defects, 13 confirmed borderline, 0 unreadable). Record: this file, `CHANGED-IDS-E2.json` (68 lines changed, none added or withdrawn), `APPLIED-E2-VERIFY.jsonl` (68 rows, one per changed id, each re-read against the source after the edit), `APPLIED-E2-KEPT.jsonl` (4 rows), `FAMILIES-OTHER-E2.json`. Decisions: DEC-FP6E2-REPORTS, -HEADINGS, -BLOT, -HOUR, -BIRNEY, -KEEP, -SIBLINGS, -HELD, -RULES. On the 14 lines that the probe lane of FP6 also changed (the same layer-word sentences) the E2 note was kept. Rules: tools/bt/kit_evidence_fp2e2.py. Crops: 33 files `digit-reads/fp6e2-*.png`, each recorded in `digit-scan-record.json` (note_readings, 300 dpi, box, lines, sha256).

## Defects (9, all fixed)
- army-hq:0093: the quote stands in Chapter XLV 'THE FIRST MINNESOTA ON THE THIRD DAY' (anchor offset 712509), the chapter after 'THE THIRD DAY'S BATTLE'; no page is stated for the heading (the layer's folio puts it on p. 363, the second reader's p. 362 is not used).
- us-2c-1d:0096: the layer's 'Mrst' and 'McKrrn' are named (and on the siblings 0094, 0108, 0111, 0113, 0114, 0121). 0405: the false waiver position is gone (the rule no longer fires, so the stale waiver is deleted) and the note says that Walker dates the captures, not the losses. 0445: 'Cforps' and 626 are named; the check says that the aggregate column does not close on its printed total because of the blots and names no cell as the one that is out (the same on 0448, and on the July 20 lines 0441, 0443, 0444).
- us-3c-2d:0153: Maj. Cooper's report is the report of the regiment (OR27-1-R178 p. 578), not of the brigade.
- us-5c:0143: quote is now the heading of McCandless' block (the layer prints no 13th label), and ']3th Pennsylvania Reserves' is said to be the layer's reading of the 12th row of Fisher's block; the wounded-officers blot is named. 0149 says that the layer prints that label (not lost). 0158: the scan prints 'Col. KENNER GARRARD.', the layer 'Kennee Gaeeaed'.
- us-6c:0105: the sentence is in Bartlett's report of 6 August 1863; the additional report of 15 August is another report.

## Borderline (13)
Applied (12): army-hq:0009 (the footnotes of the Engineer Brigade and of the provost guard), 0224 (value.detail separates the observation from the suggestion; as_of stays the letter's day); us-12c:0069 (and 0070: '.jr.'); us-2c-1d:0133 (tier inferred, two anchors from the first report of No. 95), 0348 (the plate caption is the unit anchor), 0379 (value.exchange carries 'during the past week'), 0448; us-3c-1d:0076, 0128, 0145, 0180 (Birney's closing summary; also 0071); us-5c:0153 (the hour belongs to the division's orders; also 0177).
Kept as stated (1): us-3c-1d:0121 (APPLIED-E2-KEPT.jsonl: printed_reading is the quote by contract and 'officers' cannot be a change; a sentence says so).

## Families probed over all lines of the seven groups
| family | found | fixed | kept | other groups |
|---|---|---|---|---|
| layer word kept in a heading or label quote, note silent: 'Cforps' 5 lines, 'Mrst'/'McKrrn' 2, 'Tldrd' 2, "Driytuh'" 3, '.jr.' 2, 'Torbebt' 2, 'Shode' 3, row labels 5 (us-6c 0151-0153, us-12c:0121, us-5c:0106), headings 2 (us-12c:0098, 0127), 'Stxty-third', 'Volitnteers', 'offic.ers' 2, 'afteiwards', 'j-egiment' 2, 'theenemy's', 'UKjst', 'P.Roberts' 3, running head inside a quote (us-2c-1d:0229) | 39 | 39 | 0 | 71 ids in FAMILIES-OTHER-E2.json (not read) |
| printed hour attached to the wrong event (Barnes p. 600) | 2 (us-5c:0153, 0177) | 2 | 0 | 0 |
| 'the sentence lies inside the narrative of 2 July' on Birney's closing summary | 5 (0071, 0076, 0128, 0145, 0180) | 5 | 0 | 0 (us-3c-1d:0065 and 0069 stand before 'toward dusk': true) |
| the text layer's day misprint given as the print (R095 'July 3') | 1 (us-2c-1d:0229) | 1 | 0 | 0 |
| July 31 and July 20 abstract checks that assert a sum the scan does not support | 2 (0445, 0441) | 2 | 0 | 0 |
| 'scan not held' waivers | 20 sentences read against the held volumes; four volumes were acquired during the round (one read by another lane) | 3 volumes (Maryland 1891, Bachelder 1870, OR vol. 25 part 2): us-12c:0268 to 0270, 0279, 0288 (pages 30, 31, 50, 56, 75), us-5c:0278 (page 8), army-hq:0123 to 0125 (page 550); the Craft volume (us-3c-1d:0386 to 0393) was read by the Craft lane and its version is kept | 0 | see FAMILIES-OTHER-E2.json |
| 'lost row label' where the layer prints it | 38 claims tested | 1 (us-5c:0149) | 0 | 0 |
| 'the layer prints X' with X not in the layer | 523 claims tested | 0 | 0 | 0 |
| name-letter misprints I./J. | 68 quotes | 0 (Dominick I. Connally read on p. 388: I.) | 0 | 0 |
| 'no day printed' where a day is printed | 3 candidates | 0 | 0 | 0 |
| quote or figure from OR27-1 p. 450 (killed 21, layer 31) | 0 in the seven groups | 0 | 0 | us-2c-2d3d:0206, 0207, 0301, 0361 |
| template 'the unit is read from the surrounding list or report heading' where an anchor names the unit | 298 lines tested | 1 (us-2c-1d:0348) | 0 | 0 |

## Rules (tools/bt/kit_evidence_fp2e2.py, tests/governance/test_kit_evidence_fp2e2.py, fixture fp2e2_defect_lines.json from origin/main-2hmypf c024faa3)
FP2E2_FALSE_SENTENCE (10 patterns and one offset test; 16 pre-fix lines hit) and FP2E2_QUOTE_LAYER_WORD_SILENT (six words; 8 pre-fix lines hit), both at error; 0 hits in the 26 groups after the lane's edits.
