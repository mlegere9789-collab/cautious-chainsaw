#!/bin/bash
# Regenerates timeline_seed.jsonl / timeline_elements.jsonl / timeline_merge_report.json from the COMMITTED decomposition files plus the lane files named as arguments,
# in a scratch copy of the tree (the working tree is shared: another lane's uncommitted decomposition must not enter a commit of this lane). Run under: flock /tmp/tlv.lock
# The correction files of GOVERNANCE/timeline_decomposition_corrections/ (appended corrections of single elements; tools/bt/merge_timeline_verification.py applies them on top of the lanes' files) are
# copied too: the COMMITTED ones, plus the files named after --fix (a correction file of this lane that is not committed yet). Without them the regenerated timeline_elements.jsonl would drop them.
# usage: regen_committed.sh <scratch dir> tlv-t1-1.jsonl [more lane files] [--fix tlv-restore-adopt-2026-12-20.jsonl ...]
set -e
ROOT=$(cd "$(dirname "$0")/../../../../.." && pwd)
S=$1; shift
LANES=(); FIXES=(); MODE=lane
for a in "$@"; do if [ "$a" = "--fix" ]; then MODE=fix; elif [ $MODE = lane ]; then LANES+=("$a"); else FIXES+=("$a"); fi; done
rm -rf "$S"; mkdir -p "$S/tools" "$S/docs/battle-theatre/GOVERNANCE/timeline_decomposition" "$S/docs/battle-theatre/GOVERNANCE/timeline_decomposition_corrections"
cp -r "$ROOT/tools/bt" "$S/tools/bt"
ln -s "$ROOT/tmp" "$S/tmp"
G=docs/battle-theatre/GOVERNANCE
for f in timeline_seed.jsonl timeline_conflict_updates.jsonl register_index.json; do cp "$ROOT/$G/$f" "$S/$G/$f"; done
cp -r "$ROOT/$G/timeline_corrections" "$S/$G/timeline_corrections"
( cd "$ROOT" && git ls-files "$G/timeline_decomposition" "$G/timeline_decomposition_corrections" ) | while read f; do cp "$ROOT/$f" "$S/$f"; done
for f in "${LANES[@]}"; do cp "$ROOT/$G/timeline_decomposition/$f" "$S/$G/timeline_decomposition/$f"; done
for f in "${FIXES[@]}"; do cp "$ROOT/$G/timeline_decomposition_corrections/$f" "$S/$G/timeline_decomposition_corrections/$f"; done
( cd "$S" && python3 -I tools/bt/merge_timeline_verification.py | cut -c1-240 && python3 -I tools/bt/merge_timeline_verification.py --check | cut -c1-120 )
for f in timeline_seed.jsonl timeline_elements.jsonl timeline_merge_report.json; do cp "$S/$G/$f" "$ROOT/$G/$f"; done
