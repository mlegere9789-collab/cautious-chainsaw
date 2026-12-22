#!/bin/bash
# round 15: where does the pale rim round the woodlot floors come from? the same two frames with a part of the vegetation layer off (SET_PARTS), after the layer margin was moved along the ray (DEC-CIN15-5)
cd /tmp/claude-0/s/936231452697/scratchpad/wt15 || exit 1; R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round15/probe-rim
for v in "default:" "nofeather:feather:0" "notrees:trees:0"; do n=${v%%:*}; p=${v#*:}; mkdir -p $R/$n; L=mass-charge,mass-cemetery-ridge; [ "$n" = default ] && L=mass-charge,pk-1520-wall,pk-1512-from-angle,steep-cover-1,steep-cover-2,mass-cemetery-ridge; SET_PARTS=$p SHOT_FMT=jpeg node docs/battle-theatre/app/tests/cinema15-shots.mjs $R/$n $L > $R/$n/render.log 2>&1; done
