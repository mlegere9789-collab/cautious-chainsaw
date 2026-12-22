#!/bin/bash
# the heavy gates one at a time (a container limit shared with other lanes killed three runs that overlapped: q06, q04, q05; node -9 at 4.2 to 4.7 GB): after the dense Q04's second run, Q06 and then Q05, each alone; then the marker finish12.sh waits for.
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates
while ! grep -q "q04 again done" $G/pipeline.log; do sleep 30; done
for g in "q06 q06_path" "q05 q05_speed"; do set -- $g; n=$1; s=$2
  [ -f $G/$n.log ] && cp $G/$n.log $G/$n-killed.log
  echo "=== $(date -u +%T) $n again" >> $G/pipeline.log
  tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 9500 --label ${n}c --log $G/mem/gates.jsonl -- python3 -I tools/bt/gates/$s.py --out $G/$n > $G/$n.log 2>&1; echo "$n again exit $?" >> $G/pipeline.log; head -1 $G/$n.log | cut -c1-200 >> $G/pipeline.log
done
echo "=== $(date -u +%T) done" >> $G/pipeline.log
