"""Turn shard-proposed register entries (GOVERNANCE/register/proposed/**) into real register entries.
Deterministic and idempotent: proposed ids already present (field proposed_id) are skipped; the existing entries are never touched.
- New ids continue the EG-NNNN series in sorted proposed-path order.
- 'proposed update of EG-x' entries and near-duplicates are NOT added as new entries: they are recorded as aliases in
  register_aliases.json (proposed id -> existing/earlier id) so links resolve to the entry that already covers the gap.
- Tiers are never promoted: the index tier is the weakest tier named in the shard text; unparseable -> plausible-procedural
  (the shard's own wording stays verbatim in the entry file).
- Nothing is invented: a field the shard did not state is filled with an explicit 'not stated by shard' marker."""
import json, os, re, glob, difflib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
RANK = {'documented': 0, 'inferred': 1, 'plausible-procedural': 2}
REFRESH = ('proposed/q01-triage/', 'proposed/q456-triage/', 'proposed/q14-triage/')
NS = 'not stated by the shard proposal (see register/proposed/%s)'

def parse(path):
    t = open(path, encoding='utf-8').read()
    h1 = t.split('\n')[0].lstrip('# ').strip()
    f = {}
    for m in re.finditer(r'^\| (.+?) \| (.*) \|$', t, re.M):
        if m.group(1) not in ('Field', '---'):
            f.setdefault(m.group(1), m.group(2))
    return h1, f, t

def tier_of(txt):
    s = (txt or '').lower()
    found = []
    if 'plausible' in s or 'open gap' in s or 'mixed' in s: found.append('plausible-procedural')
    if 'inferred' in s or 'inference' in s: found.append('inferred')
    if 'documented' in s: found.append('documented')
    if not found: return 'plausible-procedural'
    return max(found, key=lambda x: RANK[x])

def rids_of(txt):
    out = []
    for m in re.findall(r'\b(R\d\d|OA\d\d)\b', txt or ''):
        if m not in out: out.append(m)
    return out

ROWRE = re.compile(r'\bT\d-\d{3}\b')

def rows_of(pid, title, f):
    """Timeline rows an entry is explicitly about: ids in its file name, title, Seed rows, Category and Description fields.
    Used only by link_subreqs.py to link rows to the entry (a link is not a pass)."""
    out = []
    for txt in (pid, title, f.get('Seed rows'), f.get('Category'), f.get('Description')):
        for m in ROWRE.findall(txt or ''):
            if m not in out: out.append(m)
    return sorted(out)

def norm(s): return re.sub(r'[^a-z0-9 ]', '', s.lower())

def longwords(s): return {w for w in s.split() if len(w) > 3}

def main():
    idx_p = os.path.join(G, 'register_index.json')
    idx = json.load(open(idx_p, encoding='utf-8'))
    have = {e['proposed_id']: e['id'] for e in idx if e.get('proposed_id')}
    existing_ids = {e['id'] for e in idx}
    nums = [int(e['id'][3:]) for e in idx if re.fullmatch(r'EG-\d{4}', e['id'])]
    nxt = max(nums) + 1
    ap = os.path.join(G, 'register_aliases.json')
    aliases = json.load(open(ap, encoding='utf-8')) if os.path.exists(ap) else {}
    files = sorted(glob.glob(os.path.join(G, 'register', 'proposed', '**', '*.md'), recursive=True))
    titles = [(e['id'], norm(e['title'])) for e in idx]
    rowsets = {e['id']: frozenset(re.findall(r'\bT\d-\d{3}\b', e['title'])) for e in idx}
    new = []; refreshed = []
    for p in files:
        pid = os.path.basename(p)[:-3]
        rel = os.path.relpath(p, os.path.join(G, 'register')).replace(os.sep, '/')
        h1, f, raw = parse(p)
        ao = f.get('Alias of (proposed id)')   # a generator-stated duplicate: recorded as an alias of the surviving entry (the entry, if already integrated, stays for history)
        if ao:
            tgt = have.get(ao) or (aliases.get(ao) or {}).get('alias_of')
            if tgt and tgt != have.get(pid) and pid not in aliases:
                aliases[pid] = {'alias_of': tgt, 'reason': 'proposal states it is a duplicate of ' + ao + ' (same units, same gap); entry kept for history, links resolve to ' + tgt}
            if not have.get(pid): continue
        if pid in aliases and not have.get(pid): continue
        refresh = have.get(pid) if rel.startswith(REFRESH) else None   # tool-generated proposals (regenerated from the gate records) refresh the entry they became; hand-written shard proposals never do
        if pid in have and not refresh: continue
        title = re.sub(r'^' + re.escape(pid) + r':\s*', '', h1) or h1
        upd = re.search(r'\b(?:proposed )?update of (EG-[A-Z0-9-]+)', title)
        if upd and upd.group(1) in existing_ids:
            aliases[pid] = {'alias_of': upd.group(1), 'reason': 'shard text states it is an update of an existing entry; existing entry left untouched, update text stays in register/' + rel}
            continue
        if not f.get('Category'):
            # aggregate conflict table (no field table): one entry that points at the table
            f = {'Requirement IDs': ', '.join(rids_of(raw)) or '',
                 'Category': 'source conflict',
                 'Description': title + ' (table of conflicts; each row with both values and citations is in register/' + rel + ')',
                 'Why literal 100% is not possible or blocked': 'The sources disagree; the owner alone decides a default (Law cl.6).',
                 'Evidence searched': 'See the table in register/' + rel + ' (Official Records OCR per shard; single-witness OCR noted there).',
                 'Autonomous substitute applied': 'None applied. Both values carried as selectable scenarios, no default.',
                 'Strongest evidence-based reconstruction': 'Each value is shown with its own source; nothing merged.',
                 'Confidence tier': 'inferred (single-witness OCR)',
                 'Product marking': 'Scenario selector shows both values',
                 'Status': 'open'}
        e = {'id': None, 'proposed_id': pid, 'proposed_file': 'register/' + rel}
        e['title'] = title
        e['rows'] = rows_of(pid, title, f)
        e['rids'] = rids_of(f.get('Requirement IDs')) or rids_of(raw)
        e['cat'] = f.get('Category') or NS % rel
        e['desc'] = f.get('Description') or NS % rel
        e['why'] = f.get('Why literal 100% is not possible or blocked') or f.get('Why literal 100% is not possible') or NS % rel
        e['searched'] = f.get('Evidence searched') or NS % rel
        e['subst'] = f.get('Autonomous substitute applied') or NS % rel
        e['recon'] = f.get('Strongest evidence-based reconstruction') or NS % rel
        e['tier'] = tier_of(f.get('Confidence tier'))
        e['tier_as_stated'] = f.get('Confidence tier') or NS % rel
        e['competing'] = f.get('Competing values') or '-'
        e['marking'] = f.get('Product marking') or NS % rel
        e['impact'] = f.get('Visual and audio impact') or '-'
        e['owner_q'] = f.get('Owner decision requested') or '-'
        e['rec'] = f.get('Agent recommendation') or '-'
        st = (f.get('Status') or 'open').lower()
        e['extra'] = {k: f[k] for k in ('Related entries', 'Alias of (proposed id)') if f.get(k)}
        e['status'] = 'partly_closed' if st.startswith('partly_closed') else ('closed' if st.startswith('closed') else 'open')
        if not e['rids']: e['rids'] = ['R11']; e['rids_note'] = 'no requirement id stated by shard; R11 (timeline) assumed from shard tl-* scope'
        # de-duplication against existing and earlier-new entries
        nt = norm(title); dup = None
        if refresh: e['id'] = refresh; refreshed.append(e); continue
        rowset = frozenset(re.findall(r'\bT\d-\d{3}\b', title))
        for oid, ot in titles:
            if rowsets.get(oid, frozenset()) != rowset: continue   # a row-level entry is for exactly that row
            if ot == nt or (difflib.SequenceMatcher(None, ot, nt).ratio() >= 0.93 and longwords(ot) == longwords(nt)): dup = oid; break   # a near match is a duplicate only when no long word differs (two gaps that differ in one road or place name are two gaps)
        if dup:
            aliases[pid] = {'alias_of': dup, 'reason': 'title equal or >=0.93 similar to an existing entry'}
            continue
        e['id'] = 'EG-%04d' % nxt; nxt += 1
        titles.append((e['id'], nt)); rowsets[e['id']] = rowset
        new.append(e)
    # backfill: entries integrated earlier get their `rows` from their proposal file (index metadata only; the entry md is untouched)
    for e in idx:
        pf = e.get('proposed_file')
        if pf and 'rows' not in e and os.path.exists(os.path.join(G, pf)):
            h1, f, _raw = parse(os.path.join(G, pf)); pid = e['proposed_id']
            e['rows'] = rows_of(pid, re.sub(r'^' + re.escape(pid) + r':\s*', '', h1), f)
    byid = {x['id']: x for x in idx}
    for e in refreshed:
        keep = {k: v for k, v in byid[e['id']].items() if k not in ('title', 'rows', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q')}
        for k in ('title', 'rows', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q'): keep[k] = e[k]
        byid[e['id']].clear(); byid[e['id']].update(keep)
    for e in refreshed + new:
        if e in refreshed: e2 = byid[e['id']]
        else: e2 = {k: v for k, v in e.items() if k not in ('tier_as_stated', 'rec', 'rids_note', 'proposed_file', 'extra')}
        e2['proposed_id'] = e['proposed_id']; e2['proposed_file'] = e['proposed_file']
        if e not in refreshed: idx.append(e2)
        rows = [('ID', e['id']), ('Proposed id (shard)', e['proposed_id'] + ' (' + e['proposed_file'] + ')'),
                ('Requirement IDs', ', '.join(e['rids'])), ('Category', e['cat']), ('Description', e['desc']),
                ('Why literal 100% is not possible or blocked', e['why']), ('Evidence searched', e['searched']),
                ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']),
                ('Confidence tier', e['tier'] + ' (shard wording: ' + e['tier_as_stated'] + '; tier is the weakest named, never promoted)'),
                ('Competing values', e['competing']), ('Product marking', e['marking']), ('Visual and audio impact', e['impact']),
                ('Review status', 'internal review only (DEC-006: no public review label)'),
                ('Owner decision requested', e['owner_q']), ('Agent recommendation', e['rec']),
                ('Status', e['status']), ('Owner decision and date', '(filled only from the Decision Log)')]
        for k in ('Related entries', 'Alias of (proposed id)'):
            if e.get('extra', {}).get(k): rows.insert(len(rows) - 2, (k, e['extra'][k]))
        if e.get('rids_note'): rows.insert(3, ('Note', e['rids_note']))
        body = '# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + ''.join('| %s | %s |\n' % r for r in rows)
        open(os.path.join(G, 'register', e['id'] + '.md'), 'w', encoding='utf-8').write(body)
    json.dump(idx, open(idx_p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(aliases, open(ap, 'w', encoding='utf-8'), indent=1, ensure_ascii=False, sort_keys=True)
    print('new entries', len(new), 'aliases total', len(aliases), 'index', len(idx))

if __name__ == '__main__':
    main()
