# QC-20 leftovers: applied

Lane: the first-day sentence of the return rows that DEC-QC20-ROWDAY had left (cs-mclaws, cs-hood, cs-pickett, us-art-reserve-horse, us-12c) and four lines that part A and B had left (cs-cav:0027, 0054, 0070; us-11c:0112; army-hq:0217). Changed ids: `CHANGED-IDS-C.json` (208 lines: 203 return rows, the 3 cs-cav lines, us-11c:0112 and army-hq:0217 — 203+3+1+1). Decisions: DEC-QC20-ROWDAY (completed) and DEC-QC20-LEFTOVERS in `decision_log.md`, delegated under DEC-DELEG-K, reversible.

## Return rows (203)
- cs-mclaws 49, cs-hood 46, cs-pickett 38, us-12c 37, us-art-reserve-horse 33. Each note now says that the unit was not engaged on 1 July, from held passages with report and page (list in DEC-QC20-ROWDAY), and that the span is the one the return prints. Quotes of every sentence were re-found in the held texts (764 quotes).
- Rule RETURN_ROW_FIRST_DAY (tools/bt/kit_evidence_qc20b.py) extended to the Confederate return of the three divisions (casualty_return and corrected_return rows, span 1-3 July) and to us-12c and us-art-reserve-horse; 0 unwaived hits in the 26 groups.
- Not read as late (they were on the field on 1 July): us-art-reserve-horse:0095 (Calef's Battery A, 2d U. S. Artillery), 0096 (the total of the brigade that holds it), 0124 (derived sum). cs-hood:0162-0171 are footnote lines of the Addenda return, not rows: unchanged.
- Differing reports are both given, none chosen: Tyler against Fitzhugh and Weir (day on which the batteries of Ransom's and Fitzhugh's brigades reached the field); Lockwood against Maulsby and Ketcham (the two regiments from Baltimore). No held report prints the day of the Sixth New York Battery's own arrival; the row says so.

## Other lines
- cs-cav:0027, 0054, 0070: read on the scan at 300 dpi (OR27-2 pp. 290, 291), image_read with scan-record entries and crops, tier documented (0027 with a reasoned TIER_UNIT waiver).
- us-11c:0112: note rewritten (footnote 8 is Morgan's by the sequence of the marks 1-10; order 3 is a list position). The wound is not entered as a value: the year-1863 anchor cannot be met (the footnotes around print 1864, 1865).
- army-hq:0217: the scan of Toombs's Reminiscences (p. 87) prints 'on the 6th of July, 1863.'; quote corrected from the scan, as_of 1863-07-06.

## Checks
26 groups plain (`--coverage --require-complete`) and `--strict`: exit 0 each; `--verify-images` on cs-cav (9 image_read lines) and army-hq (1): 0 failed; `kit_evidence_selftest.py` 277 checks, 0 failed; `tests/governance/test_kit_evidence_*.py` 583 passed; `check_governance.py` exit 0.
