#!/bin/bash
# the night scan (phase dark, resumable) takes the slot when the sequence Q06, Q05, Q23 of the gate pipeline is done (the gates have priority over the scan on this machine: two slots)
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates
while ! grep -q "a done" $G/pipeline.log; do sleep 30; done
SC=/tmp/claude-0/s/936231452697/scratchpad; R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/night
cd $R && SNAP=$SC/snap1/docs/battle-theatre PHASE=dark TABLE=$R/night-dark.jsonl LISTFILE=$R/dark-list-all.txt PORT=10801 bash run-night-r12.sh >> driver-dark.log 2>&1
