# FP7 scan-apply lane, batch G: applied

Groups: us-12c, us-6c, cs-art-1c, us-3c-2d, army-hq. Input: the 30 scans registered on 2026-12-24 (library/acquired-scans.json, qc25/ACQUIRE-2026-12-24.md, HELD-INVENTORY.json). Base: origin/main-2hmypf at 56b3b78f. Record: this file, `APPLIED-SA-G.jsonl` (one re-read row per changed id, 17 rows), `CHANGED-IDS-SA-G.json`, 15 note readings with crops (digit-scan-record.json `note_readings.fp7sa-g-*`, crops digit-reads/fp7sa-g-*.png), 1 image_read (us-3c-2d:0091). Decisions: DEC-SCANAPPLY2-G-READ, -BROWNDAY, -PACOLLEGE, -CUDWORTH, -TIER.

## What was done
Every evidence line that cites one of the nine newly held books was found on its scan (text-layer search of the scan, then the leaf rendered at 300 dpi and looked at, the folio and the quote read on the image), compared with the line's quote, printed page, attribution, figures, names and every sentence of its note, and corrected where the print differs. 17 lines: us-12c:0193, 0194, 0195, 0198; us-6c:0281-0284; cs-art-1c:0158; us-3c-2d:0091, 0188, 0189; army-hq:0142, 0167, 0204, 0206, 0216. A probe over the five groups for every other line that cites the same sources (source ids us-12c:0169-0171, us-6c:0279, cs-art-1c:0157, us-3c-2d:0001-0002, army-hq:0079, 0165, 0175) and for the words 'scan not held' beside these books found no further line: the 17 are all of them. The army-hq lines 0135, 0136, 0168 and 0227 (other books of the acquisition: Haskell, Kidd, Ward) belong to other batches and still carry the error FP4C3_PAGE_NULL_HELD.

## Per line
| id | printed page | result |
|---|---|---|
| us-12c:0193, 0194 | 173 | Brown 1899. Quote and share read on the print: no change. The note's start day (26 May) was reckoned from 'the retreat of 24 to 26 May' because the source text file reads 'May 20'; the scan prints 'late on the morning of May 26' (p. 155) and the stay's end 'until June 18' (p. 171), the reason of the exchange (same calibre as the brigade) is p. 172. Note and ASOF_ENDPOINT waiver rewritten; tier inferred, as_of unchanged. |
| us-12c:0195 | 62 | Hinkley 1912. Quote exact. Note adds the pages 60-62 sequence; the date of the battle is printed nowhere near, so the day stays reckoned (inferred). |
| us-12c:0198 | 177 | Eddy 1864 (the scan has no legible title leaf; the pages are identified by the running head 'THE MARYLAND CAMPAIGN.' and the passage). Quote exact. The note's 'power and accuracy of the Enfield on both sides' was not on the page read: replaced by p. 177's own sentence. |
| us-6c:0281-0284 | 157 | Hinman, Camp and Field. Quote and anchor exact. The page opens the sketch and prints no folio: 157 is counted between the folios 156 and 158 of the leaves before and after (stated in the note). |
| cs-art-1c:0158 | 296 | Hinman. Quote exact (the text file's space after the opening quotation mark of "W. A." named in the note); p. 295 read for 'ten days after the victory of Gettysburg'. |
| us-3c-2d:0188 | 32 | Hutchinson 1893. Quote exact; the book breaks 'smooth-/bore' at a line end (stated). |
| us-3c-2d:0189 | 22 | Hutchinson. Quote exact; the note's sentences read on pp. 21-22. |
| us-3c-2d:0091 | 396 | Cudworth 1866. The quote kept the text layer's 'Miidgc'; the print is 'Mudge': corrected with image_read (300 dpi crop, scan record, crop tables). value.note names Mudge (the checker's name pool lets image_read correct only names the value itself states). The 'about 5,300 characters' distance in the note became the pages 393, 395, 397, 401. |
| army-hq:0142 | 424 | Pennsylvania College Book. The old quote began at 'dressed' (no subject) and ran across a paragraph break that the print leaves without punctuation: cut to 'the advancing Rebel cavalry were dressed in blue overcoats, and were at first mistaken for Union troops' (offset 1320655); the note names the eye-witness the sketch cites (E. L. Rowe, esq.). |
| army-hq:0167 | 191 | Curtis 1891. Quote exact. Two sentences of the note that the print does not support ('in the town on the first day', 'so that he could pass as a surgeon among the Confederates') are removed; the passage is the Washington Herald extract of Colonel Bachelder. |
| army-hq:0204 | 185 | Curtis. Quote and letter date exact. |
| army-hq:0216 | 197 | Curtis. Quote exact; 'Sunday, July 19' is printed at the foot of p. 196. |
| army-hq:0206 | 237 | Corn Exchange 1888. Quote exact. The note's 'Fifth Corps' is now carried by p. 238 (Barnes, Ayres, Crawford) and the page's own 'morning of the 2d'. |

## Probes with no hit
Tiers: none raised (DEC-SCANAPPLY2-G-TIER). Day claims: no day was added; the days of us-12c:0193-0195, 0198, us-6c:0281-0284, us-3c-2d:0091, 0188, 0189 stay reckoned from the book's sequence (the waivers and notes say so). No line says 'scan not held' for these books. Edition: no line cited the Corby, the Minnigh scans, the 1865 cemetery report or the 1915 Vincent paper.

## Checks
kit_evidence_check.py --strict --coverage --require-complete on us-12c, us-6c, cs-art-1c, us-3c-2d, army-hq: 0 errors in the 17 lines (army-hq keeps 4 errors on the lines of other batches); --verify-images on us-3c-2d: 24 image_read lines verified, 0 failed.
