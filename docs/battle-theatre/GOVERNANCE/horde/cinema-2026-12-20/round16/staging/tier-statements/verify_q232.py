#!/usr/bin/env python3
"""Runs the gate's own Q23.2 check (tools/bt/gates/q23_marking.py flag_in_data, with the gate's own Scanner and the product's own tier reading, app/src/ui/extensions.mjs tierName) on a repository
root, once as it is and once with the staged patch applied IN MEMORY (nothing is written), and compares the two. Also runs the checks the patch's own claims need:
  * every tier statement of the scanned classes is read by the product (tierName gives one of the four tiers) and the word it carries (computed, estimates, contested) is in the glossary;
  * a class declared exempt: no member carries a tier or a source (Q02.2 would void it otherwise), the member count stated in the class equals the count the gate scans, and every `shown_in`
    sentence is found in the product's own source file;
  * the tier the patch gives is the one the glossary or the file says.
  python3 -I verify_q232.py [--root REPO] [--groups A,B] [--json OUT]
Scope: the classes the scanner reads from files (kinds json, walk, file); the classes that need the history layer are unchanged by this patch and are not run (the full gate run is q23_marking.py).
Exit 0 when the seven items of R16-4 read PASS or N/A after the patch and no other class changed result; 1 otherwise."""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tsp  # noqa: E402

TARGETS = ['data.site_bookmarks', 'data.site_memorials', 'data.site_tour_stops', 'env.ephemeris', 'env.weather', 'structures.state_schedule', 'terrain.ground']
TIERS4 = ('documented', 'inferred', 'plausible-procedural', 'open gap')


def default_root():
    p = HERE
    for _ in range(12):
        if os.path.isdir(os.path.join(p, 'docs', 'battle-theatre')) and os.path.isdir(os.path.join(p, 'tools', 'bt')):
            return p
        p = os.path.dirname(p)
    return os.getcwd()


def load_gate(root):
    g = os.path.join(root, 'tools', 'bt', 'gates')
    for p in (g, os.path.join(g, 'lib')):
        if p not in sys.path:
            sys.path.insert(0, p)
    import pq_common as pq
    import datum_scan as ds
    import q23_marking as q23
    return pq, ds, q23


def tier_names(root, statements):
    """The product's own reading: node loads app/src/ui/extensions.mjs and calls tierName on each statement."""
    if not statements:
        return {}
    r = subprocess.run(['node', os.path.join(HERE, 'tier_name.mjs'), os.path.join(root, 'docs', 'battle-theatre', 'app')], input=json.dumps(statements), capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError('node tier_name.mjs failed: ' + (r.stderr or r.stdout)[-300:])
    return json.loads(r.stdout)


def run(root, overlay, pq, ds, q23):
    """-> (items by class id, scanner). overlay: {absolute path: text} served instead of the file."""
    class MemRecord(pq.Record):
        def read_json(self, path, role=None):
            if path in overlay:
                return json.loads(overlay[path])
            return super().read_json(path, role)

        def read_text(self, path, role=None):
            return overlay[path] if path in overlay else super().read_text(path, role)

        def sidecar(self, name, rows, as_jsonl=True):          # nothing is written
            return {'sidecar': 'not written', 'rows': len(rows)}

    env = pq.Env(root, os.path.join(HERE, '_no_output'))
    rec = MemRecord('Q23', env, argv=['verify_q232'])
    reg_path = os.path.join(root, 'tools', 'bt', 'gates', 'datum_classes.json')
    registry = json.loads(overlay[reg_path]) if reg_path in overlay else json.load(open(reg_path, encoding='utf-8'))
    registry = dict(registry, classes=[c for c in registry['classes'] if c['source'].get('kind') in ('json', 'walk', 'file')])
    sc = ds.Scanner(env, rec, registry, None, {})
    names = tier_names(root, sc.statements())
    sc.apply_tiernames(names)
    q23.flag_in_data(env, rec, sc, set(TIERS4))
    return {it['id'].split('/')[-1]: it for it in rec.items}, sc, names, registry


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=default_root())
    ap.add_argument('--groups', default='A,B')
    ap.add_argument('--spec', default=os.path.join(HERE, 'patches', 'tier-statements.patch.json'))
    ap.add_argument('--json', default=None)
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    pq, ds, q23 = load_gate(root)
    spec = tsp.load_spec(a.spec)
    plans = tsp.plan(root, spec, set(a.groups.split(',')))
    errs = [p for p in plans if p['status'] == 'error']
    if errs:
        for p in errs:
            print('CANNOT PLAN %s: %s' % (p['id'], p['detail']))
        return 1
    overlay = {os.path.join(root, *f.split('/')): new for f, (old, new) in tsp.final_texts(plans).items()}
    before, sc0, names0, reg0 = run(root, {}, pq, ds, q23)
    after, sc1, names1, reg1 = run(root, overlay, pq, ds, q23)
    ok = True
    report = {'targets': {}, 'others_changed': [], 'checks': []}
    print('Q23.2 on %s: before the patch, then with the patch in memory (groups %s)' % (root, a.groups))
    for cid in TARGETS:
        b, f = before.get(cid), after.get(cid)
        print('  %-28s %-6s -> %-6s  %s' % (cid, b['result'] if b else '-', f['result'] if f else '-', (f['reason'] if f else '')[:110]))
        report['targets'][cid] = {'before': b and b['result'], 'after': f and f['result'], 'reason': f and f['reason']}
        if not f or f['result'] not in ('PASS', 'N/A'):
            ok = False
    for cid in sorted(set(before) | set(after)):
        if cid not in TARGETS and (before.get(cid) or {}).get('result') != (after.get(cid) or {}).get('result'):
            report['others_changed'].append(cid)
            ok = False
    print('  classes scanned: %d; other classes whose result changed: %s' % (len(after), report['others_changed'] or 'none'))

    def check(name, good, detail=''):
        nonlocal ok
        report['checks'].append({'check': name, 'ok': bool(good), 'detail': detail})
        print('  %s %s%s' % ('ok  ' if good else 'FAIL', name, (': ' + detail) if detail else ''))
        if not good:
            ok = False

    # 1. the statements are read by the product and the words are in the glossary
    gloss = (reg1.get('tier_statements') or {})
    stm = sc1.statements()
    unread = [s for s in stm if names1.get(s) is None]
    check('every non-exact tier statement of the scanned classes is read by the product (tierName)', not unread, '; '.join(s[:60] for s in unread[:3]) if unread else '%d statements' % len(stm))
    for word in ('computed', 'estimates'):
        used = [s for s in stm if word in s.lower()]
        g = gloss.get(word) or {}
        check('the word %r is defined once in tier_statements and the statements that carry it read as its tier' % word,
              bool(g.get('means')) and bool(used) and all(names1.get(s) == g.get('tier') for s in used), '%d statement(s); glossary tier %s' % (len(used), g.get('tier')))
    # 'contested' is the printed tier of a schedule row (tier_printed): the row's tier is the glossary's tier, and the printed word and the conflict flag stay
    sp = os.path.join(root, 'docs', 'battle-theatre', 'structures', 'state_schedule.json')
    rows = json.loads(overlay[sp] if sp in overlay else open(sp, encoding='utf-8').read())['rows']
    cont = [r for r in rows if str(r.get('tier_printed', '')).lower().startswith('contested')]
    g = gloss.get('contested') or {}
    check("the word 'contested' is defined once in tier_statements; every row printed 'contested' reads as its tier and keeps the printed word, the flag and its scenarios",
          bool(g.get('means')) and bool(cont) and all(r['tier'] == g.get('tier') and r.get('flag') and r.get('scenarios') for r in cont), '%d row(s): %s' % (len(cont), ', '.join(r['id'] for r in cont)))
    # 2. exempt classes
    for cid in ('data.site_bookmarks', 'data.site_tour_stops'):
        c = sc1.classes[cid]
        ms = sc1.members(cid) or []
        void = [m['id'] for m in ms if m['tier_raw'] is not None or m['sources']]
        em = c.get('exempt_members') or {}
        check('%s: exempt with a stated reason, no member carries a tier or a source (the Q02.2 void test)' % cid, bool(c.get('exempt')) and not void, '%d members, %d void' % (len(ms), len(void)))
        check('%s: the member count in the registry equals the count the gate scans' % cid, em.get('total') == len(ms), 'stated %s, scanned %d' % (em.get('total'), len(ms)))
        for s in c.get('shown_in') or []:
            txt = open(os.path.join(root, *s['file'].split('/')), encoding='utf-8').read()
            check('%s: the product says "%s" (%s)' % (cid, s['text'], os.path.basename(s['file'])), s['text'] in txt)
    # 3. tiers the patch gives
    expect = {'env.ephemeris': 'inferred', 'env.weather': None, 'structures.state_schedule': None, 'terrain.ground': 'plausible-procedural', 'data.site_memorials': 'inferred'}
    for cid, t in expect.items():
        ms = sc1.members(cid) or []
        if t:
            check('%s: every member that had no tier now reads %s' % (cid, t), all(m['tier'] is not None for m in ms) and (cid not in ('env.ephemeris', 'terrain.ground', 'data.site_memorials') or all(m['tier'] == t for m in ms)),
                  '%d members, tiers %s' % (len(ms), dict(sorted(__import__('collections').Counter(m['tier'] for m in ms).items(), key=str))))
        else:
            check('%s: no member without a tier the product reads' % cid, all(m['tier'] is not None for m in ms), '%d members' % len(ms))
    mem = sc1.members('data.site_memorials') or []
    check('data.site_memorials: 521 members (512 monuments, 9 stars), all inherit the file tier', len(mem) == 521 and all(m['extra'].get('inherited_tier') for m in mem), '%d members' % len(mem))
    print('RESULT: %s' % ('the seven items read PASS or N/A, nothing else changed' if ok else 'NOT CLEAN'))
    report['clean'] = ok
    if a.json:
        json.dump(report, open(a.json, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
