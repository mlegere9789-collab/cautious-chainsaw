"""FP5 probe lane: shared loader for the family scripts tools/bt/fp5_probe_<family>.py (every line of the 26 groups; text of notes and waivers)."""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

def groups():
    return sorted(os.path.basename(f)[:-6] for f in glob.glob(os.path.join(K.EV, '*.jsonl')) if not os.path.basename(f).startswith('examples'))

def lines(types=('evidence',)):
    """yield (group, lineno, obj) for every line of the 26 groups"""
    for g in groups():
        with open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8') as f:
            for n, l in enumerate(f, 1):
                l = l.strip()
                if l:
                    o = json.loads(l)
                    if types is None or o.get('type') in types:
                        yield g, n, o

def texts(o):
    """[(where, text)] of every free-text member that can carry a claim: note, value.note/detail/statement/exchange/place, distinct_basis, waive_*, waive_rules values, anchor notes, image_read notes"""
    out = []
    def add(w, t):
        if isinstance(t, str) and t:
            out.append((w, t))
    add('note', o.get('note'))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'exchange', 'place', 'scope'):
        add('value.' + k, v.get(k))
    for k, t in o.items():
        if k.startswith('waive') or k in ('distinct_basis', 'as_of_basis', 'gap_note', 'reason', 'basis_note', 'searched', 'result'):
            if isinstance(t, str):
                add(k, t)
            elif isinstance(t, dict):
                for kk, tt in t.items():
                    add('%s.%s' % (k, kk), tt if isinstance(tt, str) else json.dumps(tt))
    ir = o.get('image_read')
    if isinstance(ir, list):
        for i, r in enumerate(ir):
            if isinstance(r, dict):
                add('image_read[%d].note' % i, r.get('note'))
    return out

def alltext(o):
    return ' '.join(t for _w, t in texts(o))

_SRC = {}
_DECL = {}
def declared():
    """{source id: record} of the source lines of the 26 groups (a source that is declared by a group and is not in the registry)"""
    if not _DECL:
        for g, n, o in lines(('source',)):
            _DECL[o['id']] = o
    return _DECL

def source(o):
    sid = o.get('source_id')
    if sid in _SRC:
        return _SRC[sid]
    try:
        _SRC[sid] = K.get_source(sid, declared())
    except Exception:
        _SRC[sid] = None
    return _SRC[sid]


def page_text(src, page):
    """the text layer of the printed page of an Official Records source ('' when the page is not in the leaf map)"""
    if src.kind != 'or27' or not src.leafmap:
        return ''
    lv = src.leafmap.rec['leaves']
    out = []
    for i, (leaf, start, pg) in enumerate(lv):
        if pg == page:
            end = lv[i + 1][1] if i + 1 < len(lv) else len(src.raw)
            out.append(src.raw[start:end])
    return '\n'.join(out)


_RAW = {}
def raw_text(o):
    """the text of the source of a line, read from its file without the offset maps of kit_evidence_lib.Source (a few raw texts are kept: the maps of a large volume hold gigabytes)"""
    sid = o.get('source_id')
    if sid in _RAW:
        return _RAW[sid]
    rec = K.registry().get(sid) or declared().get(sid)
    if not rec:
        return None
    p = os.path.join(K.ROOT, rec['local_path'])
    if not os.path.exists(p):
        return None
    if len(_RAW) >= 3:
        _RAW.pop(next(iter(_RAW)))
    with open(p, encoding='utf-8', newline='') as f:
        _RAW[sid] = f.read()
    return _RAW[sid]
