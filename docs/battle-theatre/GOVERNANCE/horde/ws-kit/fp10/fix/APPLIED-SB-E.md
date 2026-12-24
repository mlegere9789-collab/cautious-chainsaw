# FP10 scan-apply lane, batch E (cs-art-1c, cs-pender): applied

Base: origin/main-2hmypf at f63dd546 (acquisition lane B). Input: qc25/ACQUIRE-2026-12-24-B.md sections B, E, F. Record: this file, `APPLIED-SB-E.jsonl` (one re-read row per line), 6 note readings fp10sbe-* in digit-scan-record.json with 300 dpi crops in digit-reads/. Decisions DEC-SCANAPPLYB-E-*.

## Changed (19 lines)
| Lines | Scan | Result |
|---|---|---|
| cs-art-1c:0140 to 0156 (17) | Owen, In Camp and Battle with the Washington Artillery (1885), p. 262 (pdf page 306) | printed_page 262 set. The 12 notes that said the paragraph was read on the text layer with no scan held now say it is read on the scan. Every quote is word for word on the print ('Men badly off for shoes and under-clothing.', 'Men all well shod.', 'Tolerably well shod up'). Named layer differences: 'Oulpeper' for the italic C of Culpeper; the heading 'Battalion Washington Artillery.' prints without quotation marks ('Aktillebt' in the layer); 'Majob Henbt's' for Major Henry's; 'fiU' for fill; 'upj' for 'up;' (beyond the quote). The dateline 'Camp at Bunker Hill, Va., July 19, 1863' above the title follows the table of guns of p. 261 and is not the day of the report; the day 25 July is the title's. The 30 July order is not the report's date. No quote, value, tier or as_of changed. |
| cs-pender:0144 | Clark vol. I (1901), p. 372 (pdf page 428) | printed_page 372. Quote word for word (line-end hyphen Spring-/field joined, named). Chapter by Capt. J. S. Harris, Co. B (title leaf pdf page 417). The page prints days (15, 17 September) and no year: 1862 is read from the narrative, now said. The chapter's other statement of arms (1861) is named. |
| cs-pender:0193 | Tompkins, Company K, Fourteenth South Carolina (pamphlet), p. 20 (pdf page 28) | printed_page 20. Numerals 82 and 472 agree with the layer; the passage stands inside a quotation. |

## Read, not changed
- Unreadable, recorded as failed (scan not held; no download here, DEC-ACQUIRE-CORS-1): cs-pender:0194 (Freeman vol. 3, 404 on the route, in copyright), cs-pender:0197, 0198, 0199 (Daily National Intelligencer, 10 July 1863: not an Internet Archive item). Their page stays null.
- cs-pender:0165 (a gap): its sentence 'regimental histories of South Carolina and Georgia are not held' concerns volumes with no scan or text at all, not a scan of a text that is read; it is not touched (gaps open only through tools/bt/kit_gap_open.py).
- Probe over both groups: after the edits no evidence line with a held source has a null printed_page or a 'not held' sentence (remaining nulls: derived lines cs-art-1c:0074, 0093, 0098 with no source; the four above).

## Checks
cs-art-1c and cs-pender: plain with --coverage --require-complete, --strict, --verify-images: 0 errors; kit_evidence_selftest 714 checks 0 failed; check_governance ok; pytest test_kit_evidence_qc26a, qc27a 52 passed. No image_read line changed, so CROPTOKENS and CROPTOKENS2 gained no entry (rule CROP_TOKEN_* reads only image_read crops).
