"""DEC-RECON-ROSTER-1: the roster merge (units of the Official Records tables that the roster lacked).
Positive: every group file written by this pass passes the checker; the merge file is the one the group files and kit-links.json give; every linked unit stands in units.json under the parent the unit record names, with no gate of
its own and the roster status of its record; the kit evidence names no linked kit id any more and the gap stamps are the ones of the gaps as they stand; the committed Q01 record has no `roster-missing` item left but the ones
named in the decision; no copy-audit hit.
Negative controls: a link whose claim is a gap record, a tier that is not documented or inferred, a parent that differs from the record, or a missing claim stops the merge; a quote that the text does not hold is not found by the
checker's own search; an evidence line that still names a linked kit id fails `--check`."""
import copy, glob, gzip, importlib.util, json, os, re, subprocess, sys, tempfile
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
UND = os.path.join(BT, 'history', 'undrawn')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(UND, 'tools'))
J = lambda p: json.load(open(p, encoding='utf-8'))
KL = J(os.path.join(UND, 'kit-links.json'))
LINKS = KL['links']      # the merged links (DEC-RECON-ROSTER-2: `deferred` is empty, the three sets of DEC-RECON-ROSTER-1 are merged)
ADDED = KL['added']      # confirmed `add` records with no kit record, merged with a MARKED RECONSTRUCTION row of the table (EG-RECON-ROSTER-6)
ADDED_DEFERRED = KL['added_deferred']      # the same kind of record, held back each with its reason
ADD = J(os.path.join(UND, 'roster-additions.json'))
UNITS = {u['id']: u for u in J(os.path.join(BT, 'history', 'units.json'))['units']}
GROUPS = sorted({l['group'] for l in LINKS} | {os.path.basename(p)[:-6] for p in glob.glob(os.path.join(UND, '*.jsonl')) if os.path.basename(p)[:-6] not in ('us-hq-artres', 'us-1c-1d-art', 'us-1c-2d-3d', 'us-2c-1d-art')})


def run(*a):
    return subprocess.run([sys.executable, '-I', *a], capture_output=True, text=True, cwd=ROOT)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.mark.parametrize('gid', GROUPS)
def test_group_file_passes_the_checker(gid):
    r = run(os.path.join(UND, 'tools', 'check_undrawn.py'), gid)
    assert r.returncode == 0, r.stdout[-800:] + r.stderr[-400:]
    assert ' 0 errors, 0 warnings' in r.stdout, r.stdout[-400:]


def test_merge_file_is_in_step():
    r = run(os.path.join(ROOT, 'tools', 'bt', 'roster_merge.py'), '--check')
    assert r.returncode == 0, r.stdout + r.stderr


def test_every_addition_is_in_the_tree_without_a_gate_of_its_own():
    assert ADD['count'] == len(ADD['units']) == len({l['roster'] for l in LINKS}) + len(ADDED)      # DEC-RECON-ROSTER-2: 78 links (the 13 of round 1, the 64 held back, CS.SCSSBN) and 6 added units with no kit record
    for a in ADD['units']:
        u = UNITS[a['id']]
        assert u['parent'] == a['parent'] and a['id'] in UNITS[a['parent']]['children'], a['id']
        assert u['source'] == 'UNDRAWN-ROSTER' and u['own_gate'] is False, a['id']
        assert u['status'] == a['status'] and u['level'] == a['level'] and u['arm'] == a['arm']
        assert 'roster_addition' in u['flags']
        if a['status'] in ('never_on_field', 'never_main_field'):
            assert u['status'] != 'on_field'


def test_placeholders_are_marked_reconstructed_and_not_drawn():
    ph = [a for a in ADD['units'] if 'reconstructed_roster_unit' in a['flags']]
    assert len(ph) == 2
    for a in ph:
        assert a['status'] == 'never_on_field' and a['tier'] == 'plausible-procedural'
        assert any('RECONSTRUCTED, not documented' in n for n in UNITS[a['id']]['notes'])


def test_arrivals_file_is_not_edited_by_the_merge():
    arr = open(os.path.join(BT, 'history', 'arrivals.json'), encoding='utf-8').read()
    assert not any(a['id'] in arr for a in ADD['units'])      # a merged unit arrives with the gate of its formation, never with one of its own


def test_no_linked_kit_id_in_the_evidence_and_stamps_in_step():
    assert run(os.path.join(ROOT, 'tools', 'bt', 'roster_rekey_evidence.py'), '--check').returncode == 0
    r = run(os.path.join(ROOT, 'tools', 'bt', 'roster_restamp_gaps.py'), '--check')
    assert r.returncode == 0, r.stdout + r.stderr
    gd = J(os.path.join(BT, 'kit', 'evidence', 'groups.json'))      # (the plan is not a fixed point: `kit_evidence_plan.py --check` differs at the tip too, because units.json carries values the plan reads)
    ids = {u['unit_id'] for g in gd['groups'] for u in g['units']}
    assert not ({k for l in LINKS for k in [l['kit']]} & ids), 'the plan still holds a linked kit record as a unit of its own'
    assert {l['roster'] for l in LINKS} <= ids


def test_table_has_a_row_per_added_unit_and_no_kit_stray_for_it():
    T = J(os.path.join(BT, 'kit', 'verified_oob.json'))['units']
    for a in ADD['units']:
        assert a['id'] in T and T[a['id']]['in_roster'] is True, a['id']
        for k in a['kit']:
            assert k not in T, k
    for a in ADDED:                                    # DEC-RECON-ROSTER-2: a unit with no kit record has a row that is a MARKED reconstruction, never a verified one
        r = T[a['roster']]
        assert r['reconstruction']['id'] == 'EG-RECON-ROSTER-6' and r['reconstruction']['statement'].startswith('RECONSTRUCTED, not documented'), a['roster']
        assert r['reconstruction']['tier'] in ('inferred', 'plausible-procedural') and r['status'] in ('unverified', 'partly'), a['roster']
        assert a['roster'] not in {u for lk in LINKS for u in [lk['roster']]}, 'a unit with no kit record is not also a link'


def test_q01_roster_missing_left():
    q = J(os.path.join(BT, 'GOVERNANCE', 'gate_results', 'Q01.json'))
    miss = [i['subjects'][0] for i in q['items'] if i['check'] == 'Q01.2' and i['result'] == 'FAIL' and 'is missing from the layer' in (i['reason'] or '')]
    non_sup = [m for m in miss if '.SUP.' not in m]
    assert KL['deferred'] == [], 'DEC-RECON-ROSTER-2 merged the 64 units of DEC-RECON-ROSTER-1 that were held back'
    assert sorted(non_sup) == [], non_sup      # none is left: the 64 held back are merged and CS.SCSSBN is linked (its evidence line moved to cs-pender)
    assert not ({l['kit'] for l in LINKS} & set(non_sup)), 'a linked kit record is still missing from the layer'


def test_copy_audit_is_clean():
    r = run(os.path.join(ROOT, 'tools', 'bt', 'copy_audit.py'), '--pack')
    assert r.returncode == 0 and re.search(r'\b0 blocking hit', r.stdout), r.stdout[-300:]


# ---------------------------------------------------------------------------------------------------------- negative controls
def _merge_in(tmp, mutate):
    m = load('roster_merge_t', os.path.join(ROOT, 'tools', 'bt', 'roster_merge.py'))
    for g in {l['group'] for l in LINKS} | {a['group'] for a in ADDED}:
        open(os.path.join(tmp, g + '.jsonl'), 'w', encoding='utf-8').write(open(os.path.join(UND, g + '.jsonl'), encoding='utf-8').read())
    doc = J(os.path.join(UND, 'kit-links.json'))
    mutate(doc, tmp)
    json.dump(doc, open(os.path.join(tmp, 'kit-links.json'), 'w', encoding='utf-8'))
    m.UND = tmp
    return m


def test_merge_control_unmodified_copy_builds():
    with tempfile.TemporaryDirectory() as tmp:
        m = _merge_in(tmp, lambda d, t: None)
        assert m.build()['count'] == ADD['count']


def test_merge_refuses_a_missing_claim():
    with tempfile.TemporaryDirectory() as tmp:
        def mut(d, t):
            d['links'][0]['claims'] = ['U-nowhere-9999']
        with pytest.raises(SystemExit):
            _merge_in(tmp, mut).build()


def test_merge_refuses_a_parent_that_differs_from_the_record():
    with tempfile.TemporaryDirectory() as tmp:
        def mut(d, t):
            l = next(x for x in d['links'] if not x.get('reconstruction'))
            l['parent'] = 'cs-anv'
        with pytest.raises(SystemExit):
            _merge_in(tmp, mut).build()


def test_merge_refuses_a_tier_that_is_not_documented_or_inferred():
    with tempfile.TemporaryDirectory() as tmp:
        def mut(d, t):
            l = next(x for x in d['links'] if not x.get('reconstruction'))
            p = os.path.join(t, l['group'] + '.jsonl')
            rows = [json.loads(x) for x in open(p, encoding='utf-8')]
            for r in rows:
                if r['claim_id'] == l['claims'][0]:
                    r['tier'] = 'plausible-procedural'
            open(p, 'w', encoding='utf-8').write(''.join(json.dumps(r) + '\n' for r in rows))
        with pytest.raises(SystemExit):
            _merge_in(tmp, mut).build()


def test_merge_refuses_a_link_carried_by_a_gap_record_when_it_is_not_a_reconstruction():
    with tempfile.TemporaryDirectory() as tmp:
        def mut(d, t):
            l = next(x for x in d['links'] if x.get('reconstruction'))
            l['reconstruction'] = False
        with pytest.raises(SystemExit):
            _merge_in(tmp, mut).build()


def test_checker_does_not_find_an_invented_quote():
    import check_undrawn as CU
    repo = CU.Repo()
    assert CU.find_quote(repo, 'OR27-2', 'the Morris battery stood at the peach orchard at noon on the second of July') == []
    assert len(CU.find_quote(repo, 'OR27-2', 'Orange (Virginia) Artillery, Capt. C. W. Fry')) == 1      # control: a printed line is found


def test_rekey_check_fails_on_a_line_that_still_names_a_kit_id():
    rk = load('rk_t', os.path.join(ROOT, 'tools', 'bt', 'roster_rekey_evidence.py'))
    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, 'g.jsonl'), 'w', encoding='utf-8').write(json.dumps({'type': 'evidence', 'id': 'g:0001', 'unit_id': 'CS.CAV.4NC'}) + '\n')
        rk.EV = tmp
        assert rk.main(['--check']) == 1
        open(os.path.join(tmp, 'g.jsonl'), 'w', encoding='utf-8').write(json.dumps({'type': 'evidence', 'id': 'g:0001', 'unit_id': 'cs-cav-robertson-4nc'}) + '\n')
        assert rk.main(['--check']) == 0


def test_a_kit_that_is_kept_as_a_stray_is_not_rekeyed():
    rk = load('rk_t2', os.path.join(ROOT, 'tools', 'bt', 'roster_rekey_evidence.py'))
    assert 'US.CAV.3WV' not in rk.mapping()


def test_held_back_added_units_are_confirmed_by_a_unit_record_with_a_reason_and_not_in_the_tree():
    d = ADDED_DEFERRED
    assert len(d) == 14 and all(x['deferred'] and len(x['deferred']) > 60 and x['roster'] not in UNITS for x in d)      # 13 cavalry companies (no kit card: Q20), 3 + 4 batteries under Cutts' and Poague's battalions (stand-in windows), the 2 Richmond Howitzers (joint unit), the 4th New Jersey (no place), the section of 3d Pennsylvania Heavy Artillery H (inventory)      # DEC-RECON-Q20-1: 14 (24 before): 10 of the 13 cavalry companies are merged with a marked reconstruction card; the 3 that stand only at the edge of the ground are held back (EG-RECON-Q20-15), with 3 + 4 batteries under Cutts' and Poague's battalions, the 2 Richmond Howitzers, the 4th New Jersey's 3 companies (its place) and the section of Battery H
    rows = {}
    for x in d:
        rows.setdefault(x['group'], {r['claim_id']: r for r in map(json.loads, open(os.path.join(UND, x['group'] + '.jsonl'), encoding='utf-8'))})
        assert any(rows[x['group']][c]['kind'] == 'unit' for c in x['claims']), x['roster']      # confirmed in its group file
    assert not ({x['roster'] for x in d} & {a['roster'] for a in ADDED}), 'a unit is merged or held back, never both'


def test_added_units_have_their_group_record_and_stand_in_the_tree_with_the_marked_row():
    assert len(ADDED) == 16      # DEC-RECON-Q20-1: 16 (6 before): ten cavalry companies of headquarters escorts and guards are merged, each with a marked reconstruction card (EG-RECON-Q20-1 to -10)
    for a in ADDED:
        u = UNITS[a['roster']]
        assert u['parent'] == a['parent'] and 'reconstructed_roster_row' in u['flags'] and u['source'] == 'UNDRAWN-ROSTER', a['roster']
        assert any('RECONSTRUCTED row' in n and 'EG-RECON-ROSTER-6' in n for n in u['notes']), a['roster']


def test_merge_refuses_an_added_unit_whose_record_differs():
    with tempfile.TemporaryDirectory() as tmp:
        def mut(d, t):
            d['added'][0]['parent'] = 'cs-anv'
        with pytest.raises(SystemExit):
            _merge_in(tmp, mut).build()
    with tempfile.TemporaryDirectory() as tmp:
        def mut(d, t):
            d['added'][0]['claims'] = ['U-nowhere-9999']
        with pytest.raises(SystemExit):
            _merge_in(tmp, mut).build()
    with tempfile.TemporaryDirectory() as tmp:
        def mut(d, t):
            d['added'].append(dict(d['added'][0], roster=d['links'][0]['roster']))      # an added unit that is also a link
        with pytest.raises(SystemExit):
            _merge_in(tmp, mut).build()


def test_scssbn_evidence_line_stands_in_the_group_that_holds_its_unit():
    import re as _re
    ev = lambda g: [json.loads(l) for l in open(os.path.join(BT, 'kit', 'evidence', g + '.jsonl'), encoding='utf-8') if l.strip()]
    assert not [o for o in ev('army-hq') if o.get('id') == 'army-hq:0151' or o.get('unit_id') == 'CS.SCSSBN']
    mv = [o for o in ev('cs-pender') if o.get('unit_id') == 'cs-3c-pender-mcgowan-haskell']
    assert len(mv) == 1 and mv[0]['id'] == 'cs-pender:0215' and mv[0]['report_id'] == 'OR27-2-R557' and mv[0]['offset'] == 2471339 and mv[0]['tier'] == 'inferred'
    assert mv[0]['quote'].startswith('This battalion of sharpshooters, led by the gallant Haskell') and 'Moved from army-hq:0151' in mv[0]['note']
    assert run(os.path.join(ROOT, 'tools', 'bt', 'roster_relink_scssbn.py'), '--check').returncode == 0
    assert any(l['kit'] == 'CS.SCSSBN' and l['roster'] == 'cs-3c-pender-mcgowan-haskell' for l in LINKS)


def test_relink_tool_moves_one_line_once_and_keeps_every_word_of_it():
    rl = load('rl_t', os.path.join(ROOT, 'tools', 'bt', 'roster_relink_scssbn.py'))
    line = {'type': 'evidence', 'id': 'army-hq:0151', 'unit_id': 'CS.SCSSBN', 'field': 'roster', 'tier': 'inferred', 'offset': 2471339, 'quote': 'a quote', 'note': 'n.'}
    other = {'type': 'evidence', 'id': 'cs-pender:0007', 'unit_id': 'x', 'quote': 'q'}
    with tempfile.TemporaryDirectory() as tmp:
        w = lambda f, rows: open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='').write(''.join(json.dumps(r, separators=(',', ':')) + '\n' for r in rows))
        w('army-hq.jsonl', [line, {'type': 'evidence', 'id': 'army-hq:0152', 'unit_id': 'CS.SS_GENERIC'}]); w('cs-pender.jsonl', [other])
        rl.EV = tmp
        assert rl.run(True) == 1                                       # control: the line still stands in the wrong group
        assert rl.run(False) == 0 and rl.run(True) == 0 and rl.run(False) == 0      # moved once; idempotent
        a = [json.loads(l) for l in open(os.path.join(tmp, 'army-hq.jsonl'), encoding='utf-8')]
        p = [json.loads(l) for l in open(os.path.join(tmp, 'cs-pender.jsonl'), encoding='utf-8')]
        assert [x['id'] for x in a] == ['army-hq:0152'] and [x['id'] for x in p] == ['cs-pender:0007', 'cs-pender:0008']
        assert p[1]['unit_id'] == 'cs-3c-pender-mcgowan-haskell' and p[1]['quote'] == 'a quote' and p[1]['offset'] == 2471339 and p[1]['tier'] == 'inferred' and p[1]['note'].startswith('n. Moved from army-hq:0151')
