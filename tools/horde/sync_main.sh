#!/bin/bash
# usage: bash tools/horde/sync_main.sh      Brings origin/main and origin/main-2hmypf to the SAME commit without any force and without touching the main checkout
# (agents may have uncommitted edits there): a clean throw-away worktree at origin/main-2hmypf merges origin/main, then both branches are fast-forwarded to the result.
set -e; cd "$(dirname "$0")/../.."; git fetch -q origin
W=${TMPDIR:-/tmp}/sync-main-$$; git worktree add -q --detach "$W" origin/main-2hmypf
( cd "$W"
  if ! git merge-base --is-ancestor origin/main HEAD; then git merge -q --no-edit origin/main || { echo "merge conflict: resolve by hand"; exit 1; }; fi
  git push -q origin HEAD:main-2hmypf && git push -q origin HEAD:main
  echo "synced both branches to $(git rev-parse --short HEAD)" )
git worktree remove --force "$W"
