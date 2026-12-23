"""FP6 probe lane: atomic edit of single evidence lines by id (the other lanes edit the same files: the file is re-read right before every write and only the lines of the given ids change; every other line keeps its bytes).
    import fp6_edit as E
    E.update({'cs-heth:0056': lambda o: o.update(note=o['note'].replace(OLD, NEW))})
A line keeps the separators of its own style (', ' / ': ' or compact). The edit refuses an id listed in fp6/fix/IDS-E*.json."""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

FIX = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'fp6', 'fix')


def other_lane_ids():
    ids = set()
    for f in glob.glob(os.path.join(FIX, 'IDS-E*.json')):
        with open(f, encoding='utf-8') as fh:
            d = json.load(fh)
        for k in ('confirmed_defect_ids', 'confirmed_borderline_ids', 'unreadable_ids'):
            ids |= set(d.get(k) or [])
    return ids


def _dump(o, spaced):
    if spaced:
        return json.dumps(o, ensure_ascii=False)
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'))


def update(fns, allow_other=False):
    """fns: {id: callable(obj) mutating the object in place (return value ignored)}. Returns the list of ids changed."""
    skip = other_lane_ids()
    by_group = {}
    for i in fns:
        if i in skip and not allow_other:
            raise SystemExit('refused: %s belongs to another lane (fp6/fix/IDS-E*.json)' % i)
        by_group.setdefault(i.split(':')[0], []).append(i)
    changed = []
    for g, ids in by_group.items():
        path = os.path.join(K.EV, g + '.jsonl')
        with open(path, encoding='utf-8', newline='') as f:
            raw = f.read()
        lines = raw.split('\n')
        want = set(ids)
        for n, l in enumerate(lines):
            if not l.strip():
                continue
            m = re.match(r'^\{"type":\s*"[a-z]+",\s*"id":\s*"([^"]+)"', l)
            lid = m.group(1) if m else None
            if lid is None or lid not in want:
                continue
            o = json.loads(l)
            before = json.dumps(o, sort_keys=True, ensure_ascii=False)
            spaced = bool(re.match(r'^\{"type": ', l))
            fns[lid](o)
            if json.dumps(o, sort_keys=True, ensure_ascii=False) != before:
                lines[n] = _dump(o, spaced)
                changed.append(lid)
            want.discard(lid)
        if want:
            raise SystemExit('ids not found in %s: %s' % (g, sorted(want)))
        tmp = path + '.fp6p.%d.tmp' % os.getpid()
        with open(tmp, 'w', encoding='utf-8', newline='') as f:
            f.write('\n'.join(lines))
        os.replace(tmp, path)
    return changed


def replace_in_note(old, new, field='note', count=1):
    """callable for update(): replaces `old` by `new` in o[field] (must occur exactly `count` times)"""
    def fn(o):
        t = o.get(field)
        if not isinstance(t, str) or t.count(old) != count:
            raise SystemExit('%s: %r occurs %s times in %s' % (o.get('id'), old[:60], t.count(old) if isinstance(t, str) else None, field))
        o[field] = t.replace(old, new)
    return fn
