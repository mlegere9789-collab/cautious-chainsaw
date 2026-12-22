#!/bin/bash
# Round 12 night scan driver. Phases, each resumable (night-scan.mjs skips the minutes already in the table), chunks of at most 40 minutes of wall time, the table committed after each chunk (private index, serialised by a lock).
#   calib : a stratified sample of the minutes not measured, to calibrate and bound the analytic model (night-model.py)
#   dark  : every minute not measured whose model prediction is under LIMIT (default 31.8 = 24 + 5 margin + 1.5 + the model's leave-one-out maximum), darkest first
#   SNAP=<frozen copy of docs/battle-theatre> PHASE=calib|dark TABLE=<jsonl> LISTFILE=<comma list> PORT=<n> nohup bash run-night-r14.sh > driver-<phase>.log 2>&1 &
ROOT=/home/user/cautious-chainsaw; R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round14/night
SNAP=${SNAP:-/tmp/claude-0/s/936231452697/scratchpad/snap14/docs/battle-theatre}; TABLE=${TABLE:?TABLE}; LISTFILE=${LISTFILE:?LISTFILE}; export BT_SNAPSHOT=$SNAP PORT=${PORT:-10799}; cd $ROOT || exit 1
N=$(tr ',' '\n' < $LISTFILE | grep -c .); FAILS=0; PC=${PCOMMIT:-/tmp/claude-0/s/936231452697/scratchpad/pcommit.sh}
for chunk in $(seq 1 200); do
  have=$( [ -f $TABLE ] && grep -o '"t":[0-9]*' $TABLE | sort -u | wc -l || echo 0 ); echo "chunk $chunk: $have of $N minutes in $TABLE, $(date -u +%FT%TZ)"
  [ "$have" -ge "$N" ] && break
  T0=$SECONDS; LIST="$(cat $LISTFILE)" SCALE=${SCALE:-1} timeout 2400 tools/horde/bench.sh python3 tools/horde/memcap.py --cap-mb 6000 --label night-r14 --log $R/mem.jsonl -- node docs/battle-theatre/app/tests/night-scan.mjs $TABLE 0 0 1 3 >> $R/scan.log 2>&1; rc=$?; pkill -f "night-scan.mjs .*$(basename $TABLE)" 2>/dev/null; sleep 3   # memcap.py starts its child in a new session, so the timeout does not reach it: the end of a chunk stops a stray scan by name (a stray scan wrote the same minutes twice in chunk 1)
  echo "chunk $chunk exit $rc after $((SECONDS-T0)) s"
  if [ $rc -ne 0 ] && [ $((SECONDS-T0)) -lt 300 ]; then FAILS=$((FAILS+1)); sleep 150; [ $FAILS -ge 12 ] && { echo "twelve quick failures: stopped"; break; }; else FAILS=0; fi
  $PC "Battle Theatre cinema R14: night scan ${PHASE:-}, chunk $chunk ($(wc -l < $TABLE) of $N minutes)" $TABLE $R/scan.log $R/mem.jsonl >/dev/null 2>&1
done
echo "scan driver finished $(date -u +%FT%TZ)"
