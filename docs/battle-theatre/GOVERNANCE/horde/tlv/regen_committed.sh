#!/bin/bash
# Regenerates timeline_seed.jsonl / timeline_elements.jsonl / timeline_merge_report.json from the COMMITTED decomposition files plus the lane files named as arguments,
# in a scratch copy of the tree (the working tree is shared: another lane's uncommitted decomposition must not enter a commit of this lane). Run under: flock /tmp/tlv.lock
# usage: regen_committed.sh <scratch dir> tlv-t1-1.jsonl [more lane files]
set -e
ROOT=$(cd "$(dirname "$0")/../../../../.." && pwd)
S=$1; shift
rm -rf "$S"; mkdir -p "$S/tools" "$S/docs/battle-theatre/GOVERNANCE/timeline_decomposition"
cp -r "$ROOT/tools/bt" "$S/tools/bt"
ln -s "$ROOT/tmp" "$S/tmp"
G=docs/battle-theatre/GOVERNANCE
for f in timeline_seed.jsonl timeline_conflict_updates.jsonl register_index.json; do cp "$ROOT/$G/$f" "$S/$G/$f"; done
cp -r "$ROOT/$G/timeline_corrections" "$S/$G/timeline_corrections"
( cd "$ROOT" && git ls-files "$G/timeline_decomposition" ) | while read f; do cp "$ROOT/$f" "$S/$f"; done
for f in "$@"; do cp "$ROOT/$G/timeline_decomposition/$f" "$S/$G/timeline_decomposition/$f"; done
( cd "$S" && python3 -I tools/bt/merge_timeline_verification.py | cut -c1-240 && python3 -I tools/bt/merge_timeline_verification.py --check | cut -c1-120 )
for f in timeline_seed.jsonl timeline_elements.jsonl timeline_merge_report.json; do cp "$S/$G/$f" "$ROOT/$G/$f"; done
