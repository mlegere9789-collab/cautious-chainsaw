#!/bin/bash
# Q06 (already running when this was written), then Q05 and Q23, each under memcap.py and bench.sh; the dense Q04 runs in parallel (run-gates-b.sh) in the other slot
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates
run() { n=$1; shift; echo "=== $(date -u +%T) $n"; tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 9500 --label $n --log $G/mem/gates.jsonl -- python3 -I "$@" --out $G/$n > $G/$n.log 2>&1; echo "$n exit $?"; head -1 $G/$n.log | cut -c1-200; }
while pgrep -f "q06_path.py" > /dev/null; do sleep 20; done
echo "q06 finished $(date -u +%T): $(head -1 $G/q06.log | cut -c1-200)" >> $G/pipeline.log
{ run q05 tools/bt/gates/q05_speed.py; run q23 tools/bt/gates/q23_marking.py; echo "=== $(date -u +%T) a done"; } >> $G/pipeline.log 2>&1
