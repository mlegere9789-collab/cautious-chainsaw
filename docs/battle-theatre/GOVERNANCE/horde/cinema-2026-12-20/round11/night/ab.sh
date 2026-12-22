#!/bin/bash
# A/B of one night minute: the round-10 tree, this round's snapshot tree, the live tree, the live tree with the apron off
cd /home/user/cautious-chainsaw || exit 1; R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round11/night; SP=/tmp/claude-0/s/936231452697/scratchpad
T=${T:-56380}
one() { n=$1; snap=$2; part=$3; PORT=10781 BT_SNAPSHOT=$snap PART=$part LIST=$T node docs/battle-theatre/app/tests/night-scan.mjs $R/ab-$n.jsonl 0 0 1 3 > $R/ab-$n.log 2>&1; echo "$n: $(tail -1 $R/ab-$n.jsonl | cut -c1-80)"; }
rm -f $R/ab-*.jsonl
one round10 $SP/snap0 ""
one snap1 $SP/snap1 ""
one live "" ""
one live-apron-off "" "apron:off"
