#!/usr/bin/env python3
"""Applies schedule_rows.patch.json (R16-3, DEC-CIN16-SCHED-1) to the KEYED data files and, with --code, the two keyed code files.  Run it only in the coordinator's frozen commit.

    python3 -I apply_patch.py                    DRY RUN (the default): reads the files, applies the patch in memory, runs the checks below, prints what would change, writes NOTHING
    python3 -I apply_patch.py --apply            writes docs/battle-theatre/structures/state_schedule.json and structures.json (the files' own form: indent 1, no final newline)
    python3 -I apply_patch.py --apply --d3       also writes app/data/structures3d.json (compact form): the rec / part / state_id links of the 12 drawn objects and the sha256 of the two
                                                 changed inputs in its meta.  Preferred route: apply --code, then run app/tools/build-structures3d.mjs (needs the terrain) and take its output instead
    python3 -I apply_patch.py --apply --code     also applies app_links.diff (app/tools/build-structures3d.mjs, app/src/structures/model.mjs) with patch -p1
    python3 -I apply_patch.py --apply --checker  also applies check_structures.diff (tools/bt/check_structures.py: not keyed; without it its integrity check 'S-001..S-088' fails on the new rows)
    python3 -I apply_patch.py --root DIR ...     use DIR as the repository root (to test on a copy; the gate check uses DIR too)

Checks before anything is written (a failure stops the write): every row id is new (or identical to the one already there); every object id of a row resolves to a record, a part or a hospital;
every new record id is new; every link names a drawn object that exists; the rows keep the mechanical tier rule of tools/bt/check_structures.py (classify) and carry a clock window; the state
engine (app/src/structures/state.mjs, node) answers the row's state text with present true at every time for every row object; then the gate's own Q03.3 tests (build_patch.py check) on the result.
The patch is idempotent: running it twice adds nothing the second time.  tools/bt/build_structures.py GENERATES structures.json and state_schedule.json from its data tables: if it is
re-run the rows and records of this patch are lost and this script must be run again (the data tables of build_structures.py were not changed here)."""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
os.environ['R163_ROOT'] = ROOT
APPLY, D3, CODE, CHK = '--apply' in sys.argv, '--d3' in sys.argv, '--code' in sys.argv, '--checker' in sys.argv
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import build_patch as B   # noqa: E402  (reads evidence.py and subjects.py; R163_ROOT makes it use ROOT)
from structures_common import classify   # noqa: E402


def diff_state(name):
    """'apply' (forward dry run is clean), 'already' (the reverse dry run is clean: the diff is in place) or 'error'."""
    f = os.path.join(HERE, name)
    if subprocess.run(['patch', '-p1', '-N', '--dry-run', '-d', ROOT, '-i', f], capture_output=True, text=True).returncode == 0:
        return 'apply'
    if subprocess.run(['patch', '-p1', '-R', '--dry-run', '-d', ROOT, '-i', f], capture_output=True, text=True).returncode == 0:
        return 'already'
    return 'error'


def rd(rel):
    return json.load(open(os.path.join(BT, rel), encoding='utf-8'))


def main():
    patch = json.load(open(B.PATCH, encoding='utf-8'))
    S, SCH, D3S = rd('structures/structures.json'), rd('structures/state_schedule.json'), rd('app/data/structures3d.json')
    H = rd('structures/hospitals.json')
    problems = []
    by = {s['id']: s for s in S['structures']}
    valid = set(by) | {p['id'] for s in S['structures'] for p in s.get('parts', [])} | {h['id'] for h in H['hospitals']}
    new_ids = {r['id'] for r in patch['records_added']}
    rows_have = {r['id']: r for r in SCH['rows']}
    to_add_rows = []
    for r in patch['rows']:
        if r['id'] in rows_have:
            if rows_have[r['id']] != r:
                problems.append('row %s exists and differs' % r['id'])
            continue
        to_add_rows.append(r)
        for o in r['object_ids']:
            if o not in valid and o not in new_ids and o.split('#')[0] not in new_ids:
                problems.append('row %s: object id %s does not resolve' % (r['id'], o))
        c = classify(r['tier_printed'], r['source_keys'])
        if c['tier'] != r['tier'] or c['weak_source'] != r['weak_source']:
            problems.append('row %s: the mechanical tier rule gives %s / weak %s' % (r['id'], c['tier'], c['weak_source']))
        w = r['time']['window']
        if r['time']['time_parse'] != 'clock' or not (w and w[0]) or w[2] is not None:
            problems.append('row %s: not a clock point window without a default' % r['id'])
    to_add_recs = []
    for r in patch['records_added']:
        if r['id'] in by:
            if by[r['id']] != r:
                problems.append('record %s exists and differs' % r['id'])
            continue
        to_add_recs.append(r)
        c = classify(r['tier_printed'], r['source_keys'])
        if c['tier'] != r['tier']:
            problems.append('record %s: the mechanical tier rule gives %s' % (r['id'], c['tier']))
    for k in patch['records_schedule_rows']:
        if k not in by and k not in new_ids:
            problems.append('record %s (schedule_rows) does not exist' % k)
    d3idx = {o['id']: o for key in ('buildings', 'points', 'roads') for o in D3S.get(key, [])}
    for oid in patch['d3_links']:
        if oid not in d3idx:
            problems.append('drawn object %s does not exist in structures3d.json' % oid)
    print('rows to add: %d (of %d in the patch); records to add: %d; records whose schedule_rows grow: %d; drawn objects to link: %d' % (len(to_add_rows), len(patch['rows']), len(to_add_recs), len(patch['records_schedule_rows']), len(patch['d3_links'])))
    for r in to_add_rows:
        print('  %s  %-62s tier %s, %d evidence entries, covers %s%s' % (r['id'], r['object_printed'][:62], r['tier'], len(r['evidence_ids']), ','.join(r['covers']) or '-', ('; shares only: ' + ','.join(r['shares_id_only'])) if r['shares_id_only'] else ''))
    S2, SCH2, D32 = B.apply_in_memory(S, SCH, D3S, patch)
    # meta counts, as build_structures.py writes them
    SCH2['meta']['row_count'] = len(SCH2['rows'])
    S2['meta']['record_count'] = len(S2['structures'])
    kc = {}
    for s in S2['structures']:
        kc[s['kind']] = kc.get(s['kind'], 0) + 1
    S2['meta']['kind_counts'] = kc
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
    # the state engine and the gate's own tests on the result
    reg = B.load_registry()
    after, E2 = B.simulate(S2, SCH2, D32, reg, 'after')
    bad_state = [(o, t, v) for row in patch['rows'] for o in row['object_ids'] for t, v in (E2['state'].get(o) or {}).items() if v[0] != B.SUB.STATE or v[2] is not True]
    print('state engine: %d row objects, every one "Standing (inferred, no transition printed)" and present at 4 times: %s' % (len({o for r in patch['rows'] for o in r['object_ids']}), 'yes' if not bad_state else 'NO %s' % bad_state[:3]))
    items = B.gate_items()
    passed = [it['id'] for _, it in items if after.get(it['id'], (False,))[0]]
    print('the gate\'s Q03.3 tests on the result: %d of the %d round-15 items pass (%d still fail)' % (len(passed), len(items), len(items) - len(passed)))
    bad = bool(problems) or bool(bad_state)
    state = {}
    for flag, name in ((CODE, 'app_links.diff'), (CHK, 'check_structures.diff')):
        if flag:
            state[name] = diff_state(name)
            print('%s: %s' % (name, {'apply': 'applies cleanly', 'already': 'ALREADY applied (reverse applies cleanly); skipped'}.get(state[name], 'DOES NOT APPLY: neither forward nor reverse applies cleanly')))
            bad = bad or state[name] == 'error'
    if not APPLY:
        print('dry run: nothing written (use --apply)')
        return 1 if bad else 0
    if bad:
        print('NOT written: the problems above')
        return 1
    for rel, d in (('structures/state_schedule.json', SCH2), ('structures/structures.json', S2)):
        fn = os.path.join(BT, rel)
        crlf = b'\r\n' in open(fn, 'rb').read()       # the two files are CRLF in the repository: keep their line endings
        text = B.dumps_struct(d)
        open(fn, 'w', encoding='utf-8', newline='').write(text.replace('\n', '\r\n') if crlf else text)
    print('written: structures/state_schedule.json (%d rows), structures/structures.json (%d records)' % (len(SCH2['rows']), len(S2['structures'])))
    if D3:
        for rel in ('structures/structures.json', 'structures/state_schedule.json'):
            data = open(os.path.join(BT, rel), 'rb').read()
            D32['meta']['inputs'][rel] = dict(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
        open(os.path.join(BT, 'app', 'data', 'structures3d.json'), 'w', encoding='utf-8').write(json.dumps(D32, ensure_ascii=False, separators=(',', ':')))
        print('written: app/data/structures3d.json (links and input hashes only; the builder is the proper source of this file)')
    rc = 0
    for flag, name in ((CODE, 'app_links.diff'), (CHK, 'check_structures.diff')):
        if flag and state[name] == 'apply':      # a diff that is already in place is never run again (patch -N leaves .rej files and exits 1: found in the freeze rehearsal)
            r = subprocess.run(['patch', '-p1', '-N', '--no-backup-if-mismatch', '-r', '-', '-d', ROOT, '-i', os.path.join(HERE, name)], capture_output=True, text=True)
            print((r.stdout + r.stderr).strip())
            rc = rc or r.returncode
    return rc


if __name__ == '__main__':
    sys.exit(main())
