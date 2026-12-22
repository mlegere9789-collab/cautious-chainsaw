#!/bin/bash
# the pipeline's last step: when A (Q05, Q23) is done, Q06 once more (its first run was killed by the container's memory limit at 4.2 GB while the review renders ran: node exited -9, q06-killed.log); then, when the dense Q04's second run (run-gates-d.sh) is done too, the marker finish12.sh waits for
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates
while ! grep -q "a done" $G/pipeline.log; do sleep 60; done
cp $G/q06.log $G/q06-killed.log
echo "=== $(date -u +%T) q06 again" >> $G/pipeline.log
tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 9500 --label q06b --log $G/mem/gates.jsonl -- python3 -I tools/bt/gates/q06_path.py --out $G/q06 > $G/q06.log 2>&1; echo "q06 again exit $?" >> $G/pipeline.log; head -1 $G/q06.log | cut -c1-200 >> $G/pipeline.log
while ! grep -q "q04 again done" $G/pipeline.log; do sleep 60; done
echo "=== $(date -u +%T) done" >> $G/pipeline.log
