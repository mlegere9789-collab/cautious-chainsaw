# FP7 scan-apply lane SA, batch A (us-1c, Curtis, History of the Twenty-fourth Michigan): applied

Base: origin/main-2hmypf at 56b3b78f (acquisition lane 2026-12-24). Input: qc25/ACQUIRE-2026-12-24.md section C, source us-1c:0216 -> tmp/digits2/pdf/historyoftwentyf00curti.pdf (Winn & Hammond, Detroit, 1891; 500 pdf leaves; printed page = leaf - 10 in the chapters read). Record: this file, `APPLIED-SA-A.jsonl` (16 re-read rows), `CHANGED-IDS-SA-A.json`, 16 note readings `fp7sa-a-curtis-*` in `digit-scan-record.json` (crops under `digit-reads/`, 300 dpi). Decisions: DEC-SCANAPPLY2-A-PAGES, -A-NOTES, -A-TIERS.

## Lines (16 of us-1c:0216: 0222, 0223, 0225, 0226, 0228, 0229, 0231, 0232, 0234, 0235, 0237, 0238, 0750-0753)
| passage | lines | printed page | what the print showed against the line |
|---|---|---|---|
| head gear 'stiff, broad brimmed, tall, black hats' | 0222, 0225, 0228, 0231, 0234 | 160 | quote equals the print; the page prints no day (day is the p. 155 sentence 'Wednesday morning, July 1'); note said 'chapter on the battle of 1 July' and 'issued ... on 27 May': reworded to what pp. 155 and 142 print; the pointer to another line removed |
| badge 'a round piece of red woolen cloth' | 0223, 0226, 0229, 0232, 0235 | 117 | quote equals the print; the print says badges 'were ordered to be sewed', no 'circular' (word removed); heading and 'April 1, 1863' are on p. 116; 'On April 2, the First Division was reviewed' follows the quote on p. 117 |
| division colors flag | 0237 | 142 | quote equals the print except that the print sets em dashes where the layer reads ' - ' (said in the note); 'after June 1st, 1863' on the same page |
| Black Hats furnished | 0238 | 142 | quote equals the print; 'May 27th' printed on p. 141, 'On May 28' after the quote; the unprinted 'camp of the Westmoreland expedition' removed; the ASOF_SRC_DAY waiver now states the scan reading of the digit the layer garbles |
| bayonets fixed on the run | 0750-0753 | 156 | quote equals the print; the note said the chapter opens 'Wednesday morning, July 1': false (the chapter opens on p. 155 with 'In the closing week of June, 1863'; the day sentence is later on p. 155); 'which was done' covers loading and fixing |

Probes: grep of all evidence groups for source id us-1c:0216 (only these 16 lines; army-hq:0165 lines belong to another batch); us-1c lines quoting Curtis under another source (none); derived badge lines us-1c:0224, 0227, 0230, 0233, 0236 cite no source and are untouched. Tiers: none changed (all inferred except us-1c:0237 documented, which prints the claim and keeps its anchors). No quote token was corrected, so no image_read and no crop-token table entry was needed (qc26/CROPTOKENS.json, qc27/CROPTOKENS2.json untouched). Edition: the page text is word for word that of the archive.org OCR the offsets point into; the book is the 1891 Winn & Hammond volume (title leaf read by the acquisition lane).

## Not done / unreadable
None unreadable. The offsets stay in the archive.org text layer; no page model exists for this source (PAGE_UNCHECKED remains a warning).
