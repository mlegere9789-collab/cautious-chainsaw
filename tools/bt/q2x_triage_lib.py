"""Shared part of the deterministic triage generators q02_triage.py, q19_triage.py and q23_triage.py (like q456_triage.py).

A gate item that does not pass (FAIL, BLOCKED-INPUT, NOT-RUN) is split into the causes it names: the reasons of its member sidecar (GOVERNANCE/gate_results/evidence/<gate>/*.jsonl) when it
has one, else the `reasons` of its evidence, else its reason text. Every cause fragment is matched by the first rule of its sub-gate (the tables of the three scripts); a fragment no rule
matches is `unclassified` (the tests want zero). An item with several causes is counted once under each of them (and once in the item total); members are counted from the sidecar.
Each cause has a kind: `product` (a defect of the product, its data or a builder that the repository's own records already answer), `record` (a source search or a register entry is owed:
nothing may be invented), `owner` (a decision only the owner takes). Nothing here lowers a gate or picks a default.
Output: GOVERNANCE/horde/Q02-Q19-Q23-TRIAGE.md, one section per gate between markers; each script rewrites its own section and keeps the others."""
import collections, json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GOV = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
RES = os.path.join(GOV, 'gate_results')
BEFORE = os.path.join(GOV, 'horde', 'q02-q19-q23-triage-before.json')
OUT = os.path.join(GOV, 'horde', 'Q02-Q19-Q23-TRIAGE.md')
BAD = ('FAIL', 'BLOCKED-INPUT', 'NOT-RUN')
KINDS = ('product', 'record', 'owner')
PREFIX = re.compile(r'^\d+ of \d+ (?:members fail|members are not flagged|members have neither two independent sources nor a shown flag with an entry for the second source|source ids used by the class are in no Source Manifest): ')


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def _strip_count(s):
    return re.sub(r' \(\d+\)$', '', s.strip())


def fragments(item, root=ROOT):
    """[(fragment text, members)] of one non-passing item. members is the count of members the sidecar or the evidence reasons give for it, or None."""
    ev = item.get('evidence') or {}
    sc = (ev.get('sidecar') or {}).get('path')
    if sc and os.path.isfile(os.path.join(root, *sc.split('/'))):
        by = collections.OrderedDict()
        with open(os.path.join(root, *sc.split('/')), encoding='utf-8') as f:
            for ln in f:
                if ln.strip():
                    r = json.loads(ln)
                    why = r.get('reason') or ('source id in no manifest' if 'source' in r else '')
                    by.setdefault(why, set()).add(str(r.get('id') or r.get('source')))
        if by:
            return [(k, len(v)) for k, v in by.items()]
    rs = ev.get('reasons')
    if isinstance(rs, dict) and rs:
        return [(k, v) for k, v in rs.items()]
    r = item.get('reason') or ''
    r = PREFIX.sub('', r)
    parts = [p for p in re.split(r'(?<=\)); (?=[A-Za-z])', r)] if '; ' in r else [r]
    return [(_strip_count(p), None) for p in parts]


def classify_fragment(rules, check, frag):
    t = re.sub(r'\s+', ' ', frag)
    for chk, rx, cause in rules:
        if chk == check and re.search(rx, t):
            return cause
    return 'unclassified'


def item_causes(rules, item, root=ROOT):
    out = collections.OrderedDict()
    for frag, n in fragments(item, root):
        c = classify_fragment(rules, item['check'], frag)
        out[c] = out.get(c, 0) + (n or 0)
    return out


def kind_of(causes, cause, item_id):
    k = causes[cause]['kind']
    ov = causes[cause].get('kind_by_class') or {}
    for pat, kk in ov.items():
        if re.search(pat, item_id):
            return kk
    return k


def tally(gate, rules, causes, root=ROOT, res=None):
    res = res or load(os.path.join(RES, gate + '.json'))
    rows, items, members = collections.OrderedDict(), collections.OrderedDict(), collections.OrderedDict()
    n_items = 0
    for it in res['items']:
        if it['result'] not in BAD:
            continue
        n_items += 1
        for c, m in item_causes(rules, it, root).items():
            k = '%s|%s|%s|%s' % (it['check'], it['result'], c, kind_of(causes, c, it['id']) if c in causes else '-')
            rows[k] = rows.get(k, 0) + 1
            members[k] = members.get(k, 0) + m
    return {'run_id': res['run_id'], 'counts': res['counts'], 'non_passing_items': n_items, 'rows': rows, 'members': members}


def snapshot_before(gate, rules, causes, extra=None):
    d = load(BEFORE) if os.path.isfile(BEFORE) else {}
    d[gate] = tally(gate, rules, causes)
    if extra:
        d[gate]['extra'] = extra
    with open(BEFORE, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, indent=1, sort_keys=True)
        f.write('\n')


def render(gate, title, now, before, rules, causes, extra_md=''):
    b = before.get(gate)
    L = ['## %s' % title, '',
         '%s before (`%s`): %s; %d non-passing items. Now (`%s`): %s; %d non-passing items.' % (gate, b['run_id'] if b else '-', ', '.join('%s %d' % kv for kv in sorted(b['counts'].items()) if kv[1]) if b else '-',
                                                                                                 b['non_passing_items'] if b else 0, now['run_id'], ', '.join('%s %d' % kv for kv in sorted(now['counts'].items()) if kv[1]), now['non_passing_items']),
         '', 'An item with several causes is counted under each (the "items" columns), so the cause rows add up to more than the item total. "members" is the number of data members the cause names (sidecar rows; blank where the record gives none).', '',
         '### By sub-gate, result, cause and kind', '', '| sub-gate | result | cause | kind | items before | items now | members now |', '|---|---|---|---|---|---|---|']
    order = list(causes) + ['unclassified']
    keys = set(now['rows']) | set((b or {}).get('rows', {}))
    for k in sorted(keys, key=lambda k: (k.split('|')[0], k.split('|')[1], order.index(k.split('|')[2]) if k.split('|')[2] in order else 99, k)):
        chk, res, c, kind = k.split('|')
        L.append('| %s | %s | `%s` | %s | %s | %d | %d |' % (chk, res, c, kind, (b or {}).get('rows', {}).get(k, 0) if b else '-', now['rows'].get(k, 0), now['members'].get(k, 0)))
    L += ['', '### By cause', '', '| cause | kind | items before | items now | what it is | what was done or what is owed |', '|---|---|---|---|---|---|']
    for c, d in causes.items():
        a = sum(v for k, v in now['rows'].items() if k.split('|')[2] == c)
        bb = sum(v for k, v in (b or {}).get('rows', {}).items() if k.split('|')[2] == c)
        if a or bb:
            L.append('| `%s` | %s | %d | %d | %s | %s |' % (c, d['kind'], bb, a, d['meaning'].replace('|', '/'), d['action'].replace('|', '/')))
    un = sum(v for k, v in now['rows'].items() if k.split('|')[2] == 'unclassified')
    L += ['', 'Unclassified causes now: %d.' % un, '']
    if extra_md:
        L += [extra_md, '']
    return '\n'.join(L), un


HEAD = ['# Q02, Q19, Q23 triage: every non-passing item by sub-gate and cause', '',
        'Generated by `python3 -I tools/bt/q02_triage.py`, `q19_triage.py` and `q23_triage.py` (each rewrites its own section) from `GOVERNANCE/gate_results/{Q02,Q19,Q23}.json` and the member sidecars under `gate_results/evidence/`; deterministic, no clock, nothing guessed. '
        'Kinds: **product** = a defect of the product, its data or a builder that the repository\'s own records already answer; **record** = a source search or register entry is owed (nothing may be invented); **owner** = a decision only the owner takes (requests under `horde/requests/`). '
        'The "before" column is the stored tally of the stored results at the start of this work (`horde/q02-q19-q23-triage-before.json`). Nothing was lowered, no tier or source was invented, no default was chosen.', '']


def write_section(gate, text, out=OUT):
    beg, end = '<!-- BEGIN %s -->' % gate, '<!-- END %s -->' % gate
    cur = ''
    if os.path.isfile(out):
        with open(out, encoding='utf-8') as f:
            cur = f.read()
    sec = {}
    for g in ('Q02', 'Q19', 'Q23'):
        m = re.search(re.escape('<!-- BEGIN %s -->' % g) + r'\n(.*?)\n' + re.escape('<!-- END %s -->' % g), cur, re.S)
        if m:
            sec[g] = m.group(1)
    sec[gate] = text.rstrip('\n')
    body = '\n'.join(HEAD) + '\n' + '\n'.join('<!-- BEGIN %s -->\n%s\n<!-- END %s -->\n' % (g, sec[g], g) for g in ('Q02', 'Q19', 'Q23') if g in sec)
    return body


def main(gate, title, rules, causes, argv, extra=None, doc=''):
    import argparse, sys
    ap = argparse.ArgumentParser(description=doc.split('\n')[0])
    ap.add_argument('--snapshot-before', action='store_true')
    ap.add_argument('--check', action='store_true', help='exit 1 if the stored file differs from what the records give now')
    ap.add_argument('--out', default=OUT)
    a = ap.parse_args(argv)
    ex_data = extra() if extra else None
    if a.snapshot_before:
        snapshot_before(gate, rules, causes, ex_data[0] if ex_data else None)
        print('before snapshot written for', gate, BEFORE)
        return 0
    now = tally(gate, rules, causes)
    before = load(BEFORE) if os.path.isfile(BEFORE) else {}
    text, un = render(gate, title, now, before, rules, causes, ex_data[1] if ex_data else '')
    body = write_section(gate, text, a.out)
    if a.check:
        cur = open(a.out, encoding='utf-8').read() if os.path.isfile(a.out) else ''
        if cur != body:
            print('%s is stale: run python3 -I tools/bt/%s_triage.py' % (a.out, gate.lower()))
            return 1
        print('%s section is current; unclassified %d' % (gate, un))
        return 0 if un == 0 else 1
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(body)
    print('triage section %s written: %s; non-passing items %d; unclassified %d' % (gate, a.out, now['non_passing_items'], un))
    return 0 if un == 0 else 1
