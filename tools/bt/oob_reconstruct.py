#!/usr/bin/env python3
"""Marked reconstruction of the strength of leaf units the verified table gives no usable figure for (DEC-RECON-STRENGTHS-1).

    python3 -I tools/bt/oob_reconstruct.py --report      counts by method and by reason of every unit the pass looks at (reads history/units.json, kit/verified_oob.json)

This module owns no output file. `oob_adopt.apply` calls `reconstruct(units, table, evidence)` after the documented and inferred passes, and writes the records it returns into the unit's
`strength_verified`. Law cl. 3 (build the strongest evidence-based reconstruction, register it, mark it), cl. 4 (no number is invented: every figure below is computed from figures that a source prints
for other units, and the inputs are named in the record), cl. 6 (a conflict set is never touched), cl. 7 (the mark is visible: tier plausible-procedural, the word RECONSTRUCTED in the basis).

WHICH UNITS. A leaf unit (no children) on the field whose record the earlier passes left without a figure: no `strength_verified` of status adopted, bound_only or conflict. Units in a printed entry of
several roster units (`entry`) are left to the entry rules. Units that are not on the field get no figure (gating rule 2).

THE METHODS (the first that applies; each is deterministic: ids sorted, nearest-rank percentiles, integer arithmetic, no clock, no random number):

  aggregate_proxy  The table holds a figure of THIS unit that is not the fighting strength (`aggregate_present`: every man present, detached and extra-duty men included) dated inside the battle or in the
                   7 days before it (the same date rule as oob_adopt). It is the unit's own printed figure of another kind, so it is adopted as the unit's range with tier INFERRED and the flag
                   `aggregate_proxy` (an upper estimate of the men in the fight). A roll (`muster_or_roll`, which includes absent men) is never a proxy; it is only a CAP (below).
  peer_quartiles   The range is the interquartile range (25th to 75th percentile, nearest rank) of the strengths (top of the adopted range) that the record holds for PEERS: leaf units of the same army, level
                   and arm with an adopted documented or inferred strength. The peer set is the nearest of: the brigade's siblings, the division, the corps, the army, and (only when none has three)
                   the other army's units of the same level and arm (flagged `cross_army`); a set needs at least 3 peers. No peer set of three: the unit is left open.
  battery_count    An artillery battalion, brigade or group with no roster batteries: k times the quartile range of the battery peers, k = the number of batteries the verified table lists under it.
  person           A unit of level `person` is one man: 1 (inferred; the level says it).
  named_persons    A leaf headquarters, command or group of artillery with no battery under it and no figure: the number of distinct persons its row of the verified table names as its commanders
                   (at least one), plausible-procedural, a lower bound (DEC-RECON-ROSTER-3, register EG-RECON-ROSTER-8).

CAPS (a reconstruction never exceeds the figures it sits inside; all caps are recorded):
  * the OWN CAP: the unit's own roll or aggregate (muster_or_roll, aggregate_present_and_absent) dated in or before the battle bounds the unit from above;
  * the PARENT TOTAL: the nearest ancestor with a usable total (the best eligible documented or inferred range of its table row, else the Stone Sentinels figure that the PDF prints, weak). The leaves
    under that ancestor that the pass reconstructs (g of them) share what the documented siblings leave: hi <= floor((total_high - sum of the siblings' lowest adopted figures) / g) and
    nothing is lifted from below (the total counts staff and men this pass does not reconstruct, so a floor would overstate). When the documented siblings already use up the total (hi < 1) the unit is NOT reconstructed
    (`blocked_parent_total`), and so is a unit that the total would cut below half the lower quartile of its peers (the total and the documented siblings then do not fit the peers: a range that small would claim a precision the record lacks): it keeps the layer's procedural share; nothing is drawn above a total.

THE RECORD. {status: 'reconstructed', tier: 'plausible-procedural', min, max, method, basis ('RECONSTRUCTED, not documented ...'), register, inputs{...}} ; an aggregate proxy is a normal `adopted` record with
tier inferred. The layer draws the top of the range (contract strengthDrawn), as for every range; the basis says so. Nothing is claimed about the unit.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oob_adopt as A   # noqa: E402

REGISTER = 'EG-RECON-STR-1'          # strength reconstructed from peers (plausible-procedural)
REGISTER_PROXY = 'EG-RECON-STR-2'    # the unit's own aggregate figure used as its range (inferred)
REGISTER_OPEN = 'EG-RECON-STR-3'     # units left open: no peer set of three, or the parent total is used up
REGISTER_STAFF = 'EG-RECON-ROSTER-8'  # DEC-RECON-ROSTER-3: a headquarters, command or artillery group drawn as the persons the record names for it (a lower bound)
SOURCE_KEY = 'KIT-OOB-RECON'
MIN_PEERS = 3
LEAF_LEVELS = ('regiment', 'battalion', 'battery', 'company', 'artillery_battalion', 'artillery_brigade', 'artillery_group', 'person')
PROXY_KINDS = ('aggregate_present',)
CAP_KINDS = ('muster_or_roll', 'aggregate_present_and_absent')


def pct(values, p):
    """Nearest-rank percentile of a list of integers (p in 1..100)."""
    v = sorted(values)
    k = -(-len(v) * p // 100)          # ceil(n*p/100) without floats
    return v[max(1, k) - 1]


def on_field(u):
    return u.get('status') in ('on_field', 'partly_on_field')


def _chain(by, uid):
    out, u = [], by.get(uid)
    while u and u.get('parent') and u['parent'] in by:
        u = by[u['parent']]
        out.append(u['id'])
    return out


def _sv_range(u):
    sv = u.get('strength_verified') or {}
    if sv.get('status') == 'adopted' and sv.get('max') is not None:
        return sv['min'], sv['max']
    return None


def _total_of(tu, evidence):
    """-> (low, high, kind, as_of, tier) of the best eligible figure of a formation's table row (documented, then inferred), or None. A bound is no total."""
    if not tu:
        return None
    for tiers in (('documented',), ('documented', 'inferred')):
        cands = [c for c in A.candidates(tu, evidence, tiers) if c['why'] is None and not (c['hedge'] and c['hedge']['kind'] in ('upper', 'lower')) and c['high'] is not None]
        if cands:
            c = sorted(cands, key=A._rank)[0]
            tier = 'documented' if all(f.get('tier') == 'documented' for f in c['figs']) else 'inferred'
            return c['low'], c['high'], c['key'], c['as_of'], tier
    return None


def _own_figures(tu, evidence):
    """The unit's own non-fighting figures in or just before the battle: {'proxy': best aggregate_present candidate or None, 'cap': smallest roll/aggregate high or None}."""
    out = {'proxy': None, 'cap': None, 'cap_from': None}
    if not tu:
        return out
    cands = A.candidates(tu, evidence, ('documented', 'inferred'))
    prox, caps = [], []
    for c in cands:
        if c['high'] is None or (c['hedge'] and c['hedge']['kind'] in ('upper', 'lower')):
            continue
        sp = A._span(c['as_of'])
        if sp is None or sp[1] > A.BATTLE[1]:
            continue                                   # undated, or dated after the battle: not the battle's
        n = A._days_before_battle(sp) if sp[1] < A.BATTLE[0] else 0
        if n is None or n > A.PRE_BATTLE_DAYS or (sp[0] < A.BATTLE[0] and (A._days_before_battle((sp[0], sp[0])) or 0) > A.PRE_BATTLE_DAYS):
            continue                                   # a roll or an aggregate of more than 7 days before the battle says nothing sure of the men in it
        if c['basis'] in PROXY_KINDS and c['men'] in A.TOTAL_MEN:
            c = dict(c, dist=n)
            prox.append(c)
        if c['basis'] in CAP_KINDS or c['basis'] in PROXY_KINDS:
            caps.append(c)
    if prox:
        out['proxy'] = sorted(prox, key=lambda c: (c['dist'], A._span(c['as_of'])[0], c['key']))[0]
    if caps:
        c = sorted(caps, key=lambda c: (c['high'], c['key'], c['as_of']))[0]
        out['cap'], out['cap_from'] = c['high'], '%s on %s' % (c['key'], c['as_of'])
    return out


_SRC = []


def SOURCES_DOC():
    if not _SRC:
        try:
            with open(A.SOURCES, encoding='utf-8') as f:
                _SRC.append((json.load(f) or {}).get('sources'))
        except (OSError, ValueError):
            _SRC.append(None)
    return _SRC[0]


def reconstruct(units, table, evidence=None):
    """-> ({unit id: strength_verified record}, summary). `units` carry the adoption records of the earlier passes in `strength_verified`; nothing is modified."""
    evidence = evidence if evidence is not None else A.load_evidence()
    tu = table['units']
    by = {u['id']: u for u in units}
    sort = sorted(units, key=lambda u: u['id'])
    leaves = [u for u in sort if not u.get('children') and on_field(u)]
    adopted = {u['id']: _sv_range(u) for u in leaves if _sv_range(u)}
    peers_of_kind = {}
    for u in leaves:
        r = adopted.get(u['id'])
        sv = u.get('strength_verified') or {}
        if r and sv.get('flag') != 'aggregate_proxy' and not u.get('entry'):
            peers_of_kind.setdefault((u['army'], u['level'], u['arm']), []).append(u)
    todo = []
    for u in leaves:
        sv = u.get('strength_verified') or {}
        if sv.get('status') in ('adopted', 'bound_only', 'conflict') or u.get('entry'):
            continue
        todo.append(u)
    # the totals of the formations (best eligible table range, else the PDF's printed figure)
    total_cache = {}

    def total_of(uid):
        if uid not in total_cache:
            t = _total_of(tu.get(uid), evidence)
            if t:
                total_cache[uid] = {'low': t[0], 'high': t[1], 'key': t[2], 'as_of': t[3], 'tier': t[4], 'source': 'table'}
            else:
                s = (by[uid].get('strength') or {})
                total_cache[uid] = {'low': s['strength'], 'high': s['strength'], 'key': 'printed', 'as_of': None, 'tier': 'inferred', 'source': 'PDF-B3 (Stone Sentinels, weak)'} if isinstance(s, dict) and isinstance(s.get('strength'), (int, float)) else None
        return total_cache[uid]

    def owner_of(uid):
        for a in _chain(by, uid):
            if total_of(a):
                return a
        return None

    # pass 1: the method per unit, before the parent cap
    plan = {}
    for u in todo:
        uid = u['id']
        t = tu.get(uid)
        own = _own_figures(t, evidence)
        if u['level'] == 'person':
            plan[uid] = {'method': 'person', 'lo': 1, 'hi': 1, 'inputs': {'level': 'person'}}
            continue
        if u['level'] in ('headquarters', 'command') or (u['level'] == 'artillery_group' and not any(v.get('parent') == uid and v.get('level') == 'battery' for v in tu.values())):
            # DEC-RECON-ROSTER-3, method named_persons: a headquarters, a command or a group of artillery with no battery under it and no figure of its own is the persons the record names for it
            # (the commanders of its row of the verified table, each a documented or inferred line): a lower bound, marked; the staff, orderlies and escort that it certainly had are not counted, because no held table prints them for this unit.
            names = []
            for c in ((tu.get(uid) or {}).get('commanders') or u.get('commanders_verified') or []):
                if c.get('name') and c['name'] not in names:
                    names.append(c['name'])
            if names:
                plan[uid] = {'method': 'named_persons', 'lo': len(names), 'hi': len(names), 'inputs': {'level': u['level'], 'persons_named': names}}
                continue
        if own['proxy']:
            c = own['proxy']
            plan[uid] = {'method': 'aggregate_proxy', 'cand': c, 'lo': c['low'], 'hi': c['high']}
            continue
        k = 1
        key = (u['army'], u['level'], u['arm'])
        if u['level'] in ('artillery_battalion', 'artillery_brigade', 'artillery_group'):
            kids = sorted(x for x, v in tu.items() if v.get('parent') == uid and v.get('level') == 'battery')
            if not kids:
                plan[uid] = {'method': None, 'why': 'no_battery_count', 'detail': 'no battery is listed under this unit in the verified table: the number of batteries is not in the record'}
                continue
            k, key = len(kids), (u['army'], 'battery', 'artillery')
        # the nearest peer set of at least MIN_PEERS: the peers under each ancestor in turn (brigade, division, corps ... named by the ancestor's own level), then the army, then the other army
        chain = _chain(by, uid)
        pool = peers_of_kind.get(key, [])
        sets, seen = [], None
        for anc in chain:
            ps = [p for p in pool if anc in _chain(by, p['id']) and p['id'] != uid]
            if ps != seen:
                sets.append((by[anc]['level'], anc, ps))
                seen = ps
        sets.append(('army', None, [p for p in pool if p['id'] != uid]))
        other = {'US': 'CS', 'CS': 'US'}[u['army']]
        sets.append(('other_army', None, [p for p in peers_of_kind.get((other, key[1], key[2]), [])]))
        chosen = next(((n, a, ps) for n, a, ps in sets if len(ps) >= MIN_PEERS), None)
        if not chosen:
            plan[uid] = {'method': None, 'why': 'no_peer_set', 'detail': 'fewer than %d peers of the same army, level and arm hold an adopted strength (sets tried: %s)' % (MIN_PEERS, ', '.join('%s %d' % (n, len(ps)) for n, a, ps in sets))}
            continue
        n, anc, ps = chosen
        vals = sorted(adopted[p['id']][1] for p in ps)
        lo, hi = pct(vals, 25), pct(vals, 75)
        plan[uid] = {'method': 'battery_count' if k > 1 or u['level'] != key[1] else 'peer_quartiles', 'lo': lo * k, 'hi': hi * k, 'k': k, 'cap_own': own['cap'], 'cap_own_from': own['cap_from'],
                     'inputs': {'peer_set': n, 'peer_set_unit': anc, 'cross_army': n == 'other_army', 'n_peers': len(vals), 'peer_ids': sorted(p['id'] for p in ps), 'peer_values': vals,
                                'p25': lo, 'p75': hi, **({'batteries': k, 'battery_ids': kids} if k > 1 or u['level'] != key[1] else {})}}
    # pass 2: the parent total (g = the units of the same owner that are reconstructed by a quartile method)
    groups = {}
    for uid, p in sorted(plan.items()):
        if p.get('method') in ('peer_quartiles', 'battery_count'):
            groups.setdefault(owner_of(uid), []).append(uid)
    out, open_units = {}, {}
    for uid, p in sorted(plan.items()):
        u = by[uid]
        if p.get('method') is None:
            open_units[uid] = {'why': p['why'], 'detail': p['detail']}
            continue
        lo, hi = p['lo'], p['hi']
        caps = []
        if p['method'] in ('peer_quartiles', 'battery_count'):
            if p.get('cap_own') is not None and hi > p['cap_own']:
                hi = p['cap_own']
                caps.append({'cap': 'own_roll_or_aggregate', 'value': p['cap_own'], 'from': p['cap_own_from']})
            ow = owner_of(uid)
            if ow:
                tot = total_of(ow)
                g = len(groups[ow])
                leaves_of = [x for x in leaves if ow in _chain(by, x['id']) and owner_of(x['id']) == ow]
                sib_adopted = [adopted[x['id']] for x in leaves_of if x['id'] in adopted]
                smin = sum(a for a, b in sib_adopted)
                rem_hi = tot['high'] - smin
                cap_hi = rem_hi // g
                if cap_hi < 1:
                    open_units[uid] = {'why': 'blocked_parent_total', 'detail': 'the documented siblings under %s (%s) use up its total %s (%s): %d men left for %d unit(s) to reconstruct; nothing is drawn above a total' % (ow, tot['source'], tot['high'], tot['key'], rem_hi, g), 'owner': ow}
                    continue
                if cap_hi < p['inputs']['p25'] * p.get('k', 1) // 2:
                    open_units[uid] = {'why': 'blocked_parent_total', 'detail': 'the total of %s (%s %s, %s) leaves %d men for each of the %d unit(s) to reconstruct, less than half the lower quartile of their peers (%d): the total and the documented siblings do not fit the peers, so no range is built (a figure that small would claim a precision the record does not have); the unit keeps the layer\'s procedural share' % (ow, tot['source'], tot['high'], tot['key'], cap_hi, g, p['inputs']['p25'] * p.get('k', 1)), 'owner': ow}
                    continue
                if hi > cap_hi:
                    hi = cap_hi
                    caps.append({'cap': 'parent_total', 'owner': ow, 'total': [tot['low'], tot['high']], 'total_basis': tot['key'], 'total_as_of': tot['as_of'], 'total_tier': tot['tier'], 'total_source': tot['source'],
                                 'siblings_adopted': len(sib_adopted), 'siblings_min_sum': smin, 'reconstructed_under_owner': g, 'value': cap_hi})
        lo = min(lo, hi)
        if p['method'] == 'aggregate_proxy':
            c = p['cand']
            srcs, cites, ev = A._cites(c['figs'], SOURCES_DOC())
            out[uid] = {'status': 'adopted', 'basis_key': c['key'], 'min': lo, 'max': hi, 'tier': 'inferred', 'flag': 'aggregate_proxy', 'figure_kind': c['men'], 'exact': True, 'as_of': c['as_of'],
                        'sources': srcs, 'cites': cites, 'evidence_ids': ev, 'inferred_lines': ev, 'alternatives': A._alternatives(tu[uid], A.candidates(tu[uid], evidence, ('documented', 'inferred'))), 'register': REGISTER_PROXY,
                        'basis': 'INFERRED, not documented, RECONSTRUCTED from the unit\'s own printed figure of another kind: the report prints %s-%s for the men present (%s on %s), which counts every man present, detached and extra-duty men included, '
                                 'and is therefore an upper estimate of the men in the fight, not the fighting strength. It is drawn as the unit\'s range because it is the only figure of this unit dated in or just before the battle; '
                                 'drawn: the top of the range. Register %s.' % (lo, hi, c['key'], c['as_of'], REGISTER_PROXY)}
            continue
        if p['method'] == 'named_persons':
            n = p['lo']
            out[uid] = {'status': 'reconstructed', 'method': 'named_persons', 'tier': 'plausible-procedural', 'min': n, 'max': n, 'sources': [SOURCE_KEY], 'evidence_ids': [], 'register': REGISTER_STAFF, 'inputs': p['inputs'], 'caps': [],
                        'basis': 'RECONSTRUCTED, not documented: no held table or return prints a strength for this %s; the %d person(s) the record names for it (%s) are drawn, a lower bound: the staff, orderlies and escort that it certainly had are not counted because no held text counts them for this unit. Register %s.'
                                 % (p['inputs']['level'].replace('_', ' '), n, '; '.join(p['inputs']['persons_named']), REGISTER_STAFF)}
            continue
        if p['method'] == 'person':
            out[uid] = {'status': 'reconstructed', 'method': 'person', 'tier': 'plausible-procedural', 'min': 1, 'max': 1, 'sources': [SOURCE_KEY], 'evidence_ids': [], 'register': REGISTER, 'inputs': p['inputs'], 'caps': [],
                        'basis': 'RECONSTRUCTED, not documented: a unit of level person is one man (1); no record states a staff or escort for this person. Register %s.' % REGISTER}
            continue
        inp = p['inputs']
        what = ('%d batteries listed under it in the verified table, each at the quartile range of battery strengths' % p['k']) if p['method'] == 'battery_count' else 'the interquartile range of the strengths of its peers'
        out[uid] = {'status': 'reconstructed', 'method': p['method'], 'tier': 'plausible-procedural', 'min': lo, 'max': hi, 'sources': [SOURCE_KEY], 'evidence_ids': [], 'register': REGISTER, 'inputs': inp, 'caps': caps,
                    **({'alternatives': A._alternatives(tu[uid], A.candidates(tu[uid], evidence, ('documented', 'inferred')))} if (tu.get(uid) or {}).get('strength', {}).get('ranges') else {}),
                    'basis': ('RECONSTRUCTED, not documented: no report or return held prints this unit\'s strength. Range %d to %d = %s (%d %sunits of the same army, level and arm in its %s, strengths %s; 25th and 75th percentile %d and %d)%s. '
                              'Nothing is claimed about this unit; it is drawn at the top of the range, as every range is, and it is never above the total of the formation it sits in. Register %s.') % (
                        lo, hi, what, inp['n_peers'], 'cross-army ' if inp['cross_army'] else '', inp['peer_set'], ', '.join(str(v) for v in inp['peer_values']), inp['p25'], inp['p75'],
                        ('; capped by ' + '; '.join('%s %s' % (c['cap'].replace('_', ' '), c['value']) for c in caps)) if caps else '', REGISTER)}
    summ = {'looked_at': len(todo), 'reconstructed': sum(1 for r in out.values() if r['status'] == 'reconstructed'), 'aggregate_proxy': sum(1 for r in out.values() if r.get('flag') == 'aggregate_proxy'),
            'by_method': {m: sum(1 for r in out.values() if r.get('method') == m) for m in ('peer_quartiles', 'battery_count', 'person', 'named_persons')}, 'open': len(open_units),
            'open_by_reason': {w: sum(1 for v in open_units.values() if v['why'] == w) for w in sorted({v['why'] for v in open_units.values()})}, 'open_units': {k: open_units[k] for k in sorted(open_units)}}
    return out, summ


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--units', default=A.UNITS)
    a = ap.parse_args(argv)
    with open(a.units, encoding='utf-8') as f:
        doc = json.load(f)
    table = A.load_table()
    out, s = reconstruct(doc['units'], table)
    print(json.dumps({k: v for k, v in s.items() if k != 'open_units'}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
