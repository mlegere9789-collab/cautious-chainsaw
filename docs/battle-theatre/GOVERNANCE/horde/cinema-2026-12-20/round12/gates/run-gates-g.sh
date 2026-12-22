#!/bin/bash
# THE FINAL-TREE GATE RUNS (after the line of real.mjs that a comment had swallowed was repaired: the first runs of this round, in gates/ and gates/default/, ran on a layer without the gun and infantry records' conflicts; they are kept as the first runs, not claimed).
# One heavy job at a time (the container limit killed three overlapping runs). Order: Q23, Q03; Q06, Q05 on the DEFAULT scenario; then S* REDUCED to 157 of the 15,515 scenarios (every scenario outside the interacting group {C-005, C-007, C-021, C-030}, and of that group every one in which at most one of its four conflicts leaves its default: the one-at-a-time views and the named ones), judged from a dump (verdict INCOMPLETE by the gate's own rule, said so); then the dense Q04 on that reduced set; then the full S* Q06.
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates/final; mkdir -p $G/mem; B=tools/horde/bench.sh; MC=tools/horde/memcap.py; ONLY="$(cat $G/subset-157-ids.txt)"; export BT_GATES_NODE_HEAP_MB=7000
step() { echo "=== $(date -u +%T) $*" >> $G/pipeline.log; }
jud() { n=$1; shift; "$B" python3 "$MC" --cap-mb 9500 --label $n --log $G/mem/g.jsonl -- python3 -I "$@" > $G/$n.log 2>&1; echo "$n exit $?" >> $G/pipeline.log; grep -m1 "verdict" $G/$n.log | cut -c1-200 >> $G/pipeline.log; }
step q23; jud q23 tools/bt/gates/q23_marking.py --out $G/q23
step q03; jud q03 tools/bt/gates/q03_anachronism.py --out $G/q03
step q06 default; jud q06-default tools/bt/gates/q06_path.py --scenarios default --out $G/q06-default
step q05 default; jud q05-default tools/bt/gates/q05_speed.py --scenarios default --out $G/q05-default
for g in "q06 q06_path" "q05 q05_speed" "q04 q04_arrival"; do set -- $g; n=$1; s=$2
  step $n reduced S* node; "$B" python3 "$MC" --cap-mb 9500 --label $n-node --log $G/mem/g.jsonl -- node tools/bt/gates/$s.mjs --out $G/$n-red-dump.json --only "$ONLY" > $G/$n-red-node.log 2>&1; echo "$n node exit $?" >> $G/pipeline.log
  step $n reduced S* judge; jud $n-reduced tools/bt/gates/$s.py --dump $G/$n-red-dump.json --out $G/$n-reduced
done
echo "=== $(date -u +%T) reduced done" >> $G/pipeline.log
step q06 full S*; jud q06-full tools/bt/gates/q06_path.py --out $G/q06-full
echo "=== $(date -u +%T) done" >> $G/pipeline.log
