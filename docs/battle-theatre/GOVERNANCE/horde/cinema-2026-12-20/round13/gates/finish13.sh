#!/bin/bash
# After the gate pipeline of round 13: item differences against round 11 (the dense Q04 against round 9's: the last complete one), the outputs compressed, committed by path through the private index and pushed (fetch first, fast-forward only, never force).
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round13/gates; PC=/tmp/claude-0/s/936231452697/scratchpad/pcommit.sh
while ! grep -q "=== .* done" $G/pipeline.log; do sleep 60; done
( cd $G; : > item-diff.txt; for g in q03:q03c:Q03 q06:q06:Q06 q05:q05:Q05 q23:q23:Q23; do IFS=: read n r11 J <<< "$g"; [ -f $n/$J.json ] && python3 item-diff.py $n $n/$J.json ../../round11/gates/$r11/$J.json >> item-diff.txt 2>&1; done; [ -f q04/Q04.json ] && python3 item-diff.py q04 q04/Q04.json ../../round9/gates/q04-mine/Q04.json.gz >> item-diff.txt 2>&1 )
for g in q03 q05 q04 q23 q06; do for f in $G/$g/*.json; do [ -f "$f" ] && gzip -f "$f"; done; rm -rf $G/$g/evidence 2>/dev/null; done
$PC "Battle Theatre cinema R13: gate results (Q03, Q23, Q06, Q05, the dense Q04 over the whole of S*, the Q10 spec) on the final tree with item diffs against round 11" $G
git fetch -q origin && git merge-base --is-ancestor origin/main-2hmypf HEAD && git push -q origin HEAD:main-2hmypf && git push -q origin HEAD:main; echo "finish13 $(date -u +%T) rc $?"
