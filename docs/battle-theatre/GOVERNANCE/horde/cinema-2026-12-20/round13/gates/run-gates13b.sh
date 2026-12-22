#!/bin/bash
# Round 13, continuation of run-gates13.sh: that script was stopped while Q05 was running (Q05 itself was not touched), so that the two long gates, Q05 and the dense Q04, run on two cores at once, each under its own memory cap and a machine slot (the night scan was stopped to free the slot and is resumed afterwards). Then the Q10 spec.
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round13/gates
echo "=== $(date -u +%T) q04 (alongside q05; the pipeline script was stopped after q05 began)" >> $G/pipeline.log
( BT_GATES_HEAPLOG=1 tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 6000 --label q04 --log $G/mem/gates.jsonl -- python3 -I tools/bt/gates/q04_arrival.py --out $G/q04 > $G/q04.log 2>&1; echo "q04 exit $?" >> $G/pipeline.log; grep -m1 verdict $G/q04.log >> $G/pipeline.log ) &
while ! grep -q '"label": "q05"' $G/q05.log; do sleep 30; done
echo "q05 finished $(date -u +%T)" >> $G/pipeline.log; grep -m1 verdict $G/q05.log >> $G/pipeline.log
wait
echo "=== $(date -u +%T) q10 sky spec" >> $G/pipeline.log
tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 6000 --label q10 --log $G/mem/gates.jsonl -- node --test docs/battle-theatre/app/tests/sky.spec.mjs > $G/q10-sky-spec.log 2>&1; echo "q10 exit $?" >> $G/pipeline.log
echo "=== $(date -u +%T) done" >> $G/pipeline.log
