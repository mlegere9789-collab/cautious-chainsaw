"""DEC-RECON-Q20-1: marked reconstructions for the cavalry records of gate Q20 (register EG-CAV-09, EG-CAV-04, EG-RECON-Q20-1 to -10).
Positive: the B.6.12 validator accepts a cavalry officer figure with the explicit no-long-arm item and a cavalry trumpeter with the bugle; the Confederate cavalry default carries the captured Federal bridle and sabre as
plausible-procedural, flagged, captured entries; the 10 headquarters-escort cards are marked reconstructions with no source key, one register id each, a roster unit each, and the crosswalk maps each unit to its card.
Negative controls: the no-long-arm item on a PRIVATE or on an infantry officer is refused (the exemption is the officer figure of a cavalry unit only); a bugle on a rifleman of a cavalry unit that does not name it is refused
(the exemption is the trumpeter role only); a card with a source key or a tier other than plausible-procedural fails the card test; a Union cavalry card is not changed."""
import json, os, sys
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import check_kit as CK  # noqa: E402
import gen_golden_manifests as GG  # noqa: E402

J = lambda p: json.load(open(p, encoding='utf-8'))
NA = 'weapon_none_officer_no_long_arm'


@pytest.fixture(scope='module')
def kit():
    k = CK.get_kit()
    GG.add_defaults(k)
    return k


def fails(m, kit):
    return [f['code'] for f in CK.validate_manifest(m, kit=kit) if f['severity'] == 'FAIL']


def with_item(m, fld, item, role=None):
    m = json.loads(json.dumps(m))
    m['fields'][fld] = {'items': [item], 'tier': 'inferred', 'source_keys': [], 'weak_source': None, 'owner': 'rule:no long arm', 'assignment_id': None, 'captured': [], 'pile_ids': []}
    m['tier_map'][fld] = 'inferred'
    if role:
        m['role'] = role
    return m


def test_cavalry_officer_with_no_long_arm_item_is_accepted(kit):
    m = CK.manifest_for('t:0001', 'US.CAV.8IL', 1863, date='1863-07-02', rank='field officer', role='commander', kit=kit)
    assert 'weapon' not in m['fields']
    assert fails(with_item(m, 'weapon', NA), kit) == []


@pytest.mark.parametrize('unit,rank', [('US.CAV.8IL', 'private'), ('DEFAULT.union.infantry', 'captain')])
def test_the_no_long_arm_item_is_refused_outside_a_cavalry_officer(kit, unit, rank):
    m = CK.manifest_for('t:0002', unit, 1863, date='1863-07-02', rank=rank, role='rifleman', kit=kit)
    assert fails(with_item(m, 'weapon', NA), kit), 'negative control: the item must be refused for %s %s' % (unit, rank)


def test_trumpeter_bugle_is_accepted_and_a_rifleman_bugle_refused(kit):
    for unit in ('CS.CAV.1NC', 'US.CAV.8IL'):
        m = CK.manifest_for('t:0003', unit, 1863, date='1863-07-02', rank='private', role='trumpeter', kit=kit)
        assert not [c for c in fails(with_item(m, 'flag_or_instrument', 'bugle', 'trumpeter'), kit) if c == 'WRONG_UNIT_ITEM']
    m = CK.manifest_for('t:0004', 'CS.CAV.1NC', 1863, date='1863-07-02', rank='private', role='rifleman', kit=kit)
    assert 'WRONG_UNIT_ITEM' in fails(with_item(m, 'flag_or_instrument', 'bugle'), kit), 'negative control: a Confederate rifleman has no bugle in the unit spec'


def test_confederate_cavalry_default_has_the_marked_captured_bridle_and_sabre():
    d = J(os.path.join(BT, 'kit', 'kit_specs.json'))['defaults']['default.confederate.cavalry']['fields']
    br = [e for e in d['accoutrements']['allowed'] if e['item'] == 'bridle_union_cav']
    sb = [e for e in d['sidearm_sword']['allowed'] if e['item'] == 'm1860_light_cav_saber']
    for e in br + sb:
        assert e['tier'] == 'plausible-procedural' and e['captured'] is True and e.get('source_keys', []) == [] and 'RECONSTRUCTED, not documented' in e['detail'] and 'EG-CAV-09' in e['detail']
    assert len(br) == 1 and len(sb) == 1
    uc = J(os.path.join(BT, 'kit', 'kit_specs.json'))['defaults']['default.union.cavalry']['fields']
    assert not [e for e in uc['sidearm_sword']['allowed'] if e.get('captured')], 'negative control: the Union default is not given captured items'


CARDS = {k: c for k, c in J(os.path.join(BT, 'kit', 'cavalry_units.json'))['cards'].items() if 'reconstructed_company_card' in c}
UNITS = {u['id']: u for u in J(os.path.join(BT, 'history', 'units.json'))['units']}
XW = J(os.path.join(BT, 'app', 'data', 'kit-crosswalk.json'))['units']


def card_ok(c):
    return c['tier'] == 'plausible-procedural' and c['source_keys'] == [] and c['reconstructed_company_card']['label'] == 'RECONSTRUCTED, not documented'


def test_thirteen_marked_reconstruction_cards():
    # ten by DEC-RECON-Q20-1 (EG-RECON-Q20-1 to -10) and the three that were held for want of a place by DEC-RECON-Q20-3 (EG-RECON-Q20-20 to -22; the numbers 11 to 19 are other entries)
    assert len(CARDS) == 13
    regs = [c['reconstructed_company_card']['register'] for c in CARDS.values()]
    assert sorted(regs, key=lambda r: int(r.rsplit('-', 1)[1])) == ['EG-RECON-Q20-%d' % i for i in list(range(1, 11)) + [20, 21, 22]]
    for kid, c in CARDS.items():
        assert card_ok(c), kid
        rid = c['reconstructed_company_card']['roster_unit']
        assert rid in UNITS and UNITS[rid]['arm'] == 'cavalry', rid
        assert XW[rid]['kit'] == kid and XW[rid]['how'] == 'alias' and 'RECONSTRUCTED, not documented' in XW[rid]['note'], rid
        r = c.get('commander_rank_reconstructed')
        assert r is None or (r['rank'] in ('lieutenant', 'captain', 'field officer') and r['tier'] == 'plausible-procedural' and 'name' not in r)


def test_card_test_has_teeth():
    c0 = next(iter(CARDS.values()))
    assert card_ok(c0) and not card_ok(dict(c0, source_keys=['Wiki-OOB-Union'])) and not card_ok(dict(c0, tier='documented'))
    real = J(os.path.join(BT, 'kit', 'cavalry_units.json'))['cards']['US.CAV.8IL']
    assert 'reconstructed_company_card' not in real and real['source_keys'], 'a documented Union card is not marked as a reconstruction'
