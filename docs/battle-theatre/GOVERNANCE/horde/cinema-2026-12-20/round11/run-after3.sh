#!/bin/bash
cd /home/user/cautious-chainsaw || exit 1; R=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round11
echo "=== $(date -u +%T) shots after"
node docs/battle-theatre/app/tests/cinema11-shots.mjs $R/after g4-1jul-opening-film,g4-1jul-1400-herr,g4-1jul-1400-oak,g8-pike-1jul-film,g8-wheatfield-film,g8-pettigrew-film,g8-pettigrew-close,g2-crowns-far,g2-crown-below,g3-smoke-wide-film,night-darkest-10jul,night-twilight-7jul,dusk-ech-film > $R/after/run.log 2>&1
echo "=== $(date -u +%T) guidon"
ONLY="guidon25,25,1,5,25,2.0;guidon6,6,1,3.5,40,2.0" node docs/battle-theatre/app/tests/cinema10-flags-shots.mjs $R/flags 5 > $R/flags/run-guidon.log 2>&1
echo "=== $(date -u +%T) done"
