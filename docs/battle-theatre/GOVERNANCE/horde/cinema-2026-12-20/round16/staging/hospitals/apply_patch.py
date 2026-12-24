#!/usr/bin/env python3
"""Applies hospitals.patch.json (R16-8, DEC-CIN16-HOSP-1..4) to structures/hospitals.json (KEYED; run it only in the coordinator's frozen commit).
Written in the freeze rehearsal (round16/FREEZE-REHEARSAL.md): the bundle had no apply script, and structures/hospitals.json is CRLF with indent 1.

    python3 -I apply_patch.py                    DRY RUN (default): prints every window that would be set and the Q03.3 hospital test before / after; writes nothing
    python3 -I apply_patch.py --apply            writes structures/hospitals.json in its own form (indent 1, CRLF, no final newline)
    python3 -I apply_patch.py --root DIR ...     use DIR as the repository root (to rehearse on a copy)

For every site of the patch whose setup_window / closing_window has apply true, the record's window is replaced by the patch's `set` object, in the schema of the file:
{window, time_parse, granularity}; `granularity` is not carried by most `set` objects and equals `time_parse` in every record of the file, so it is filled from time_parse.
Nothing else in a record changes. Checks (a failure writes nothing): the file serialises back to itself byte for byte before the edit (so a diff shows only the windows);
a window already present that differs from the patch's `set` and from the `record_before` is refused (the patch assumes the unpatched file); the Q03.3 hospital test
(build_patch.py hospital_item, a copy of tools/bt/gates/q03_structures.py) passes for every site the patch says moves. Idempotent: a second run says ALREADY for every window.
Exit 0 when all windows are applicable or already applied, 1 otherwise."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
APPLY = '--apply' in sys.argv
HOSP = os.path.join(ROOT, 'docs', 'battle-theatre', 'structures', 'hospitals.json')
PATCH = os.path.join(HERE, 'hospitals.patch.json')


def hospital_item(h):
    """The test of tools/bt/gates/q03_structures.py (hospital sites) on one record: the reasons it fails ([] = passes)."""
    sw = ((h.get('setup_window') or {}).get('window')) or None
    cw = ((h.get('closing_window') or {}).get('window')) or None
    reasons = []
    if not sw or not (sw[0] or sw[1]):
        reasons.append('no setup window')
    if not cw or not (cw[0] or cw[1]):
        reasons.append('no closing window')
    if sw and cw:
        a, b = (sw[1] or sw[0]), (cw[0] or cw[1])
        if a and b and a > b:
            reasons.append('the closing window (%s) begins before the setup window ends (%s)' % (b, a))
    return reasons


def dumps(d):
    return json.dumps(d, indent=1, ensure_ascii=False).replace('\n', '\r\n')


def main():
    raw = open(HOSP, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    doc = json.loads(raw)
    form = json.dumps(doc, indent=1, ensure_ascii=False)
    if crlf:
        form = form.replace('\n', '\r\n')
    patch = json.load(open(PATCH, encoding='utf-8'))
    problems, todo, already = [], [], 0
    by = {h['id']: h for h in doc['hospitals']}
    if form != raw:
        problems.append('structures/hospitals.json does not serialise back to itself (indent 1, %s): the script would rewrite other lines' % ('CRLF' if crlf else 'LF'))
    before = {hid: hospital_item(h) for hid, h in by.items()}
    for hid, s in sorted(patch['sites'].items()):
        if hid not in by:
            problems.append('%s: no such hospital record' % hid)
            continue
        for k in ('setup_window', 'closing_window'):
            p = s.get(k)
            if not (p and p.get('apply')):
                continue
            new = dict(p['set'])
            new.setdefault('granularity', new['time_parse'])
            new = {'window': new['window'], 'time_parse': new['time_parse'], 'granularity': new['granularity']}   # the key order of the file
            cur = by[hid].get(k)
            if cur == new:
                already += 1
                print('ALREADY  %-5s %-15s %s' % (hid, k, new['window']))
                continue
            was = (s.get('record_before') or {}).get(k)
            if cur is not None and (cur.get('window') or [None, None])[:2] != [None, None] and cur != was:
                problems.append('%s %s: the record holds %s, the patch assumes %s' % (hid, k, cur, was))
                continue
            print('SET      %-5s %-15s %s -> %s' % (hid, k, (cur or {}).get('window'), new['window']))
            todo.append((hid, k, new))
    for hid, k, new in todo:
        by[hid][k] = new
    after = {hid: hospital_item(h) for hid, h in by.items()}
    moved = [hid for hid in by if before[hid] and not after[hid]]
    broke = [hid for hid in by if not before[hid] and after[hid]]
    print('Q03.3 hospital test: %d of %d pass before, %d after (%s moves; %d break)' % (sum(1 for v in before.values() if not v), len(by), sum(1 for v in after.values() if not v), ','.join(moved) or '-', len(broke)))
    if broke:
        problems.append('the patch breaks the hospital test for ' + ','.join(broke))
    for pr in problems:
        print('PROBLEM  ' + pr)
    if problems:
        print('NOT written')
        return 1
    if not todo:
        print('nothing to write (%d windows already applied)' % already)
        return 0
    if not APPLY:
        print('DRY RUN: %d window(s) would be set (use --apply)' % len(todo))
        return 0
    open(HOSP, 'w', encoding='utf-8', newline='').write(dumps(doc) if crlf else json.dumps(doc, indent=1, ensure_ascii=False))
    print('written: structures/hospitals.json (%d windows)' % len(todo))
    return 0


if __name__ == '__main__':
    sys.exit(main())
