# FP2 fixes, lane P (groups us-1c, us-12c, us-11c): applied

Ids: 38 of `fp2/confirmed.json` for the three groups (13 confirmed_defect, 21 confirmed_borderline, 4 unreadable) plus the ids of the FP1 FAMILIES-OTHER files that belong to the groups (30 ids of lanes A to H, verified one by one) plus the lines that the family probes found. Record: this file, `APPLIED-P-VERIFY.jsonl` (72 re-read rows), `CHANGED-IDS-P.json` (71 changed lines, 1 source line added), `FAMILIES-OTHER-P.json`, `UNREADABLE-P.json`, the rules of `tools/bt/kit_evidence_fp2p.py`, the fixture `tests/governance/fixtures/fp2p_defect_lines.json` (14 lines as the snapshot held them), `tests/governance/test_kit_evidence_fp2p.py` (10 tests), 5 selftest checks. Decisions: DEC-FP2P-VERIFY, -KIND, -SPAN, -SUPERSEDE, -WEAPON, -RIVAL, -SOURCE, -DIGITS, -UNREADABLE (`decision_log.md`).

## Result by class (the 38 confirmed ids)
| class of the ruling | ids | fixed | kept | unreadable |
|---|---|---|---|---|
| note states what the source does not print or misses a printed word (us-12c:0002, 0003, 0285; us-1c:0440, 0467, 0630, 0498, 0410; us-11c:0178, 0186, 0228, 0269) | 12 | 12 | 0 | 0 |
| waiver states an unprinted day (us-12c:0237; sibling 0211) | 1 | 1 | 0 | 0 |
| basis kind not printed (us-12c:0167) | 1 | 1 | 0 | 0 |
| day too wide or wrong (us-1c:0065 to 4 July, 0295 to 1 July; borderline 0534, 0632, 0766, 0325, 0326) | 7 | 7 | 0 | 0 |
| digit or word the layer misprints in a quote (us-1c:0603 scan reading; 0252, 0708 note) | 3 | 3 | 0 | 0 |
| value prints what the page does not (us-1c:0755 'printed'; 0316 rank_printed) | 2 | 2 | 0 | 0 |
| supersession of another fact (us-1c:0648) | 1 | 1 | 0 | 0 |
| tier or anchors (us-1c:0257 sentence; 0460, 0481 anchors) | 3 | 3 | 0 | 0 |
| undeclared held source quoted in a note (us-1c:0761, 0762, 0763) | 3 | 3 | 0 | 0 |
| weak evidence (us-12c:0199) | 1 | 1 (weapon_id dropped; withdrawal PENDING OWNER) | 0 | 0 |
| scan not held (us-1c:0386, 0771, 0773, 0774) | 4 | 0 | 0 | 4 |
| total | 38 | 34 | 0 | 4 |
Every borderline line was corrected (none kept as is).

## FAMILIES: FP1 FAMILIES-OTHER ids that belong to the three groups (all read)
us-12c:0266 (SCAN_HELD claim: the note now says what the scan prints, no false 'not held' claim stands in the three groups); us-12c:0279 and us-11c:0282 (damaged quote, note silent: fixed); us-11c:0058 (anchor of another corps: already replaced by FP1 lane C, verified: anchors 'ELEVENTH ARMY CORPS.*', 'thied division. Maj. Gen.', footnote); us-11c:0176 (inferred, no hit); us-11c:0207 (template sentence: fixed); us-11c:0209 ('N men' carried as enlisted: kept, the convention question of lane E stays with the owner); us-11c:0227 (no pointer stands); us-11c:0291 (removed by lane C); us-1c:0018, 0886 (NOTE_HEADING_OF_PART: fixed); 0029 (boilerplate unit sentence: names the heading); 0067, 0068, 0158 (circular date as context: replaced by the dateline of R046); 0169 (documented under a 'first day's battle' anchor: inferred); 0176, 0195, 0205, 0208 (label_read ordinals 2d, 83d, 142d, 143d on the scan); 0281, 0284 (ocr_corrected that corrects nothing: exact mode); 0391, 0408, 0511 (line pointers: the passages named); 0407 (no false waiver stands: the note says the scan of p. 729 prints 1); 0630, 0707, 0708, 0712 (damaged quote, note silent: fixed). The 24 badge lines derived from the circular of 21 March 1863 (us-1c:0414-0437): derived lines of 1 July 1863 with the division of the July organization table, no hit.

## Families probed over all lines of the three groups
| family | hits found | fixed | note |
|---|---|---|---|
| template 'span the statement describes' | 12 lines carry it | 9 false fixed, 3 true kept (us-1c:0406, 0408, us-11c:0216) | rule SPAN_SENTENCE_DAYS_PRINTED (error, 0 hits in 26 groups after); 69 lines of other groups listed |
| strength that names no kind ('numbered', 'marched') under taken_into_action | 4 (us-12c:0167, us-1c:0272, 0454, 0459) | 4 | rule BASIS_KIND_NOT_NAMED (warning: 5 lines of us-2c-1d and us-2c-2d3d) |
| note that says 'no day' where an anchor prints one | 15 probe hits | 0 | all read: the anchor's day belongs to another statement, the notes are true |
| 'evening' for 'afternoon' | 4 hits of 'evening of 2 July' | 0 | read: true (Greene's brigade ordered to the left in the evening; Alexander; Barlow) |
| Lockwood's 'July 3' for 'July 2' | 0 | 0 | the five lines fixed by lane C hold |
| false 'scan not held' | 8 lines say 'not held' | 0 false; 3 reworded (us-1c:0326, 0352, 0386: 'no PDF of that volume is held') | all true statements (Small 1886, Vermont roster 1892, Bates vol. 2, Register part VI, AG report of New York: no PDF in HELD-INVENTORY); lane F's rule WAIVER_SCAN_HELD, read with ENFORCE_ALL, fires on the phrase 'scan ... not held' on a line whose own source (OR27-1) is held, so the three notes name the missing PDF instead |
| name-letter misprints I./J. | 3 probe hits | 0 | initials, not I/J |
| 'no held text prints his post' (addressee lines dated 4 months after the battle) | 2 (us-1c:0632, 0644) | 2 | four lines of us-2c-1d listed |
| line pointers, damaged-quote notes, ocr_corrected with no correction, ordinals | see above | all | the advisory rules of lanes A to H have 0 hits in the three groups |

## Rules (tools/bt/kit_evidence_fp2p.py)
CITATION_YEAR_MISMATCH (error; 1 hit at the snapshot, us-1c:0498; 0 after), SUPERSEDES_OTHER_FACT (error; 1 hit, us-1c:0648; 0 after), SPAN_SENTENCE_DAYS_PRINTED (error; 4 hits, us-1c:0638-0640, us-12c:0162; 0 after), BASIS_KIND_NOT_NAMED (warning; 3 hits in the groups, 0 after; 5 in us-2c-1d and us-2c-2d3d). Wiring: kit_evidence_rules.py (RULE_CODES, ADVISORY), kit_evidence_lib.py (contract table), kit_evidence_check.py (hook), kit_evidence_selftest.py (5 checks), the crop tables qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json (the crop of us-1c:0603), digit-scan-record.json (one entry) and digit-reads/us-1c-0603.png.

## Left open
us-1c:0386, 0771, 0773, 0774 (scan not held: UNREADABLE-P.json); PENDING OWNER: DEC-FP2P-WEAPON (us-12c:0199 withdrawal or gap) and DEC-FP2P-RIVAL (Patrick's letter as alternative B of a conflict set for us-1c:0325 and 0326). Not done: the other lanes' groups (FAMILIES-OTHER-P.json).
