#!/bin/bash
# After a container restart: list what died. Prints the commands to relaunch; the coordinator runs them (background jobs must be started with the tool's run_in_background).
echo "watchdog:  bash tools/horde/watch.sh 7000"
ps aux | grep -q "[r]esume15\|[r]un-gates15" && echo "round 15 gates: running" || echo "round 15 gates: NOT running -> bash <scratchpad>/resume15.sh (only missing steps run, caches are on disk)"
git -C /home/user/cautious-chainsaw fetch -q 2>&1 | tail -1
echo "origin files: $(git -C /home/user/cautious-chainsaw ls-tree -r --name-only origin/main-2hmypf | wc -l) (must be above 20000)"
df -h / | tail -1 | awk '{print "disk free: "$4}'
