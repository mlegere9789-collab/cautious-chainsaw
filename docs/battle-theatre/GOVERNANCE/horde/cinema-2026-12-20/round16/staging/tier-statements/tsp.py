"""Edit engine of the staged patch (DEC-CIN16-TIER-1): plans the edits of a patch spec against a repository root without writing anything.
Used by apply_tier_statements.py (writes after --apply) and verify_q232.py (reads the planned text in memory, writes nothing).
Edit kinds: `raw` (exact text, found exactly once; already applied when the new text is there and the old is not) and `json` (ops on a parsed file written back in the file's own format;
the file must serialise back to itself byte for byte before an op is applied, so nothing but the ops changes)."""
import json
import os


class PatchError(Exception):
    pass


def load_spec(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def read(root, rel):
    p = os.path.join(root, *rel.split('/'))
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


def dump(obj, fmt):
    if fmt.get('compact'):
        s = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    else:
        s = json.dumps(obj, ensure_ascii=False, indent=fmt.get('indent', 1))
    return s + ('\n' if fmt.get('trailing_newline') else '')


def _select(node, step):
    if isinstance(step, dict) and 'class' in step:
        for c in node:
            if c.get('id') == step['class']:
                return c
        raise PatchError('no class %s' % step['class'])
    return node[step]


def _set(doc, path, value, after=None):
    """Plain dict path (no class selector). True when the document changed."""
    node = doc
    for step in path[:-1]:
        node = node.setdefault(step, {})
    key = path[-1]
    if key in node and node[key] == value:
        return False
    if after and after in node and key not in node:
        items = list(node.items())
        node.clear()
        for k, v in items:
            node[k] = v
            if k == after:
                node[key] = value
    else:
        node[key] = value
    return True


def apply_json(text, edit):
    fmt = edit['format']
    doc = json.loads(text)
    if dump(doc, fmt) != text:
        raise PatchError('%s does not serialise back to itself with format %s: refusing to rewrite it' % (edit['file'], fmt))
    changed = False
    for op in edit['ops']:
        if op['op'] != 'set':
            raise PatchError('unknown op %r' % op['op'])
        path = op['path']
        # a path may start with a class selector: resolve it inside doc['classes']
        if isinstance(path[0], dict):
            target = _select(doc['classes'], path[0])
            sub = path[1:]
            node = target
            for step in sub[:-1]:
                node = node.setdefault(step, {})
            key = sub[-1]
            if key in node and node[key] == op['value']:
                continue
            node[key] = op['value']
            changed = True
        else:
            if _set(doc, path, op['value'], op.get('after')):
                changed = True
    return dump(doc, fmt) if changed else text


def plan(root, spec, groups=None):
    """-> list of dicts {id, group, file, status: 'apply'|'already'|'error', detail, old, new} in spec order; later edits of a file see the text the earlier ones planned."""
    texts, out = {}, []
    for e in spec['edits']:
        if groups and e['group'] not in groups:
            continue
        rec = {'id': e['id'], 'group': e['group'], 'file': e['file'], 'why': e.get('why', '')}
        try:
            cur = texts[e['file']] if e['file'] in texts else read(root, e['file'])
            rec['old'] = cur
            if e['kind'] == 'raw':
                find, repl = e['find'], e['replace']
                if cur.count('\r\n') and cur.count('\r\n') == cur.count('\n'):          # a file written with CRLF throughout (the weather, schedule and terrain files): the edit keeps it
                    find, repl = find.replace('\n', '\r\n'), repl.replace('\n', '\r\n')
                n_old, n_new = cur.count(find), cur.count(repl)
                if n_new >= 1:                      # checked first: a new text that contains the old one (an insertion) must not be applied twice
                    new, rec['status'] = cur, 'already'
                elif n_old == 1:
                    new = cur.replace(find, repl, 1)
                    rec['status'] = 'apply'
                else:
                    raise PatchError('the text to replace was found %d times (need exactly 1)' % n_old)
            elif e['kind'] == 'json':
                new = apply_json(cur, e)
                rec['status'] = 'apply' if new != cur else 'already'
            else:
                raise PatchError('unknown kind %r' % e['kind'])
            rec['new'] = new
            texts[e['file']] = new
        except (PatchError, OSError, ValueError) as ex:
            rec['status'], rec['detail'], rec['new'] = 'error', str(ex), rec.get('old')
        out.append(rec)
    return out


def final_texts(plans):
    """file -> (old text as first read, final planned text)."""
    first, last = {}, {}
    for p in plans:
        if p['status'] == 'error':
            continue
        first.setdefault(p['file'], p['old'])
        last[p['file']] = p['new']
    return {f: (first[f], last[f]) for f in last}
