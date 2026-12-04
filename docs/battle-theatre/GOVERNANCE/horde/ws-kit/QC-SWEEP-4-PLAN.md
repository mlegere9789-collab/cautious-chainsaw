# Kit evidence QC sweep 4: plan (phase 1 done, phase 2 not started), 4 December 2026

Source: `tmp/review-notes/QC-kit-evidence-4.md` (32 of 121 sampled lines defective, 26.4 percent). Nothing committed; no gate runner, `kit_verified.py build` or `oob_adopt` run.

## Phase 1 done
1. The 32 listed lines were fixed exactly as QC-4 states (52 lines changed in 19 groups, because every line of a new conflict set was touched; counterparts joined sets: cs-pickett:0065, us-3c-2d:0100/0106/0125/0129, us-art-corps:0149 with 0148 as one conflict set of agreeing guns that print the type differently). Each group was rewritten in a scratchpad copy, validated with `python3 -I tools/bt/kit_evidence_check.py <group> --coverage --require-complete` and with `--strict`, then replaced in one step. All 19 groups pass both.
2. Rule classes fixed in `tools/bt/kit_evidence_rules.py` (red-first tests in `tests/governance/test_kit_evidence_rules.py`, 79 tests, all pass):
   - **distinct_basis (casualties)**: a different set of kinds never excuses a shared kind with another figure; kinds are read from the value and from the quote ("killed, wounded, and missing"); the periods are cut to the unit's engagement window (days its own non-return lines name as single days) before they are compared, so the return's printed 1-4 July is no basis; only a different scope or a really different effective period passes. Error code FIGURE_DISAGREE.
   - **anchors** (code ANCHOR, never waivable): the surname needs the initial or given name of the value (another man of the surname is wrong, a bare surname is weak); the anchor that carries the name or unit must tie person to unit; a calendar day in an anchor needs the line's year in the text around it; a roster designation is matched by exact words (Andrew is not Andrews).
   - **waivers**: ASOF_HOUR (hour not in quote, anchor or surrounding text) has no waiver; a waiver with no finding of its code is stale; one that cites hour bounds on a line without an hour, or "the kit's declared limits", is an error (code WAIVER).
   - **as_of widening** (new ASOF_WIDE, waivable with a reason): a range as_of while the quote, an anchor or the 400 characters before / 300 after the quote name one day of it, or while the value carries a single day (change.date, from, to, one-day period) the text does not state. "first/second/third day" now names July 1/2/3 (needed by fixes 23 and 7).
   - `examples.jsonl` lines 0003 and 0004 lost their now-stale ASOF_POINT waivers.
3. Old checker (without --strict) still passes every group.

## Strict error counts with the tightened rules (nothing fixed yet)
Columns: ANCHOR (anchor class), ASOF_HOUR and WAIVER (waiver class), ASOF_WIDE (as_of widening class), FIGURE_DISAGREE (distinct_basis class and open pairs), TIER_UNIT and VALUE_NAMES (names, mostly from stricter anchor reading).

| group | ANCHOR | ASOF_HOUR | ASOF_WIDE | FIGURE_DISAGREE | TIER_UNIT | VALUE_NAMES | WAIVER | total |
|---|---|---|---|---|---|---|---|---|
| us-1c | 211 | 2 | 31 | 1 | 3 | 8 | 8 | 264 |
| us-2c-1d | 96 | 0 | 34 | 11 | 1 | 5 | 0 | 147 |
| us-2c-2d3d | 46 | 0 | 43 | 16 | 1 | 9 | 1 | 116 |
| us-3c-1d | 58 | 0 | 38 | 11 | 0 | 2 | 0 | 109 |
| us-3c-2d | 23 | 0 | 25 | 8 | 0 | 0 | 0 | 56 |
| us-5c | 22 | 0 | 5 | 0 | 0 | 2 | 0 | 29 |
| us-6c | 11 | 0 | 8 | 1 | 0 | 1 | 0 | 21 |
| us-11c | 40 | 0 | 9 | 0 | 0 | 1 | 0 | 50 |
| us-12c | 14 | 0 | 3 | 0 | 0 | 1 | 0 | 18 |
| us-art-corps | 30 | 8 | 27 | 5 | 0 | 4 | 5 | 79 |
| us-art-reserve-horse | 2 | 0 | 17 | 1 | 0 | 0 | 0 | 20 |
| us-cav | 4 | 0 | 1 | 0 | 0 | 1 | 0 | 6 |
| army-hq | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| cs-mclaws | 3 | 0 | 4 | 8 | 0 | 0 | 0 | 15 |
| cs-pickett | 9 | 0 | 7 | 3 | 0 | 0 | 0 | 19 |
| cs-hood | 28 | 0 | 11 | 6 | 0 | 0 | 0 | 45 |
| cs-early | 10 | 0 | 19 | 13 | 0 | 1 | 0 | 43 |
| cs-johnson | 7 | 0 | 27 | 8 | 0 | 1 | 0 | 43 |
| cs-rodes | 13 | 0 | 1 | 13 | 0 | 1 | 0 | 28 |
| cs-anderson | 29 | 0 | 11 | 4 | 0 | 2 | 0 | 46 |
| cs-heth | 32 | 0 | 4 | 0 | 0 | 2 | 0 | 38 |
| cs-pender | 14 | 0 | 4 | 2 | 0 | 2 | 0 | 22 |
| cs-art-1c | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 3 |
| cs-art-2c | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| cs-art-3c | 2 | 0 | 3 | 0 | 0 | 0 | 0 | 5 |
| cs-cav | 15 | 0 | 6 | 7 | 0 | 2 | 0 | 30 |
| TOTAL | 722 | 10 | 340 | 118 | 5 | 46 | 14 | 1255 |

## Phase 2 (per-group full reads, not started)
For each group: read every flagged line against its source (offset, 400 characters before, 300 after), then correct (day, anchor, conflict key, null the unsupported date) or, where a reading proves the line right, waive with a stated reason. Order by size: us-1c, us-2c-1d, us-2c-2d3d, us-3c-1d, us-art-corps, cs-hood, cs-anderson, cs-heth, rest. ANCHOR repairs: replace the anchor with the passage that names full name and unit, or drop it and make the line inferred. FIGURE_DISAGREE: one conflict key `<unit>|casualties|total-loss-at-gettysburg`, alts, no default. Run both validators per group on a scratchpad copy and replace atomically.
