"""Gate Q14.5, per emplacement G-01 to G-18: what the plan's row PRINTS about the guns at an emplacement (kit/emplacement_guns.json, built by tools/bt/kit_emplacements.py) against what the product draws.

The comparison is three-valued and never a guess:
  FAIL            a printed fact the product contradicts: a battery the plan names that the product's roster does not carry although the plan's own kit table lists it; guns the product does not draw for a named
                  battery; a count, type or total outside what the row prints; a unit that is not on the field by the printed day; a per-battery comparison with the verified table that FAILs.
  BLOCKED-INPUT   the record cannot decide: a name that matches no unit anywhere, or more units than the row expects (the mapping would be a guess); a unit that is not under the container the row names (a mapping
                  that disagrees with the row is not used); a membership the row does not give (a line "from various commands"); a type the layer leaves open; a row that prints nothing comparable.
  PASS            every comparison the row's printed facts allow holds, none is undecided.
The identity of a named battery with a roster unit is DERIVED here, per run (resolve_ref), from two anchors in sourced records: the designation (the roster unit's printed name, the plan's B.3 list) and the commander
(the Official Records commanders of the roster unit with their evidence ids, `commanders_verified`). Both anchors are required where the row prints both. The tier of the mapping is `inferred` in every item.
"""
import datetime
import re

D0 = datetime.date(1863, 6, 1)
LEVELS = {'battery': ('battery',), 'battalion': ('artillery_battalion',), 'brigade': ('artillery_brigade', 'artillery_group')}
STATES = [(r'new york', 'ny'), (r'massachusetts', 'ma'), (r'connecticut', 'ct'), (r'new hampshire', 'nh'), (r'pennsylvania', 'pa'), (r'rhode island', 'ri'), (r'maryland', 'md'), (r'new jersey', 'nj'), (r'\bw\.?\s?va\.?', 'wv'),
          (r'\bmaine\b', 'me'), (r'\bohio\b', 'oh'), (r'\bmichigan\b', 'mi'), (r'\bmass\b', 'ma')]
MAPPING_TIER = 'inferred'
MAPPING_BASIS = ('the designation the plan row prints equals the printed name of a roster unit (history/units.json, the plan\'s B.3 list) and the commander it prints is a commander the Official Records name for that unit '
                 '(`commanders_verified` with evidence ids); two printed lists of one plan and an Official Records commander agree, no source states the identity in so many words')


def norm_name(s):
    t = str(s or '').lower().replace('’', '').replace("'", '').replace('independent', '').replace('battery', '')
    for pat, to in STATES:
        t = re.sub(pat, to, t)
    t = re.sub(r'(\d+)(st|nd|rd|th)\b', r'\1', t)
    return re.sub(r'[^a-z0-9]', '', t)


def surname(name):
    t = re.sub(r',?\s*(jr|sr|ii|iii)\.?$', '', str(name or '').strip().lower())
    w = re.findall(r"[a-z]+", t.replace("'", ''))
    return w[-1] if w else ''


def unit_commanders(u):
    """surname -> the Official Records commanders of the roster unit (`commanders_verified`: tier and evidence ids). The plan's own printed commanders (`commanders_printed`, its B.3 list) are NOT an anchor: a row of the plan
    matched against another list of the same plan agrees with itself, it is no second record."""
    out = {}
    for c in u.get('commanders_verified') or []:
        out.setdefault(surname(c.get('name')), {'name': c.get('name'), 'tier': c.get('tier'), 'evidence_ids': c.get('evidence_ids') or [], 'via': 'commanders_verified'})
    return out


def designation_wants(des):
    """The normalised unit names a printed designation stands for: its `names` (a row that prints one designation for several units, "Pa. F&G"), else its regiment and battery."""
    if not des:
        return None
    if des.get('names'):
        return {norm_name(n) for n in des['names']}
    return {norm_name('%s %s' % (des['regiment'], des.get('battery') or ''))}


def resolve_ref(ref, roster, kit_batteries):
    """The roster units a reference of a row resolves to. Returns {status: resolved|ambiguous|absent|no_anchor, units, candidates, anchors, kit_known}. Never maps on one anchor where the row prints two."""
    lv = LEVELS[ref['level']]
    want_des = designation_wants(ref.get('designation'))
    cmd = [surname(c) for c in ref.get('commanders') or []]
    if not want_des and not cmd:
        return {'status': 'no_anchor', 'units': [], 'candidates': [], 'anchors': {}, 'kit_known': []}
    cands, anchors = [], {}
    for u in roster:
        if u.get('level') not in lv:
            continue
        a = {}
        if want_des:
            a['designation'] = norm_name(u.get('name')) in want_des
        if cmd:
            have = unit_commanders(u)
            hit = [c for c in cmd if c in have]
            a['commander'] = dict(have[hit[0]], surname=hit[0]) if hit else False
        if all(bool(v) for v in a.values()):
            cands.append(u['id'])
            anchors[u['id']] = a
    kit_known = []
    if not cands:
        for k in kit_batteries or []:
            ok = True
            if want_des:
                ok = ok and norm_name(k.get('name')) in want_des
            if cmd:
                ok = ok and any(c in re.findall(r'[a-z]+', str(k.get('commanders_printed') or '').lower()) for c in cmd)
            if ok:
                kit_known.append(k.get('id'))
    n = ref.get('expect_units', 1)
    status = 'resolved' if len(cands) == n else ('ambiguous' if len(cands) > n else 'absent')
    if 0 < len(cands) < n:
        status = 'ambiguous'                      # fewer than the row expects is not a resolved reference either (one of two batteries would be a guess)
    return {'status': status, 'units': cands if status == 'resolved' else [], 'candidates': cands, 'anchors': anchors, 'kit_known': kit_known}


def shared_entries(units, vb):
    """Printed entries of the verified battery table that the table attributes to two or more of `units` (one cite: same report, page and offset, same date, same printed figure). [{units, as_of, total, report, page, printed}]."""
    seen = {}
    for u in units:
        for e in (vb.get(u) or {}).get('guns') or []:
            c = e.get('cite') or {}
            if e.get('state') != 'present' or e.get('scope', 'battery') != 'battery' or e.get('total') is None or (c.get('offset') is None and not e.get('shared_with')):
                continue
            # the table's own marker (`shared_with`, kit_verified.py: the units of one consolidated entry) groups the members whatever their cites; without it the same cite, date and figure does
            k = ('entry', tuple(sorted([u] + list(e.get('shared_with') or []))), e.get('as_of'), e.get('total')) if e.get('shared_with') else (c.get('source_id'), c.get('report_id'), c.get('printed_page'), c.get('offset'), e.get('as_of'), e.get('total'))
            seen.setdefault(k, {'units': [], 'as_of': e.get('as_of'), 'total': e['total'], 'report': c.get('report_id'), 'page': c.get('printed_page'), 'printed': ' + '.join(str(p.get('printed')) for p in e.get('pieces') or [])})
            if u not in seen[k]['units']:
                seen[k]['units'].append(u)
    return [g for g in seen.values() if len(g['units']) > 1]


def day_iso(day):
    return (D0 + datetime.timedelta(days=int(day))).isoformat()


def _res(conds):
    fails = [c for c in conds if c['v'] == 'fail']
    blocks = [c for c in conds if c['v'] == 'blocked']
    return 'FAIL' if fails else ('BLOCKED-INPUT' if blocks else 'PASS'), fails, blocks


def evaluate_row(row, ctx):
    """One emplacement row against the product. ctx: roster (list of roster units), kit_batteries, batteries (the layer's leaf units by id), guns_on(unit, key) -> [counts], bres (id -> result of the per-battery item),
    type_classes. Returns (result, reason, evidence)."""
    roster, byid = ctx['roster'], {u['id']: u for u in ctx['roster']}
    bat = ctx['batteries']
    children = {}
    for u in roster:
        children.setdefault(u.get('parent'), []).append(u['id'])

    def leaves(uid):
        if uid in bat:
            return [uid]
        return [x for c in children.get(uid, []) for x in leaves(c)]
    conds = []

    def add(v, name, detail=None):
        conds.append({'v': v, 'name': name, 'detail': detail})
    refs = row.get('refs') or []
    res = {r['ref_id']: resolve_ref(r, roster, ctx.get('kit_batteries')) for r in refs}
    containers = {r['container'] for r in refs if r.get('container')}
    first_day = row['days'][0]['day'] if row.get('days') else None
    ev_refs = []
    for r in refs:
        x = res[r['ref_id']]
        label = '%s (%s)' % (r['printed'], r['ref_id'])
        ev_refs.append({'ref_id': r['ref_id'], 'printed': r['printed'], 'status': x['status'], 'units': x['units'], 'candidates': x['candidates'], 'kit_known': x['kit_known'],
                        'anchors': {k: {a: v for a, v in d.items()} for k, d in x['anchors'].items()}, 'anchors_used': sorted({a for d in x['anchors'].values() for a in d}) if x['status'] == 'resolved' else [], 'mapping_tier': MAPPING_TIER})
        if x['status'] == 'resolved':
            add('ok', 'the reference %s resolves to the roster unit(s) %s by %s' % (label, x['units'], ' and '.join(sorted({a for d in x['anchors'].values() for a in d}))))
        elif x['status'] == 'ambiguous':
            add('blocked', 'the reference %s matches %d roster units %s where the row expects %d: no unit is chosen by guess' % (label, len(x['candidates']), x['candidates'], r.get('expect_units', 1)))
        elif x['status'] == 'no_anchor':
            add('blocked', 'the reference %s prints no designation and no commander to match' % label)
        elif x['kit_known']:
            add('fail', 'the plan names %s; the plan\'s own kit table lists it (%s) but the product\'s roster has no such unit' % (label, ', '.join(x['kit_known'])))
        else:
            add('blocked', 'the reference %s matches no roster unit and no entry of the kit table: the name is not in any record read' % label)
    for r in refs:
        x = res[r['ref_id']]
        if r.get('container') and x['status'] == 'resolved' and res[r['container']]['status'] == 'resolved':
            parent_ids = set(res[r['container']]['units'])
            bad = [u for u in x['units'] if byid[u].get('parent') not in parent_ids]
            if bad:
                add('blocked', 'the unit(s) %s are not under the container %s the row names: the mapping disagrees with the row and is not used' % (bad, sorted(parent_ids)))
    # per-reference comparisons (a container-only reference has no figures of its own)
    day_of_unit = {}
    for r in refs:
        x = res[r['ref_id']]
        if x['status'] != 'resolved':
            continue
        g = r.get('guns')
        top_leaf = [u for u in x['units'] if u in bat]             # the units of the reference that the layer draws as units; a formation (brigade, group) or a container with batteries under it is compared as a pool below
        for uid in top_leaf:
            b = bat[uid]
            d = first_day if first_day is not None else (int(b['enter_min'] // 1440) if b.get('enter_min') is not None else None)
            day_of_unit[uid] = d
            if first_day is not None:
                if b.get('enter_min') is None or b['enter_min'] > first_day * 1440 + 1439:
                    add('fail', 'the unit %s (%s) is not on the field by the day the row prints (%s): entry minute %s' % (uid, b['name'], day_iso(first_day), b.get('enter_min')))
        if r['ref_id'] in containers or not top_leaf or r['level'] == 'brigade':
            continue
        key_days = {uid: day_iso(day_of_unit[uid]) for uid in top_leaf if day_of_unit.get(uid) is not None}
        if len(key_days) != len(top_leaf):
            add('fail', 'the unit(s) %s have no entry minute: the product never puts them on the field' % [u for u in top_leaf if u not in key_days])
            continue
        # every day the row prints is compared (the day of the unit's own entry where the row prints none): a count that holds on the first day and not on a later printed day is a contradiction
        days_cmp = sorted({day_iso(d['day']) for d in row['days']}) if row.get('days') else None
        per_day = {}
        for dk in days_cmp or sorted(set(key_days.values())):
            us = top_leaf if days_cmp else [u for u in top_leaf if key_days[u] == dk]
            cnt = [ctx['guns_on'](bat[u], dk) for u in us]
            per_day[dk] = (sum(min(c) for c in cnt), sum(max(c) for c in cnt))
        lo_s, hi_s = min(v[0] for v in per_day.values()), max(v[1] for v in per_day.values())
        shown = lambda lo, hi: lo if lo == hi else [lo, hi]  # noqa: E731
        class_mode = bool(g and g.get('type_class') and not g.get('types') and (g.get('count') is not None or g.get('count_range')))
        if class_mode:                                           # "ten rifled guns": the printed count is the count of a CLASS of the battalion's guns, not of all its guns (triage Q14C)
            lo_p, hi_p = (g['count'], g['count']) if g.get('count') is not None else g['count_range']
            allowed = set(ctx['type_classes'].get(g['type_class'], []))
            inside = amb = outside = 0
            miss = []
            for uid in top_leaf:
                comp = bat[uid]['guns'].get('composition')
                if not comp or sum(c['count'] for c in comp) != hi_s or lo_s != hi_s:
                    miss.append(uid)
                    continue
                for c in comp:
                    st = set([c['type_id']] if c.get('type_id') else c.get('type_candidates') or [])
                    if not st:                                  # a piece of no known type could be of the class: ten is not shown, never counted as outside
                        amb += c['count']
                    elif st <= allowed:
                        inside += c['count']
                    elif st & allowed:
                        amb += c['count']
                    else:
                        outside += c['count']
            if miss or amb:
                add('blocked', 'the row prints %s (%s) for %s and the layer cannot split its guns by class: %s' % (g['printed'], g['type_class'], r['printed'], ('no composition of the count drawn for %s' % miss) if miss else '%d guns have a type that is unknown or partly inside the class' % amb))
            elif lo_p <= inside <= hi_p:
                add('ok', 'the product draws %d %s guns of the %s it draws for %s (%d of other classes); the row prints %s' % (inside, g['type_class'], shown(lo_s, hi_s), r['printed'], outside, g['printed']))
            else:
                add('fail', 'the product draws %d %s guns of the %s it draws for %s (%d of other classes); the row prints %s (%s)' % (inside, g['type_class'], shown(lo_s, hi_s), r['printed'], outside, g['printed'], [lo_p, hi_p]))
        elif g and (g.get('count') is not None or g.get('count_range')):
            lo_p, hi_p = (g['count'], g['count']) if g.get('count') is not None else g['count_range']
            bad_days = {dk: v for dk, v in per_day.items() if not (v[0] >= lo_p and v[1] <= hi_p)}
            if not bad_days:
                add('ok', 'the product draws %s guns for %s on %s; the row prints %s' % (shown(lo_s, hi_s), r['printed'], sorted(per_day), g['printed']))
            else:
                guns_txt = ' / '.join('%s on %s' % (shown(*v), dk) for dk, v in sorted(bad_days.items())) if len(bad_days) > 1 else str(shown(*list(bad_days.values())[0]))
                add('fail', 'the product draws %s guns for %s on %s; the row prints %s (%s)' % (guns_txt, r['printed'], sorted(bad_days), g['printed'], [lo_p, hi_p]))
        elif r['level'] != 'brigade':
            if hi_s > 0:
                add('ok', 'the product draws guns (%s) for %s' % (hi_s, r['printed']))
            else:
                add('fail', 'the row names %s at the emplacement and the product draws no guns for it (the layer states no gun count for the unit)' % r['printed'])
        if g and (g.get('types') or g.get('type_class')) and hi_s > 0 and not class_mode:
            allowed = set(g.get('types') or ctx['type_classes'].get(g['type_class'], []))
            have = {t['type_id'] for u in top_leaf for t in bat[u]['guns'].get('types') or []}
            if not have:
                add('blocked', 'the row prints the type %r for %s and the layer leaves the type open (no type stated for the unit)' % (g['printed'], r['printed']))
            elif have <= allowed:
                add('ok', 'the type(s) %s the product draws for %s are among the printed type(s) %s' % (sorted(have), r['printed'], sorted(allowed)))
            else:
                add('fail', 'the type(s) %s the product draws for %s are not among the printed type(s) %s' % (sorted(have), r['printed'], sorted(allowed)))
        for uid in top_leaf:
            br = ctx['bres'].get(uid)
            if br == 'FAIL':
                add('fail', 'the per-battery comparison of %s with the verified battery table FAILs' % uid)
            elif br != 'PASS':                                   # no row, no verified count, no table, a run that was not made: the count the row stands on is not compared with the verified battery table (GATE-SPEC GE-2)
                add('blocked', 'the per-battery comparison of %s with the verified battery table is %s, not PASS: the count the product draws is not equal to a verified count' % (uid, br or 'missing'))
        # one printed entry of the verified table that the table attributes to several units of the reference (Hunt prints "Ricketts' (F and G, First Pennsylvania, six 3-inch)" once): the figure is the pair's, the product may not draw it for each
        for grp in shared_entries(top_leaf, ctx.get('vb') or {}):
            cnt = [ctx['guns_on'](bat[u], grp['as_of']) for u in grp['units']]
            lo_g, hi_g = sum(min(c) for c in cnt), sum(max(c) for c in cnt)
            what = '%s p. %s, "%s"' % (grp['report'], grp['page'], grp['printed'])
            if lo_g == grp['total'] and hi_g == grp['total']:
                add('ok', 'the verified table prints one entry (%s) for the units %s together: %d guns, and the product draws %d' % (what, grp['units'], grp['total'], lo_g))
            else:
                add('fail', 'the verified table prints one printed entry (%s) for the units %s together: %d guns on %s; the product draws %s' % (what, grp['units'], grp['total'], grp['as_of'], shown(lo_g, hi_g)))
    # totals and numbers of batteries
    tot, nb, pool = row.get('total'), row.get('n_batteries'), row.get('pool')
    top = [r for r in refs if not r.get('container')]
    if tot or nb:
        d_row = first_day
        if pool == 'refs':
            units = [l for r in top if res[r['ref_id']]['status'] == 'resolved' for u in res[r['ref_id']]['units'] for l in leaves(u)]
            members = [r for r in refs if r.get('container')]
            if nb:
                got = {u for r in members if res[r['ref_id']]['status'] == 'resolved' for u in res[r['ref_id']]['units']}
                if len(got) == nb['n']:
                    add('ok', 'the row prints %s and %d battery units resolve' % (nb['printed'], len(got)))
                else:
                    add('fail', 'the row prints %s ("%s"); %d of them are units of the product\'s roster' % (nb['n'], nb['printed'], len(got)))
            if tot:
                cs = [ctx['guns_on'](bat[u], day_iso(d_row if d_row is not None else int(bat[u]['enter_min'] // 1440))) for u in units if bat[u].get('enter_min') is not None]
                lo_s, hi_s = sum(min(c) for c in cs), sum(max(c) for c in cs)
                if not units:
                    pass
                elif tot['lo'] <= lo_s and hi_s <= tot['hi']:
                    add('ok', 'the product draws %s guns for %s; the row prints %s' % (lo_s, [r['printed'] for r in top], tot['printed']))
                else:
                    add('fail', 'the product draws %s guns for %s; the row prints %s (%s to %s%s)' % (lo_s if lo_s == hi_s else [lo_s, hi_s], [r['printed'] for r in top], tot['printed'], tot['lo'], tot['hi'], ', approximate' if tot.get('approx') else ''))
        else:
            if d_row is None:
                add('blocked', 'the row prints a total and no day')
            else:
                end = d_row * 1440 + 1439
                if pool == 'children':
                    rs = [res[r['ref_id']] for r in top]
                    ids = [l for x in rs if x['status'] == 'resolved' for u in x['units'] for l in leaves(u)]
                    scope = 'the batteries of %s' % [r['printed'] for r in top]
                else:
                    ids = [i for i, b in bat.items() if b['army'] == row['side']]
                    scope = 'every %s unit of the product' % row['side']
                on = [i for i in ids if bat[i].get('enter_min') is not None and bat[i]['enter_min'] <= end]
                cs = [ctx['guns_on'](bat[i], day_iso(d_row)) for i in on]
                lo_s, hi_s = sum(min(c) for c in cs), sum(max(c) for c in cs)
                if nb and len(on) < nb['n']:
                    add('fail', 'the row prints %s; %s has %d units on the field on %s' % (nb['printed'], scope, len(on), day_iso(d_row)))
                elif tot and hi_s < tot['lo']:
                    add('fail', 'the row prints %s; %s draws at most %d guns on %s, fewer than the lowest figure %d' % (tot['printed'], scope, hi_s, day_iso(d_row), tot['lo']))
                elif ids and len(on) == (nb['n'] if nb else -1) and pool == 'children':
                    if tot and not (tot['lo'] <= lo_s and hi_s <= tot['hi']):
                        add('fail', 'the row prints %s and the %d batteries on the field draw %s guns' % (tot['printed'], len(on), lo_s))
                    else:
                        add('ok', 'the %d batteries on the field are the %d the row prints%s' % (len(on), nb['n'], ' and draw %s guns, inside %s' % (lo_s, tot['printed']) if tot else ''))
                else:
                    add('blocked', 'the row does not say which of the %d units of %s on %s are at the emplacement%s: the total %s cannot be compared with an unnamed membership (the drawn guns of the whole set are %s)' %
                        (len(on), scope, day_iso(d_row), ' (assembled from various commands)' if pool == 'side' and row['id'] == 'G-11' else '', tot['printed'] if tot else nb['printed'], lo_s if lo_s == hi_s else [lo_s, hi_s]))
    if not refs and not tot and not nb:
        add('blocked', 'the plan row names no battery, no gun type, no count and no total: nothing in it can be compared with the product')
    result, fails, blocks = _res(conds)
    ev = {'refs': ev_refs, 'conditions': conds, 'days': row.get('days'), 'not_compared': row.get('not_compared'), 'mapping_tier': MAPPING_TIER, 'mapping_basis': MAPPING_BASIS, 'printed': row.get('printed')}
    if result == 'FAIL':
        reason = 'emplacement %s: ' % row['id'] + '; '.join(c['name'] for c in fails)
    elif result == 'BLOCKED-INPUT':
        reason = '%s: ' % row['id'] + '; '.join(c['name'] for c in blocks)
    else:
        anchors = '; '.join('%s: %s%s' % (e['ref_id'], ' and '.join(e['anchors_used']), ' (single anchor)' if len(e['anchors_used']) == 1 else '') for e in ev_refs if e['anchors_used'])
        reason = 'emplacement %s: every comparison the printed row allows holds (%d); the identity of the named batteries with roster units is %s (anchors used, %s)' % (row['id'], len([c for c in conds if c['v'] == 'ok']), MAPPING_TIER, anchors or 'none: the row names no unit')
    return result, reason, ev
