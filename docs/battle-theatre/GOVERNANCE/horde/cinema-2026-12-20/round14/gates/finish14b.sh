#!/bin/bash
# After run-gates14.sh: item differences against round 13, the outputs compressed, committed by path through the private index and pushed (fetch first, fast-forward only, never force). With --slow it waits for run-gates14-slow.sh (Q05, Q04) instead.
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round14/gates; R13=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round13/gates; PC=/tmp/claude-0/s/936231452697/scratchpad/pcommit.sh
if [ "$1" = "--slow" ]; then LOG=$G/pipeline-slow.log; GATES="q05:Q05 q04:Q04"; OUT=item-diff-slow.txt; MSG="Q05 and the dense Q04 over the whole of S* (46,342 scenarios) on the final tree"; else LOG=$G/pipeline.log; GATES="q03:Q03 q23:Q23 q06:Q06"; OUT=item-diff.txt; MSG="Q03, Q23, Q06 and the Q10 spec on the final tree, S* 46,342"; fi
while ! grep -q "=== .* done" $LOG 2>/dev/null; do sleep 60; done
while [ ! -f $R13/q04/Q04.json.gz ] && [ ! -f $R13/q04/Q04.json ]; do sleep 60; done
( cd $G; : > $OUT; for g in $GATES; do IFS=: read n J <<< "$g"; old=../../round13/gates/$n/$J.json.gz; [ -f $old ] || old=../../round13/gates/$n/$J.json; [ -f $n/$J.json ] && python3 item-diff.py $J $n/$J.json $old >> $OUT 2>&1; done )
for g in $GATES; do IFS=: read n J <<< "$g"; for f in $G/$n/*.json; do [ -f "$f" ] && gzip -f "$f"; done; rm -rf $G/$n/evidence 2>/dev/null; done
$PC "Battle Theatre cinema R14: gate results ($MSG) with item diffs against round 13" $G
git fetch -q origin && git merge-base --is-ancestor origin/main-2hmypf HEAD && git push -q origin HEAD:main-2hmypf && git push -q origin HEAD:main; echo "finish14 $1 $(date -u +%T) rc $?"
