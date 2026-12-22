"""Probe of the kit evidence for lines whose unit the quote and the anchors do not support (the us-11c:0203 / us-11c:0175 pattern: a monument inscription or a list heading of another regiment filed
under its neighbour in the volume). Every hit is a line to READ against the source; the probe lists, it does not decide.

    python3 -I tools/bt/kit_wrongunit_probe.py [--json OUT] [--group G ...]

Three probes over the evidence lines of the groups:
  FRAME     a line whose quote stands within 4,000 characters after a monument caption '(Front', '(Left Side', '(INSCRIPTIONS' of a state volume: the text of the caption (160 characters) is compared with the
            unit: the number of the unit (as digits or words) must be printed in it. An inscription of a regiment stands at the end of the section before its own heading in the New York volumes, so a line
            filed under the section of the neighbour carries the neighbour's inscription. A caption damaged by the text layer prints no number: it is a hit, to be read.
  DESIG     the quote and the anchors print the designation (number and state) of other regiments and not that of the line's unit: a table row whose label the text layer damaged, a list, an alias; read.
  SAMEFIG   two lines of different units (different parents) cite the same source at the same offset (within 150 characters), or within 600 for a figure field, with the same figures in the same field:
            one regiment's statement filed under two units.
The probe's recall on the case that motivated it (the inscription of the 57th New York filed under the 54th) is a test (tests/governance/test_kit_wrongunit_probe.py).
"""
import argparse, collections, gc, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_gap_search as G1
import kit_gap_search2 as G2

FIGURE_FIELDS = ('strength', 'casualties', 'horses', 'guns', 'ammunition', 'detachment')
CAPTION = re.compile(r'[\(\{\[]\s*(?:INSCRIPTIONS?|Front|Frottt|FRONT|Right Side|Left Side|Reverse)\b', re.I)
FRONT_ONLY = re.compile(r'[\(\{\[]\s*(?:Front|Frottt|FRONT|Right Side|Left Side)\b', re.I)
NUMWORDS = None


def unit_numbers(sp):
    return {d[0] for d in (sp.get('desig') or [])}


def ulist(o):
    if o.get('unit_ids'):
        return list(o['unit_ids'])
    return [o['unit_id']] if o.get('unit_id') else []


def load_lines(groups=None, evdir=None):
    evdir = evdir or K.EV
    out = []
    for fn in sorted(os.listdir(evdir)):
        if not fn.endswith('.jsonl') or fn == 'examples.jsonl' or (groups and fn[:-6] not in groups):
            continue
        with open(os.path.join(evdir, fn), encoding='utf-8') as f:
            for raw in f:
                if raw.strip():
                    o = json.loads(raw)
                    if o.get('type') == 'evidence':
                        out.append((fn[:-6], o))
    return out


def declared_sources(evdir=None):
    evdir = evdir or K.EV
    d = {}
    for fn in sorted(os.listdir(evdir)):
        if fn.endswith('.jsonl') and fn != 'examples.jsonl':
            with open(os.path.join(evdir, fn), encoding='utf-8') as f:
                for raw in f:
                    if raw.strip() and '"type":"source"' in raw.replace(' ', ''):
                        o = json.loads(raw)
                        if o.get('type') == 'source':
                            d.setdefault(o['id'], o)
    return d


def figures(v):
    out = []

    def w(x, k=None):
        if isinstance(x, bool):
            return
        if isinstance(x, (int, float)):
            if k != 'order':
                out.append(x)
        elif isinstance(x, dict):
            for a, b in sorted(x.items()):
                w(b, a)
        elif isinstance(x, list):
            for b in x:
                w(b, k)
    w(v)
    return tuple(out)


def samefig(lines_, units):
    """[(id a, id b, field, offsets)] lines of different units (different parents) that file the same figures from the same place."""
    rows = []
    for g, o in lines_:
        if o.get('source_id') and o.get('offset') is not None and o.get('field') in FIGURE_FIELDS:
            for uid in ulist(o):
                if uid in units:
                    rows.append((o['source_id'], o['field'], o['offset'], figures(o.get('value')), uid, o['id'], (o.get('quote') or '')))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    hits = []
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if b[0] != a[0] or b[1] != a[1] or b[2] - a[2] > 600:
                break
            if a[4] == b[4] or a[3] != b[3] or len(a[3]) < 2:
                continue
            if units[a[4]].get('parent') == units[b[4]].get('parent'):
                continue
            if a[2] == b[2] and a[6] == b[6] and len(a[6]) < 40:
                pass
            hits.append((a[5], b[5], a[1], (a[2], b[2]), a[3][:6]))
    return hits


def desig_conflict(lines_, units, spec):
    hits = []
    for g, o in lines_:
        text = ' | '.join([o.get('quote') or ''] + [a.get('text') or '' for a in (o.get('anchor') or [])])
        ds = [(d[0], d[1]) for d in G2.scan_designations(text)]
        if not ds:
            continue
        for uid in ulist(o):
            if uid not in units:
                continue
            sp = spec(uid)
            own = set(map(tuple, sp.get('desig') or []))
            if own and not any(d in own for d in ds) and any(d not in own for d in ds):
                hits.append((o['id'], uid, o.get('field'), ds[:4]))
    return hits


def frame(lines_, units, spec, declared):
    """Lines whose quote lies within 4,000 characters after a monument caption: the caption must print the unit's number."""
    bysrc = collections.defaultdict(list)
    for g, o in lines_:
        if o.get('source_id') and o.get('offset') is not None:
            bysrc[o['source_id']].append(o)
    hits = []
    for sid, items in bysrc.items():
        try:
            s = K.get_source(sid, declared)
        except Exception:
            continue
        if s.kind not in ('statevol', 'plain'):
            K._SRC.pop(sid, None)
            continue
        raw = s.raw
        for o in items:
            off = o['offset']
            seg = raw[max(0, off - 4000):off]
            ms = [m for m in CAPTION.finditer(seg)]
            if not ms:
                continue
            fr = [m for m in FRONT_ONLY.finditer(seg)]
            m = (fr or ms)[-1]
            cap = re.sub(r'\s+', ' ', seg[m.start():m.start() + 160])
            digs = {int(x) for x in re.findall(r'\d{1,3}', re.sub(r'(?<=\d)[,.](?=\d)', '', cap))} | {d[0] for d in G2.scan_designations(cap)}
            for uid in ulist(o):
                if uid not in units:
                    continue
                nums = unit_numbers(spec(uid))
                if nums and not (nums & digs):
                    hits.append((o['id'], uid, o.get('field'), cap))
        K._SRC.pop(sid, None)
        del raw, s
        gc.collect()
    return hits


def run(groups=None):
    import kit_gap_search_cs as C
    union_spec = G2.unit_spec
    C.install()
    units = G1.all_units()

    def spec(uid):
        return C.cs_unit_spec(uid, units) if (uid.startswith('cs-') or uid.startswith('CS.')) else union_spec(uid, units)
    L = load_lines(groups)
    dec = declared_sources()
    return {'lines': len(L), 'FRAME': frame(L, units, spec, dec), 'DESIG': desig_conflict(L, units, spec), 'SAMEFIG': samefig(L, units)}


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--json')
    ap.add_argument('--group', action='append')
    a = ap.parse_args(argv)
    res = run(a.group)
    print('lines', res['lines'], {k: len(v) for k, v in res.items() if k != 'lines'})
    for k in ('FRAME', 'DESIG', 'SAMEFIG'):
        for h in res[k]:
            print(k, *[str(x)[:140] for x in h])
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(res, f, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
