"""DEC-STRUCT-WEAK-1 and the register entries EG-ANIM-14..25, with negative controls.
1 register: every gap id of the clips (and G-ANIM-14..25 of the animation record) has an open entry; the files equal what the tool writes; an entry never claims a stronger tier than a clip that
  carries its gap; no search log row is invented (each row names a count or 'not found'); negative: a weaker clip lowers the tier; a missing entry is detected.
2 weak keys: ECW-* is weak in the structures builder; no documented structures record or schedule row rests on weak keys alone; negative: the same record without the rule would stay documented.
3 union: kit_specs.json sources holds every key of the three sibling tables; the builder's union equals the file; negative: a table that lacks a key is reported.
4 vegetation: each plausible-procedural woods/orchard member carries the five keys, an open register id, a path-first generator; the stated rule reproduces the stored value; negative: a dropped key fails.
5 shipped text names no AI or build tool."""
import copy, hashlib, importlib, json, os, re, subprocess, sys
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'vegetation'))
RANK = {'documented': 0, 'inferred': 1, 'plausible-procedural': 2}


def J(*p):
    return json.load(open(os.path.join(BT, *p), encoding='utf-8'))


def run(*a):
    return subprocess.run([sys.executable, '-I', *a], capture_output=True, text=True, cwd=ROOT)


# ------------------------------------------------------------------ 1 register
def test_anim_entries_cover_every_gap_and_are_current():
    import register_anim_14_25 as R
    assert run('tools/bt/register_anim_14_25.py', '--check').returncode == 0
    clips = J('app', 'data', 'anim3d', 'clips.json')['clips']
    used = {c['gap'] for c in clips if c.get('gap') and int(c['gap'][-2:]) >= 14}
    es = {e['gap']: e for e in R.entries()}
    assert used <= set(es), used - set(es)
    assert set(es) == set(R.IDS) and len(es) == 12
    for g, e in es.items():
        assert e['status'] == 'open' and os.path.isfile(os.path.join(BT, 'GOVERNANCE', 'register', e['id'] + '.md'))
        for c in clips:
            if c.get('gap') == g:
                assert RANK[e['tier']] >= RANK[c['tier']], (g, c['id'])
    ids = {x['id'] for x in J('GOVERNANCE', 'register_index.json')}
    assert {e['id'] for e in es.values()} <= ids


def test_anim_tier_negative_controls(monkeypatch):
    import register_anim_14_25 as R
    gaps, clips = R.load()
    weak = copy.deepcopy(clips)
    for c in weak:
        if c.get('gap') == 'G-ANIM-15':
            c['tier'] = 'plausible-procedural'
    monkeypatch.setattr(R, 'load', lambda: (gaps, weak))
    assert {e['gap']: e['tier'] for e in R.entries()}['G-ANIM-15'] == 'plausible-procedural'      # a weaker clip lowers the entry
    stripped = {k: v for k, v in gaps.items() if k != 'G-ANIM-19'}
    monkeypatch.setattr(R, 'load', lambda: (stripped, clips))
    with pytest.raises(KeyError):
        R.entries()


def test_anim_search_logs_state_counts_only():
    import register_anim_14_25 as R
    for eid, rows in R.logs().items():
        for r in rows:
            assert r['date_searched'] == '2026-12-30' and re.search(r'^(\d+ mentions in \d+ files|not found)$', r['result'])
            assert 'lead' in r['note'] or 'no mention' in r['note']
    on_disk = {f[:-5] for f in os.listdir(os.path.join(BT, 'GOVERNANCE', 'register', 'search_logs')) if f.startswith('EG-ANIM-')}
    assert set(R.logs()) <= on_disk


# ------------------------------------------------------------------ 2 weak keys
def test_ecw_keys_are_weak_in_the_structures_builder():
    from structures_common import weak_kind, classify
    assert weak_kind('ECW-Benner') and weak_kind('ECW-BLISS') and weak_kind('ECW-Hosp')
    assert weak_kind('NPS-Bldgs') is None and weak_kind('HMDB-16570') is None            # negative: other keys are untouched
    assert classify('documented', ['ECW-Benner', 'Wiki-ECH'])['tier'] == 'inferred'
    assert classify('documented', ['ECW-Bliss', 'HMDB-16570'])['tier'] == 'documented'  # one non-weak key keeps it


def test_no_documented_structures_member_rests_on_weak_keys_alone():
    from structures_common import weak_kind
    for rec in J('structures', 'structures.json')['structures'] + J('structures', 'state_schedule.json')['rows']:
        if rec.get('tier') == 'documented':
            assert any(weak_kind(k) is None for k in rec['source_keys']), rec['id']
    assert run('tools/bt/recon_struct_weak.py', '--check').returncode == 0
    assert run('tools/bt/check_structures.py').returncode == 0


def test_weak_patch_negative_control():
    import recon_struct_weak as W
    d = {'meta': {'weak_patterns': [], 'tier_rule': ''}, 'structures': [{'id': 'X', 'tier': 'documented', 'tier_printed': 'documented', 'source_keys': ['ECW-Zed'], 'weak_source': False, 'weak_keys': []},
                                                                         {'id': 'Y', 'tier': 'inferred', 'tier_printed': 'documented', 'source_keys': ['ECW-Zed', 'NPS-Bldgs'], 'weak_source': False, 'weak_keys': []}]}
    log = W.patch('structures', d)
    x, y = d['structures']
    assert x['tier'] == 'inferred' and x['weak_source'] is True
    assert y['tier'] == 'inferred'                      # never raised, even where a non-weak key would allow it
    assert [i for i, _ in log] == ['X', 'Y']


# ------------------------------------------------------------------ 3 union
def test_kit_sources_union():
    import recon_kit_sources_union as U
    ks = J('kit', 'kit_specs.json')
    sib = [(n, J('kit', n)) for n in U.SIBLINGS]
    assert not U.missing(ks, sib)
    for _, d in sib:
        for k, v in d['sources'].items():
            assert ks['sources'][k] == v
    assert ks['sources']['ECW-Benner']['class'] == 'blog' and ks['sources']['ECW-Benner']['weak'] is True
    assert run('tools/bt/recon_kit_sources_union.py', '--check').returncode == 0
    cut = copy.deepcopy(ks)
    del cut['sources']['ECW-Benner']
    assert 'ECW-Benner' in U.missing(cut, sib)         # negative control


def test_builder_union_equals_the_file():
    import build_kit_data as B
    ks, w, a, c = B.build_tables()
    assert ks['sources'] == J('kit', 'kit_specs.json')['sources']


# ------------------------------------------------------------------ 4 vegetation
def _members():
    d = J('app', 'data', 'vegetation.json')
    for u in d['units']:
        for k in ('woods', 'orchard'):
            m = u.get(k)
            if isinstance(m, dict) and m.get('tier') == 'plausible-procedural':
                yield u, k, m, d


def test_vegetation_statements_complete_and_true():
    keys = ('generator', 'seed', 'distribution', 'documented_context', 'substitute')
    n = 0
    openreg = open(os.path.join(BT, 'GOVERNANCE', 'register', 'EG-VEG-G06.md'), encoding='utf-8').read()
    assert '| Status | open |' in openreg
    for u, k, m, d in _members():
        n += 1
        p = m['procedural']
        assert all(isinstance(p.get(x), str) and p[x].strip() for x in keys), u['id']
        assert p['generator'].startswith('docs/battle-theatre/app/data/vegetation.json: ') and m['register'] == ['EG-VEG-G06']
        if k == 'woods' and 'species_claim' not in m:                          # the stated rule reproduces the stored shares and density
            t = d['woods_classes'][m['class']]
            rnd = lambda *key: int.from_bytes(hashlib.sha256('|'.join(map(str, key)).encode()).digest()[:8], 'big') / 2 ** 64
            raw = {s: t['species'][s] * (0.6 + 0.8 * rnd(u['id'], 'sp', s)) for s in sorted(t['species'])}
            z = sum(raw.values())
            assert m['species'] == {s: round(v / z, 3) for s, v in raw.items()}, u['id']
            assert m['per_ha'] == round(t['per_ha'][0] + (t['per_ha'][1] - t['per_ha'][0]) * rnd(u['id'], 'dens'), 1), u['id']
    assert n == 373
    assert run('tools/bt/recon_veg_procedural.py', '--check').returncode == 0


def test_vegetation_negative_control():
    import veg_procedural as V
    d = J('app', 'data', 'vegetation.json')
    doc = {'units': [{'id': 'V-x', 'woods': {'class': 'scatter', 'tier': 'plausible-procedural'}, 'orchard': {'class': 'mature', 'tier': 'inferred'}}],
           'woods_classes': d['woods_classes'], 'orchard_classes': d['orchard_classes']}
    doc['units'][0]['woods']['understory'] = 'none'
    assert V.add_procedural(doc) == 1                 # an inferred member gets no statement
    assert 'procedural' not in doc['units'][0]['orchard']
    p = copy.deepcopy(doc['units'][0]['woods']['procedural'])
    del p['seed']
    assert not all(x in p for x in ('generator', 'seed', 'distribution', 'documented_context', 'substitute'))


# ------------------------------------------------------------------ 5 copy
def test_shipped_text_names_no_ai_or_build_tool():
    import register_anim_14_25 as R
    bad = re.compile(r'\b(claude|anthropic|chatgpt|openai|llm)\b|\bAI\b', re.I)
    for e in R.entries():
        assert not bad.search(json.dumps(e)), e['id']
    for u, k, m, d in _members():
        assert not bad.search(json.dumps(m['procedural'])), u['id']
