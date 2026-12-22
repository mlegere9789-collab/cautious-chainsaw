#!/bin/bash
# Round 15: when run-gates15.sh has finished a phase: item differences, the outputs compressed, committed by path in the private worktree and pushed (fetch first, rebase on origin/main-2hmypf, fast-forward only, never force).
#   bash finish15.sh fast   -> after pipeline.log ends with "done": Q03, Q23, Q06 against round 14's outputs (same gates, round 14's final tree); the Q10 spec log
#   bash finish15.sh slow   -> after pipeline-slow.log ends with "done": Q05 and the dense Q04 against round 13's outputs (round 14's own runs were killed at the 6 h limit and left no output)
ROOT=${ROOT:-/tmp/claude-0/s/936231452697/scratchpad/wt15}; PUB=${PUB:-/tmp/claude-0/s/936231452697/scratchpad/wtP}; cd $ROOT || exit 1; R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20; G=$R/round15/gates
if [ "$1" = slow ]; then LOG=$G/pipeline-slow.log; GATES="q05:Q05:round13 q04:Q04:round13"; OUT=item-diff-slow.txt; MSG="Q05 and the dense Q04 over the whole of S* on the final tree of round 15"
else LOG=$G/pipeline.log; GATES="q03:Q03:round14 q23:Q23:round14 q06:Q06:round14"; OUT=item-diff.txt; MSG="Q03, Q23, Q06 and the Q10 spec on the final tree of round 15"; fi
while ! grep -q "=== .* done" $LOG 2>/dev/null; do sleep 60; done
( cd $G; : > $OUT; for g in $GATES; do IFS=: read n J rr <<< "$g"; old=../../$rr/gates/$n/$J.json.gz; [ -f $old ] || old=../../$rr/gates/$n/$J.json; [ -f $n/$J.json ] && [ -f $old ] && python3 item-diff.py $J $n/$J.json $old >> $OUT 2>&1; done )
for g in $GATES; do IFS=: read n J rr <<< "$g"; for f in $G/$n/*.json; do [ -f "$f" ] && gzip -f "$f"; done; rm -rf $G/$n/evidence 2>/dev/null; done
# publish from the separate sparse worktree (the gate tree ROOT is frozen while the gates run: a rebase there would change their inputs)
mkdir -p $PUB/$G && cp -a $ROOT/$G/. $PUB/$G/ && cd $PUB || exit 1
git add -f $G && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "Battle Theatre cinema R15: gate results ($MSG) with item diffs

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YP4o7TZ5ZvXhfdfCTcjKRZ" -- $G
git fetch -q origin && git -c user.name=Claude -c user.email=noreply@anthropic.com rebase -q --autostash origin/main-2hmypf && git push -q origin HEAD:main-2hmypf && git push -q origin HEAD:main; echo "finish15 $1 $(date -u +%T) rc $?"
