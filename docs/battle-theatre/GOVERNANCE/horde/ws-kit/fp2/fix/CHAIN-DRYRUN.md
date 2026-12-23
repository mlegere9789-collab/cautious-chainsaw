# Downstream rebuild chain: dry run on origin/main-2hmypf @ 8fcab1e8 (2026-12-23)

Private full worktree (25,529 files), nothing committed from it except this report. Cinema gates (Q02 to Q06, Q23, browser and WebGL jobs) were NOT run; none of the steps below needs a browser. Q01, Q14 and Q20 are node-and-python gates (heavy on CPU/RAM only), run through `tools/horde/bench.sh` and `tools/horde/memcap.py`. No gate, threshold or evidence file was edited.

## Preconditions (a failure here is silent)

1. **`tmp/` must hold the source texts.** A plain `git worktree add` has no `tmp/`. `kit_verified.py build` then exits 0 in 4 s with `evidence_lines_used 228, rejected_lines 7369, verified 0, partly 110, unverified 715`: every quote fails to re-find, and the table written is garbage (diff 494k lines). `tools/horde/mkwt.sh` symlinks `tmp` (line 9), so lane worktrees are fine. For a bare worktree: `for e in /home/user/cautious-chainsaw/tmp/*; do ln -s "$e" tmp/; done`. With the sources: `evidence_lines_used 6632, rejected 0, verified 187, partly 636, unverified 2` (oob); batteries `verified 46, inferred 50, conflict 7, gap 26, unverified 2`. Smallest fix, not made: `kit_verified.py build` should exit non-zero when `rejected_lines` is more than half of the lines or `tmp/` has no source texts.
2. **Memory.** Other lanes hold 5 to 7 GB at times (`runall.py`). The OOM killer killed my first `build_expenditure.py` (7.1 GB, exit 137). Use `memcap.py` and the two env switches below.

## Order and commands that work (all from the repo root, `python3 -I`)

Wall time includes lock waits and other lanes' load (4 vCPU). Diffs are `git diff --stat` against origin/main-2hmypf, lines changed (+ and -).

| # | Command | Exit | Time | Peak RSS | Diff it makes |
|---|---|---|---|---|---|
| 1 | `tools/bt/kit_verified.py build` | 0 | 173 s | not measured, completed alongside a 5 GB job | `kit/verified_oob.json` 294,871 lines; `kit/verified_batteries.json` 884 |
| 2 | `tools/bt/build_arrivals.py` | 0 | 1 s | small | `history/units.json` 8,407 |
| 3 | `tools/bt/oob_adopt.py --check` | 0 | 1 s | small | none ("history/units.json holds exactly what the verified table gives") |
| 4 | `KIT_LOW_MEM=1 tools/bt/build_expenditure.py` | 0 | 165 s | 2,987 MB (without the switch 6.6 to 7.1 GB, killed twice) | `app/data/ordnance-expenditure.json` 173 (15 batteries, 4 non-roster lines) |
| 4b | `tools/bt/build_gun_record.py --check` | 0 | 1 s | small | none (current) |
| 5 | `node docs/battle-theatre/app/tools/build-guns.mjs` (guns audit) | 0 | <1 s | small | `app/data/battery-guns.json` 1,340 |
| 6 | `tools/bt/build_guns_by_date.py` | 0 | <1 s | small | `kit/guns_by_date.json` 196 (34 rows) |
| 7 | `node docs/battle-theatre/app/tools/build-claim-placement.mjs` (claim audit) | 0 | 22 s | small | none (36 approaches, 22 stops, 1 departure, 7 conflicts, 3,628 unresolved) |
| 8 | `node docs/battle-theatre/app/tools/approach-audit.mjs` (approach audit) | 0 | 24 s | small | `app/APPROACH-AUDIT.md` 16 |
| 9 | `KIT_LOW_MEM=8 tools/bt/build_claim_ledger.py` | 0 | 231 s | 1,519 MB (without the switch over 9 GB, stopped by the 9,000 MB cap at 66 s, twice more at 4.5 and 6.5 GB) | `GOVERNANCE/claim_ledger.json` 125,758 |
| 10 | `tools/bt/gates/q01_oob.py` | 1 (verdict FAIL, normal) | 59 s | 712 MB | `gate_results/Q01.json` 41,103; `Q01.prev.json` 208 |
| 11 | `tools/bt/gates/q14_ordnance.py` | 1 (FAIL, normal) | 135 s | 547 MB | `Q14.json` 26,948; `Q14.prev.json` 218 |
| 12 | `tools/bt/gates/q20_cavalry.py` | 1 (FAIL, normal) | 19 s | 253 MB | `Q20.json` 854; `Q20.prev.json` 14 (its gait test, 14 of 14, runs in node without a browser) |
| 13 | `tools/bt/q01_triage.py` | 0 | 1 s | small | `horde/Q01-TRIAGE.md` 54; unclassified 0 |
| 14 | `tools/bt/q14_triage.py` (not `--snapshot-before`: that would overwrite the stored before-column) | 0 | 1 s | small | `horde/Q14-TRIAGE.md` 2; unclassified 0 |

Order constraint: 1 before 2 to 14 (everything reads `verified_oob.json` / `verified_batteries.json`); 2 before 3, 4, 5 (they read `history/units.json`); 10 to 12 before 13, 14. Steps 5 to 8 are independent of each other. Gates exit 1 on a FAIL verdict by design (`INCOMPLETE` is 2); the exit code is not a breakage signal. Total diff of the chain: 17 files, about 301k insertions and 200k deletions, almost all in `verified_oob.json` (the file is rewritten wholesale: its layout changed with the 6,632 accepted lines) and `claim_ledger.json`.

Heavy steps (use `bench.sh`, at most two at once): 1, 4, 9 (RAM and minutes), 10, 11. The rest are seconds.

## The known issue: withdrawn lines (us-11c:0175, us-11c:0203, us-11c:0291, us-1c:0760, us-5c:0233)

Confirmed in the committed derived files, gone after the chain:

| Line | `verified_oob.json` (HEAD / now) | `history/units.json` | `claim_ledger.json` (HEAD / now) |
|---|---|---|---|
| us-11c:0175 | 2 / 0 | 2 / 0 | 3 / 0 |
| us-11c:0203 | 2 / 0 | 0 | 3 / 0 |
| us-5c:0233 | 2 / 0 | 0 | 3 / 0 |
| us-11c:0291, us-1c:0760 | 0 / 0 | 0 | 0 / 0 (not in any derived file at HEAD, nor in any evidence file) |

No evidence file holds any of the five ids. So the withdrawn lines are cleared by steps 1, 2 and 9; no tool change and no hand edit is needed. They only stay in the committed files until the chain is run for real.

## Failures and fixes

1. **`build_expenditure.py` OOM (exit 137, 7.1 GB anon RSS, kernel OOM log)**. Cause: `kit_evidence_lib._SRC` keeps every source text (raw, folded text and offset map) for the whole run; 26 groups cite most of OR27 and the state volumes. Fix (worktree only, 2 lines, no output change): when `KIT_LOW_MEM` is set, `K._SRC.clear()` after each group. Peak 2,987 MB, 165 s. Without the switch the step needs more than 7 GB, which is not safe while another lane holds 5 to 7 GB.
2. **`build_claim_ledger.py` memory (over 9 GB, stopped by my own cap three times)**. Same cause: `Finder.source()` never evicts. Fix (worktree only, 5 lines, output identical because a dropped source is re-read on need): when `KIT_LOW_MEM=N` is set, keep at most N held sources, oldest dropped. `KIT_LOW_MEM=8` gives 1,519 MB and 231 s. Patch:
   ```
   -            return K.get_source(sid, dict(adoption()[0], **self.declared))
   +            src = K.get_source(sid, dict(adoption()[0], **self.declared))
   +            lim = int(os.environ.get('KIT_LOW_MEM') or 0)
   +            while lim and len(K._SRC) > lim:
   +                K._SRC.pop(next(iter(K._SRC)))
   +            return src
   ```
   and in `build_expenditure.py` after `files[g['id']] = ...`: `if os.environ.get('KIT_LOW_MEM'): K._SRC.clear()`. Both patches are in my worktree only; I did not push them. The coordinator can apply them (or an equivalent bounded cache in `kit_evidence_lib.get_source`) before the final run. `kit_verified.py` has the same loop and probably the same growth (it finished, 173 s, peak not measured); the same one-line clear would apply.
3. No other step failed.

## What the gates read after the rebuild (counts only; the lanes own the evidence)

| Gate | origin/main-2hmypf record | after this chain |
|---|---|---|
| Q01 | PASS 2813, FAIL 406, BLOCKED-INPUT 514, N/A 170 | PASS 2797, FAIL 506, BLOCKED-INPUT 430, N/A 170 (3,903 items) |
| Q14 | PASS 135, COVERED 5, FAIL 64, BLOCKED-INPUT 27 | PASS 372, COVERED 25, FAIL 70, BLOCKED-INPUT 16 (483 items) |
| Q20 | PASS 169, FAIL 141, N/A 8 | identical |

Q01 reading: BLOCKED-INPUT fell by 84 because gaps became figures, but FAIL rose by 100 and PASS fell by 16. Per the regenerated triage the new FAILs are mostly `table-inferred-only` (Q01.3 40 to 123, Q01.7 73 to 101: a figure with only inferred lines is a FAIL, not a pass), plus `rollup-layer-vs-table` 7 to 13 (Q01.4) and `layer-procedural-vs-table` 14 to 15; `layer-printed-vs-table` fell 13 to 9, `arrivals-no-road` 91 to 76. One new class item: `table-unverified` 1 (a unit whose group has an evidence file but no figure and no gap line; kit_verified lists 2 units unverified). Nothing in the triage is `unclassified`. These are the numbers the evidence would produce if accepted now; they are not a gate pass and no gate was changed.

## Final run (after the evidence is accepted)

```
cd <worktree made by tools/horde/mkwt.sh>      # has tmp/ linked
export KIT_LOW_MEM=8                            # only with the two patches above
python3 -I tools/bt/kit_verified.py build
python3 -I tools/bt/build_arrivals.py && python3 -I tools/bt/oob_adopt.py --check
KIT_LOW_MEM=1 python3 -I tools/bt/build_expenditure.py && python3 -I tools/bt/build_gun_record.py --check
node docs/battle-theatre/app/tools/build-guns.mjs && python3 -I tools/bt/build_guns_by_date.py
node docs/battle-theatre/app/tools/build-claim-placement.mjs && node docs/battle-theatre/app/tools/approach-audit.mjs
python3 -I tools/bt/build_claim_ledger.py
tools/horde/bench.sh python3 -I tools/bt/gates/q01_oob.py ; (same for q14_ordnance.py, q20_cavalry.py)   # exit 1 = FAIL verdict
python3 -I tools/bt/q01_triage.py && python3 -I tools/bt/q14_triage.py
```
About 12 minutes end to end on an idle machine, dominated by steps 1, 4 and 9 (and 11). Not run here: `build_claim_ledger.py --check`, `check_governance.py`, the unit tests, the Cinema gates.
