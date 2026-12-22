#!/bin/bash
# Round 9 gate pipeline: base = a clean worktree of the round-8 HEAD plus the one memory patch of the arrival model (tmp/r9base), mine = this round's HEAD (tmp/r9mine); every step one at a time through tools/horde/bench.sh;
# the heavy ones (Q04, Q05 dense over S*) under tools/horde/memcap.py (a cap, a measured peak; the cap stops the tree before the container's limit kills it silently).
#   bash docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round9/run-gates.sh [fast|heavy]
ROOT="$(git rev-parse --show-toplevel)"; G="$ROOT/docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round9/gates"; mkdir -p "$G/mem"; B="$ROOT/tools/horde/bench.sh"; MC="$ROOT/tools/horde/memcap.py"
step() { echo "=== $(date +%H:%M:%S) $*"; }
run_gate() {   # run_gate <tree> <tag> <gate script> <name>
  ( cd "$ROOT/tmp/$1" && "$B" python3 -I tools/bt/gates/$3 --out "$G/$4-$2" > "$G/$4-$2.log" 2>&1 ); tail -1 "$G/$4-$2.log" | cut -c1-200; }
run_heavy() {  # run_heavy <tree> <tag> <gate script> <name>   (dense grid, full S*, one node process, capped)
  ( cd "$ROOT/tmp/$1" && BT_GATES_NODE_HEAP_MB=7000 "$B" python3 "$MC" --cap-mb 9500 --label "$4-$2" --log "$G/mem/$4.jsonl" -- python3 -I tools/bt/gates/$3 --out "$G/$4-$2" > "$G/$4-$2.log" 2>&1 ); tail -2 "$G/$4-$2.log" | cut -c1-240; }
if [ "${1:-fast}" = fast ]; then
  for t in r9base r9mine; do tag=${t#r9}
    step Q23 $tag; run_gate $t $tag q23_marking.py q23
    step Q03 $tag; run_gate $t $tag q03_anachronism.py q03
    step Q06 $tag; run_gate $t $tag q06_path.py q06
  done
else
  for t in r9mine r9base; do tag=${t#r9}
    step Q04 $tag; run_heavy $t $tag q04_arrival.py q04
    step Q05 $tag; run_heavy $t $tag q05_speed.py q05
  done
fi
step done
