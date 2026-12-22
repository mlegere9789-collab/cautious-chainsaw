#!/bin/bash
# Round 14: Q05 and the dense Q04 over the whole of S* of the final tree (46,342 scenarios), each under its own memory cap and a machine slot, side by side (round 13: Q05 7,646 s and Q04 11,567 s over 15,515; about three times that now).
# Waits for run-gates14.sh to finish (its Q03, Q23, Q06 and Q10 come first). The behaviour cache is the one that run-gates14.sh filled.
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round14/gates; mkdir -p $G/q05 $G/q04
while ! grep -q "=== .* done" $G/pipeline.log; do sleep 60; done
echo "=== $(date -u +%T) q05 and q04 (side by side)" >> $G/pipeline-slow.log
for n in q05:q05_speed q04:q04_arrival; do IFS=: read g s <<< "$n"; ( BT_GATES_HEAPLOG=1 tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 6000 --label $g --log $G/mem/gates.jsonl -- python3 -I tools/bt/gates/$s.py --out $G/$g > $G/$g.log 2>&1; echo "$g exit $? $(date -u +%T)" >> $G/pipeline-slow.log; grep -m1 verdict $G/$g.log >> $G/pipeline-slow.log ) & done
wait
echo "=== $(date -u +%T) done" >> $G/pipeline-slow.log
