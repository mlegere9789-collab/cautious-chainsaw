#!/bin/bash
cd /home/user/cautious-chainsaw || exit 1; R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round11/night
for f in 0.42 0.46; do PORT=10781 FLOOR=$f LIST=${T:-56380} node docs/battle-theatre/app/tests/night-scan.mjs $R/ab-floor$f.jsonl 0 0 1 3 > $R/ab-floor$f.log 2>&1; echo "floor $f: $(tail -1 $R/ab-floor$f.jsonl | cut -c1-70)"; done
