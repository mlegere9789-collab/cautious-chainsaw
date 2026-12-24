# Scan-apply lane 2 (2026-12-24), batch E: us-1c, Davis (13th Massachusetts), Small (16th Maine), Miller

Base: origin/main-2hmypf. Input: the three newly held scans (library/acquired-scans.json, horde/ws-kit/qc25/ACQUIRE-2026-12-24.md): threeyearsinarmy00davis.pdf (1894 printing, copyright 1893; title read on pdf leaf 7), sixteenthmainere00small.pdf (Portland 1886; leaf 9), historicviewsofg00mill_0.pdf (1909 printing; leaf 3). Record: this file, `APPLIED-SA-E-VERIFY.jsonl` (one re-read row per changed id), `CHANGED-IDS-SA-E.json`. Decisions: DEC-SCANAPPLY2-E-PAGES, -E-DAY, -E-FOLIO, -E-IMAGEREAD, -E-PROBE.

## Result
12 lines changed (11 with a printed page or a note read against the print, 1 quote corrected): us-1c:0244, 0245, 0246, 0247 (Davis, New York Herald piece), 0412, 0413 (Davis, the corps-badge circular), 0065, 0248, 0316, 0401, 0465 (Small), 0765 (Miller). None is unreadable. Every cited page was found on the scan, rendered at 300 dpi (pdftoppm) and looked at.

| id | scan page (pdf leaf) | printed page | what the print showed | change |
|---|---|---|---|---|
| 0244-0247 | 41 (Herald piece), 45 (Chapter I), 35 (Boston Daily Journal, for 0244) | xxxv (roman, front matter) | the Herald piece's heading, 'arrived in this city yesterday', the uniform and arm sentences exactly as quoted; Chapter I opens with 'Tuesday, July 30, 1861' (the layer reads 1S61) | printed_page stays null (a roman folio is not the contract's integer; waiver FP4C3_PAGE_NULL_HELD with the reason; the folio is in the note); notes rewritten without the layer's character distances; value.note of 0244 cites page xxix for the Boston Daily Journal |
| 0412 | 255 (and 254 for the date line) | 195 | 'First Division' where the layer reads 'Firsl'; the print's em dash | quote corrected with image_read (kind numberword, crop digit-reads/us-1c-0412.png, scan-record entry), printed_page 195 |
| 0413 | 255 | 195 | the sentence opens the page | printed_page 195 |
| 0065 | 146, 147 | 127 | margin date 'July 4.' on p. 126 beside 'The remnant of the Sixteenth is sadly depressed.'; 'Worth rejoined the regiment on the morning of the fourth.' ends p. 126; no later margin date on p. 127 before the sentence | printed_page 127; note: the day rests on Small's own entry; 'the scan of Small is not held' and the layer's damaged margin date removed |
| 0248 | 154 | 134 | margin 'July 12.' | printed_page 134 |
| 0316 | 158 | 138 | margin 'July 25.' beside 'Marched at seven.' | printed_page 138; note names the printed margin date (the layer's 'juiy 25' is named as the layer's) |
| 0401 | 131 | 111 | margin 'June 12.'; 281 men, 32 officers, 263 guns | printed_page 111 |
| 0465 | 134 | 114 | margin 'June 28.'; '29th' in the sentence before; next margin date 'June 29.'; 230 guns, 267 men, 25 officers | printed_page 114 |
| 0765 | 61 | none (unnumbered plate page) | the caption prints the quote; Miller spells 'Freemantle' | printed_page stays null (waiver FP4C3_PAGE_NULL_HELD with the reason); note names the 1909 printing and the spelling |

## Probes (same group, same source)
Every line of us-1c citing us-1c:0218, 0219 or 0749 was listed (grep over the group): exactly the 12 above. The lines of the same group that cite other sources (0222-0238, 0750-0753: Curtis, source us-1c:0216) are other batches' and were not touched. Tiers: 0412 and 0401 stay documented (the circular and the strength figures are printed exactly in a regimental history; no extra claim); the Small day for 0065 and 0316 is read from the unit's own history; no tier lowered, none raised. No source conflict touched, no gap opened.

## Not done / limits
- The roman folio xxxv and the unnumbered plate page of Miller cannot be entered as printed_page integers; recorded in the note and by waiver, not guessed.
- The Maine at Gettysburg (1898) sentences in the note of 0065 and the Fremantle page of 0765 were not re-read here except that Fremantle's sentence was found in the held text layer of threemonthsinsou00frem.pdf and agrees with the note.
