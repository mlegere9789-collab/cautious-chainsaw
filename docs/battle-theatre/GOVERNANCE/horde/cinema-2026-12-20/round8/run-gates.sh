#!/bin/bash
# Round 8 gate pipeline: every step one at a time through tools/horde/bench.sh, base = a clean worktree of HEAD (tmp/r8base), mine = HEAD plus the round's files (tmp/r8mine).
#   bash docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round8/run-gates.sh
ROOT="$(git rev-parse --show-toplevel)"; G="$ROOT/docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round8/gates"; mkdir -p "$G"; B="$ROOT/tools/horde/bench.sh"
step() { echo "=== $(date +%H:%M:%S) $*"; }
run_gate() {   # run_gate <tree> <tag> <gate script> <name>
  ( cd "$ROOT/tmp/$1" && "$B" python3 -I tools/bt/gates/$3 --out "$G/$4-$2" > "$G/$4-$2.log" 2>&1 ); tail -1 "$G/$4-$2.log" | cut -c1-200; }
for t in r8base r8mine; do tag=${t#r8}
  step Q23 $tag; run_gate $t $tag q23_marking.py q23
  step Q03 $tag; run_gate $t $tag q03_anachronism.py q03
done
for t in r8base r8mine; do tag=${t#r8}
  step Q04 $tag; run_gate $t $tag q04_arrival.py q04
  step Q05 $tag; run_gate $t $tag q05_speed.py q05
  step Q06 $tag; run_gate $t $tag q06_path.py q06
done
step Q10-sky; ( cd "$ROOT/tmp/r8mine" && "$B" node --test docs/battle-theatre/app/tests/sky.spec.mjs > "$G/q10-run.log" 2>&1 ); grep -E "^# (pass|fail)" "$G/q10-run.log"
step night-82; ( cd "$ROOT/tmp/r8mine" && LIST="$(cat $G/night-list.txt)" "$B" node docs/battle-theatre/app/tests/night-scan.mjs "$G/night-rerun.jsonl" 3:0:0 3:0:1 > "$G/night-rerun.log" 2>&1 ); wc -l "$G/night-rerun.jsonl"
step node-suite; ( cd "$ROOT/tmp/r8mine/docs/battle-theatre/app" && "$B" node --test tests/*.test.mjs > "$G/node-suite.log" 2>&1 ); grep -E "^# (tests|pass|fail)" "$G/node-suite.log"
step mutation; ( cd "$ROOT/tmp/r8mine" && python3 -I docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round8/mutate8.py > "$G/mutation8.log" 2>&1 ); tail -4 "$G/mutation8.log"
step done
