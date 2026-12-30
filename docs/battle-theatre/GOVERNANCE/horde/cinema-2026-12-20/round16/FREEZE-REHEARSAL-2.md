# Round 16: second rehearsal of the Phase B freeze, on the tip `aa20779f` (2026-12-30)

Governing text: CLAUDE.md "The Law". Scratch trees only (`git worktree`, sparse; removed afterwards); **the real tree was not touched, nothing keyed was applied to it, nothing downloaded, no gate lowered or edited**. Decision entry: `DEC-CIN16-FREEZE-6` in `decision_log.md`. Same machine for every number below (4 cores, the container's incomplete `tmp/`: see "Machine limits").

## 1. Step 7.95 regenerated

Cause: `aa20779f` (DEC-GUNS-INFERRED-1) changed the literals of `gun-detachment.test.mjs` and `gun-fire-basis.test.mjs` (127 to 133 serving pieces, 351 to 415 drawn), so the staged patch no longer applied to those two files. Done: the old patch applied to the tip with `git apply -3`; the two conflicts resolved to the tip's text, then the cannonade expectations measured on THIS data (not assumed):

| | before the patch (tip) | after the patch | what |
|---|---|---|---|
| serving pieces in a fire window | 133 | **186** | + Washington 8, McIntosh 15, Lane/Cutts 10, Poague 10, Second Connecticut 6, Sixth Maine 4 = 53 (the older figure 180 = 127 + 53) |
| batteries serving | 22 | **28** | the same six batteries (not 27) |
| pieces drawn (world) | 415 | 415 | the patch draws no piece (the older test said 351) |

The literals are in `gun-detachment` (`PIECES_SERVING = 186`, the 28 battery ids, the test titles) and `gun-fire-basis` (the `by` table with the six, "186 of 415"). With them: `gun-detachment` 22/0, `gun-fire-basis` 19/0, `cannonade-play` 8/0, `gun-fire-windows` 20/0, `cannonade-window-cap` 4/0; `tools/bt/build_gun_record.py --check`: current. `make_patches.py --tree <wt> --since aa20779f` rewrote `cannonade.patch` (17 files, 284,246 bytes) and `manifest.json` (base `aa20779f`); README note added. **Manifest: `real.mjs` has a fourth valid hash** (`b4bcf495...`, the file as the FULL freeze leaves it: steps 1 to 7.6 also edit it; before this, step 7.95 applied but stopped with "files differ from manifest.json: mixed"; the hunk is the same, all 7 added lines of the patch are in that file). `apply_patch.py` on the tip alone: dry run APPLY, then ALREADY.

## 2. The full freeze, twice, on a scratch tree at `aa20779f`

`python3 -I round16/staging/freeze_apply.py --root <wt2> --apply` (all steps 1 to 8): run 1 `done (applied)`, no step stopped; run 2 (`--apply` again): every step `ALREADY`, exit 0, **tree hash equal** (sha256 of the sorted list of every changed or new file with its own sha256, 162 files, `5b179a81b98d3b3b` before and after; the two lists are byte-identical). Step 7.6 (read-only) is NOT OK, see section 5 (not fatal in the script).

## 3. Cheap gates, pre-freeze tip against the patched tree (same machine, same commands: `q23_marking.py`, `q03_anachronism.py`, `q06_path.py --scenarios default`, `q02_provenance.py`, `q19_claims.py`)

The tip reproduces round 15 exactly (Q23 19, Q03 453, Q06 114, Q02 194, Q19 129 FAIL).

| Gate | tip | patched | change |
|---|---|---|---|
| Q23 (108) | FAIL 19, PASS 81, N/A 6, NOT-RUN 2 | **FAIL 1**, PASS 97, N/A 8, NOT-RUN 2 | 18 cleared; the one left is `Q23.8/units-map-marker`. (Round 16 rehearsal 1: 12 left; the 11 Q23.8 register links of step 7.5 now clear.) Verdict still FAIL (INCOMPLETE: 2 NOT-RUN) |
| Q03 (1,423 to 1,448) | FAIL 453, PASS 965 | **FAIL 396**, PASS 1,047 | 57 cleared, 25 new items all PASS, none newly FAIL (as rehearsal 1) |
| Q06 default (1,822 to 1,858) | FAIL 114 | **FAIL 96** | 18 cleared, 54 new items all PASS, no existing item newly FAIL (rehearsal 1: 97) |
| Q02 (320 to 312) | FAIL 194 | **FAIL 193** | 5 cleared, **4 N/A to FAIL**: `Q02.4 data.site_memorials`, `Q02.4 env.ephemeris`, `Q02.5 terrain.ground` (as rehearsal 1) and **`Q02.5 data.placement_claims` (new: "3 of 3 members fail: no procedural block; no register id for the gap")** |
| Q19 (216 to 208) | FAIL 129 | **FAIL 126** | Q19.3 items: tip FAIL 13 / N/A 39; patched FAIL 15 / N/A 35. The two N/A to FAIL of rehearsal 1 stay but are smaller (`structures.state_schedule` 5 of 7 members, `structures.structures` 1 of 3: "no pair is shown independent"; 7 and 3 before step 7.5's relations) |

Nothing is newly FAIL among items that existed (Q03, Q06, Q23); the Q02 and Q19 N/A to FAIL moves are the ones listed. No gate was lowered.

## 4. Node suites (one at a time; tip against patched; identical where both exist)

`ext-site-data` 13/5 (both; no `node_modules`), `ext-monuments` 47/0, `ext-tour` 13/0, `ext-site-places-loader` 5/0, `ext-loader` 29/0, `cinema16-scarp` 4/0, `cinema12-reconstruction` 10/0, `structures3d` 14/0, `structures-ws6` 19/**1** (both: "us-3c-art-1njb: the kit table says undefined", the gun-count change of `aa20779f`, not the freeze), `history` 27/**1** (both), `sibling` 13/0, `claims` 23/0, `daypos` 24/0, `ledgerE` 9/**2** (both: "12 of the 42 pool leaves carry an adopted figure" and 135883 !== 133305), `scenario-defaults` 14/0, `gun-fire-windows` 20/0, `gun-detachment` 22/0, `gun-fire-basis` 19/0, `check_structures.py` ALL PASS. New in the patched tree only: `cinema16-roads` 6/0, `cinema16-road-conflicts-data` 7/0, `cannonade-play` 8/0, `cannonade-window-cap` 4/0, `d4-seam` 8/0, `d5-labels` 14/0, `d6-far-dab` 6/0, `d7-ground` 7/0, `d7-smoke-place` 7/0, `battle-smoke-reach` 9/0. **The tip's own failures (ws6 1, history 1, ledgerE 2, ext-site-data 5 of which the node_modules ones are environmental) are not freeze regressions and were not touched.**

Python: `pytest tests/governance/gates/test_q02, test_q02_q19_q23_triage, test_q03*, test_q06, test_q19, test_q23, test_q23_app` plus `test_source_relations`: patched tree 340 passed, **1 failed** (`test_source_relations::test_the_file_is_what_the_scan_of_the_held_texts_gives`: "NPS-CLR-1STDAY: the citation of OR27-1 was not found": the NPS text held here is the re-fetched one of DEC-REANCHOR-NPS-1, the relation scan of step 7.5 was written against the old text layer). Tip, same eleven gate test files: 337 passed, 0 failed (the three `test_q23_app` failures of rehearsal 1 are gone at this tip; `test_source_relations` is a file of the freeze and does not exist there). The patched tree's 340 passed are those files plus the freeze's added tests.

## 5. What blocks the REAL freeze (not applied; the real tree is untouched)

1. **Step 7.6 and `ledger_rows.py --check`**: the held Howard 1907 text is archive.org's current OCR (sha `3ec27687...`, not `e5cf170f...`). Re-anchored in the staged files (the three Howard quotes located again by the script's own `locate`, exactly one match each, folios 408 and 413 re-asserted, offsets 800127/800173/809949 to 801723/801769/811551 and the ends, sha and byte count, two prose mentions of an offset; no quote edited). **The check still stops, on a different file: the Adams 1886 text (`tmp/library/town/HISTORY-ADAMS-1886/...`) is not held on this machine**, so the check, and any `--write`, cannot be completed here; its offsets (18939, 4325672) were left as they are. Also `GOVERNANCE/conflicts/SOURCES.md` still carries the old Howard sha (governance text outside this bundle).
2. **`test_source_relations`**: the relation scan of step 7.5 (`source_relations_scan.py --check`) must be re-run against the NPS texts as re-anchored; until then the Q19.3 relations are written from the old text layers.
3. **Q02.5 `data.placement_claims`** newly FAIL (no procedural block, no register id for the gap): a data-class statement, like the three of rehearsal 1, owed before the freeze is called complete.
4. **Q23.8 `units-map-marker`** stays FAIL; Q23 still has 2 NOT-RUN (frames).
5. **Step 8 on an incomplete `tmp/`**: `scan_record_roads.py` wrote 0 claims on a tree whose `tmp` link was missing (my first attempt) and 562 with it; the real freeze must run where `tmp/library/or27` is complete, and `approach-record-scan.json` must be compared (the tip has 558 claims).
6. The tip's own suite failures (above) and the unchanged items of rehearsal 1 section 5 (R16-5 reconstructions, Q05.5 register entries, the owner decisions of `DECISIONS-PREPARED.md`).
7. One behaviour-cache fill (about 3.5 h) after the real freeze, as before.

## 6. Machine limits and not done

Q04, Q05 and Q06 over all scenarios, the warm-cache jobs and the browser pictures were not run (by instruction).
