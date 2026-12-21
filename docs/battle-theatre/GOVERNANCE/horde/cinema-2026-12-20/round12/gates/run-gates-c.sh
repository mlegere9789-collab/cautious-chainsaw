#!/bin/bash
cd /home/user/cautious-chainsaw || exit 1; G=docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/gates
while ! (grep -q "a done" $G/pipeline.log && grep -q "b done" $G/pipeline.log); do sleep 60; done; echo "=== $(date -u +%T) done" >> $G/pipeline.log
