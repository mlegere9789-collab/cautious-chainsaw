#!/bin/bash
# after the gate pipeline: item diffs against round 11 (and round 10 for the dense Q04: round 9's), the outputs compressed, committed (private index) and pushed (fetch first, fast-forward only, never force)
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates; O=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20; PC=/tmp/claude-0/s/936231452697/scratchpad/pcommit.sh
while ! grep -q "=== .* done" $G/pipeline.log; do sleep 60; done
( cd $G; : > item-diff.txt; for g in q03:q03c:Q03 q06:q06:Q06 q05:q05:Q05 q23:q23:Q23; do IFS=: read n r11 J <<< "$g"; python3 item-diff.py $n $n/$J.json ../../round11/gates/$r11/$J.json >> item-diff.txt 2>&1; done; python3 item-diff.py q04 q04/Q04.json ../../round9/gates/q04-mine/Q04.json.gz >> item-diff.txt 2>&1 )
for g in q03 q05 q04 q23 q06; do for f in $G/$g/*.json; do [ -f "$f" ] && gzip -f "$f"; done; rm -rf $G/$g/evidence 2>/dev/null; done
$PC "Battle Theatre cinema R12: gate results (Q03, Q06, Q05, the dense Q04, Q23) on the final tree with item diffs against round 11" $G
git fetch -q origin && git merge-base --is-ancestor origin/main-2hmypf HEAD && git push -q origin HEAD:main-2hmypf && git push -q origin HEAD:main; echo "finish12 $(date -u +%T) rc $?"
