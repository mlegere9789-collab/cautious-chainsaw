# Backlog (the open work; read by the hourly self-wake; update as lanes land)
Rule: a turn does not end while this list has open items and no lane is running. Human-only items never block the rest.
State at 2027-01-02 00:35 UTC, tip d9b58d0a: the final gate pipeline (warm -> Q06 -> Q03 -> Q23 -> Q05 -> Q04 -> Q10) runs from /home/user/runs/run-final.sh on /home/user/wt-gates3 (idempotent: relaunch it if `pgrep -f run-final.sh` is empty and /home/user/runs/gates/final-pipeline.log lacks ALL DONE; chunks of Q05/Q04 run in parallel through /home/user/runs/chunk_only.py). Any change under app/src or kit data invalidates the warm (~2.5 h) and the long gates (Q05 ~4 h, Q04 ~6 h in parallel): batch such changes.

## Open, doable by lanes
1. Q20 (35 FAIL): US.CAV.3WV needs the us-cav gap-search re-apply (DEC-RECON-Q20-5); 16 horse batteries (no held text gives cannoneers' arms; Q20.4 mounting conflicts with crews drawn from the same strength); 35th Virginia two-visit arrival model; G-ANIM-07 (gate writes a constant: gate-side).
2. Q01 (126), Q02 (155), Q19 (113), Q14 (7): see DEC-RECON-Q02Q19-4 for the groups no legitimate route reduces (source conflicts carried as scenarios; gate loaders that cannot read `procedural`/`weak_source`).
3. Q05.5: four vehicle classes have no documented range except Gibbon p. 393 (march convoy); staged patches in round16/staging/q055-*; no loosening applied.
4. Q03.1 5th Michigan dress: shell re-dress by scene day (crowd/data.mjs, figures3d/index.mjs) is large and keyed; the gate judges the kit data.
5. Acceptance: browser lane (hygiene, input matrix, soak, visual QA) and 8 consecutive clean passes; Safari/Firefox/devices/real GPU are human-only.
6. Cinema: near-field tree crowns, smoke banks (G3: a marked reconstruction is in, DEC-SMOKE-BANK-1, gap FX-G17; it needs a real-GPU look, and the small-arms volley banks are not modelled) and muzzle flash need a real-GPU look; the film lens fix is in (DEC-CIN17-1).
7. Regenerate the claim ledger on a machine with the complete tmp/library (`python3 -I tools/bt/build_claim_ledger.py --force`; do NOT run it here: it degrades the ledger) and restore the recorded hash of dickert-1899-gutenberg-13124.txt.

8. Turn on arrival (DEC-TURN-1): units that arrive at double-quick turn while standing for up to 58 minutes (252 arrival turns over 300 s). Staged fix pair in GOVERNANCE/horde/turn-staging/: stage.mjs (keyed, 3 lines) AND the one-line q05_speed.mjs `speedAt` end-exclusive correction must be applied together in one commit (the stage patch alone turns Q05.3 PASS into FAIL). The auto-mode classifier refused `git apply` of the gate half (2027-01-02 06:30 UTC); needs the user's exact-command permission or another legitimate route. 110 mid-leg double-quick turns over 300 s remain open after it.

9. State at 2027-01-02 14:45 UTC: the final gate pipeline runs on tip 6be83083 (warm-up ends ~16:30, then Q06/Q03/Q23, then Q05 and Q04 in parallel chunks); keyed pushes are paused until it finishes (any app/src or kit data change restarts it). Findings so far: Q06 regression fixed (DEC-UI-LEAVE-2), Q03 FAIL 1 (5th Michigan, gate premise), static regression 0, copy audits 0 blocking.
10. Horse batteries (Q20.3/Q20.4): staged evidence in horde/horse-2027-01-02 (US: mounted cannoneers, sabres, saddle horses documented; Stuart: inferred; no carbine in any held text). Not buildable coherently: Q20.4 counts only the unit's own figures while the US crews are separate groups; Q20.3 needs a carbine nobody documents. Needs a gate premise decision or a mounted-crew clip + train reconciliation (large).
11. After the gate verdicts: fix what they show, ONE keyed batch, final rerun; then acceptance passes on an idle machine (software-GL driver warnings and load-induced map errors are environment defects of the lane, see DEC-ACCEPT-GRM-1).

## Human-only (report once, never block)
Real-GPU run; human ear for audio; licensed scans (Busey & Martin, Freeman vol. 3); publishing the zips; Safari/Firefox/real devices.
