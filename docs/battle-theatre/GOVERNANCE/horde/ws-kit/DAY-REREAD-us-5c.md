# Day-resolution re-read: us-5c, us-6c, us-11c, us-12c

Every evidence line whose as_of is a range, or whose scope/note names a day, was re-read against its quote and the report context in the source text (scans rendered where the text layer is doubtful: Barnes p. 600, McCandless p. 657, Hawley p. 823). Per-line verdicts (853 lines, last per id wins): `tmp/dayread/us-5c-verdicts.jsonl`.

Conventions: return and table rows keep their printed span (the checker treats a return's printed 1-4 July as no window; narrowing them raised FIGURE_DISAGREE and was reverted); narratives take the day the unit's own report supports; corps-wide or state statements stay ranges with an honest basis; waivers are dropped wherever as_of changed.

Checkers on the real files after replacement: `kit_evidence_check.py <group> --coverage --require-complete` and the same with `--strict`, exit 0 for all four groups (warnings only: OFF_FIELD, PAGE_UNCHECKED).

## Changed ids (old -> new as_of)

### us-5c (19 lines)

- `us-5c:0153`: 1863-07-01/1863-07-03 -> 1863-07-02
- `us-5c:0154`: 1863-07-01/1863-07-03 -> 1863-07-02
- `us-5c:0156`: 1863-07-01/1863-07-03 -> 1863-07-02
- `us-5c:0158`: 1863-07-01/1863-07-03 -> 1863-07-02
- `us-5c:0177`: 1863-07-01/1863-07-03 -> 1863-07-02
- `us-5c:0180`: 1863-07-01/1863-07-03 -> 1863-07-02
- `us-5c:0181`: 1863-07-01/1863-07-03 -> 1863-07-02
- `us-5c:0183`: 1863-07-01/1863-07-03 -> 1863-07-02
- `us-5c:0184`: 1863-07-01/1863-07-03 -> 1863-07-02
- `us-5c:0232`: 1861-10-01/1861-10-31 -> 1861-10-23
- `us-5c:0235`: 1862-09-02/1862-09-14 -> 1862-09-03/1862-09-17
- `us-5c:0241`: 1861-07-01/1861-07-31 -> 1861-07-18/1861-07-21
- `us-5c:0242`: 1861-08-01/1861-09-30 -> 1861-04-25/1861-04-30
- `us-5c:0244`: 1861-08-01/1861-09-30 -> 1861-04-25/1861-04-30
- `us-5c:0246`: 1863-07-01/1863-07-03 -> 1863-07-03
- `us-5c:0247`: 1863-07-01/1863-07-03 -> 1863-07-03
- `us-5c:0269`: 1861-11-01/1862-03-31 -> 1861-12-21
- `us-5c:0270`: 1861-11-01/1862-03-31 -> 1861-12-21
- `us-5c:0272`: 1863-07-01/1863-07-03 -> 1863-07-02

### us-6c (5 lines)

- `us-6c:0114`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-6c:0206`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-6c:0207`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-6c:0259`: as_of unchanged (1863-07-01/1863-07-03); basis text corrected
- `us-6c:0260`: as_of unchanged (1863-07-01/1863-07-03); basis text corrected

### us-11c (31 lines)

- `us-11c:0102`: 1863-07-01/1863-07-03 -> 1863-07-01
- `us-11c:0195`: 1863-07-01/1863-07-04 -> 1863-07-01/1863-07-03
- `us-11c:0196`: 1863-07-01/1863-07-04 -> 1863-07-01/1863-07-03
- `us-11c:0204`: 1863-07-01/1863-07-04 -> 1863-07-01/1863-07-03
- `us-11c:0205`: 1863-07-01/1863-07-04 -> 1863-07-01/1863-07-03
- `us-11c:0229`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0230`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0231`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0232`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0233`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0234`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0235`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0236`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0237`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0238`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0239`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0240`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0241`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0242`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0243`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0244`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0245`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0246`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0247`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0248`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0249`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0250`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0251`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0252`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0253`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03
- `us-11c:0254`: 1863-07-01/1863-07-03 -> 1863-03-21/1863-07-03

### us-12c (37 lines)

- `us-12c:0096`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-12c:0148`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-12c:0158`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-12c:0159`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-12c:0160`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-12c:0161`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-12c:0165`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-12c:0167`: 1863-07-01/1863-07-03 -> 1863-07-02/1863-07-03
- `us-12c:0193`: 1862-09-20/1862-12-10 -> 1862-05-26/1862-06-18
- `us-12c:0194`: 1862-09-20/1862-12-10 -> 1862-05-26/1862-06-18
- `us-12c:0199`: 1862-07-01/1862-08-31 -> 1862-05-24
- `us-12c:0211`: 1863-04-14/1863-04-25 -> 1863-04-15/1863-04-25
- `us-12c:0212`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0213`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0214`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0215`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0216`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0217`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0218`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0219`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0220`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0221`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0225`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0226`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0227`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0228`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0229`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0230`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0231`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0232`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0233`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0234`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0235`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0236`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0237`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0238`: 1863-04-14/1863-07-03 -> 1863-04-15/1863-07-03
- `us-12c:0247`: 1863-06-26/1863-07-02 -> 1863-06-25/1863-07-02

## Findings that changed substance

- us-5c: Fifth Corps narrative lines dated 2 July (Barnes scan p. 600: reached Gettysburg 7 a.m. of 2 July; text layer misprints the day). 44th NY arms exchange 23 Oct 1861 by Nash's own text. 83rd PA 0242/0244 left stale after QC 10 fixed 0243; now April 1861 (three-months regiment). Parker review Dec. 21 1861 (year inferred; tier inferred).
- us-6c: 0114, 0206, 0207 dated 2-3 July (Sixth Corps not on the field on 1 July); 0259/0260 basis text corrected.
- us-11c: 0102 -> 1 July (Brady's own report); 0195/0196/0204/0205 -> 1-3 July; badge lines 0229-0254 start on the circular's date, 21 March 1863 (OR-25-1), not 1 July.
- us-12c: 27th Indiana exchange was at Williamsport May-June 1862 (not autumn 1862); 5th Connecticut Springfield line 24 May 1862 (was July-Aug 1862); 0247 starts 25 June (OCR 2Sth); badge cluster starts 15 April 1863 (137th NY receipt, after the 14th-15th move entries).

## Kept as printed, with reasons

Organization-table rows (heading July 1-3), casualty_return and derived rows (printed span; 4 July footnote), Ohio memorial tables, Adjutant General letters, undated history/state sentences, McDougall and Crane letters dated 1-3 July.

## Open items

- Downstream files citing changed lines are not rebuilt: `us-12c.REPORT.md`, `claim_ledger.json`, `kit/verified_oob.json`, `us-3c-2d.REPORT.md` ('autumn 1862' wording).
- Proposed rule (not applied; rules file untouched): the start-day logic takes a return's printed span as the window, which conflicts with a corps-arrival start day for table rows of units not present on 1 July (Fifth and Sixth Corps). Those rows stay as printed pending an owner/rule decision.
- Badge lines of us-11c and us-12c are dated from a circular or a regiment's receipt: inferred tier, stated in each note.
- Single-day lines were scanned only for scope/note day tokens.
