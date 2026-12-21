#!/bin/bash
# Round 11 every-minute night scan driver: chunks of about 40 minutes of wall time, resumable (night-scan.mjs skips the minutes already in the table), the table committed after each chunk (private index, never the real one).
#   SNAP=<frozen copy of docs/battle-theatre> nohup bash run-night-scan.sh > driver.log 2>&1 &
ROOT=/home/user/cautious-chainsaw; R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round11/night; OUT=$R/night-scan.jsonl
SNAP=${SNAP:?SNAP}; export BT_SNAPSHOT=$SNAP PORT=${PORT:-10799}; cd $ROOT || exit 1
LIST=$(cat $R/scan-order.txt); N=$(echo "$LIST" | tr ',' '\n' | wc -l)
FAILS=0
for chunk in $(seq 1 60); do
  have=$( [ -f $OUT ] && wc -l < $OUT || echo 0 ); echo "chunk $chunk: $have of $N minutes in the table, $(date -u +%FT%TZ)"
  [ "$have" -ge "$N" ] && break
  T0=$SECONDS; LIST="$LIST" timeout 2400 tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 6000 --label night-scan --log $R/mem.jsonl -- node docs/battle-theatre/app/tests/night-scan.mjs $OUT 0 0 1 3 >> $R/scan.log 2>&1; rc=$?; echo "chunk $chunk exit $rc after $((SECONDS-T0)) s"; if [ $rc -ne 0 ] && [ $((SECONDS-T0)) -lt 300 ]; then FAILS=$((FAILS+1)); sleep 150; [ $FAILS -ge 12 ] && { echo "twelve quick failures: stopped"; break; }; else FAILS=0; fi
  IDX=$R/private.idx; ( export GIT_INDEX_FILE=$IDX; rm -f $IDX; git read-tree HEAD && git add -- $OUT $R/scan.log $R/mem.jsonl 2>/dev/null; git diff --cached --quiet || git commit -q -m "Battle Theatre cinema R11: every-minute night scan, chunk $chunk ($(wc -l < $OUT) of $N minutes)

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YP4o7TZ5ZvXhfdfCTcjKRZ" ); rm -f $IDX
done
echo "scan driver finished $(date -u +%FT%TZ)"
