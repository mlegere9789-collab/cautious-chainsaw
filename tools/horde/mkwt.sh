#!/bin/bash
# usage: tools/horde/mkwt.sh <dir> [branch=origin/main-2hmypf]
# Sparse worktree for evidence lanes: the evidence, the checkers, the tests, the governance files, the scans index and the arrivals ledger
# (docs/battle-theatre/history: without it ASOF_BEFORE_LEDGER_ARRIVAL does not run). Run from the main checkout. Never changes the main checkout's sparse settings.
set -e; D=$1; B=${2:-origin/main-2hmypf}; git fetch -q origin
git worktree add --no-checkout --detach "$D" "$B" >/dev/null   # no checkout yet: a full checkout before the cone is set spends gigabytes of the disk allowance
cd "$D"; git sparse-checkout init --cone >/dev/null
git sparse-checkout set docs/battle-theatre/kit docs/battle-theatre/GOVERNANCE docs/battle-theatre/history docs/battle-theatre/library docs/battle-theatre/app/data docs/battle-theatre/BIBLE tools tests/governance >/dev/null
git checkout -q --detach "$B"
ln -s /home/user/cautious-chainsaw/tmp tmp 2>/dev/null || true
git ls-files tmp | xargs -r git update-index --assume-unchanged --skip-worktree   # the symlink hides the 14 tracked files under tmp/: without this the tree is dirty and rebase/stash refuse
echo "worktree ready: $D at $(git rev-parse --short HEAD), $(git ls-files | wc -l) files in the cone"
