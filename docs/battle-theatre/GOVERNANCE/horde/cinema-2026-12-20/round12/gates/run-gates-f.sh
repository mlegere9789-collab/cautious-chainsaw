#!/bin/bash
# interim: Q06 and Q05 on the DEFAULT scenario only (the layer's own resolution of every conflict, C-030 at 15:00), while the S* runs wait their turn: a few minutes against hours, to give the verdict differences against round 11 as far as one scenario goes. Not a replacement for S*; named as such in every table.
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates; mkdir -p $G/default
for g in "q06 q06_path" "q05 q05_speed"; do set -- $g; n=$1; s=$2
  echo "=== $(date -u +%T) $n default" >> $G/pipeline.log
  tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 6000 --label ${n}-default --log $G/mem/gates.jsonl -- python3 -I tools/bt/gates/$s.py --scenarios default --out $G/default/$n > $G/default/$n.log 2>&1; echo "$n default exit $?" >> $G/pipeline.log; head -1 $G/default/$n.log | cut -c1-200 >> $G/pipeline.log
done
echo "=== $(date -u +%T) default done" >> $G/pipeline.log
