#!/bin/bash
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates
{ echo "=== $(date -u +%T) q04"; tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 9500 --label q04 --log $G/mem/gates.jsonl -- python3 -I tools/bt/gates/q04_arrival.py --out $G/q04 > $G/q04.log 2>&1; echo "q04 exit $?"; head -1 $G/q04.log | cut -c1-200; echo "=== $(date -u +%T) b done"; } >> $G/pipeline.log 2>&1
