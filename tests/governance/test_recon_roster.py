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
    assert len(d) == 2 and all(x['deferred'] and len(x['deferred']) > 60 and x['roster'] not in UNITS for x in d)      # DEC-RECON-Q20-3: the 2 Richmond Howitzers (the joint record) only (5 before: the 3 cavalry companies with a road and no place on the ground are merged, their place having been read in DEC-RECON-Q20-2; DEC-RECON-Q20-1 had merged the other ten with a marked card); DEC-RECON-ROSTER-3 merged the 7 batteries of Cutts' and Poague's battalions, the 4th New Jersey and the section of Battery H, 3d Pennsylvania Heavy Artillery (14 to 5)
    rows = {}
    for x in d:
        rows.setdefault(x['group'], {r['claim_id']: r for r in map(json.loads, open(os.path.join(UND, x['group'] + '.jsonl'), encoding='utf-8'))})
        assert any(rows[x['group']][c]['kind'] == 'unit' for c in x['claims']), x['roster']      # confirmed in its group file
    assert not ({x['roster'] for x in d} & {a['roster'] for a in ADDED}), 'a unit is merged or held back, never both'


def test_added_units_have_their_group_record_and_stand_in_the_tree_with_the_marked_row():
    assert len(ADDED) == 28      # 3 by DEC-RECON-Q20-3 (the cavalry companies that were held for want of a place: 1st New Jersey Co L, 1st Pennsylvania Co H, Price's regiment), 6 by DEC-RECON-ROSTER-2, 10 by DEC-RECON-Q20-1 (the cavalry companies with a marked card), 9 by DEC-RECON-ROSTER-3 (the Sumter companies, Poague's four batteries, the 4th New Jersey, the section of Battery H)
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


# ---------------------------------------------------------------------------------------------------------------------------------- DEC-RECON-ROSTER-3
NINE = ['cs-3c-anderson-cutts-coa', 'cs-3c-anderson-cutts-cob', 'cs-3c-anderson-cutts-coc', 'cs-3c-pender-poague-albemarle', 'cs-3c-pender-poague-brooke', 'cs-3c-pender-poague-charlottenc', 'cs-3c-pender-poague-madisonms',
        'us-6c-1d-provost-4nj', 'us-cav-2d-mcintosh-3paheavy-h']


def test_roster3_merged_nine_units_stand_in_the_tree_under_their_parents():
    assert set(NINE) <= {a['roster'] for a in ADDED}
    assert not (set(NINE) & {x['roster'] for x in ADDED_DEFERRED})
    for r in NINE:
        assert r in UNITS and UNITS[r]['parent'] == next(a['parent'] for a in ADDED if a['roster'] == r), r
    for f in ('cs-3c-anderson-cutts', 'cs-3c-pender-poague'):
        assert UNITS[f]['children'] and all(UNITS[c]['level'] == 'battery' for c in UNITS[f]['children']), f     # the two leaf battalions are formations of batteries now


def test_attach_pending_every_listed_line_names_its_roster_unit_and_the_check_passes():
    A = load('attach_pending', os.path.join(ROOT, 'tools', 'bt', 'roster_attach_pending.py'))
    assert A.main(['--check']) == 0
    for rid, (group, parent, names, why) in A.ATTACH.items():
        rows = [json.loads(l) for l in open(os.path.join(BT, 'kit', 'evidence', group + '.jsonl'), encoding='utf-8') if l.strip()]
        mine = [o for o in rows if o.get('type') == 'evidence' and o.get('parent_unit_id') == parent and o.get('unit_name') in names]
        assert mine and all(o['unit_id'] == rid for o in mine), rid
        assert len(why) > 40


def test_attach_pending_negative_controls(tmp_path):
    A = load('attach_pending_neg', os.path.join(ROOT, 'tools', 'bt', 'roster_attach_pending.py'))
    ev = tmp_path / 'ev'
    ev.mkdir()
    for g in {v[0] for v in A.ATTACH.values()}:
        src = open(os.path.join(BT, 'kit', 'evidence', g + '.jsonl'), encoding='utf-8').read()
        (ev / (g + '.jsonl')).write_text(src, encoding='utf-8')
    changed, problems = A.run(write=False, ev_dir=str(ev))
    assert changed == [] and problems == []                       # the committed lines are attached already: nothing to change
    # (1) a line of the table below that names no line of the group is a problem, not a silent skip
    saved = dict(A.ATTACH)
    try:
        A.ATTACH['cs-3c-anderson-cutts-coa'] = ('cs-art-3c', 'cs-3c-anderson-cutts', ['Company Z (Nobody), Sumter Battalion'], 'x' * 50)
        changed, problems = A.run(write=False, ev_dir=str(ev))
        assert any('no evidence line' in p for p in problems), problems
    finally:
        A.ATTACH.clear(); A.ATTACH.update(saved)
    # (2) a line attached to ANOTHER unit is a problem and is never re-keyed
    g = ev / 'cs-art-3c.jsonl'
    t = g.read_text(encoding='utf-8')
    assert '"unit_id":"cs-3c-anderson-cutts-cob"' in t.replace('"unit_id": "', '"unit_id":"')
    t = t.replace('"unit_id": "cs-3c-anderson-cutts-cob"', '"unit_id": "cs-3c-anderson-cutts-coa"').replace('"unit_id":"cs-3c-anderson-cutts-cob"', '"unit_id":"cs-3c-anderson-cutts-coa"')
    g.write_text(t, encoding='utf-8')
    changed, problems = A.run(write=False, ev_dir=str(ev))
    assert any('already' in p for p in problems), problems


def test_return_rows_for_the_provost_command_and_the_signal_corps_are_in_the_evidence_and_sum_to_the_printed_total():
    R = load('return_rows', os.path.join(ROOT, 'tools', 'bt', 'roster_add_return_rows.py'))
    assert R.main(['--check']) == 0
    L = R.lines()
    by = {(o['unit_id'], o['value']['men']): o for o in L}
    assert by[('us-aop-hq-provost', 'enlisted_only')]['value']['low'] == 1445 and by[('us-aop-hq-provost', 'officers_only')]['value']['low'] == 84
    assert by[('us-aop-hq-signal', 'officers_only')]['value']['low'] == 6 and ('us-aop-hq-signal', 'enlisted_only') not in by, 'the Signal Corps\' men cell prints dots: no men figure'
    assert 50 + 84 + 40 + 2 + 6 + 759 + 968 + 831 + 837 + 1031 + 603 + 541 + 773 + 104 == R.IDENT['equals'] == 6629      # the officers column of the block of 30 June
    # negative control: a file without the lines reports them missing
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(os.path.join(BT, 'kit', 'evidence', 'army-hq.jsonl'), os.path.join(tmp, 'army-hq.jsonl'))
        txt = [l for l in open(os.path.join(tmp, 'army-hq.jsonl'), encoding='utf-8') if 'us-aop-hq-provost' not in l or '"field":"strength"' not in l]
        open(os.path.join(tmp, 'army-hq.jsonl'), 'w', encoding='utf-8').write(''.join(txt))
        R.FILE = os.path.join(tmp, 'army-hq.jsonl')
        assert R.main(['--check']) == 1


def test_units_without_a_printed_strength_have_a_marked_figure_and_the_returns_are_adopted():
    U = UNITS
    # the command of the Provost-Marshal-General holds its row of the return of 30 June in the table (documented: 84 officers, 1,445 men, 1,787 present); once DEC-RECON-Q20-1 merged two of its cavalry companies it is a formation, so the row is the TOTAL its children share and the unit itself is not adopted as a leaf (DEC-RECON-ROSTER-3: it was adopted as a leaf at 1,529 before)
    assert U['us-aop-hq-provost']['children'] and not U['us-aop-hq-provost'].get('strength_verified')
    T = J(os.path.join(BT, 'kit', 'verified_oob.json'))['units']['us-aop-hq-provost']['strength']['figures']
    assert {(f['basis'], f['men'], f['low'], f['tier']) for f in T} >= {('present_for_duty', 'enlisted_only', 1445, 'documented'), ('present_for_duty', 'officers_only', 84, 'documented'), ('aggregate_present', 'aggregate', 1787, 'documented')}
    for uid in ('cs-anv-hq', 'cs-1c-art'):
        sv = U[uid]['strength_verified']
        assert sv['status'] == 'reconstructed' and sv['method'] == 'named_persons' and sv['tier'] == 'plausible-procedural' and sv['register'] == 'EG-RECON-ROSTER-8', uid
        assert sv['basis'].startswith('RECONSTRUCTED, not documented') and sv['inputs']['persons_named'], uid
    assert U['us-hancock-acting']['strength_verified']['method'] == 'person'
    sg = U['us-aop-hq-signal']['strength_verified']
    assert sg['status'] in ('adopted',) and sg['max'] == 6


def test_named_persons_method_negative_controls():
    R = load('oob_reconstruct_t', os.path.join(ROOT, 'tools', 'bt', 'oob_reconstruct.py'))
    mk = lambda uid, level, **kw: dict({'id': uid, 'level': level, 'arm': None, 'army': 'CS', 'status': 'on_field', 'children': [], 'parent': None, 'strength': None}, **kw)
    table = {'units': {'hq': {'commanders': [{'name': 'A. Lee'}, {'name': 'A. Lee'}, {'name': 'B. Taylor'}]}, 'hq0': {'commanders': []}, 'bat': {'commanders': [{'name': 'C. Smith'}]}}}
    units = [mk('hq', 'headquarters'), mk('hq0', 'headquarters'), mk('bat', 'battery', arm='artillery')]
    out, summ = R.reconstruct(units, table, evidence=[])
    assert out['hq']['method'] == 'named_persons' and out['hq']['min'] == out['hq']['max'] == 2, 'two distinct persons are two'
    assert 'hq0' not in out and summ['open_units']['hq0']['why'] == 'no_peer_set', 'a headquarters that names no person is left open, never filled'
    assert 'bat' not in out or out['bat']['method'] != 'named_persons', 'a battery is never reconstructed from its commander'


def test_claim_ledger_reflects_the_moved_line_of_haskell_s_battalion():
    """DEC-RECON-ROSTER-3 (6): the ledger holds the row of the line at its new id (cs-pender:0215) with the quote and offset of the evidence line, and no row of the old id (army-hq:0151); negative control: the same check on a ledger that still holds the old row fails."""
    led = J(os.path.join(BT, 'GOVERNANCE', 'claim_ledger.json'))
    rows = {c['claim_id']: c for c in led['claims']}
    ev = {o['id']: o for o in map(json.loads, open(os.path.join(BT, 'kit', 'evidence', 'cs-pender.jsonl'), encoding='utf-8')) if o.get('type') == 'evidence'}
    line = ev['cs-pender:0215']

    def ok(rows_):
        return 'CL-KIT-cs-pender:0215' in rows_ and 'CL-KIT-army-hq:0151' not in rows_

    assert ok(rows)
    r = rows['CL-KIT-cs-pender:0215']
    assert line['unit_id'] == 'cs-3c-pender-mcgowan-haskell' and 'Haskell' in (line.get('quote') or '')
    assert r['datum_id'].startswith('kit:cs-3c-pender-mcgowan-haskell:'), r['datum_id']
    stale = dict(rows, **{'CL-KIT-army-hq:0151': dict(r, claim_id='CL-KIT-army-hq:0151')})
    assert not ok(stale), 'a ledger that still carries the row of the old id is caught'
    assert not ok({k: v for k, v in rows.items() if k != 'CL-KIT-cs-pender:0215'}), 'a ledger without the new row is caught'
