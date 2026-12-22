#!/bin/bash
# Round 8 gate pipeline, second part (the first part's Q04/Q05/Q06 children were killed by the container's memory limit, and its browser steps needed node_modules in the worktree): one step at a time.
ROOT="$(git rev-parse --show-toplevel)"; G="$ROOT/docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round8/gates"; B="$ROOT/tools/horde/bench.sh"
step() { echo "=== $(date +%H:%M:%S) $*"; }
run_gate() { ( cd "$ROOT/tmp/$1" && "$B" python3 -I tools/bt/gates/$3 --out "$G/$4-$2" ${5:-} > "$G/$4-$2.log" 2>&1 ); tail -1 "$G/$4-$2.log" | cut -c1-200; }
step Q06 base; run_gate r8base base q06_path.py q06
step Q10-sky; ( cd "$ROOT/tmp/r8mine" && "$B" node --test docs/battle-theatre/app/tests/sky.spec.mjs > "$G/q10-run.log" 2>&1 ); grep -E "^# (pass|fail)" "$G/q10-run.log"
step night-82; rm -f "$G/night-rerun.jsonl"; ( cd "$ROOT/tmp/r8mine" && LIST="$(cat $G/night-list.txt)" "$B" node docs/battle-theatre/app/tests/night-scan.mjs "$G/night-rerun.jsonl" 3:0:0 3:0:1 > "$G/night-rerun.log" 2>&1 ); wc -l "$G/night-rerun.jsonl"
step node-suite; ( cd "$ROOT/tmp/r8mine/docs/battle-theatre/app" && "$B" node --test tests/*.test.mjs > "$G/node-suite.log" 2>&1 ); grep -E "^# (tests|pass|fail)" "$G/node-suite.log"
step Q04-coarse base; run_gate r8base base q04_arrival.py q04c "--grid coarse"
step Q04-coarse mine; run_gate r8mine mine q04_arrival.py q04c "--grid coarse"
step Q05-coarse base; run_gate r8base base q05_speed.py q05c "--grid coarse"
step Q05-coarse mine; run_gate r8mine mine q05_speed.py q05c "--grid coarse"
step done
