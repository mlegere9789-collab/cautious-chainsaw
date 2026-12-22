#!/bin/bash
# Round 15: the gates on the final tree of this round (the private worktree: ROOT), each under the memory cap (tools/horde/memcap.py) and the machine lock (the shared checkout's tools/horde/bench.sh, so that the two slots are shared with the other jobs); outputs into this folder
# (--out: the committed gate_results are never written).
#   step 1: fill the content-hash cache of the scenario behaviours for the S* of this tree (q456_warm.mjs, two parts): app/src changed, so the key is new
#   step 2: Q03, Q23, Q06, then the Q10 spec
#   step 3: Q05 and the dense Q04 over the whole of S*, side by side, each as BT_GATES_CHUNKS chunks of the scenarios (the node child of a chunk has its own 6 h limit: round 14's whole-S* children were killed at 21,600 s with no result, `../round14/gates/q05.log`, `q04.log`)
# usage: ROOT=<tree> bash run-gates15.sh [fast|slow|all]     (default all)
ROOT=${ROOT:-/tmp/claude-0/s/936231452697/scratchpad/wt15}; BENCH=/home/user/cautious-chainsaw/tools/horde/bench.sh; MODE=${1:-all}
cd $ROOT || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round15/gates; mkdir -p $G/mem $G/q03 $G/q23 $G/q06 $G/q05 $G/q04; export BT_GATES_CHUNKS=${BT_GATES_CHUNKS:-4} BT_GATES_NODE_HOURS=${BT_GATES_NODE_HOURS:-24}
run() { n=$1; shift; echo "=== $(date -u +%T) $n"; BT_GATES_HEAPLOG=1 $BENCH python3 tools/horde/memcap.py --cap-mb 6000 --label $n --log $G/mem/gates.jsonl -- python3 -I "$@" --out $G/$n > $G/$n.log 2>&1; echo "$n exit $?"; grep -m1 "verdict" $G/$n.log | cut -c1-200; }
if [ "$MODE" = fast ] || [ "$MODE" = all ]; then
  echo "=== $(date -u +%T) warm" >> $G/pipeline.log
  for i in 0 1; do ( $BENCH python3 tools/horde/memcap.py --cap-mb 3500 --label warm$i --log $G/mem/gates.jsonl -- node --max-old-space-size=3000 tools/bt/gates/q456_warm.mjs --part $i/2 > $G/warm$i.log 2>&1; echo "warm$i exit $?" >> $G/pipeline.log ) & done; wait
  { run q03 tools/bt/gates/q03_anachronism.py; run q23 tools/bt/gates/q23_marking.py; run q06 tools/bt/gates/q06_path.py; } >> $G/pipeline.log 2>&1
  echo "=== $(date -u +%T) q10 sky spec" >> $G/pipeline.log
  $BENCH python3 tools/horde/memcap.py --cap-mb 6000 --label q10 --log $G/mem/gates.jsonl -- node --test docs/battle-theatre/app/tests/sky.spec.mjs > $G/q10-sky-spec.log 2>&1; echo "q10 exit $?" >> $G/pipeline.log
  echo "=== $(date -u +%T) done" >> $G/pipeline.log
fi
if [ "$MODE" = slow ] || [ "$MODE" = all ]; then
  echo "=== $(date -u +%T) q05 and q04 (side by side, $BT_GATES_CHUNKS chunks each)" >> $G/pipeline-slow.log
  for n in q05:q05_speed q04:q04_arrival; do IFS=: read g s <<< "$n"; ( BT_GATES_HEAPLOG=1 $BENCH python3 tools/horde/memcap.py --cap-mb 6000 --label $g --log $G/mem/gates.jsonl -- python3 -I tools/bt/gates/$s.py --out $G/$g > $G/$g.log 2>&1; echo "$g exit $? $(date -u +%T)" >> $G/pipeline-slow.log; grep -m1 verdict $G/$g.log >> $G/pipeline-slow.log ) & done
  wait
  echo "=== $(date -u +%T) done" >> $G/pipeline-slow.log
fi
