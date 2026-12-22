# FP1 fixes, lane C (groups us-12c and us-11c): applied

Ids: 120 of `fp1/confirmed.json` (81 confirmed_defect, 38 confirmed_borderline, 1 unreadable) plus 10 family lines found by the probes. Record: this file, `APPLIED-C-VERIFY.jsonl` (one re-read row per changed id: 129), `CHANGED-IDS-C.json` (129 changed lines, 1 removed), `FAMILIES-OTHER-C.json` (ids in groups of other lanes), the rules of `tools/bt/kit_evidence_fp1c.py`, the fixture `tests/governance/fixtures/fp1c_defect_lines.json` (24 lines as HEAD held them), `tests/governance/test_kit_evidence_fp1c.py` (11 tests), 5 selftest checks. Decisions: DEC-FP1C-NOTES, -DIGITS, -TIERDAY, -CIRCULAR, -WILLIAMS, -WRONGUNIT, -SCANLESS, -CAVEAT, -VERIFY (`decision_log.md`).

## Result by class (confirmed ids of the two groups)
| class of the ruling | ids | fixed | kept | unreadable |
|---|---|---|---|---|
| note states what the layer or the print does not (false layer claim, wrong distance, time of day, 'scan not held', wrong addressee, wrong page, citation) | 71 | 71 | 0 | 0 |
| digit or day token read wrong from the text layer (224, 265/247, 239, 220, July 2, 2 p. m., 19th, 60 rounds, 1356/1990/1392, 2d) | 17 | 17 | 0 | 0 |
| value drops a printed fact (officers, 60 rounds, split, caveat of the total) or scope missing | 12 | 12 | 0 | 0 |
| day or tier (reckoned day documented, span wider than the report, wrong day) | 9 | 9 | 0 | 0 |
| wrong passage or unit (us-11c:0058 anchor, 0062 locator, 0291 wrong unit) | 3 | 3 | 0 | 0 |
| figure not readable on a scan (us-11c:0276, Howard vol. 1 text only) | 1 | 0 | 0 | 1 |
| total | 120 (0276 apart: 119 changed) | 119 | 0 | 1 |
Every borderline line was corrected (none kept as is).

## Families probed over all lines of the two groups (and the 26 for the rules)
| family | hits found | fixed | note |
|---|---|---|---|
| 'the text layer runs the words out of order' (false) | 5 (us-11c:0019, 0020, 0021, 0060, 0061); 0063 and 0064 are true | 5 | no other group |
| Lockwood's 'July 3' for 'July 2' (R282 p. 804) | 5 (us-12c:0087, 0105, 0107, 0108, 0115) | 5 | no other group |
| 'on the evening of 2 July' for 'afternoon' (Greene's brigade swords) | 5 (us-12c:0201-0209) | 5 | cs-hood:0209, 0210 in FAMILIES-OTHER |
| note says the issue of the stars is dated 'to the spring camp near Stafford Court House'; 'cut out of flannel' in another regiment's badge | 24 lines (us-12c:0212-0221, 0225-0238), 13 of them with the flannel | 24 | |
| 'printed about 700 characters before the quote' (circular of 21 March, heading 982 / date line 934) | 26 (us-11c:0229-0254) | 26 | |
| division on 21 March not shown by the held tables of 31 January and 31 May 1863 | 4 of 26 (us-11c:0231, 0243, 0246, 0252) | 4 | 22 regiments stand in the same division in both tables |
| 'no scan held' where the volume is held | 6 (us-11c:0294, us-12c:0266; us-1c:0407, us-2c-2d3d:0432, us-3c-2d:0191, us-5c:0231) | 2 | 4 in FAMILIES-OTHER |
| total of the Eleventh / Twelfth Corps without the caveat of the Artillery Brigade row | 2 (us-11c:0164, us-12c:0135) | 2 | |
| truncated value.statement | 1 (us-11c:0216); a probe of all groups finds no other | 1 | |
| 'a history of the 28th Pennsylvania' without source or page | 2 (us-12c:0211, 0237) | 2 | Fox quoted in Foering's address, PA-GB-1904 p. 206 |

## Method
Each claim of the second reader was checked in the held text; every digit, ordinal, day or letter that decides a claim was read on the 300 dpi render (crops under `digit-reads/fp1c-*.png`; 13 crops; `digit-scan-record.json` has the `lines` entries of the image_read lines and 8 `note_readings`). Where the second reader was wrong: us-12c:0097 (the 29th Ohio stands on p. 165 of the table, not 166). Edits were made on scratch copies by id; a patch that changed a key it had not declared stopped the run; both checkers (plain and strict) and the coverage check ran on the copies and then on the live files. Verify-after-write: every changed line was read again after the write against the passage (APPLIED-C-VERIFY.jsonl); this re-read caught three faults of the lane's own first edits (a note that was not written because its key was misplaced in two patches; us-11c:0292, whose one-day as_of collides with us-11c:0272 under CONFLICT; us-11c:0062, whose short corrected quote the checker could not place).

## Open (named, not hidden)
- us-11c:0276 (Howard, Autobiography vol. 1, 'now not over 800 men'): no scan of the volume is held and the archive host is refused; unreadable, the line keeps its place in qc25/SCANLESS-FIGURES.json.
- us-12c:0003: the starts of Williams's command of the corps (R272 pp. 771-772, R271 p. 768, R273 p. 778) are carried in the note, not yet as three lines of one conflict set.
- us-12c:0180: the footnote of Crane's report 'The number of enlisted men present at the battle ... was 322' (OR27-1 p. 819) is named in the note, not yet a line of its own (the layer damages its words; it needs an ocr_corrected quote with crops).
- The replacement of us-11c:0291 (120th New York colours) belongs to us-3c-2d (FAMILIES-OTHER-C.json).
