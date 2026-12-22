#!/bin/bash
cd /home/user/cautious-chainsaw; g=$1
cur=docs/battle-theatre/kit/evidence/cs-$g.jsonl
cp tmp/dayread/scratch-$g.jsonl $cur.new && mv $cur.new $cur && echo replaced
python3 tools/bt/kit_evidence_check.py cs-$g --coverage --require-complete >/dev/null 2>&1; echo plain=$?
python3 tools/bt/kit_evidence_check.py cs-$g --coverage --require-complete --strict >/dev/null 2>&1; echo strict=$?
git diff --stat -- $cur | tail -1
