"""Files the 26 register entries EG-TL-<row> that the product's timeline card links to (app/src/data.mjs `loadTimeline`: `register: EG-TL-<row id>` when the register index holds that id)
for the open-gap rows that had no such entry (Q23.8 review R2 of 08f1c051).

    python3 -I tools/bt/register_timeline_gaps.py [--check] [--record PATH]

Reads: register_timeline_gaps_data.py (per row: what is missing, what the product shows, tier, the reading of the search hits, leads), timeline_seed.jsonl and timeline_windows.jsonl
(the printed row), timeline_corrections/*.jsonl (the earlier searches and the verdict of the row), app/data/timeline-overlay.json (what the card shows), and the search record of
tools/bt/timeline_gap_search.py (GOVERNANCE/horde/egtl/search_record.json).
Writes, for each of the 26 rows and only for them: register/EG-TL-<row>.md, register/search_logs/EG-TL-<row>.json (GATE-SPEC 1.4: {source_id, locator, date_searched, result, note}) and the entry in
register_index.json (appended or replaced by id; every other entry of the index is left byte for byte as it is). Idempotent; `--check` exits 1 when a file differs from what this tool writes.
A closing source is never applied here: a lead is recorded in the entry for the verification lane, and no timeline row changes tier."""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from register_timeline_gaps_data import ROWS, DATE, ROW_ORDER  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
REC_DEFAULT = os.path.join(G, 'horde', 'egtl', 'search_record.json')
STATUS_ROWS = ('seeded_unverified',)


def jl(p):
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]


def printed_row(seed, win):
    """The words of the row as the card prints them (app/src/data.mjs loadTimeline): the time, the text before the tier cell, the notes after it."""
    cells = (seed.get('text_raw') or '').split(' | ')
    head = cells.pop(0)
    while cells and head.count('(') > head.count(')'):
        head += ' ' + cells.pop(0)
    ti = next((i for i, c in enumerate(cells) if c.strip().lower() == win['tier']), -1)
    what, after = (cells[:ti], cells[ti + 1:]) if ti >= 0 else (cells, [])
    tidy = lambda xs: re.sub(r'\s+', ' ', ' '.join(xs)).replace('\ufffd', "'").strip()
    return head, tidy(what), tidy(after)


def short_hits(d, n=6):
    items = sorted(d['by_source'].items(), key=lambda kv: (-kv[1], kv[0]))
    return '; '.join('%s %d' % (k.split('|', 1)[1].replace('tmp/library/', ''), v) for k, v in items[:n]) + (' (and %d more sources)' % (len(items) - n) if len(items) > n else '')


def search_text(row, rec, corr):
    """The 'Evidence searched' field: this filing's search (from the record), the reading of it, then the earlier searches of the timeline shard."""
    R = ROWS[row]
    out = ['Search made %s for this entry (tools/bt/timeline_gap_search.py; record GOVERNANCE/horde/egtl/search_record.json; dated log register/search_logs/EG-TL-%s.json). Text of tmp/library (%d files: Official Records vol. 27 parts 1 to 3, state volumes, Battles and Leaders, town, medical and National Park Service texts, %s newspaper pages, rosters) and the claim ledger, position ledgers and kit evidence, whitespace collapsed, case-insensitive regex; a hit is the anchor with every near term inside the window (characters each side).'
           % (DATE, row, rec['n_files'], '{:,}'.format(rec['corpus'].get('newspaper pages (Chronicling America, tmp/library/web/ca)', {}).get('files', 0)))]
    for s in rec['specs'][row]:
        d = rec['results'][row][s['id']]
        total = sum(d['by_source'].values())
        near = (' with ' + ' and '.join('/%s/' % n for n in s['near']) + ' within %d characters' % s['window']) if s['near'] else ''
        res = ('%d hit(s) in %d source(s): %s' % (total, len(d['by_source']), short_hits(d))) if total else '0 hits in any source'
        out.append('(%s) %s: /%s/%s: %s. Read: %s' % (s['id'], s['what'], s['anchor'], near, res, R['read'][s['id']]))
    out.append('Result of the filing: ' + R['result'])
    if R.get('leads'):
        out.append('LEAD(S) FOR THE VERIFICATION LANE (the timeline row and its tier are not changed here; each quotation was re-found in the text by this tool): ' + ' '.join(lead_text(l) for l in R['leads']))
    out.append('Earlier searches (timeline shard, %s, field `searched` of id %s): %s' % (corr['_file'], row, corr_summary(corr)))
    return ' || '.join(out)


_TEXT_CACHE = {}


def lead_check(l):
    """Re-finds the quotation of a lead in the whitespace-collapsed text of its file; returns (offset, sha256 of the file bytes). Raises when the quotation is not there: a lead is never written from memory."""
    import hashlib
    p = os.path.join(ROOT, l['path'])
    if p not in _TEXT_CACHE:
        b = open(p, 'rb').read()
        _TEXT_CACHE[p] = (re.sub(r'\s+', ' ', b.decode('utf-8', 'replace')), hashlib.sha256(b).hexdigest())
    t, sha = _TEXT_CACHE[p]
    q = re.sub(r'\s+', ' ', l['quote']).strip()
    off = t.find(q)
    if off < 0 or t.count(q) < 1:
        raise SystemExit('lead quotation not found in %s: %r' % (l['path'], q[:80]))
    return off, sha, t.count(q)


def lead_text(l):
    off, sha, n = lead_check(l)
    return '[%s; %s; offset %d in the whitespace-collapsed text, file sha256 %s%s] "%s" What it says: %s Why it does not close the row: %s' % (l['source'], l['path'], off, sha[:16], '' if n == 1 else '; the quotation occurs %d times, first offset given' % n, re.sub(r'\s+', ' ', l['quote']).strip(), l['says'], l['limit'])


def corr_summary(c):
    ss = c.get('searched') or []
    parts = []
    for s in ss:
        if isinstance(s, dict):
            nm = (' near /%s/' % s['near']) if s.get('near') else ''
            parts.append('[%s] /%s/%s -> %s hit(s) (%s)' % (s.get('scope'), s.get('pattern'), nm, s.get('hits'), s.get('what')))
        else:
            t = re.sub(r'\s+', ' ', str(s))
            parts.append(t if len(t) <= 420 else t[:417] + '...')
    return ('; '.join(parts) if parts else 'no search recorded in the row-level record beyond its citations') + ' (full text in %s)' % c['_file']


def build(row, rec, seed, win, corr, overlay):
    R = ROWS[row]
    head, what, notes = printed_row(seed, win)
    aud = (overlay.get(row) or {}).get('audit')
    upd = (overlay.get(row) or {}).get('updates') or []
    cc = corr.get('corrected_claim') or {}
    weak = ' and the weak-source flag' if seed.get('weak_source_flag') else ''
    shows = ('The Events card of %s (Views, Events, "Selected event"): the row as the plan prints it (time "%s"), the plan\'s own tier pill (%s), ' % (row, head, win['tier'])
             + ('the pill "Audit tier: Open gap" with the note "%s" and the sentence that the audit tier is %s against the plan\'s %s, ' % (aud['note'], aud['tier'], aud['seed']) if aud else
                'NO audit-tier pill (the overlay data data/timeline-overlay.json holds no audit record for this row, because its row record has no tier_change and the builder tools/build_timeline_overlay.mjs reads only that: the card shows the plan\'s tier %s alone; recorded here so the gap is not concealed, and reported for the overlay builder), ' % win['tier'])
             + 'the pill "Seeded, unverified" (status %s), "Plan page %s"%s, and the button "Open the evidence-gap entry" that opens this entry' % (seed.get('status'), seed.get('page'), weak)
             + ('; the conflict readings that bear on the row: ' + '; '.join('%s (%s): %s' % (u['conflict'], u['tier'], u['label']) for u in upd) + ' (selectable in Sources, no default chosen)' if upd else '') + '. ' + R['shows'])
    marking = (shows.strip() + ' ' + R['marking']).strip()
    desc = ('Timeline row %s (plan p.%s, seed tier %s, correction-record tier %s, verdict %s). Printed: time "%s"; "%s"%s. THE GAP: %s'
            % (row, seed.get('page'), seed['tier'], cc.get('tier'), corr.get('verdict'), head, what, (' Notes: ' + notes) if notes else '', R['gap']))
    why = R['why']
    related = R['related']
    rec_text = R['recon']
    e = {'id': 'EG-TL-' + row, 'title': 'Timeline open gap %s: %s' % (row, R['short']), 'rids': R['rids'], 'cat': R['cat'], 'desc': desc, 'why': why,
         'searched': search_text(row, rec, corr), 'subst': R['subst'], 'recon': rec_text, 'tier': R['tier'], 'competing': R['competing'],
         'marking': marking, 'impact': R['impact'], 'owner_q': R['owner_q'], 'rec': R['rec'] + ' Related register entries: ' + ', '.join(related) + '.',
         'status': 'open', 'rows': [row]}
    return e


MD_ROWS = [('ID', 'id'), ('Requirement IDs', 'rids'), ('Category', 'cat'), ('Description', 'desc'), ('Why literal 100% is not possible or blocked', 'why'), ('Evidence searched', 'searched'),
           ('Autonomous substitute applied', 'subst'), ('Strongest evidence-based reconstruction', 'recon'), ('Confidence tier', 'tier'), ('Competing values', 'competing'), ('Product marking', 'marking'),
           ('Visual and audio impact', 'impact'), ('Review status', None), ('Owner decision requested', 'owner_q'), ('Agent recommendation', 'rec'), ('Status', 'status'), ('Owner decision and date', None)]


def md(e):
    # the layout of the generated entries of seed_register.py (16 fields and the owner-decision line), so that seed_register.py adopts the file unchanged if it is ever re-run
    lines = ['# %s: %s' % (e['id'], e['title']), '', '| Field | Content |', '|---|---|']
    for k, f in MD_ROWS:
        if k == 'Review status':
            v = 'internal review only (DEC-006: no public review label)'
        elif k == 'Owner decision and date':
            v = '(filled only from the Decision Log)'
        else:
            v = e[f]
            v = ', '.join(v) if isinstance(v, list) else v
        lines.append('| %s | %s |' % (k, str(v).replace('\n', ' ')))
    return '\n'.join(lines) + '\n'


def log_rows(row, rec):
    """GATE-SPEC 1.4 search log: one row per search and source with hits (found) and, for a search with no hit, one negative row per group of texts searched."""
    out = []
    groups = rec['corpus']
    for s in rec['specs'][row]:
        d = rec['results'][row][s['id']]
        near = (' with /' + '/ and /'.join(s['near']) + '/ within %d characters' % s['window']) if s['near'] else ''
        loc = 'local texts of tmp/library and the structured ledgers, whitespace-collapsed, case-insensitive regex /%s/%s, for %s (tools/bt/timeline_gap_search.py, search %s of %s)' % (s['anchor'], near, s['what'], s['id'], row)
        by_group = {}
        for key, n in d['by_source'].items():
            g, lab = key.split('|', 1)
            by_group.setdefault(g, []).append((lab, n))
        for g, items in sorted(by_group.items()):
            for lab, n in sorted(items, key=lambda x: (-x[1], x[0])):
                ex = (d['excerpts'].get('%s|%s' % (g, lab)) or [None])[0]
                words = ' '.join(ex['excerpt'][EXC_LEAD:].split()[:14]) if ex else None
                out.append({'source_id': lab, 'locator': loc, 'date_searched': DATE, 'result': 'found',
                            'note': '%d hit(s)%s. The hit is a word match; whether the passage supports the claim of the row is stated in the entry (field Evidence searched), not here.' % (n, ('; first extract: "%s"' % words) if words else '')})
        for g, info in sorted(groups.items()):
            if g not in by_group:
                out.append({'source_id': g, 'locator': loc, 'date_searched': DATE, 'result': 'negative', 'note': '0 hits in %d file(s) of this group' % info['files']})
    for l in ROWS[row].get('leads') or []:
        off, sha, _n = lead_check(l)
        out.append({'source_id': l['source'], 'locator': '%s, whitespace-collapsed offset %d, file sha256 %s' % (l['path'], off, sha[:16]), 'date_searched': DATE, 'result': 'found',
                    'note': 'LEAD for the verification lane, row tier not changed: "%s" %s Not closing: %s' % (re.sub(r'\s+', ' ', l['quote']).strip(), l['says'], l['limit'])})
    return out


EXC_LEAD = 170       # the excerpt of the record starts 170 characters before the anchor (timeline_gap_search.EXCERPT_BEFORE)


def main(argv):
    check = '--check' in argv
    rp = argv[argv.index('--record') + 1] if '--record' in argv else REC_DEFAULT
    rec = json.load(open(rp, encoding='utf-8'))
    seed = {r['id']: r for r in jl(os.path.join(G, 'timeline_seed.jsonl'))}
    win = {r['id']: r for r in jl(os.path.join(G, 'timeline_windows.jsonl'))}
    overlay = json.load(open(os.path.join(BT, 'app', 'data', 'timeline-overlay.json'), encoding='utf-8'))['rows']
    corr = {}
    for f in sorted(glob.glob(os.path.join(G, 'timeline_corrections', 'tl-*.jsonl'))):
        for r in jl(f):
            r['_file'] = 'timeline_corrections/' + os.path.basename(f)
            corr[r['id']] = r
    ip = os.path.join(G, 'register_index.json')
    raw = open(ip, encoding='utf-8', newline='').read()
    idx = json.loads(raw)
    by = {e['id']: i for i, e in enumerate(idx)}
    changed = []
    os.makedirs(os.path.join(G, 'register', 'search_logs'), exist_ok=True)
    for row in ROW_ORDER:
        e = build(row, rec, seed[row], win[row], corr[row], overlay)
        if e['id'] in by:
            if idx[by[e['id']]] != e:
                idx[by[e['id']]] = e; changed.append(e['id'] + ' index')
        else:
            idx.append(e); changed.append(e['id'] + ' index (new)')
        files = {os.path.join(G, 'register', e['id'] + '.md'): md(e),
                 os.path.join(G, 'register', 'search_logs', e['id'] + '.json'): json.dumps(log_rows(row, rec), ensure_ascii=False, indent=1) + '\n'}
        for p, body in files.items():
            if not os.path.exists(p) or open(p, encoding='utf-8', newline='').read() != body:
                changed.append(os.path.relpath(p, G))
                if not check:
                    open(p, 'w', encoding='utf-8', newline='\n').write(body)
    if changed and not check:
        open(ip, 'w', encoding='utf-8', newline='').write(json.dumps(idx, indent=1, ensure_ascii=False))
    print('changed' if changed else 'current', len(changed))
    return 1 if (check and changed) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
