# Scan apply lane SB-D (cs-hood, cs-mclaws, cs-anderson, cs-early)

Base: origin/main-2hmypf at f63dd546 (acquisition lane B). Input: qc25/ACQUIRE-2026-12-24-B.md (sections B, E, F), HELD-INVENTORY.json. Record: this file, `APPLIED-SB-D-VERIFY.jsonl` (one re-read row per changed line), `CHANGED-IDS-SB-D.json`, 17 note readings fp10sbd-* (digit-scan-record.json note_readings, 300 dpi crops digit-reads/fp10sbd-*.png), decisions DEC-SCANAPPLYB-D-PAGES, -NOTHELD, -NOTEREAD, -NPS, -MARKS.

## Probe (by script, the four groups)
Lines of the four groups whose source has a held scan and whose printed_page is null or whose note says that a scan is not held or that only the text layer was read: 15 evidence lines (cs-hood:0187, 0188, 0189, 0203-0208, 0213, 0227, 0228; cs-mclaws:0056; cs-anderson:0229; cs-early:0216) plus the note sentences of cs-hood:0224-0226 (the cited extended edition of CMH Texas is held now). No other line of the groups carries such a sentence. The six source records of the volumes (cs-hood:0155, 0184, 0185, 0200, 0201, 0202; cs-mclaws:0003; cs-anderson:0144) carry no 'not held' sentence; cs-hood:0201 gets an edition sentence.

## Lines changed (19 records: 18 evidence, 1 source)
| id | volume and page read | change |
|---|---|---|
| cs-early:0216 | SHSP vol. VI p. 18 | printed_page 18; note names the print |
| cs-mclaws:0056 | CMH vol. VII part 1 (Mississippi) p. 260 | printed_page 260; note names the layer's 'and,' (a speck on the page) and 'Twenty- first' (no space on the page); the quote keeps the layer's marks |
| cs-anderson:0229 | CMH extended edition, Alabama, p. 828 | printed_page 828; 'text layer only / scan not held' sentence replaced: 1,932 and 613 read on the page |
| cs-hood:0187 | Norton p. 91 (heading of the extract p. 77) | printed_page 91; 'scan of Norton not held' sentence replaced; 154 read |
| cs-hood:0188, 0189 | CMH extended edition, Alabama, p. 64 | printed_page 64; the entry (Chilton, 14 November 1862) matches the print |
| cs-hood:0203-0208 | NPS Slaughter Pen study, Appendix A (pdf page 50) | rows read again at 300 dpi, all figures agree; the page prints no folio: printed_page stays null, FP4C3_PAGE_NULL_HELD waived with that reason |
| cs-hood:0213 | Ross p. 155 | printed_page 155; the note said 'chapter on small-arms', the page prints the running head SMALL-ARMS; the held copy has no title leaf, Preface dated March 1865 |
| cs-hood:0224-0226 | CMH extended edition, Texas, p. 215 | 'not the held scan' and 'as the layer prints them' replaced: the cited item is held and prints the sentence on p. 215 |
| cs-hood:0227, 0228 | Warren p. 56 and p. 57 | printed_page 56; the note said that the regiment reached 'Orange on the 6th and 7th': the page prints that it moved on from Gordonsville on the 6th and 7th up through Orange Courthouse; 0228 names the line-end hyphen of 'seedi-ness' |
| cs-hood:0201 (source) | Ross | edition sentence |

No quote token was corrected, so no image_read was added and no CROPTOKENS entry is needed. Tier, as_of, share, conflict and value fields were not changed; no gap was opened.

## Unreadable
None. (cs-hood:0203-0208 have no printed page because the page has none, not because it could not be read.)

## Verification (sparse worktree, one check at a time)
`kit_evidence_check.py <group> --coverage --require-complete` and with `--strict`: exit 0, 0 errors for cs-hood, cs-mclaws, cs-anderson, cs-early (strict before: cs-early:0216 and the six NPS lines were FP4C3_PAGE_NULL_HELD errors). selftest, check_governance and the pytest files: see the end of this file.
`kit_evidence_selftest.py`: 714 checks, 0 failed. `check_governance.py`: exit 0 (no tracked file changed). `pytest tests/governance/test_kit_evidence_*.py` (all files, one run): 1,307 passed, 4 failed: test_kit_evidence_fp1c, fp1f, fp2c3, fp2d1 (live no-error-level-hit tests); every hit they list is an FP4C3_PAGE_NULL_HELD hit on a line of another batch's groups (army-hq, us-2c-2d3d, us-3c-1d: their sources became held by the acquisition lane); none is a line of cs-hood, cs-mclaws, cs-anderson or cs-early. test_kit_evidence_qc26a.py and qc27a.py: 52 passed. No image_read changed: --verify-images and the CROPTOKENS tables need no entry.
