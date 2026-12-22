#!/bin/bash
# Round 13: the gates on the final tree, one at a time, each under the memory cap (tools/horde/memcap.py) and the machine lock (tools/horde/bench.sh); outputs into this folder (--out: the committed gate_results are never written).
#   step 1: fill the content-hash cache of the scenario behaviours (q456_warm.mjs, two parts), so that Q04, Q05 and Q06 read the 15,515 scenarios instead of computing them three times
#   step 2: Q03, Q23, Q06, Q05, the dense Q04 over the whole of S*, then the Q10 spec
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round13/gates; mkdir -p $G/mem
echo "=== $(date -u +%T) warm"
for i in 0 1; do ( tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 3500 --label warm$i --log $G/mem/gates.jsonl -- node --max-old-space-size=3000 tools/bt/gates/q456_warm.mjs --part $i/2 > $G/warm$i.log 2>&1; echo "warm$i exit $?" ) & done; wait
run() { n=$1; shift; echo "=== $(date -u +%T) $n"; BT_GATES_HEAPLOG=1 tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 6000 --label $n --log $G/mem/gates.jsonl -- python3 -I "$@" --out $G/$n > $G/$n.log 2>&1; echo "$n exit $?"; grep -m1 "verdict" $G/$n.log | cut -c1-200; }
mkdir -p $G/q03 $G/q23 $G/q06 $G/q05 $G/q04
run q03 tools/bt/gates/q03_anachronism.py
run q23 tools/bt/gates/q23_marking.py
run q06 tools/bt/gates/q06_path.py
run q05 tools/bt/gates/q05_speed.py
run q04 tools/bt/gates/q04_arrival.py
echo "=== $(date -u +%T) q10 sky spec"
tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 6000 --label q10 --log $G/mem/gates.jsonl -- node --test docs/battle-theatre/app/tests/sky.spec.mjs > $G/q10-sky-spec.log 2>&1; echo "q10 exit $?"
echo "=== $(date -u +%T) done"
