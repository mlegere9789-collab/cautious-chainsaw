# Speed and usage plan (2026-12-23)

Measured causes of slow progress and waste, and the change made for each. Nothing here lowers a gate or narrows scope; it removes idle time and repeated work.

| Cause (measured) | Change |
|---|---|
| Rounds ran as serial phases (read, second read, fix, re-read), each 6 to 9 h of wall clock | Phases overlap: a fix lane starts as soon as its groups have second-read rulings; a re-read starts per group as each lane lands |
| Fix lanes ran about 2 h and used 600 to 750k tokens each, because one agent carried a whole corps of groups and its context grew all the way | Lanes of at most 40 confirmed ids (one or two groups), target 30 to 45 min, relaunched at once when one lands; no lane above about 300k tokens |
| Sampling rounds QC-17 to QC-28 repeated one method at a 5 to 8 % plateau | No more sampled rounds. Every confirmed defect becomes a script probe over all lines first (zero tokens); agents read only for new fault classes. Reads of untouched lines are ordered by measured risk (defect rate by group, field kind, note kind, source kind from FP1 and FP2) |
| Detached jobs died with each container restart and a stopped job was reported as running | `tools/horde/resume.sh` relaunches the watchdog and every resumable job; after any restart notice I run it and check process lists before reporting state. Gate caches are on disk, so a restart costs only the unfinished step |
| Lanes merged each other and fought over shared files | Lanes push only to `main-2hmypf` by path; one integrator (the coordinator) merges and runs the matrix once |
| Lanes lost time on sparse worktrees missing `docs/battle-theatre/history` | `tools/horde/mkwt.sh` makes the worktree with the right cone |
| Downstream rebuild chain waited for the end | Dry run of the whole chain on the current tree now (outputs not committed), so breakage from withdrawn lines surfaces early and the final run is one step |
| Evidence, Cinema, rebuild chain and regression ran one after another | Four tracks run at once; agents live at once are capped at about 4 (the machine has 4 cores and 15 GB) |

Honest limits: every line is still checked against its source scan, which is the expensive part and is required by the Law. Lanes cannot read scans that are not held. The 2 % evidence bar, the Cinema gates and the 8-pass acceptance still have to be met in full.
