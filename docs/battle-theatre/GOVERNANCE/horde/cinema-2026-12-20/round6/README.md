# Round 6 evidence (2026-12-20)
Software GL (SwiftShader, system Chrome headless), deviceScaleFactor 1, thresholds unchanged. Real-GPU confirmation and the listening review are owed.
- `before/`, `before-film/`: 23 camera moments and the director's 8 shots at u 0.3 and 0.7 on the build before the fixes (jpg; `before/stats.json` has frame times and light state; two moments, the Chambersburg Pike and the Hagerstown Road, are outside the loaded ground and were skipped, said in the stats). `after/`, `after-film/`, `after-film2/`: the same moments after (film: u 0.7 and 0.95; `after-film2` is the final Angle rig and the cannonade).
- `cmp-*.jpg`: before above, after below (trampled ground, depth of field, labels and tray, the Angle, Devil's Den, the cannonade).
- `q03.log`, `q03-items.json`: Q03 re-run (950 / 453, 0 item differences). `q23-before-HEAD.json`, `q23-after-with-round6.json`, `q23-*.log`: Q23 on a clean HEAD worktree and on HEAD plus the round-6 files (0 differences).
- `night-rerun.jsonl`, `night-rerun.log`: 82 night minutes re-measured with `app/tests/night-scan.mjs` (list: the eight lowest-mean minutes of every night and the ten gate minutes). `q10-run.log`: gate `sky.spec.mjs`.
- `mutate6.py`, `mutation6.log`: 22 mutants, 22 killed.
- Scripts: `app/tests/cinema-round6.mjs` (the moments), `cinema-film.mjs` (the director's shots, `BT_SCALE` picks the pixel ratio), `cinema-wgsl-post.mjs`, `night-scan.mjs`.
