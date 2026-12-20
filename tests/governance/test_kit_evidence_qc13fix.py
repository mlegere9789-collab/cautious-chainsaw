"""QC-13 fixes: content checks on the kit evidence files that the readers' defects came from (no import of the checker)."""
import glob, json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EVD = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')


def groups():
    return sorted(os.path.basename(f)[:-6] for f in glob.glob(EVD + '/*.jsonl') if not f.endswith('examples.jsonl'))


def load(g):
    with open('%s/%s.jsonl' % (EVD, g), encoding='utf-8', newline='') as f:
        return [json.loads(l) for l in f.read().split('\n') if l.strip()]


def live(lines):
    sup = {d['supersedes'] for d in lines if d.get('supersedes')}
    return [d for d in lines if d.get('type') == 'evidence' and d['id'] not in sup]


def test_dress_star_gap_lists_no_unit_with_a_dress_line():
    bad = []
    for g in groups():
        L = load(g)
        have = {d['unit_id'] for d in live(L) if d['field'] == 'dress' and d.get('unit_id')}
        for d in L:
            if d.get('type') == 'gap' and d.get('kit_field') == '*':
                us = d.get('unit_ids') or [d.get('unit_id')]
                bad += [(d['id'], u) for u in us if u in have]
    assert not bad, bad[:10]


def test_dress_gap_per_field_lists_no_unit_with_that_field():
    bad = []
    for g in groups():
        L = load(g)
        have = {(d['unit_id'], d.get('kit_field')) for d in live(L) if d['field'] == 'dress' and d.get('unit_id')}
        for d in L:
            if d.get('type') == 'gap' and d.get('field') in (None, 'dress') or (d.get('type') == 'gap' and d.get('fields') == ['dress']):
                kf = d.get('kit_field')
                if kf in (None, '*'):
                    continue
                us = d.get('unit_ids') or [d.get('unit_id')]
                bad += [(d['id'], u, kf) for u in us if (u, kf) in have]
    assert not bad, bad[:10]


def test_arms_gaps_of_the_older_lists_name_no_unit_with_a_line_of_the_kit_field():
    for g, gid in (('us-1c', 'us-1c:0362'), ('us-2c-1d', 'us-2c-1d:0256'), ('us-2c-1d', 'us-2c-1d:0258'), ('us-2c-1d', 'us-2c-1d:0259'), ('us-2c-1d', 'us-2c-1d:0452'), ('cs-early', 'cs-early:0189')):
        L = load(g)
        gap = [d for d in L if d['id'] == gid][0]
        have = {d['unit_id'] for d in live(L) if d['field'] == 'arms' and d.get('kit_field') == gap['kit_field']}
        assert not [u for u in gap['unit_ids'] if u in have], gid


def test_heth_bayonet_gap_lists_no_unit_with_a_bayonet_line():
    L = load('cs-heth')
    have = {d['unit_id'] for d in live(L) if d['field'] == 'arms' and d.get('kit_field') == 'bayonet'}
    gap = [d for d in L if d['id'] == 'cs-heth:0171'][0]
    assert not [u for u in gap['unit_ids'] if u in have]


def test_rank_printed_carries_no_name_in_the_artillery_tables():
    rank = re.compile(r'^(Lieut\. Col\.|Lieutenant Colonel|Col\.|Colonel|Maj\.|Major|Capt\.|Captain|Lieut\.|Lieutenant|Brig\. Gen\.|Maj\. Gen\.|Lieutenant-Colonel|General)$')
    bad = []
    for g in ('cs-art-2c', 'cs-art-3c', 'us-cav'):
        for d in live(load(g)):
            v = d.get('value')
            if d['field'] in ('commander', 'officer') and isinstance(v, dict) and v.get('rank_printed') and not rank.match(v['rank_printed'].strip()):
                bad.append((d['id'], v['rank_printed']))
    assert not bad, bad[:10]


def test_organization_table_roles_claim_no_report_signature_or_event():
    bad = []
    for g in groups():
        for d in live(load(g)):
            v = d.get('value')
            if d['field'] in ('commander', 'officer') and d.get('basis') == 'organization_table' and d.get('tier') == 'documented' and isinstance(v, dict):
                if re.search(r'sign|fell|wounded|taken to the rear|evening|also commanded|absent', v.get('role') or '', re.I):
                    bad.append((d['id'], v['role']))
    assert not bad, bad[:10]


def test_no_history_of_the_line_in_free_text():
    pat = re.compile(r'earlier line gave|earlier recorded|\(was \d|is superseded by us-|a gap line cannot carry|Restates gap line')
    bad = []
    for g in groups():
        for d in load(g):
            for k in ('note', 'basis_note', 'distinct_basis'):
                if isinstance(d.get(k), str) and pat.search(d[k]):
                    bad.append((d['id'], k))
    assert not bad, bad[:10]


def test_five_pointed_only_where_the_quote_says_so():
    bad = []
    for g in groups():
        for d in live(load(g)):
            if d['field'] == 'dress' and 'five-pointed' in json.dumps(d['value']) and 'five' not in d.get('quote', '').lower():
                bad.append(d['id'])
    assert not bad, bad[:10]


def test_hardly_over_is_no_open_lower_bound():
    d = [x for x in load('us-11c') if x['id'] == 'us-11c:0165'][0]
    assert d['value']['low'] == d['value']['high'] == 6000


def test_combined_figure_of_killed_or_wounded_is_not_filed_under_wounded():
    d = [x for x in load('us-1c') if x['id'] == 'us-1c:0282'][0]
    assert d['value']['wounded'] == {} and d['value']['combined'][0]['kinds'] == ['killed', 'wounded']


def test_new_lines_of_the_gap_findings_exist():
    assert any(d['field'] == 'arms' and d.get('kit_field') == 'bayonet' and d['unit_id'].startswith('cs-1c-pickett') for d in live(load('cs-pickett')))
    assert any(d['field'] == 'dress' and d.get('kit_field') == 'flag_or_instrument' and d['unit_id'] == 'us-11c-1d-gilsa-54ny' for d in live(load('us-11c')))
    assert any(d['field'] == 'dress' and d.get('kit_field') == 'flag_or_instrument' and d['unit_id'] == 'cs-1c-hood-benning-20ga' for d in live(load('cs-hood')))
