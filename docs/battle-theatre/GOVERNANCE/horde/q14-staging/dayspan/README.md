# Q14.5 day-range reading of 4th US G and 2nd Maine B: staged, measured, NOT applied (DEC-RECON-Q14-3, 2026-12-31)

`dayspan.patch` (`git apply -p1` from the repository root; checked with `git apply --check` on the tip d674c263) adds rule RQ-GUN-DAYSPAN to `tools/bt/recon_q14_guns.py` (two printed figures of one battery on one day, from two reports, are one range of that day via `range_key`; every line keeps its `alt` letter), makes `app/tools/build-guns.mjs` draw the top of that range (marked inferred, `conflict_alternatives` still selectable with `default: null`), and adds the tests of the rule.

After it: re-run `kit_verified.py build`, `recon_q14_guns.py --apply`, `register_recon_q14_3.py`, `build_guns_by_date.py`, `app/tools/build-guns.mjs`; then `tests/governance/test_recon_q14_guns.py` (the patch changes `test_conflicts_stay_selectable_without_default`) and `app/tests/guns-by-date.test.mjs` tests 6 and 7 must be changed by the person who records the default view: they assert that the layer holds no default.

Measured on a scratch tree (plain Q14 gate): FAIL 10 to 7 with it (4th US G and 2nd Maine B PASS), no other item changed.

Why it is not applied: it makes the layer draw one count among conflicting sources (Law cl. 6, CLAUDE.md: the default view is recorded first). Apply only after a DEC entry says so.
