#!/bin/bash
# Round 11: Q23, Q03, Q06, Q05, then the dense Q04 over S*, one after another, each under the memory cap, outputs into this folder (the committed gate_results are never written: --out).
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round11/gates
run() { n=$1; shift; echo "=== $(date -u +%T) $n"; tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 9500 --label $n --log $G/mem/gates.jsonl -- python3 -I "$@" --out $G/$n > $G/$n.log 2>&1; echo "$n exit $?"; head -1 $G/$n.log | cut -c1-200; }
run q23 tools/bt/gates/q23_marking.py
run q03 tools/bt/gates/q03_anachronism.py
run q06 tools/bt/gates/q06_path.py
run q05 tools/bt/gates/q05_speed.py
run q04 tools/bt/gates/q04_arrival.py
echo "=== $(date -u +%T) done"
