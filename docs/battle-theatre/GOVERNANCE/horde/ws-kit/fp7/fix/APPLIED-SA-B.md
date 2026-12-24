# Scan apply 2, batch B: Ward, History of the 106th Pennsylvania (applied)

Source: us-2c-2d3d:0008 and army-hq:0187 (the same book), scan `historyofonehund00wardj.pdf` (tmp/digits2/pdf, 572 pdf pages, Philadelphia 1906; leaf-to-folio offset not constant: pdf page 51 = p. 25, 205 = p. 157, 236 = p. 182, 264 = p. 204 because plates are tipped in). Lines: the 26 lines of us-2c-2d3d:0008 (0403-0407, 0467-0486, 0551) and army-hq:0227. Record: this file, `APPLIED-SA-B.jsonl` (one re-read row per changed line, 27 rows), `CHANGED-IDS-SA-B.json`, crops `scanapply2-b-*.png` under digit-reads/ with five entries in digit-scan-record.json note_readings, decisions DEC-SCANAPPLY2-B-* in decision_log.md.

## What the scan showed (every page rendered at 300 dpi and read by eye)
The 27 lines quote four passages of the book:
- p. 204 (pdf 264): the strength passage ('thirty officers and three hundred and thirteen men present for duty ... about three hundred officers and men in the fight'): us-2c-2d3d:0403, 0404, army-hq:0227. The print equals the quote in every word; the layer's 'viz :' and 'three- hundred' are marks (a raised mark joins 'three' and 'hundred' with no space on the page); the quote keeps the layer's marks and the note says so with a scan reading (no word, figure or name is corrected, so no image_read).
- p. 25 (pdf 51): the plumed hats (0405). The print matches the quote; the entry is headed 'February 27th.' on p. 24 and the crossing of the Potomac 'about 8 o'clock' is on p. 24 (read at 300 dpi). Two statements were not printed and are corrected (below).
- p. 157 (pdf 205): the corps badges (0406, 0407, 0467-0486, 22 lines). The print matches the quote word for word. One attribution corrected (below).
- p. 182 (pdf 236) with p. 181 (pdf 235): 'General Gibbon assumed command of the Corps and General Harrow our Division.' (0551). The print matches; the hour 'About 1 o'clock' on p. 181 is in old-style figures, no a.m. or p.m.

## Changes (27 lines)
- printed_page set on all 27 lines (204: 0403, 0404, army-hq:0227; 25: 0405; 157: 0406, 0407, 0467-0486; 182: 0551). FP4C3_PAGE_NULL_HELD no longer fires on them.
- us-2c-2d3d:0405: value item note 'the men threw them into the river at the bridge on crossing into Virginia' is not printed (the book says a hat was seen 'to drop overboard' as the head of the column was on the bridge, others followed and the light breeze carried them off; the rest were ordered abandoned at the first dress parade after); replaced by what the print says; the note sentence 'has the men letting them drop overboard' likewise.
- us-2c-2d3d:0406: 'that in three months he made an army of it and each corps adopted a badge' attributed to Ward: the first clause is Bryant's sentence that Ward quotes, and the page says each corps 'was required to adopt and wear' a badge; corrected; the two dates the note relies on (January 25th, p. 156; April 27th, p. 162) were read on the scan at 300 dpi (crops, records).
- us-2c-2d3d:0551: the note said 'the scan is not held' and read the hour from the layer ('About i o'clock'); rewritten from the print (SCAN_HELD_CLAIMED_UNHELD and SCAN_HELD_WAIVER_FALSE fired before and not after). The note now says that the passage prints no day and no hour for Gibbon's assuming command, that as_of 1 July is the day of the narrative (the chapter's 'early on the morning of July 1st'), and that the hour of the preceding news carries no a.m. or p.m.; as_of, tier (inferred), value unchanged. A first try that widened as_of to 1-2 July was refused by ASOF_WIDE (the text around the quote names only 1 July) and withdrawn.
- us-2c-2d3d:0403, 0404, army-hq:0227: the note names p. 204 and the layer marks with the scan reading.
- Not changed: tiers (all inferred, as before: the quotes do not name the unit), quotes, values, as_of of the other lines, derived_from. Source conflicts: none touched.

## Probes (same book, same defect)
- Lines citing the Ward text under another source id: none in any group (grep of every evidence file for the local file pa106_ward.txt: only us-2c-2d3d and army-hq, source ids 0008 and 0187). Lines that mention Ward only in a note: us-2c-2d3d:0271 (Ward pp. 190-191, the Bliss house, cited beside Banes), us-3c-1d:0166, 0284, 0469 (Ward = other Wards: R135, a Wheeler quotation, Hobart Ward): not lines of this source; 0271 names pages of Ward that were not opened in this batch (its source is OR27-1; its claim stays as the note's own reading of the layer).
- Lines with 'scan not held': one in the batch (us-2c-2d3d:0551), fixed.
- Other FP4C3_PAGE_NULL_HELD hits in us-2c-2d3d (0323, 0324, 0354, 0379: source us-2c-2d3d:0001) and army-hq (0135, 0136, 0142, 0167, 0168, 0204, 0206, 0216) are other books' lines (other batches); not edited here.

## Checks run (one at a time, in the worktree)
kit_evidence_check us-2c-2d3d --coverage --require-complete (0 errors), --strict (the errors left are the four FP4C3 lines of source 0001 and CONFLICT_MEMBER 0124/0314, all present at the base and not on these lines), --verify-images (66 image_read lines verified, 0 failed; no crop of an image_read line changed, so qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json get no entries); army-hq --coverage --require-complete (0 errors) and --strict (the errors left are other lines' FP4C3, none on army-hq:0227).

## Not done / limits
- No quote was corrected, so no image_read was added. The raised mark between 'three' and 'hundred' is described, not interpreted (hyphen or dot).
- The distance claims of us-2c-2d3d:0406/0407 ('about 2,100 characters before') rest on the layer offsets; the two dates were read on the scan.
