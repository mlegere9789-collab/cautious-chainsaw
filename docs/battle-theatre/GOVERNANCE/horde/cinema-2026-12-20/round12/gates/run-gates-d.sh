#!/bin/bash
# the dense Q04 once more: its first run was killed by the container's memory limit (node exited -9 after 7,138 s at 4.3 GB, while review renders and other lanes' jobs held memory; q04-killed.log). No browser runs beside it this time.
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates
{ echo "=== $(date -u +%T) q04 again"; tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 9500 --label q04b --log $G/mem/gates.jsonl -- python3 -I tools/bt/gates/q04_arrival.py --out $G/q04 > $G/q04.log 2>&1; echo "q04 again exit $?"; head -1 $G/q04.log | cut -c1-200; echo "=== $(date -u +%T) q04 again done"; } >> $G/pipeline.log 2>&1
