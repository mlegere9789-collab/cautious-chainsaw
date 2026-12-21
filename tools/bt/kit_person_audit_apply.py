"""Apply a plan of the person-field audit to one group file and to the record of the gap search (tools/bt/kit_person_audit.py finds and classifies the mentions; this module writes what was read).

Both checkers must exit 0 on a scratch copy (the group file and the record are edited there first, the record through KIT_GAP_RECORD); the files are replaced only if their hashes are still those that were read
(other lanes edit the same files). A plan is JSON: group; line_edits {line id: {key: new value, or null to drop the key}} (an evidence line rewritten in place, e.g. a quote corrected from the scan); corpus {id, files, bytes}; new_lines (ids 'NEW:k', numbered after the file's last id); remove_gaps; gap_edits {gap id: drop_fields, drop_units,
searched_add, note_append, replace}; gap_rewrites {gap id: cards [{ck, rel, s, uid, verdict, reason}], set_aside {rule: n}, note, searched_add, units_with_a_line}; rules {rule id: entry}; record_remove_gaps.

    python3 -I tools/bt/kit_person_audit_apply.py PLAN.json [--dry]
"""
import copy, gzip, hashlib, json, os, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BT = os.path.join(ROOT, 'tools', 'bt')
EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
REC = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-record.json.gz')
sys.path.insert(0, BT)


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def load():
    with gzip.open(REC, 'rt', encoding='utf-8') as f:
        return json.load(f), sha(REC)


def dump(rec, path):
    with gzip.GzipFile(path, 'wb', mtime=0) as fb:
        fb.write((json.dumps(rec, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n').encode('utf-8'))


def edit(fn):
    """fn(rec) edits the record in place; the file is replaced only if its hash is still the one read (three tries)."""
    for _ in range(3):
        rec, h = load()
        fn(rec)
        tmp = REC + '.%d.tmp' % os.getpid()
        dump(rec, tmp)
        if sha(REC) != h:
            os.remove(tmp)
            continue
        os.replace(tmp, REC)
        return True
    return False


def run(group, path, env, extra):
    return subprocess.run([sys.executable, '-I', os.path.join(BT, 'kit_evidence_check.py'), group, '--file', path] + extra, env=env, capture_output=True, text=True, cwd=ROOT)


def main(plan_path, dry=False):
    import kit_gap_search as G1, kit_gap_search2 as G2
    plan = json.load(open(plan_path, encoding='utf-8'))
    group = plan['group']
    gpath = os.path.join(EV, group + '.jsonl')
    scratch = os.path.join(os.path.dirname(os.path.abspath(plan_path)), 'scratch-' + group)
    os.makedirs(scratch, exist_ok=True)
    corpus = plan.get('corpus')
    for attempt in range(3):
        base = sha(gpath)
        raw = [x.rstrip('\n') for x in open(gpath, encoding='utf-8') if x.strip()]
        objs = [json.loads(x) for x in raw]
        nums = [int(o['id'].split(':')[1]) for o in objs if isinstance(o.get('id'), str) and o['id'].startswith(group + ':')]
        mx = max(nums)
        mp, news = {}, []
        for o in plan.get('new_lines', []):
            k = o.get('id')
            if isinstance(k, str) and k.startswith('NEW:'):
                mp[k] = '%s:%04d' % (group, mx + 1 + len(mp))
                o = dict(o, id=mp[k])
            news.append(o)

        def sub(x):
            if isinstance(x, str):
                for k, v in mp.items():
                    x = x.replace('{' + k + '}', v.split(':')[1])
                return x
            if isinstance(x, list):
                return [sub(y) for y in x]
            if isinstance(x, dict):
                return {a: sub(b) for a, b in x.items()}
            return x
        news = [sub(o) for o in news]
        remove = set(plan.get('remove_gaps', []))
        rec_ops = {'gaps': {}, 'passages': {}, 'sigs': {}}
        out = []
        for o, r in zip(objs, raw):
            gid = o.get('id')
            if gid in remove:
                continue
            ge = plan.get('gap_edits', {}).get(gid)
            gw = plan.get('gap_rewrites', {}).get(gid)
            le = plan.get('line_edits', {}).get(gid)
            if le:
                o = copy.deepcopy(o)
                for k, v in sub(le).items():
                    if v is None:
                        o.pop(k, None)
                    else:
                        o[k] = v
                out.append(json.dumps(o, ensure_ascii=False, separators=(',', ':')))
                continue
            if not ge and not gw:
                out.append(r)
                continue
            o = copy.deepcopy(o)
            if ge:
                if ge.get('drop_fields'):
                    fl = o.get('fields') if o.get('fields') is not None else [o.get('field')]
                    fl = [f for f in fl if f not in ge['drop_fields']]
                    if o.get('fields') is not None:
                        o['fields'] = fl
                    else:
                        o['field'] = fl[0]
                if ge.get('drop_units'):
                    ul = o.get('unit_ids') if o.get('unit_ids') is not None else [o.get('unit_id')]
                    ul = [u for u in ul if u not in ge['drop_units']]
                    if o.get('unit_ids') is not None:
                        o['unit_ids'] = ul
                    else:
                        o['unit_id'] = ul[0]
                if ge.get('searched_add'):
                    o['searched'] = list(o.get('searched') or []) + sub(ge['searched_add'])
                if ge.get('note_append'):
                    o['note'] = (o.get('note') or '').rstrip() + ' ' + sub(ge['note_append'])
                if ge.get('replace'):
                    o.update(sub(ge['replace']))
            if gw:
                if gw.get('searched_add'):
                    o['searched'] = list(o.get('searched') or []) + sub(gw['searched_add'])
                if gw.get('note') is not None:
                    o['note'] = sub(gw['note'])
                if gw.get('note_append'):
                    o['note'] = (o.get('note') or '').rstrip() + ' ' + sub(gw['note_append'])
            units_ = G1.all_units()
            keep_ = G1.gap_units(o)
            sc = dict(o.get('scope') or {})
            if corpus:
                sc['index'] = corpus['id']
                sc['sources'] = 'all held texts (%d files, %s bytes)' % (corpus['files'], format(corpus['bytes'], ','))
            sc['unit_terms'] = sorted({t for u in keep_ for t in G1.unit_term_list(units_.get(u) or {}, units_)})
            sc['field_terms'] = G1.field_regex(o)
            sc['sig'] = G1.gap_sig(o)
            sc.setdefault('parent_level', 0)
            if gw:
                cks = {}
                for c in gw['cards']:
                    key = '%s|%s' % (c['uid'], c['ck'])
                    cks[key] = {'source': c['rel'], 'offset': c['s'], 'unit_id': c['uid'], 'verdict': c['verdict'], 'reason': c.get('reason') or ''}
                sa = {k: v for k, v in gw.get('set_aside', {}).items() if v}
                cand = len(cks) + sum(sa.values())
                sc['passages'] = cand
                psig = G2.gap_sig2(o, sc['index'])
                sc['precision'] = {'engine': G2.ENGINE, 'index': sc['index'], 'sig': psig, 'candidates': cand, 'read': len(cks), 'set_aside': sa}
                rec_ops['gaps'][gid] = {'sig': psig, 'candidates': cand, 'read': len(cks), 'set_aside': sa, 'passages': sorted(cks), 'units_searched': keep_, 'units_with_a_line': sorted(set(gw.get('units_with_a_line', [])))}
                rec_ops['passages'].update(cks)
            elif isinstance(sc.get('precision'), dict):
                pr = dict(sc['precision'])
                pr['sig'] = G2.gap_sig2(o, pr['index'])
                sc['precision'] = pr
                rec_ops['sigs'][gid] = pr['sig']
            o['scope'] = sc
            out.append(json.dumps(o, ensure_ascii=False, separators=(',', ':')))
        out += [json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in news]
        data = ''.join(x + '\n' for x in out).encode('utf-8')
        sp = os.path.join(scratch, group + '.jsonl')
        open(sp, 'wb').write(data)

        def edit_record(rec):
            P = rec['precision']
            if corpus:
                P.setdefault('corpora', {})[corpus['id']] = {'files': corpus['files'], 'bytes': corpus['bytes']}
            for rid, ent in plan.get('rules', {}).items():
                P['rules'][rid] = ent
            P['passages'].update(rec_ops['passages'])
            for gid_, ent in rec_ops['gaps'].items():
                P['gaps'][gid_] = ent
            for gid_, sg in rec_ops['sigs'].items():
                if gid_ in P['gaps']:
                    P['gaps'][gid_]['sig'] = sg
            for gid_ in plan.get('record_remove_gaps', []):
                P['gaps'].pop(gid_, None)
        rec_, _h = load()
        edit_record(rec_)
        rs = os.path.join(scratch, 'record.json.gz')
        dump(rec_, rs)
        env = dict(os.environ, KIT_GAP_RECORD=rs)
        ok = True
        for extra in (['--coverage', '--require-complete'], ['--strict']):
            r = run(group, sp, env, extra)
            print(group, extra, 'exit', r.returncode)
            if r.returncode != 0:
                print('\n'.join(l for l in r.stdout.splitlines() if not l.startswith('  warn'))[-5000:], r.stderr[-1500:])
                ok = False
        if not ok:
            return 1
        if dry:
            print('dry run ok; new lines', [o['id'] for o in news], 'rewritten gaps', sorted(rec_ops['gaps']))
            return 0
        tmp = gpath + '.%d.tmp' % os.getpid()
        open(tmp, 'wb').write(data)
        if sha(gpath) != base:
            os.remove(tmp)
            print('file changed meanwhile; again')
            continue
        os.replace(tmp, gpath)
        print('applied', group, 'new lines', [o['id'] for o in news], 'removed gaps', sorted(remove))
        okr = edit(edit_record)
        print('record', okr)
        return 0
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], '--dry' in sys.argv))
