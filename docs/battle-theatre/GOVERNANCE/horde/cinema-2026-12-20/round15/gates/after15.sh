#!/bin/bash
# Round 15, after the fast gates (pipeline.log done): the frames of the steep scarps, dusk, smoke and night with the final shader (round 15's first try was killed by the machine's memory limit), then the whole node suite on the final tree; both under the machine lock; results published from the separate worktree.
ROOT=/tmp/claude-0/s/936231452697/scratchpad/wt15; PUB=/tmp/claude-0/s/936231452697/scratchpad/wtP; BENCH=/home/user/cautious-chainsaw/tools/horde/bench.sh; cd $ROOT || exit 1
R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round15; while ! grep -q "=== .* done" $R/gates/pipeline.log 2>/dev/null; do sleep 60; done
mkdir -p $R/frames-d; for i in 1 2 3; do SHOT_FMT=jpeg $BENCH node docs/battle-theatre/app/tests/cinema15-shots.mjs $R/frames-d steep-cover-1,steep-cover-2,dusk-early-film,smoke-cannonade-film,night-lrt-film > $R/frames-d/render.log 2>&1; [ "$(ls $R/frames-d/*.jpg 2>/dev/null | wc -l)" -ge 6 ] && break; done
$BENCH python3 $R/gates/node-suite15.py $R/gates/node-suite15.jsonl > $R/gates/node-suite15.log 2>&1
cp -a $R/frames-d $PUB/$R/ ; cp $R/gates/node-suite15.jsonl $R/gates/node-suite15.log $PUB/$R/gates/ ; cd $PUB || exit 1
python3 - <<'P' > docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round15/gates/node-suite15-summary.txt
import json
t=p=f=s=0;bad=[]
for l in open('docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round15/gates/node-suite15.jsonl'):
    r=json.loads(l); t+=r['tests'] or 0; p+=r['pass'] or 0; f+=r['fail'] or 0; s+=r['skipped'] or 0
    if r['fail'] or r['exit']: bad.append((r['file'],r['fail'],r['exit'],r['failing'][:3]))
print('node suite on the final tree of round 15:',t,'tests',p,'pass',f,'fail',s,'skipped'); print(bad)
P
git add -f docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round15 && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "Battle Theatre cinema R15: frames of the steep scarps, dusk, smoke and night with the final shader; the node suite on the final tree

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YP4o7TZ5ZvXhfdfCTcjKRZ"
git fetch -q origin && git -c user.name=Claude -c user.email=noreply@anthropic.com rebase -q --autostash origin/main-2hmypf && git push -q origin HEAD:main-2hmypf; git push -q origin HEAD:main; echo "after15 $(date -u +%T) rc $?"
