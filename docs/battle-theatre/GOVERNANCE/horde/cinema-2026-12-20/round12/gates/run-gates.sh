#!/bin/bash
# Round 12: Q03, Q06, Q05, the dense Q04 over S*, then Q23 (the marking gate reads the overlay and the UI files, which the film-view tuning may still touch while the others run), one after another, each under the memory cap, outputs into this folder (the committed gate_results are never written: --out).
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates
run() { n=$1; shift; echo "=== $(date -u +%T) $n"; tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 9500 --label $n --log $G/mem/gates.jsonl -- python3 -I "$@" --out $G/$n > $G/$n.log 2>&1; echo "$n exit $?"; head -1 $G/$n.log | cut -c1-200; }
run q03 tools/bt/gates/q03_anachronism.py
run q06 tools/bt/gates/q06_path.py
run q05 tools/bt/gates/q05_speed.py
run q04 tools/bt/gates/q04_arrival.py
run q23 tools/bt/gates/q23_marking.py
echo "=== $(date -u +%T) done"
