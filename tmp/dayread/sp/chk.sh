#!/bin/bash
cd /home/user/cautious-chainsaw
g=$1; f=$2
for fl in "" "--strict"; do
 python3 tools/bt/kit_evidence_check.py cs-$g ${f:+--file $f} --coverage --require-complete $fl > tmp/dayread/chk-$g.out 2>&1; ec=$?
 echo "strict='$fl' exit=$ec"; grep -E '^\s*ERROR' tmp/dayread/chk-$g.out | head -10 | cut -c1-400
done
