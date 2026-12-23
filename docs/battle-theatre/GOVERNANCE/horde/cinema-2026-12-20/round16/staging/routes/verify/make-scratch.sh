#!/bin/bash
# R16-6: a scratch copy of the app tools with the proposed rule change, outside the repository (the repository is only read).
# usage: SCRATCH=<empty dir> bash make-scratch.sh <path of a full checkout, the docs/battle-theatre directory> <path of sibling-rule-nearest-formation.patch>
set -e; M=$1; P=$2; mkdir -p "$SCRATCH/bt/app"
for e in $(ls "$M"); do [ "$e" = app ] || ln -s "$M/$e" "$SCRATCH/bt/$e"; done
for e in $(ls "$M/app"); do case "$e" in tools|data) ;; *) ln -s "$M/app/$e" "$SCRATCH/bt/app/$e";; esac; done
cp -r "$M/app/tools" "$SCRATCH/bt/app/tools"; mkdir "$SCRATCH/bt/app/data"
for f in $(ls "$M/app/data"); do ln -s "$M/app/data/$f" "$SCRATCH/bt/app/data/$f"; done
rm "$SCRATCH/bt/app/data/sibling-approach.json" "$SCRATCH/bt/app/data/sibling-review.json"
cp "$M/app/data/sibling-approach.json" "$M/app/data/sibling-review.json" "$SCRATCH/bt/app/data/"
# the patch has repository paths docs/battle-theatre/app/tools/...: apply it inside a tree that has them
mkdir -p "$SCRATCH/p/docs/battle-theatre/app" && cp -r "$SCRATCH/bt/app/tools" "$SCRATCH/p/docs/battle-theatre/app/tools"
(cd "$SCRATCH/p" && git apply --unsafe-paths -p1 "$P" 2>/dev/null || patch -p1 < "$P")
cp "$SCRATCH/p/docs/battle-theatre/app/tools/sibling-rule.mjs" "$SCRATCH/bt/app/tools/sibling-rule.mjs"
echo "scratch tree ready: $SCRATCH/bt"
