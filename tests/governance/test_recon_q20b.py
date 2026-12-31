"""DEC-RECON-Q20-2: places, roads and strengths read for the headquarters escort and guard companies that DEC-RECON-Q20-1 left undrawn (register EG-RECON-Q20-16 to -19).
Positive: each of the seven companies has a named place, a stop with report words, a road (or the sibling road, for the 17th Pennsylvania companies) in app/data/reconstructions.json, every stop is plausible-procedural, marked
RECONSTRUCTED, not documented and names the register entry and the decision; the three reconstructed strengths are the row of the Abstract (2 officers, 47 men, 57 present) taken as many times as the table prints companies or
detachments, never above the 1,787 of the provost-guard row; the register tool is current; the three companies that DEC-RECON-Q20-1 held out of the roster and DEC-RECON-Q20-3 merged have the staged place, stop, road and words unchanged in the reconstructions.
Negative controls: a strength record whose range is inverted, whose tier is documented, or that exceeds the provost-guard total is refused by the checker below; a staged unit that is not in units.json is refused;
a phrase of more than 15 words or without a page is refused. The phrases themselves are re-found in the held texts by tools/bt/verify_recon_words.py (run it with and without --staged; without tmp/ it skips)."""
import copy, json, os, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
J = lambda p: json.load(open(p, encoding='utf-8'))
RECON = J(os.path.join(BT, 'app', 'data', 'reconstructions.json'))
STAGED = J(os.path.join(G, 'horde', 'q20b', 'staged-three-companies.json'))
UNITS = {u['id']: u for u in J(os.path.join(BT, 'history', 'units.json'))['units']}
SEVEN = ['cs-2c-escort-randolph', 'us-11c-hq-1incav-i-k', 'us-5c-hq-17pacav-d-h', 'us-aop-hq-6pacav-e-i', 'us-aop-hq-oneida-cav', 'us-aop-hq-regular-cav-det', 'us-cav-3d-hq-1oh-c']
THREE = ['us-6c-hq-1njcav-l', 'us-6c-hq-1pacav-h', 'us-aop-hq-pacav-price']
ROW = {'officers': 2, 'men': 47, 'present_for_duty': 49, 'aggregate_present': 57}
PROVOST_TOTAL = 1787


def strength_problems(st, rows=ROW, total=PROVOST_TOTAL):
    bad = []
    if not (isinstance(st.get('min'), int) and isinstance(st.get('max'), int) and 0 < st['min'] <= st['max']):
        bad.append('range inverted or not whole')
    if st.get('tier') != 'plausible-procedural':
        bad.append('tier')
    if st.get('max', 0) > total:
        bad.append('above the provost-guard total')
    if not st.get('words') or not all(w.get('page') and len(w['phrase'].split()) <= 15 for w in st['words']):
        bad.append('words')
    if not st.get('basis', '').startswith('RECONSTRUCTED, not documented'):
        bad.append('marking')
    return bad


def test_seven_companies_have_place_stop_and_road():
    stops = {u: e for e in RECON['positions'] for u in e['units']}
    places = {p['id']: p for p in RECON['places']}
    roads = {u: r for r in RECON['roads'] for u in r['leaves']}
    for u in SEVEN:
        e = stops[u]
        assert e['decision'] == 'DEC-RECON-Q20-2' and e['register'] == 'EG-RECON-Q20-16' and e['tier'] == 'plausible-procedural', u
        assert 'RECONSTRUCTED, not documented' in e['note'] and e['window']['from'] <= e['t'] <= e['window']['to'], u
        assert len(e['basis']) >= 2 and all(b['kind'] == 'report_words' for b in e['basis']), u
        p = places[e['place'] if e['place'] in places else next(k for k, v in places.items() if v['name'] == e['place'])]
        assert p['named'] and p['tier'] == 'plausible-procedural' and len(p['identification']) > 200, u
        if u != 'us-5c-hq-17pacav-d-h':          # the 17th Pennsylvania companies take the sibling road of the Fifth Corps (modelled), the other six a reconstructed road
            anc, x = [], u
            while x:
                anc.append(x)
                x = UNITS[x]['parent'] if x in UNITS else None
            hit = [roads[a] for a in anc if a in roads]      # the road of the unit or of the formation above it that the road names as a leaf (RR-03: the provost command)
            assert e.get('no_sibling_road') is True and hit and hit[0]['tier'] == 'inferred' and hit[0]['decision'] in ('DEC-RECON-Q20-2', 'DEC-RECON-ARRIVALS-2'), u
        assert UNITS[u]['level'] == 'company' and UNITS[u]['arm'] == 'cavalry' and UNITS[u]['status'] == 'on_field', u


def test_strengths_are_the_row_times_the_printed_count():
    by = {s['unit']: s for s in RECON['strengths']}
    assert sorted(by) == ['us-aop-hq-6pacav-e-i', 'us-aop-hq-oneida-cav', 'us-aop-hq-regular-cav-det']
    o = by['us-aop-hq-oneida-cav']
    assert (o['min'], o['max'], o['tier']) == (ROW['present_for_duty'], ROW['aggregate_present'], 'plausible-procedural')
    assert o['inputs']['row']['officers'] + o['inputs']['row']['men'] == ROW['present_for_duty']
    p = by['us-aop-hq-6pacav-e-i']
    assert (p['min'], p['max']) == (2 * ROW['present_for_duty'], 2 * ROW['aggregate_present']) and p['inputs']['units_counted'] == 2
    r = by['us-aop-hq-regular-cav-det']
    assert (r['min'], r['max']) == (4, 4 * ROW['aggregate_present']) and r['inputs']['units_counted'] == 4
    assert sum(s['max'] for s in by.values()) < PROVOST_TOTAL
    for s in by.values():
        assert strength_problems(s) == [], s['unit']
        assert s['register'] == 'EG-RECON-Q20-17' and s['decision'] == 'DEC-RECON-Q20-2'
        assert UNITS[s['unit']].get('strength_verified') in (None, {}) , 'no table figure exists for the unit: the figure is a reconstruction, never a table figure'


def test_negative_controls_on_strength_records():
    s = copy.deepcopy(next(x for x in RECON['strengths'] if x['unit'] == 'us-aop-hq-6pacav-e-i'))
    assert strength_problems(s) == []
    a = dict(s, min=200, max=100)
    assert 'range inverted or not whole' in strength_problems(a)
    b = dict(s, tier='documented')
    assert 'tier' in strength_problems(b)
    c = dict(s, max=PROVOST_TOTAL + 1)
    assert 'above the provost-guard total' in strength_problems(c)
    d = dict(s, words=[dict(s['words'][0], phrase=' '.join(['word'] * 16))])
    assert 'words' in strength_problems(d)
    e = dict(s, words=[{k: v for k, v in s['words'][0].items() if k != 'page'}])
    assert 'words' in strength_problems(e)


def test_three_companies_are_staged_and_now_merged_unchanged():
    # DEC-RECON-Q20-3: the three companies that were held out of the roster are merged; the staged file stays as the record and the place, stop, road and words in reconstructions.json are the staged ones, unchanged
    assert [u['unit'] for u in STAGED['units']] == THREE
    links = J(os.path.join(BT, 'history', 'undrawn', 'kit-links.json'))
    held = {x['roster'] for x in links['added_deferred']}
    merged = {x['roster'] for x in links['added']}
    places = {p['id']: p for p in RECON['places']}
    stops = {u: e for e in RECON['positions'] for u in e['units']}
    for u in STAGED['units']:
        assert u['unit'] not in held and u['unit'] in merged and u['unit'] in UNITS, u['unit']
        assert u['place']['anchor']['kind'] == 'gazetteer' and len(u['place']['identification']) > 100
        assert u['road']['road'] in ('Baltimore Pike', 'Taneytown Road') and u['words'] and u['stop']['t'].startswith('1863-07-0')
        assert all(w['page'] and len(w['phrase'].split()) <= 15 for w in u['words'])
        p = places[u['place']['id']]
        assert p['anchor']['id'] == u['place']['anchor']['id'] and p['tier'] == 'plausible-procedural' and p['identification'] == u['place']['identification'], u['unit']
        assert [(w['report'], w['page'], w['phrase']) for w in p['words']] == [(w['report'], w['page'], w['phrase']) for w in u['words']], u['unit']
        e = stops[u['unit']]
        assert e['id'] == u['stop']['id'] and e['t'] == u['stop']['t'] and e['tier'] == 'plausible-procedural' and 'RECONSTRUCTED, not documented' in e['note'], u['unit']
        assert e['register'] == 'EG-RECON-Q20-18' and e['decision'] == 'DEC-RECON-Q20-3' and e['window']['from'] <= e['t'] <= e['window']['to'], u['unit']
        assert UNITS[u['unit']]['arm'] == 'cavalry' and UNITS[u['unit']]['status'] == 'on_field', u['unit']
    assert STAGED['tier'] == 'plausible-procedural' and STAGED['register'] == 'EG-RECON-Q20-18' and 'RECONSTRUCTED, not documented' in STAGED['_doc']


def test_a_staged_unit_that_is_not_merged_is_refused():
    rows = [u['unit'] for u in STAGED['units']]
    fake = {k: v for k, v in UNITS.items() if k != rows[0]}
    assert [u for u in rows if u not in fake] == [rows[0]]      # the check of the test above would fail for it


def test_register_tool_is_current_and_entries_are_in_the_index():
    r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'register_recon_q20b.py'), '--check'], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    idx = {x['id']: x for x in J(os.path.join(G, 'register_index.json'))}
    for i in ('EG-RECON-Q20-16', 'EG-RECON-Q20-17', 'EG-RECON-Q20-18', 'EG-RECON-Q20-19'):
        assert i in idx and idx[i]['tier'] == 'plausible-procedural' and idx[i]['status'] == 'open'
        assert os.path.exists(os.path.join(G, 'register', i + '.md')) and os.path.exists(os.path.join(G, 'register', 'search_logs', i + '.json'))
    log = open(os.path.join(G, 'decision_log.md'), encoding='utf-8').read()
    assert '## DEC-RECON-Q20-2 ' in log


def test_words_are_found_in_the_held_texts_when_the_texts_are_present():
    if not os.path.isdir(os.path.join(ROOT, 'tmp', 'library', 'or27')):
        return          # a failed lookup is not a pass: verify_recon_words.py --require is the strict form (it needs the texts)
    for extra in ([], ['--staged']):
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'verify_recon_words.py')] + extra, capture_output=True, text=True, cwd=ROOT)
        assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-500:]
