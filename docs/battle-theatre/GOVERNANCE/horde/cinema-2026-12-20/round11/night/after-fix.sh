#!/bin/bash
# the dawn floor 0.58: the darkest minutes of the table measured again on the live tree (LIST from the table's minutes under 29.6)
cd /home/user/cautious-chainsaw || exit 1; R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round11/night
LIST=$(python3 - <<'P'
import json
rows=[json.loads(l) for l in open('/home/user/cautious-chainsaw/docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round11/night/night-scan.jsonl') if l.strip()]
print(','.join(str(r['t']) for r in sorted(rows, key=lambda r:r['mean'])[:40]))
P
)
PORT=10781 LIST=$LIST node docs/battle-theatre/app/tests/night-scan.mjs $R/fix-dawn058.jsonl 0 0 1 3 > $R/fix-dawn058.log 2>&1; echo "exit $?"
