#!/bin/bash
# Round 9, the rest of the pipeline, on the final tree (tmp/r9mine at the commit given): Q10 (sky.spec.mjs), the 82 night minutes, the whole app suite, then the dense Q04/Q05 over S* under memcap.
#   bash .../round9/run-rest.sh <commit>
ROOT="$(git rev-parse --show-toplevel)"; G="$ROOT/docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round9/gates"; B="$ROOT/tools/horde/bench.sh"; R8="$ROOT/docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round8/gates"
step() { echo "=== $(date +%H:%M:%S) $*"; }
git -C "$ROOT/tmp/r9mine" checkout -q --detach "$1" && echo "r9mine at $(git -C $ROOT/tmp/r9mine rev-parse --short HEAD)"
step Q10-sky; ( cd "$ROOT/tmp/r9mine" && "$B" node --test docs/battle-theatre/app/tests/sky.spec.mjs > "$G/q10-run.log" 2>&1 ); grep -E "^# (pass|fail)" "$G/q10-run.log"
step night-82; ( cd "$ROOT/tmp/r9mine" && LIST="$(cat $R8/night-list.txt)" "$B" node docs/battle-theatre/app/tests/night-scan.mjs "$G/night-rerun.jsonl" 3:0:0 3:0:1 > "$G/night-rerun.log" 2>&1 ); wc -l "$G/night-rerun.jsonl"
step node-suite; ( cd "$ROOT/tmp/r9mine/docs/battle-theatre/app" && "$B" node --test tests/*.test.mjs > "$G/node-suite.log" 2>&1 ); grep -E "^# (tests|pass|fail)" "$G/node-suite.log"
bash "$ROOT/docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round9/run-gates.sh" heavy
step done
