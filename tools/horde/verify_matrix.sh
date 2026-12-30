cd "${1:?usage: verify_matrix.sh <clean worktree dir>}"
echo "HEAD $(git rev-parse --short HEAD)"
python tools/bt/check_governance.py >/dev/null 2>&1; echo gov $?
python tools/bt/kit_evidence_selftest.py 2>&1 | tail -3
python tools/bt/copy_audit.py --pack 2>&1 | tail -1
python -m pytest -q -p no:cacheprovider tests/governance/test_kit_evidence_*.py 2>&1 | tail -4
for g in $(ls docs/battle-theatre/kit/evidence/*.jsonl | xargs -n1 basename | sed 's/.jsonl//' | grep -v '^examples$'); do
 python tools/bt/kit_evidence_check.py $g --coverage --require-complete >/dev/null 2>&1; a=$?
 python tools/bt/kit_evidence_check.py $g --strict --coverage --require-complete >/dev/null 2>&1; b=$?
 python tools/bt/kit_evidence_check.py $g --strict --verify-images >/dev/null 2>&1; c=$?
 echo $g $a $b $c
done
echo DONE
