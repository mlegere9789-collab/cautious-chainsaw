#!/bin/bash
# after the gate pipeline: item-diffs against round 10 (Q05) and round 9 (the dense Q04), the outputs compressed, committed (private index) and pushed (fetch first, fast-forward only, never force)
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round11/gates; O=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20
while ! grep -q "=== .* done" $G/pipeline.log; do sleep 60; done
( cd $G; python3 item-diff.py q05 q05/Q05.json ../../round10/gates/q05-mine/Q05.json.gz >> item-diff.txt 2>&1; python3 item-diff.py q04 q04/Q04.json ../../round9/gates/q04-mine/Q04.json.gz >> item-diff.txt 2>&1 )
for g in q03 q03b q05 q04 q23 q06 q03c; do for f in $G/$g/*.json; do [ -f "$f" ] && gzip -f "$f"; done; rm -rf $G/$g/evidence 2>/dev/null; done
IDX=$G/finish.idx; export GIT_INDEX_FILE=$IDX; rm -f $IDX; git read-tree HEAD && git add -- $G && git commit -q -m "Battle Theatre cinema R11: gate results (Q23, Q03, Q06, Q05, the dense Q04) with item diffs against round 10 and round 9

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YP4o7TZ5ZvXhfdfCTcjKRZ"; rm -f $IDX; unset GIT_INDEX_FILE
git fetch -q origin && git merge-base --is-ancestor origin/main-2hmypf HEAD && git push -q origin HEAD:main-2hmypf && git push -q origin HEAD:main; echo "finish $(date -u +%T) rc $?"
