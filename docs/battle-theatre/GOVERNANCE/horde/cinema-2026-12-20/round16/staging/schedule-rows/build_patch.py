#!/usr/bin/env python3
"""Round 16, R16-3: schedule rows ('stood unchanged', tier inferred) for the Q03.3 items whose only failing check is the schedule (DEC-CIN16-SCHED-1).

    python3 -I build_patch.py build        write schedule_rows.patch.json, patches/rows/*.json, patches/objects/*.json from evidence.py and subjects.py (cuts every quote from the held text)
    python3 -I build_patch.py verify       re-read every quote of the patch against a fresh load of the held text (OR27 passages: tools/bt/or27_find.py --verify); exit 1 on any miss
    python3 -I build_patch.py check        apply the patch IN MEMORY to copies of structures.json, state_schedule.json and structures3d.json, ask the application's own state engine (node, app/src/structures/state.mjs)
                                           and run the gate's own Q03.3 tests (tools/bt/gates/q03_structures.py: judge_drawn_object and q033_records) before and after; prints PASS/FAIL per item
    python3 -I build_patch.py register     write register/proposed/cinema16/q03-schedule-rows.md from check_result.json and the patch
    python3 -I build_patch.py searches     re-run the dated negative searches of the subjects left open and write register/search_logs/cinema16-q03-schedule-rows.json (slow: loads the held texts)

structures/structures.json, structures/state_schedule.json and app/data/structures3d.json are KEYED files (they change the behaviour-cache key): this tool never writes them.
Reads only (tmp/library, structures/*.json, app/data/structures3d.json, docs/basemap1863/features, the round 15 gate output); writes inside this folder and register/."""
import collections, copy, datetime, glob, gzip, hashlib, importlib.util, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('R163_ROOT') or os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
GOV = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
LIB = os.path.join(ROOT, 'tmp', 'library')
PATCH = os.path.join(HERE, 'schedule_rows.patch.json')
R15 = os.path.join(GOV, 'horde', 'cinema-2026-12-20', 'round15', 'gates', 'q03', 'Q03.json.gz')
TODAY = '2026-12-23'


def _load_mod(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


EV = _load_mod('evidence')
SUB = _load_mod('subjects')
E = EV.E


def norm(s):
    s = s.replace('\u00ad', '')
    s = re.sub(r'-\s*\n\s*', '', s)
    s = s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip()


_cache = {}


def text_of(rel):
    if rel not in _cache:
        _cache[rel] = norm(open(os.path.join(LIB, rel), encoding='utf-8', errors='replace').read())
    return _cache[rel]


def page_marker(t, pos):
    last = None
    for m in re.finditer(r'=== PAGE (\d+) ===', t):
        if m.start() > pos:
            break
        last = int(m.group(1))
    return last


def cut(e):
    """-> (list of quote segments, pdf page markers of the segments)"""
    t = text_of(e['file'])
    qs, pgs = [], []
    for a, b in e['segs']:
        a, b = norm(a), norm(b)
        k = t.find(a)
        if k < 0:
            raise SystemExit('start anchor not found: %s: %s' % (e['id'], a[:80]))
        j = t.find(b, k)
        if j < 0:
            raise SystemExit('end anchor not found: %s: %s' % (e['id'], b[:80]))
        qs.append(t[k:j + len(b)])
        pgs.append(page_marker(t, k))
    return qs, pgs


def or27_verify(quote, report, page):
    r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'or27_find.py'), '--verify', quote], capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        return False, 'NOT FOUND by or27_find --verify'
    heads = [l for l in r.stdout.splitlines() if l.startswith('[OR Ser.I')]

    def page_ok(h):
        m = re.search(r', p\. ~?(\d+)(?:-(\d+))?(?: \((\d+)-(\d+)\))?\]', h)
        if not m:
            return False
        lo = int(m.group(3) or m.group(1))
        hi = int(m.group(4) or m.group(2) or m.group(1))
        return lo <= page <= hi
    ok = any(report in h and page_ok(h) for h in heads)
    return ok, '; '.join(heads)[:160]


def source_key(e):
    if e['mode'] == 'or27':
        return 'OR27-1'
    f = e['file']
    if f.startswith('web/nps/pages/'):
        return f.split('/')[3].split('@')[0]
    if f.startswith('web/nps/'):
        return f.split('/')[2]
    m = re.search(r'(gettysburg-compiler-\d{4}-\d\d-\d\d)', f)
    if m:
        return m.group(1).upper().replace('GETTYSBURG-COMPILER', 'GBG-COMPILER')
    return {'conflicts/C-016/norton-1913_djvu.txt': 'NORTON-1913', 'conflicts/C-026/historicviewsofg00mill_0_djvu.txt': 'MILLER-1909',
            'misc/finalreportonba01chatgoog_djvu.txt': 'NY-GETTYSBURG-1900', 'town/HISTORY-ADAMS-1886/cu31924028852619_djvu.txt': 'HISTORY-ADAMS-1886'}.get(f, os.path.basename(f))


def j(name):
    return json.load(open(os.path.join(BT, name), encoding='utf-8'))


def dumps_struct(d):
    return json.dumps(d, indent=1, ensure_ascii=False)


# ------------------------------------------------------------------------------------------------------------ build
def evidence_record(eid, check=True):
    e = E[eid]
    rec = dict(id=eid, mode=e['mode'], class_=e['klass'], basis=e['basis'], source=e['work'], locator=e['locator'], note=e['note'], source_key=source_key(e))
    if e['mode'] == 'or27':
        rec.update(report=e['report'], page=e['page'], quote=[e['quote']], file=None)
        if check:
            ok, msg = or27_verify(e['quote'], e['report'], e['page'])
            if not ok:
                raise SystemExit('OR27 quote not verified: %s (%s)' % (eid, msg))
    else:
        qs, pgs = cut(e)
        rec.update(file=e['file'], quote=qs, pdf_page_markers=pgs)
        if any(p for p in pgs):
            rec['locator'] = '%s [held scan page marker(s): %s]' % (e['locator'], ', '.join(str(p) for p in pgs if p))
    return rec


def row_text(s, evs):
    cov = ', '.join(s['covers']) or 'the record itself (no drawn object of its own)'
    parts = ['No transition is printed for this object in B.8.7 and none is said to have happened in 1-3 July 1863; stood through the battle (tier inferred, DEC-CIN16-SCHED-1).',
             'Evidence: %s.' % '; '.join('%s [%s, %s]' % (v['id'], v['class_'], v['basis']) for v in evs),
             s['reading'],
             'Covers (own evidence): %s.' % cov]
    if s['shares']:
        parts.append('Shares the id WITHOUT a dating source (open gaps, register proposal cinema16-q03-schedule-rows): %s.' % ', '.join(s['shares']))
    parts.append('Not scheduled here (damage and use are not a change of existence): %s.' % s['damage'])
    return ' '.join(parts)


def build_rows(evidence):
    rows, records = [], []
    for n, s in enumerate(SUB.ROWS):
        rid = 'S-%03d' % (SUB.FIRST_ROW + n)
        evs = [evidence[i] for i in s['ev']]
        keys = []
        for v in evs:
            if v['source_key'] not in keys:
                keys.append(v['source_key'])
        classes = sorted({v['class_'] for v in evs})
        row = collections.OrderedDict([
            ('id', rid), ('object_printed', '%s (no transition printed in B.8.7; stood through 1-3 July 1863, inferred)' % s['name']),
            ('object_ids', list(s['ids'])), ('from_state', SUB.STATE), ('to_state', SUB.STATE),
            ('time', collections.OrderedDict([('printed', 'Jul 1-3 1863 (no transition: stood throughout)'), ('time_parse', 'clock'), ('granularity', 'clock'), ('window', [SUB.POINT, SUB.POINT, None]),
                                              ('part_of_day', None), ('approx', False), ('begin', None), ('finish', None), ('sub_events', None),
                                              ('derived', 'point window: the instant 1863-07-01T00:00 is not an event time. From state and to state are the same, so the state engine answers "Standing" at every minute (before, at and after the instant) and never "indeterminate"; the date is the first day of the battle (R16-3)'),
                                              ('default_basis', 'none')])),
            ('trigger', 'n/a'), ('flag', ('shares the id without a dating source: %s' % ', '.join(s['shares'])) if s['shares'] else None),
            ('source_keys', keys), ('out_of_battle_scope', False), ('notes', row_text(s, evs)), ('scenarios', {}), ('phases', None), ('parse_status', 'parsed'), ('section', SUB.SECTION),
            ('tier', 'inferred'), ('tier_printed', 'inferred (Cinema round 16, R16-3: a delegated decision under DEC-DELEG-K, reversible; source classes: %s)' % ', '.join(classes)),
            ('tier_mixed', False), ('weak_source', False), ('weak_keys', []),
            ('tier_reason', 'inferred by DEC-CIN16-SCHED-1: the object stood before and through the battle on the evidence quoted; the date inside July and the exact state are not printed by any source'),
            ('claim_support_verified', False),
            ('evidence_ids', list(s['ev'])), ('covers', list(s['covers'])), ('shares_id_only', list(s['shares'])), ('unscheduled', s['damage'])])
        rows.append(row)
        if s.get('new'):
            r = s['rec']
            is_road = s['kind'] == 'road'
            rec = collections.OrderedDict([
                ('id', s['record']), ('section', SUB.SECTION), ('kind', 'road' if is_road else 'building'), ('name', r['name']), ('location', r['location']), ('preexisting', True)])
            if is_road:
                rec['exists_in_1863'] = True
            rec.update([('description', r['description']), ('role_in_battle', r['role_in_battle']), ('state_and_damage_printed', 'not printed in B.8.2 or B.8.4 (the record is new in R16-3); see the schedule row %s' % rid),
                        ('what_survives', r['what_survives']), ('dimensions', None), ('parse_status', 'parsed')])
            if not is_road:
                rec['built'] = r['built']
            rec.update([('parts', []), ('tier', 'inferred'), ('tier_printed', 'inferred (Cinema round 16, R16-3, DEC-CIN16-SCHED-1)'), ('tier_mixed', False), ('weak_source', False), ('weak_keys', []),
                        ('tier_reason', 'inferred: new record written from the quoted sources of schedule row %s' % rid), ('claim_support_verified', False), ('source_keys', keys), ('conflicts', []),
                        ('gaps', ['no built year found' if not (r.get('built')) else 'surface and width not stated'] if not is_road else ['surface, width and grade not stated']), ('schedule_rows', [rid]),
                        ('evidence_ids', list(s['ev']))])
            records.append(rec)
    return rows, records


def gate_items():
    d = json.load(gzip.open(R15, 'rt', encoding='utf-8'))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
    import q03_triage as T
    want = {'record-no-schedule-row', 'building-no-schedule-row', 'marker-no-schedule', 'road-no-schedule', 'building-no-record'}
    out = []
    for it in d['items']:
        if it['result'] in ('FAIL', 'BLOCKED-INPUT', 'NOT-RUN') and T.classify(it) in want:
            out.append((T.classify(it), it))
    return out


def make_code_diff(root=None):
    """The two code changes that carry the links into the drawn objects (unified diff, `patch -p1` from the repository root): app/tools/build-structures3d.mjs (crosswalk entries, a road table,
    the depot) and app/src/structures/model.mjs (a road takes the state id the builder gives it). Both files are KEYED."""
    import difflib
    root = root or ROOT
    b_rel, m_rel = 'docs/battle-theatre/app/tools/build-structures3d.mjs', 'docs/battle-theatre/app/src/structures/model.mjs'
    b = open(os.path.join(root, b_rel), encoding='utf-8', newline='').read()
    m = open(os.path.join(root, m_rel), encoding='utf-8', newline='').read()
    braw, mraw = b, m
    b, m = b.replace('\r\n', '\n'), m.replace('\r\n', '\n')
    nb, nm = b, m
    new_xw = ''.join("  '%s': { all: ['%s'] },\n" % (rec, sid) for sid, (rec, part) in SUB.LINKS.items() if rec.startswith('bld-') and rec != 'bld-rr-station')
    anchor = "parts: { poorhouse: [], christ_lutheran_church: ['STR-TOWN-CHRIST_LUTHERAN'] } },\n};"
    assert b.count(anchor) == 1
    nb = nb.replace(anchor, "parts: { poorhouse: [], christ_lutheran_church: ['STR-TOWN-CHRIST_LUTHERAN'] } },\n  // R16-3 (DEC-CIN16-SCHED-1): records written from quoted sources for four drawn buildings that had none (schedule rows S-0xx name them)\n" + new_xw + "};")
    road_tab = ', '.join("'%s': '%s'" % (sid, rec) for sid, (rec, part) in SUB.LINKS.items() if sid.startswith('RD-'))
    anchor2 = "const road = (f, cls) => {"
    assert nb.count(anchor2) == 1
    nb = nb.replace(anchor2, "// R16-3: the structures.json record each drawn road names (the same road is named in both catalogues); a road with no entry keeps no record (open gap, register proposal cinema16-q03-schedule-rows)\nconst ROAD_REC = { %s };\n%s" % (road_tab, anchor2))
    old3 = "src: srcKeys(p), period_note: p.period_note || null, tier: TIER_OF_CONF[p.confidence] });"
    assert nb.count(old3) == 1
    nb = nb.replace(old3, "src: srcKeys(p), rec: ROAD_REC[p.id] || null, part: null, state_id: ROAD_REC[p.id] || null, period_note: p.period_note || null, tier: TIER_OF_CONF[p.confidence] });")
    for old, new in (("rec: p.id === 'RL-007' ? 'bld-rock-creek-rr-bridge' : null", "rec: RAIL_REC[p.id] || null"), ("state_id: p.id === 'RL-007' ? 'bld-rock-creek-rr-bridge' : null", "state_id: RAIL_REC[p.id] || null"),
                     ("row.record = p.id === 'RL-007' ? 'bld-rock-creek-rr-bridge' : null", "row.record = RAIL_REC[p.id] || null")):
        assert nb.count(old) == 1
        nb = nb.replace(old, new)
    rail_anchor = "for (const f of RAIL) {"
    assert nb.count(rail_anchor) == 1
    nb = nb.replace(rail_anchor, "// the record of each railway marker: the trestle (as before) and, R16-3, the Carlisle Street depot (RL-006 is the depot of the record bld-rr-station, built 1858-59)\nconst RAIL_REC = { 'RL-007': 'bld-rock-creek-rr-bridge', 'RL-006': 'bld-rr-station' };\n" + rail_anchor)
    old4 = "state_id: r.cls === 'rail_track' ? 'RD-gettysburg-railroad' : null, rec: null,"
    assert nm.count(old4) == 1
    nm = nm.replace(old4, "state_id: r.state_id || (r.cls === 'rail_track' ? 'RD-gettysburg-railroad' : null), rec: r.rec || null, part: r.part || null,")
    out = ''
    nb, nm = nb.replace('\n', '\r\n'), nm.replace('\n', '\r\n')
    for rel, a, z in ((b_rel, braw, nb), (m_rel, mraw, nm)):
        out += ''.join(difflib.unified_diff(a.splitlines(True), z.splitlines(True), 'a/' + rel, 'b/' + rel, n=2))
    return out


def make_check_diff(root=None):
    """tools/bt/check_structures.py asserts that the schedule rows are exactly S-001..S-088 (the PDF's rows). The diff keeps that assertion for the PDF rows and adds three for the round-16 rows
    (section CIN16-R16-3): numbered S-089 on without a gap, tier inferred, from state = to state. It lowers nothing."""
    import difflib
    root = root or ROOT
    rel = 'tools/bt/check_structures.py'
    raw = open(os.path.join(root, rel), encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    a = raw.replace('\r\n', '\n')
    old = "    G.ok([r['id'] for r in rows] == ['S-%03d' % i for i in range(1, 89)], 'schedule ids must be S-001..S-088')\n"
    assert a.count(old) == 1
    new = ("    G.ok([r['id'] for r in rows if r.get('section') != 'CIN16-R16-3'] == ['S-%03d' % i for i in range(1, 89)], 'the PDF schedule rows must be S-001..S-088')\n"
           "    ext = [r for r in rows if r.get('section') == 'CIN16-R16-3']      # R16-3 (DEC-CIN16-SCHED-1): 'stood unchanged' rows at tier inferred\n"
           "    G.ok([r['id'] for r in ext] == ['S-%03d' % i for i in range(89, 89 + len(ext))], 'the round-16 rows (section CIN16-R16-3) must follow S-088 without a gap')\n"
           "    G.ok(all(r['tier'] == 'inferred' and r['from_state'] == r['to_state'] and not r['out_of_battle_scope'] for r in ext), 'a round-16 row is inferred, unchanged (from state = to state) and inside the window')\n")
    z = a.replace(old, new)
    if crlf:
        z = z.replace('\n', '\r\n')
    return ''.join(difflib.unified_diff(raw.splitlines(True), z.splitlines(True), 'a/' + rel, 'b/' + rel, n=2))


def cmd_build():
    ids = sorted({i for s in SUB.ROWS for i in s['ev']})
    evidence = {i: evidence_record(i) for i in ids}
    rows, records = build_rows(evidence)
    structs = j('structures/structures.json')
    by = {s['id']: s for s in structs['structures']}
    # the existing records that get the new row ids in their schedule_rows list
    rec_updates = collections.OrderedDict()
    for row in rows:
        for oid in row['object_ids']:
            base = oid.split('#')[0]
            if base in by:
                rec_updates.setdefault(base, []).append(row['id'])
    links = collections.OrderedDict((k, dict(rec=v[0], part=v[1], state_id=v[0] if not v[1] else '%s#%s' % v)) for k, v in SUB.LINKS.items())
    # the object (state id) -> row map
    row_of = {}
    for row in rows:
        for oid in row['object_ids']:
            row_of[oid] = row['id']
    patch = collections.OrderedDict([
        ('meta', collections.OrderedDict([('round', 16), ('item', 'R16-3'), ('decision', 'DEC-CIN16-SCHED-1'), ('built', TODAY), ('tool', 'build_patch.py'),
                                           ('applies_to', ['docs/battle-theatre/structures/state_schedule.json (KEYED: rows appended)', 'docs/battle-theatre/structures/structures.json (KEYED: records added, schedule_rows of records extended)',
                                                           'docs/battle-theatre/app/data/structures3d.json (KEYED: rec/part/state_id of the linked drawn objects; regenerate with app/tools/build-structures3d.mjs after the two code diffs)',
                                                           'docs/battle-theatre/app/tools/build-structures3d.mjs and docs/battle-theatre/app/src/structures/model.mjs (KEYED code: app_links.diff)']),
                                           ('rows', len(rows)), ('records_added', len(records)), ('records_extended', len(rec_updates)), ('links', len(links))])),
        ('rows', rows), ('records_added', records), ('records_schedule_rows', rec_updates), ('d3_links', links), ('evidence', evidence),
        ('open', [{k: v for k, v in o.items() if k != 'patterns'} for o in SUB.OPEN])])
    open(PATCH, 'w', encoding='utf-8').write(json.dumps(patch, indent=1, ensure_ascii=False))
    # one JSON per row (patches/rows) and one per gate item (patches/objects)
    os.makedirs(os.path.join(HERE, 'patches', 'rows'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'patches', 'objects'), exist_ok=True)
    for s, row in zip(SUB.ROWS, rows):
        rp = collections.OrderedDict([('subject', s['key']), ('row', row), ('record_added', next((r for r in records if r['id'] == s['record'] and s.get('new')), None)),
                                      ('record_schedule_rows', {k: v for k, v in rec_updates.items() if row['id'] in v}), ('d3_links', {k: v for k, v in links.items() if v['rec'] == s['record']}),
                                      ('evidence', [evidence[i] for i in s['ev']])])
        open(os.path.join(HERE, 'patches', 'rows', '%s.json' % s['key']), 'w', encoding='utf-8').write(json.dumps(rp, indent=1, ensure_ascii=False))
    items = gate_items()
    open_of = {}
    for o in SUB.OPEN:
        for i in o['ids']:
            open_of[i] = o
    nobj = 0
    for cls, it in items:
        iid = it['id']
        oid = iid.split('/')[-1]
        if iid.startswith('Q03/Q03.3/record/'):
            st = [r for r in rows if oid in [x.split('#')[0] for x in r['object_ids']]]
        else:
            ev = it.get('evidence') or {}
            sid = ev.get('state_id') or ev.get('record')
            st = [r for r in rows if (sid in r['object_ids']) or (links.get(oid) and links[oid]['state_id'] in r['object_ids'])]
        rec = collections.OrderedDict([('gate_item', iid), ('triage_class', cls), ('reason_round15', it.get('reason'))])
        if st:
            r0 = st[0]
            sk = next(s for s in SUB.ROWS if s['ids'] == r0['object_ids'])
            own = oid in sk['covers'] or iid.startswith('Q03/Q03.3/record/')
            rec.update([('result', 'row'), ('row_id', r0['id']), ('subject', sk['key']), ('own_evidence', bool(own)), ('shares_id_only', oid in sk['shares']),
                        ('row_text', r0['notes']), ('tier', 'inferred'), ('evidence', [evidence[i] for i in sk['ev']]),
                        ('link', links.get(oid))])
        elif oid in links:
            lk = links[oid]
            sk = next((s for s in SUB.ROWS if lk['state_id'] in s['ids']), None)
            rec.update([('result', 'row via link' if sk else 'link only'), ('link', lk), ('row_id', next((r['id'] for r in rows if lk['state_id'] in r['object_ids']), 'S-076 (existing)')), ('subject', sk['key'] if sk else 'rr-station'),
                        ('own_evidence', bool(sk and oid in sk['covers'])), ('evidence', [evidence[i] for i in (sk['ev'] if sk else [])])])
        else:
            o = open_of.get(oid)
            rec.update([('result', 'open'), ('subject', o['key'] if o else None), ('why', o['why'] if o else 'not covered by this patch'), ('register_proposal', 'register/proposed/cinema16/q03-schedule-rows.md'),
                        ('search_log', 'register/search_logs/cinema16-q03-schedule-rows.json')])
        open(os.path.join(HERE, 'patches', 'objects', '%s.json' % oid), 'w', encoding='utf-8').write(json.dumps(rec, indent=1, ensure_ascii=False))
        nobj += 1
    open(os.path.join(HERE, 'app_links.diff'), 'w', encoding='utf-8', newline='').write(make_code_diff())
    open(os.path.join(HERE, 'check_structures.diff'), 'w', encoding='utf-8', newline='').write(make_check_diff())
    print('built: %d rows, %d new records, %d records extended, %d links, %d evidence entries, %d gate items' % (len(rows), len(records), len(rec_updates), len(links), len(evidence), nobj))


# ------------------------------------------------------------------------------------------------------------ verify
def cmd_verify():
    patch = json.load(open(PATCH, encoding='utf-8'))
    bad = 0
    n = 0
    for eid, rec in patch['evidence'].items():
        e = E[eid]
        if rec['mode'] == 'or27':
            n += 1
            ok, msg = or27_verify(rec['quote'][0], rec['report'], rec['page'])
            print('%-26s %s  %s' % (eid, 'OK  ' if ok else 'FAIL', msg[:100]))
            bad += (not ok)
            continue
        t = text_of(rec['file'])
        fresh, _ = cut(e)
        for q, f in zip(rec['quote'], fresh):
            n += 1
            ok = t.count(q) >= 1 and q == f
            print('%-26s %s  (%d occurrence(s), %d chars) %s' % (eid, 'OK  ' if ok else 'FAIL', t.count(q), len(q), q[:60]))
            bad += (not ok)
    used = {i for r in patch['rows'] for i in r['evidence_ids']}
    missing = used - set(patch['evidence'])
    print('evidence ids used by a row but not defined:', sorted(missing))
    print('verify: %d quote segments, %d failed' % (n, bad + len(missing)))
    sys.exit(1 if bad or missing else 0)


# ------------------------------------------------------------------------------------------------------------ check (the gate's own Q03.3 tests, before and after)
def apply_in_memory(S, SCH, D3, patch):
    S, SCH, D3 = copy.deepcopy(S), copy.deepcopy(SCH), copy.deepcopy(D3)
    by = {s['id']: s for s in S['structures']}
    for r in patch['records_added']:
        if r['id'] not in by:
            S['structures'].append(copy.deepcopy(r))
            by[r['id']] = S['structures'][-1]
    for k, rows in patch['records_schedule_rows'].items():
        by[k]['schedule_rows'] = sorted(set(by[k].get('schedule_rows') or []) | set(rows))
    have = {r['id'] for r in SCH['rows']}
    for r in patch['rows']:
        if r['id'] not in have:
            SCH['rows'].append(copy.deepcopy(r))
    for oid, lk in patch['d3_links'].items():
        for k in ('buildings', 'points', 'roads'):
            for o in D3.get(k, []):
                if o['id'] == oid:
                    o['rec'] = lk['rec']
                    o['part'] = lk['part']
                    o['state_id'] = lk['state_id']
    return S, SCH, D3


class _Rec:
    def __init__(self):
        self.items = []

    def item(self, iid, result, reason, ev=None, **kw):
        self.items.append((iid, result, reason, ev))


class _R:
    def struct(self, *a):
        return []


class _Inp:
    pass


def simulate(S, SCH, D3, registry, label):
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates'))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
    import q03_structures as Q
    tmp = tempfile.mkdtemp(prefix='r163-')
    for name, d in (('structures.json', S), ('state_schedule.json', SCH)):
        open(os.path.join(tmp, name), 'w', encoding='utf-8').write(dumps_struct(d))
    for name in ('works_stages.json', 'hospitals.json'):
        open(os.path.join(tmp, name), 'w', encoding='utf-8').write(open(os.path.join(BT, 'structures', name), encoding='utf-8').read())
    objs = []
    for k, cls in (('buildings', 'buildings'), ('points', 'markers'), ('roads', 'roads')):
        for o in D3.get(k, []):
            objs.append(dict(id=o['id'], cls=cls, pool=k, rec=o.get('rec') if not isinstance(o.get('rec'), dict) else o['rec'].get('id'), state_id=o.get('state_id'), name=o.get('name')))
    ids = sorted({s['id'] for s in S['structures']} | {p['id'] for s in S['structures'] for p in s.get('parts', [])} | {i for o in objs for i in (o['rec'], o['state_id']) if i}
                 | {h['id'] for h in json.load(open(os.path.join(tmp, 'hospitals.json')))['hospitals']})
    idf = os.path.join(tmp, 'ids.json')
    json.dump(ids, open(idf, 'w'))
    r = subprocess.run(['node', os.path.join(HERE, 'engine_dump.mjs'), ROOT, tmp, idf, json.dumps(['1863-06-26T00:00', '1863-07-01T12:00', '1863-07-03T12:00', '1863-07-14T23:59'])], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit('engine failed: ' + r.stderr[:600])
    E_ = json.loads(r.stdout)
    eng = dict(rows=E_['rows'], known=E_['known'], asked_known={i: E_['known'][i] for i in E_['known']})
    inp = _Inp()
    inp.structures, inp.sched, inp.d3, inp.works = S, SCH, D3, None
    inp.hospitals = json.load(open(os.path.join(tmp, 'hospitals.json')))
    inp.by_id = {s['id']: s for s in S['structures']}
    d3idx = {k: {o['id']: o for o in D3.get(k, [])} for k in ('buildings', 'points', 'roads')}
    res = {}
    for o in objs:
        d3rec = d3idx[o['pool']].get(o['id'])
        props = registry.get(o['id'])
        srec = inp.by_id.get((o.get('rec') or '').split('#')[0]) if o.get('rec') else None
        ok, reasons, ev = Q.judge_drawn_object(o, d3rec, props, srec, eng)
        res['Q03/Q03.3/object/%s' % o['id']] = (ok, '; '.join(reasons)[:300], ev.get('checks'))
    rec = _Rec()
    mdl = dict(objects=[dict(rec=o['rec'], state_id=o['state_id'], id=o['id']) for o in objs])
    Q.q033_records(None, rec, inp, dict(engine=eng, model=mdl), _R())
    for iid, result, reason, ev in rec.items:
        if iid.startswith('Q03/Q03.3/record/'):
            res[iid] = (result == 'PASS', reason[:300], None)
    shutil_rm(tmp)
    return res, E_


def shutil_rm(p):
    import shutil
    shutil.rmtree(p, ignore_errors=True)


def load_registry():
    reg = {}
    base = os.path.join(ROOT, 'docs', 'basemap1863', 'features')
    for rel in ['structures/structures.geojson', 'roads-rail-water/fences.geojson', 'roads-rail-water/roads.geojson', 'roads-rail-water/lanes.geojson', 'roads-rail-water/railways.geojson', 'roads-rail-water/bridges.geojson']:
        for ft in json.load(open(os.path.join(base, *rel.split('/')), encoding='utf-8')).get('features', []):
            p = ft.get('properties') or {}
            if 'id' in p:
                reg[p['id']] = p
    return reg


def cmd_check():
    patch = json.load(open(PATCH, encoding='utf-8'))
    S, SCH, D3 = j('structures/structures.json'), j('structures/state_schedule.json'), j('app/data/structures3d.json')
    reg = load_registry()
    before, _ = simulate(S, SCH, D3, reg, 'before')
    S2, SCH2, D32 = apply_in_memory(S, SCH, D3, patch)
    after, E2 = simulate(S2, SCH2, D32, reg, 'after')
    items = gate_items()
    ids = [it['id'] for _, it in items]
    summary = collections.OrderedDict()
    print('%-62s %-7s %-7s %s' % ('gate item (round 15 FAIL, one of the 83)', 'before', 'after', 'reason after (when still FAIL)'))
    cleared = own = shared = 0
    out = []
    for cls, it in items:
        iid = it['id']
        b, a = before.get(iid), after.get(iid)
        bs = 'n/a' if b is None else ('PASS' if b[0] else 'FAIL')
        as_ = 'n/a' if a is None else ('PASS' if a[0] else 'FAIL')
        oid = iid.split('/')[-1]
        own_ev = any(oid in s['covers'] for s in SUB.ROWS)
        sh = any(oid in s['shares'] for s in SUB.ROWS)
        if as_ == 'PASS':
            cleared += 1
            if sh:
                shared += 1
            else:
                own += 1
        out.append(dict(item=iid, class_=cls, before=bs, after=as_, own_evidence=own_ev, shares_id_only=sh, reason_after=(a[1] if a and not a[0] else None)))
        print('%-62s %-7s %-7s %s' % (iid[len('Q03/Q03.3/'):], bs, as_, (a[1][:120] if a and not a[0] else ('(shares the id only)' if sh and as_ == 'PASS' else ''))))
    # regression: every other item of the simulated set that passed before and fails after
    reg_fail = [i for i in after if i in before and before[i][0] and not after[i][0]]
    newly = [i for i in after if i in before and not before[i][0] and after[i][0]]
    print()
    print('of the %d round-15 items: %d pass after the patch (%d on the object\'s own evidence or the record, %d only by sharing the id of a covered object); %d still fail' % (len(items), cleared, own, shared, len(items) - cleared))
    print('items that passed before and fail after (must be 0): %d %s' % (len(reg_fail), reg_fail[:5]))
    print('items newly passing in the simulated set (all objects and records, not only the 83): %d' % len(newly))
    # the states the engine gives (a row must not make a drawn object absent or uncertain)
    bad_state = []
    for row in patch['rows']:
        for oid in row['object_ids']:
            st = E2['state'].get(oid) or {}
            for t, (state, status, present) in st.items():
                if state != SUB.STATE or present is not True:
                    bad_state.append((oid, t, state, status, present))
    print('state of every row object at 4 times (must be the state text of the row, present true): %d exceptions %s' % (len(bad_state), bad_state[:3]))
    json.dump(dict(items=out, cleared=cleared, own=own, shared_only=shared, still_failing=len(items) - cleared, regressions=reg_fail, newly_passing=len(newly), state_exceptions=bad_state),
              open(os.path.join(HERE, 'check_result.json'), 'w', encoding='utf-8'), indent=1)
    return 0 if not reg_fail and not bad_state else 1


# ------------------------------------------------------------------------------------------------------------ searches (dated negatives)
def cmd_searches():
    skip = ('rosters/', '.layout.', '.raw.', '/prior/')
    files = [p for p in glob.glob(os.path.join(LIB, '**', '*.txt'), recursive=True) if not any(s in p for s in skip)]
    groups = {'web/nps (NPS reports, inventories, pages)': 'web/nps/', 'town (newspapers, county history, church and town books)': 'town/', 'conflicts + misc + law + ws9 (regimental and general histories, Official Records scans)': ('conflicts/', 'misc/', 'law2/', 'law3/', 'ws9/', 'or27/')}
    logs = []
    for o in SUB.OPEN:
        if not o['patterns']:
            logs.append(dict(source_id='R16-3-%s' % o['key'], locator='no search: the rule of DEC-CIN16-SCHED-1 (an object whose state is said to have changed gets no "stood unchanged" row); records %s' % ', '.join(o['ids']),
                             date_searched=TODAY, result='negative', note=o['why']))
            continue
        for pat in o['patterns']:
            rx = re.compile(pat, re.I)
            counts = {}
            first = []
            for g, pref in groups.items():
                nf = nh = 0
                for p in files:
                    rel = os.path.relpath(p, LIB)
                    if not rel.startswith(pref if isinstance(pref, tuple) else (pref,)):
                        continue
                    t = text_of(rel)
                    hits = list(rx.finditer(t))
                    if hits:
                        nf += 1
                        nh += len(hits)
                        if len(first) < 3:
                            m = hits[0]
                            first.append('%s: "%s"' % (rel, t[max(0, m.start() - 60):m.end() + 60]))
                counts[g] = '%d hit(s) in %d file(s)' % (nh, nf)
            logs.append(dict(source_id='R16-3-%s' % o['key'], locator='tmp/library whole held corpus without the rosters (%d text files, whitespace collapsed, line-end hyphens joined); case-insensitive regex /%s/; subject: %s (%s)' % (len(files), pat, o['what'], ', '.join(o['ids'])),
                             date_searched=TODAY, result='negative', note='%s. Read for this entry: %s. Result: %s' % ('; '.join('%s: %s' % kv for kv in counts.items()), ' | '.join(first)[:900] or 'no hit', o['why'])))
    path = os.path.join(GOV, 'register', 'search_logs', 'cinema16-q03-schedule-rows.json')
    json.dump(logs, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('wrote %s (%d entries)' % (os.path.relpath(path, ROOT), len(logs)))


def cmd_register():
    """register/proposed/cinema16/q03-schedule-rows.md: one proposed entry for the objects that stay open and for the objects that share a row's id without a source of their own."""
    res = json.load(open(os.path.join(HERE, 'check_result.json'), encoding='utf-8'))
    patch = json.load(open(PATCH, encoding='utf-8'))
    still = [i['item'].split('/')[-1] for i in res['items'] if i['after'] == 'FAIL']
    shared = [i['item'].split('/')[-1] for i in res['items'] if i['after'] == 'PASS' and i['shares_id_only']]
    link_only = [i['item'].split('/')[-1] for i in res['items'] if i['after'] == 'PASS' and i['item'].split('/')[-1] in ('RL-006',)]
    n_rows, n_rec = len(patch['rows']), len(patch['records_added'])
    only_during = [r['id'] + ' ' + r['object_ids'][0] for r in patch['rows'] if {patch['evidence'][e]['basis'] for e in r['evidence_ids']} == {'stood_during'}]
    opens = '; '.join('**%s** (%s): %s' % (o['key'], ', '.join(o['ids']), o['why']) for o in SUB.OPEN)
    sh = '; '.join('**%s**: %s share the id %s' % (s['key'], ', '.join(s['shares']), ','.join(s['ids'])) for s in SUB.ROWS if s['shares'])
    md = """# q03-schedule-rows: objects with no 'stood unchanged' row, and objects that share a row's id without a source of their own (Round 16, R16-3, 2026-12-23; updates EG-0963, EG-0961, EG-0962 and EG-0964 for the schedule check; the staged change is `horde/cinema-2026-12-20/round16/staging/schedule-rows/`)

| Field | Content |
|---|---|
| ID | q03-schedule-rows (PROPOSED; updates EG-0963, which stays the entry for the schedule question; no EG number assigned) |
| Requirement IDs | R02, R13 |
| Category | evidence missing (existence in July 1863) for %d of the 83 objects; %d more are cleared by a shared id and are listed here so that they are not hidden |
| Description | Round 15's Q03.3 failed 83 items on the schedule check only (record-no-schedule-row 24, building-no-schedule-row 12, marker-no-schedule 32, road-no-schedule 10, building-no-record 5). Decision DEC-CIN16-SCHED-1 allows a row 'stood unchanged' at tier inferred only where a held non-lead source states the object before or during the battle and says nothing of a change. The patch writes %d rows (S-089 to S-%03d) and %d new records; %d of the 83 items pass on it by the gate's own Q03.3 tests (applied in memory, `build_patch.py check`), %d still fail. **Open (no row)**: %s. |
| Objects that pass only by sharing the id of a covered object | %s. The row names the farm record (the id the drawn objects share); the quote supports the house (or the named building), not these Warren-plate symbols (a survey of 1868-69, five years after the battle). They are drawn already; the row adds the state 'Standing (inferred, no transition printed)' to them. They stay open gaps here: a source that dates each building before 1 July 1863 is needed, or the crosswalk (app/tools/build-structures3d.mjs XW) must give them a part of their own. |
| Why literal 100%% is not possible or blocked | The held corpus has no document that dates these buildings: the HABS records of the Culp, Slyder and other farms are not held (the folders under web/nps/NPS-HABS-* are empty), the Hopkins map of 1858 is not among the held texts, the 1868-69 Warren plate is a survey of five years after the battle, and the Pickett's Charge CLI the registry cites for the Schultz house prints no entry for it. Where a source says that a state changed (a barn burned, a summer kitchen under construction, fences burned) the rule of the decision forbids a 'stood unchanged' row. |
| Evidence searched | The whole held corpus without the rosters (1961 text files), dated 2026-12-23: `register/search_logs/cinema16-q03-schedule-rows.json` (pattern and hit count per source group for every subject, the first hits read, the reading); the sources that gave a row are quoted in `staging/schedule-rows/schedule_rows.patch.json` (36 evidence entries, 38 quote segments, each re-read against the held text by `build_patch.py verify`; the Official Records passages by `tools/bt/or27_find.py --verify`). |
| Autonomous substitute applied | A row only where the evidence exists; the object left open otherwise, still drawn as before (no object is removed or hidden). Rows say in their notes which objects the quotes cover and which only share the id. |
| Strongest evidence-based reconstruction | The %d rows (tier inferred): the Brien, Codori, Slyder, Thompson, Rogers, McMillan, Warfield, Snyder and Bushman buildings; the Courthouse and Christ Lutheran Church (period newspaper advertisements of 1857-1860); the Dobbin, Garlach and Sheads houses and McAllister's Mill (new records); the Cemetery Ridge walls (a pre-existing feature, no construction); the Baltimore, Chambersburg, Taneytown, Wheatfield, Emmitsburg, Harrisburg and York roads and the turnpikes record. |
| Confidence tier | inferred (every row): the date inside July and the exact state are printed by no source; 'stood_during' evidence (a building named in the action of 1-3 July, not under construction) is read as standing the day before |
| Competing values | None for the rows. Noticed: the Wentz barn (burned on 2 July per the 2nd New Hampshire; 'damaged by shell fire but still intact on July 3' per the NPS historian, A Common Pride and Fame Part II) is a conflict that stops the Wentz row; the record RD-baltimore-pike's 'chartered 1807 as the Gettysburg and Petersburg Turnpike' is the PDF's and no held text equates that turnpike with the Baltimore Pike (the 1886 history charters it in 1807 and names no road). |
| Product marking | Every new state text reads 'Standing (inferred, no transition printed)' (it matches the existing rule for a standing object in visual-state.mjs: no change is drawn) and each row's `tier` is inferred. |
| Visual and audio impact | None drawn: the new rows give the objects the state they already have. The state card shows the new text instead of 'no scheduled state'. |
| How it would be closed | HABS data pages for the Culp, Slyder (barn), Bushman, Biggs, Weikert and Hummelbaugh farms (loc.gov; archive.org data hosts are refused by the proxy), the Hopkins map of Adams County 1858 and the 1860 census/tax lists read from scans, the damage claims of 1863-1879 (the Brien and Warfield claims are cited by NPS studies but not held), the Bachelder 1876 and Warren 1868-69 sheets read as images with the farm symbols matched to the 1858 map, and the National Register documentation 2004 (cited by the CLIs, not held). |
| Owner decision requested | (1) Whether 'stood_during' evidence (the building is named in the action of 1-3 July and not said to be under construction) may stand as existence before 1 July at tier inferred; if not, the rows built on it alone (%s) are struck: their `evidence_ids` carry the class and basis of every quote. (2) Whether the objects that share a row's id are to be split into parts of their own (a crosswalk change) so that the row stays with the documented building. (3) Whether a crossing (BR-*, RL-*) is judged through its road record (proposal (c) of the round 16 plan). |
| Status | open (proposed by round 16, R16-3; not yet in register/) |
""" % (len(still), len(shared), n_rows, 88 + n_rows, n_rec, 83 - len(still), len(still), opens, sh, n_rows, '; '.join(only_during))
    path = os.path.join(GOV, 'register', 'proposed', 'cinema16', 'q03-schedule-rows.md')
    open(path, 'w', encoding='utf-8').write(md)
    print('wrote %s (%d open, %d shared-id, %d chars)' % (os.path.relpath(path, ROOT), len(still), len(shared), len(md)))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'build': cmd_build, 'verify': cmd_verify, 'check': cmd_check, 'searches': cmd_searches, 'register': cmd_register}.get(cmd, lambda: print(__doc__))()
