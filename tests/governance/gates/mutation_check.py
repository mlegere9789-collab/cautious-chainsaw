"""Mutation check of the Q01, Q14 and Q20 runners (GATE-SPEC U-25, K11: a gate must be able to fail).

    python3 tests/governance/gates/mutation_check.py [label prefix]

Mutation check of the runners: each mutation disables or inverts one check in a COPY of tools/bt/gates; the unit tests of the gate must go red (a test that stays green would not catch the defect)."""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SRC = os.path.join(ROOT, 'tools', 'bt', 'gates')
MUT = [
 # (file, test module, old, new, label)
 ('q01_oob.py', 'test_q01', "mk(rec, ctx, 'Q01.2', uid, 'default', 'FAIL', 'layer unit %s is not in the table", "mk(rec, ctx, 'Q01.2', uid, 'default', 'PASS', 'layer unit %s is not in the table", 'Q01.2 layer unit not in table passes'),
 ('q01_oob.py', 'test_q01', "mk(rec, ctx, 'Q01.2', tid, 'default', 'FAIL', 'table unit %s is missing from the layer", "mk(rec, ctx, 'Q01.2', tid, 'default', 'PASS', 'table unit %s is missing from the layer", 'Q01.2 table unit missing passes'),
 ('q01_oob.py', 'test_q01', "cond('brigade assignment (parent) equal', (t.get('parent') or None) == (u['parent'] or None)", "cond('brigade assignment (parent) equal', True", 'Q01.2 parent ignored'),
 ('q01_oob.py', 'test_q01', "cond('the record puts the unit off the field: never drawn', not u['drawn'] and", "cond('the record puts the unit off the field: never drawn', True or not u['drawn'] and", 'Q01.2 off-field drawn ignored'),
 ('q01_oob.py', 'test_q01', "cond('the layer figure lies in a verified range', bool(inside)", "cond('the layer figure lies in a verified range', True", 'Q01.3 range ignored'),
 ('q01_oob.py', 'test_q01', "cond('same basis: the layer names the basis key or cites a source of the table row', bool(matching)", "cond('same basis: the layer names the basis key or cites a source of the table row', True", 'Q01.3 basis ignored'),
 ('q01_oob.py', 'test_q01', "conds.append(cond('no range is collapsed: the layer carries the table range', bool(carried)", "conds.append(cond('no range is collapsed: the layer carries the table range', True", 'Q01.3 collapse ignored'),
 ('q01_oob.py', 'test_q01', "if len(keys) != 2 or len(set(keys)) != 2 or", "if len(keys) < 1 or", 'Q01.3 composition: repeated or single part accepted'),
 ('q01_oob.py', 'test_q01', "if len({k.split('|', 1)[0] for k in keys}) != 1:", "if False:", 'Q01.3 composition: parts of different bases accepted'),
 ('q01_oob.py', 'test_q01', "if r.get('tier') != 'documented':\n            return None, '%s is %s, not documented'", "if False:\n            return None, '%s is %s, not documented'", 'Q01.3 composition: inferred part accepted'),
 ('q01_oob.py', 'test_q01', "if len(reports) != 1:", "if False:", 'Q01.3 composition: parts of different reports accepted'),
 ('q01_oob.py', 'test_q01', "if not (men[1] == 'officers_only' and men[0] in ('enlisted_only', 'rank_and_file')):", "if False:", 'Q01.3 composition: two enlisted parts accepted'),
 ('q01_oob.py', 'test_q01', "'low': sum(p['low'] for p in parts), 'high': sum(p['high'] for p in parts), 'tier': 'documented'}", "'low': sum(p['low'] for p in parts) - 1, 'high': sum(p['high'] for p in parts), 'tier': 'documented'}", 'Q01.3 composition: wrong sum'),
 ('q01_oob.py', 'test_q01', "cond('the layer sum lies inside the sum of the table ranges of one kind (a range that spans dates only on the figure of the date the layer names, never on its wide span)', bool(inside_leaf)", "cond('the layer sum lies inside the sum of the table ranges of one kind (a range that spans dates only on the figure of the date the layer names, never on its wide span)', True", 'Q01.4 sum ignored'),
 ('q01_oob.py', 'test_q01', "cond('the army total lies inside the verified total', bool(inside_own)", "cond('the army total lies inside the verified total', True", 'Q01.4 army total ignored'),
 ('q01_oob.py', 'test_q01', "cond('an arrivals record exists', a is not None", "cond('an arrivals record exists', True", 'Q01.5 missing record ignored'),
 ('q01_oob.py', 'test_q01', "and e <= d <= l, 'earliest %s, default %s, latest %s'", "and True, 'earliest %s, default %s, latest %s'", 'Q01.5 window order ignored'),
 ('q01_oob.py', 'test_q01', "cond('sources: at least one, and every key resolves in the layer\\'s source list', bool(ks) and not bad", "cond('sources: at least one, and every key resolves in the layer\\'s source list', True", 'Q01.5 sources ignored'),
 ('q01_oob.py', 'test_q01', "cond('place: the arrivals record gives the entry place', bool(a.get('entry'))", "cond('place: the arrivals record gives the entry place', True", 'Q01.5 place ignored'),
 ('q01_oob.py', 'test_q01', "cond('rendered instances equal the present strength', v['rendered_when_present'] == exp", "cond('rendered instances equal the present strength', True", 'Q01.6 instances ignored'),
 ('q01_oob.py', 'test_q01', "cond('at every grid time evaluated the rendered count equals the present strength', not v['violations'] and not v.get('n_violations')", "cond('at every grid time evaluated the rendered count equals the present strength', True", 'Q01.6 violations ignored'),
 ('q01_oob.py', 'test_q01', "        if hits:\n            rec.item('Q01/Q01.6/cap-scan/default', 'FAIL'", "        if False:\n            rec.item('Q01/Q01.6/cap-scan/default', 'FAIL'", 'Q01.6 cap hits ignored'),
 ('q01_oob.py', 'test_q01', "cond('every commander of the table (by order of succession) is in the layer', not missing", "cond('every commander of the table (by order of succession) is in the layer', True", 'Q01.7 commander ignored'),
 ('q01_oob.py', 'test_q01', "cond('the layer holds the commander', False,", "cond('the layer holds the commander', True,", 'Q01.7 no commander ignored'),
 ('q01_oob.py', 'test_q01', "if src_is_lead(ln.get('source_id'), reg):", "if False:", 'Q01.1 lead source accepted'),
 ('q01_oob.py', 'test_q01', "        if len(str(q).split()) > max_words:", "        if False:", 'Q01.1 long quote accepted'),
 ('q01_oob.py', 'test_q01', "    if not ss.get('complete'):\n        rec.incomplete('scenario set", "    if False:\n        rec.incomplete('scenario set", 'Q01 incomplete scenario set ignored'),
 ('q01_oob.py', 'test_q01', "        elif T is None:\n            mk(rec, ctx, 'Q01.5', uid, 'default', 'BLOCKED-INPUT'", "        elif T is None:\n            mk(rec, ctx, 'Q01.5', uid, 'default', 'PASS'", 'Q01.5 without table passes'),
 ('q14_ordnance.py', 'test_q14', "elif mx > ceil:\n                rec.item(iid, 'FAIL'", "elif False:\n                rec.item(iid, 'FAIL'", 'Q14.4 rate above ceiling ignored'),
 ('q14_ordnance.py', 'test_q14', "if any(a == 'found' and b == 'found' for a, b in res):", "if True:", 'Q14.2 ocr re-match ignored'),
 ('q14_ordnance.py', 'test_q14', "        if not found:\n            rec.item(sid, 'FAIL', 'the product prints", "        if False:\n            rec.item(sid, 'FAIL', 'the product prints", 'Q14.2 unprinted range ignored'),
 ('q14_ordnance.py', 'test_q14', "        if bad_c:\n            rec.item(sid, 'FAIL', 'ballistics: '", "        if False:\n            rec.item(sid, 'FAIL', 'ballistics: '", 'Q14.2 inverse ignored'),
 ('q14_ordnance.py', 'test_q14', "        if ok:\n            rec.item('Q14/Q14.2/%s/gap' % tid, 'COVERED'", "        if True:\n            rec.item('Q14/Q14.2/%s/gap' % tid, 'COVERED'", 'Q14.2 gap always covered'),
 ('q14_ordnance.py', 'test_q14', "if lo <= have <= hi:", "if True:", 'Q14.5 army total ignored'),
 ('q14_ordnance.py', 'test_q14', "ok = all(any(r['low'] <= h <= r['high'] for s_, r in st.items() if s_ in ('present', 'engaged')) for h in by_day)", "ok = True", 'Q14.5 table count ignored'),
 ('q14_ordnance.py', 'test_q14', "ok = all(any(r['low'] <= h <= r['high'] for s_, r in st.items() if s_ in ('present', 'engaged')) for h in by_day)", "ok = any(any(r['low'] <= h <= r['high'] for s_, r in st.items() if s_ in ('present', 'engaged')) for h in by_day)", 'Q14.5 one day of a key is enough'),
 ('q14_ordnance.py', 'test_q14', "    return [c] + [st['count'] for st in steps if day * 1440 < st['from_min'] < (day + 1) * 1440]", "    return [c]", 'Q14.5 mid-day step ignored'),
 ('q14_ordnance.py', 'test_q14', "    return [c for d in days for c in at(d)] if days", "    return [c for d in days[:1] for c in at(d)] if days", 'Q14.5 only first day of a key checked'),
 ('q14_ordnance.py', 'test_q14', "    if not sch or not sch.get('steps'):\n        return [g['count']]", "    if True:\n        return [g['count']]", 'Q14.5 schedule ignored (single count)'),
 ('q14_ordnance.py', 'test_q14', "cond('the guns the world draws equal the count the layer states', (g['status'] != 'drawn') or b['world']['guns'] == g['count']", "cond('the guns the world draws equal the count the layer states', True", 'Q14.5 world guns ignored'),
 ('q14_ordnance.py', 'test_q14', "elif e['shots'] > ceiling:", "elif False:", 'Q14.6 expenditure ignored'),
 ('q14_ordnance.py', 'test_q14', "cond('the product offers the crew size as a selectable scenario value (the crew posts differ with the choice)', bool(D['crew'].get('selectable'))", "cond('the product offers the crew size as a selectable scenario value (the crew posts differ with the choice)', True", 'Q14.7 crew selectable ignored'),
 ('q14_ordnance.py', 'test_q14', "if miss or any(v == 'no_item' for v in res.values()):", "if False:", 'Q14.7 posts ignored'),
 ('q14_ordnance.py', 'test_q14', "conds.append(cond('a documented tier needs a claim support that this run can re-match: a manual item (drill/*.json) that confirms it', bool(ok_items) and not bool(row.get('weak_source'))", "conds.append(cond('a documented tier needs a claim support that this run can re-match: a manual item (drill/*.json) that confirms it', True", 'Q14.1 documented support ignored'),
 ('q14_ordnance.py', 'test_q14', "if row is None:\n            rec.item(sid, 'FAIL', 'the product can fire", "if False:\n            rec.item(sid, 'FAIL', 'the product can fire", 'Q14.1 missing row ignored'),
 ('q14_ordnance.py', 'test_q14', "        if r_ in want:\n            rec.item(iid, 'PASS'", "        if True:\n            rec.item(iid, 'PASS'", 'Q14.3 round band ignored'),
 ('q14_ordnance.py', 'test_q14', "                present = b.get('enter_min') is not None\n", "                present = True\n", 'Q14.5 undated row counted as present even when the unit has no entry minute'),
 ('q14_emplacements.py', 'test_q14', 'if all(bool(v) for v in a.values()):', 'if any(bool(v) for v in a.values()):', 'Q14.5 emp one anchor is enough to map a name'),
 ('q14_emplacements.py', 'test_q14', "status = 'resolved' if len(cands) == n else ('ambiguous' if len(cands) > n else 'absent')", "status = 'resolved' if len(cands) >= 1 else 'absent'", 'Q14.5 emp ambiguous name resolved by guess'),
 ('q14_emplacements.py', 'test_q14', '    if 0 < len(cands) < n:', '    if False:', 'Q14.5 emp fewer units than expected accepted'),
 ('q14_emplacements.py', 'test_q14', "add('fail', 'the plan names %s; the plan\\'s own kit table lists it", "add('blocked', 'the plan names %s; the plan\\'s own kit table lists it", 'Q14.5 emp kit-listed battery missing from roster not failed'),
 ('q14_emplacements.py', 'test_q14', '            bad_days = {dk: v for dk, v in per_day.items() if not (v[0] >= lo_p and v[1] <= hi_p)}', '            bad_days = {}', 'Q14.5 emp printed count ignored'),
 ('q14_emplacements.py', 'test_q14', '            elif have <= allowed:', '            elif True:', 'Q14.5 emp printed type ignored'),
 ('q14_emplacements.py', 'test_q14', '            if not have:', '            if False:', 'Q14.5 emp open type accepted'),
 ('q14_emplacements.py', 'test_q14', "            if hi_s > 0:\n                add('ok', 'the product draws guns", "            if True:\n                add('ok', 'the product draws guns", 'Q14.5 emp named battery without guns accepted'),
 ('q14_emplacements.py', 'test_q14', "if b.get('enter_min') is None or b['enter_min'] > first_day * 1440 + 1439:", 'if False:', 'Q14.5 emp late arrival ignored'),
 ('q14_emplacements.py', 'test_q14', "            if bad:\n                add('blocked', 'the unit(s) %s are not under the container", "            if False:\n                add('blocked', 'the unit(s) %s are not under the container", 'Q14.5 emp container mismatch ignored'),
 ('q14_emplacements.py', 'test_q14', "            if br == 'FAIL':", '            if False:', 'Q14.5 emp per-battery FAIL not carried'),
 ('q14_emplacements.py', 'test_q14', "elif ids and len(on) == (nb['n'] if nb else -1) and pool == 'children':", "elif ids and pool == 'children':", 'Q14.5 emp superset pool taken as exact'),
 ('q14_emplacements.py', 'test_q14', "elif tot and hi_s < tot['lo']:", 'elif False:', 'Q14.5 emp side total below lowest figure ignored'),
 ('q14_emplacements.py', 'test_q14', "if nb and len(on) < nb['n']:", 'if False:', 'Q14.5 emp fewer batteries than printed ignored'),
 ('q14_emplacements.py', 'test_q14', 'if not refs and not tot and not nb:', 'if False:', 'Q14.5 emp row without content passes'),
 ('q14_emplacements.py', 'test_q14', "elif tot['lo'] <= lo_s and hi_s <= tot['hi']:", 'elif True:', 'Q14.5 emp named units total ignored'),
 ('q14_emplacements.py', 'test_q14', "if len(got) == nb['n']:", 'if True:', 'Q14.5 emp number of resolved batteries ignored'),
 ('q14_emplacements.py', 'test_q14', "return w[-1] if w else ''", "return w[0] if w else ''", 'Q14.5 emp surname by first word'),
 ('q14_emplacements.py', 'test_q14', "            elif br != 'PASS':", '            elif False:', 'Q14.5 emp per-battery BLOCKED/missing result not carried (review)'),
 ('q14_emplacements.py', 'test_q14', "            if lo_g == grp['total'] and hi_g == grp['total']:", '            if True:', 'Q14.5 emp one printed entry drawn for each unit accepted (review)'),
 ('q14_emplacements.py', 'test_q14', "    return [g for g in seen.values() if len(g['units']) > 1]", "    return [g for g in seen.values() if len(g['units']) > 99]", 'Q14.5 emp shared printed entry not detected (review)'),
 ('q14_emplacements.py', 'test_q14', "sorted({day_iso(d['day']) for d in row['days']}) if row.get('days') else None", "sorted({day_iso(d['day']) for d in row['days']})[:1] if row.get('days') else None", 'Q14.5 emp only the first printed day compared (review)'),
 ('q14_emplacements.py', 'test_q14', "    for c in u.get('commanders_verified') or []:\n        out.setdefault(surname(c.get('name')), {'name': c.get('name'), 'tier': c.get('tier'), 'evidence_ids': c.get('evidence_ids') or [], 'via': 'commanders_verified'})\n    return out", "    for c in (u.get('commanders_verified') or []) + [{'name': x, 'tier': 'printed'} for x in u.get('commanders_printed') or []]:\n        out.setdefault(surname(c.get('name')), {'name': c.get('name'), 'tier': c.get('tier'), 'evidence_ids': c.get('evidence_ids') or [], 'via': 'x'})\n    return out", 'Q14.5 emp plan-printed commander accepted as an anchor (review)'),
 ('q14_emplacements.py', 'test_q14', "        return {norm_name(n) for n in des['names']}", "        return {norm_name(des['names'][0])}", 'Q14.5 emp several printed designations reduced to one (review)'),
 ('q14_emplacements.py', 'test_q14', "' (single anchor)' if len(e['anchors_used']) == 1 else ''", "''", 'Q14.5 emp single-anchor mapping not disclosed (review)'),
 ('q14_ordnance.py', 'test_q14', "    order = [prod[k['n']]['element']['id'] for k in sorted(kit_states", "    order = dr.get('cycle_order') or []\n    _unused = [prod[k['n']]['element']['id'] for k in sorted(kit_states", 'Q14.7 drill step order taken from the product list not the plan (review)'),
 ('q14_emplacements.py', 'test_q14', '            elif have <= allowed:', '            elif have & allowed:', 'Q14.5 emp overlap of printed and drawn types accepted (review)'),
 ('q14_emplacements.py', 'test_q14', "            bad_days = {dk: v for dk, v in per_day.items() if not (v[0] >= lo_p and v[1] <= hi_p)}", "            bad_days = {dk: v for dk, v in per_day.items() if not (v[1] >= lo_p and v[0] <= hi_p)}", 'Q14.5 emp printed range met by any overlap (review)'),
 ('q14_ordnance.py', 'test_q14', "pst['status'] == 'driven', '%s: %s' % (pst['status'], pst['reason'])", "True, '%s: %s' % (pst['status'], pst['reason'])", 'Q14.7 drill state not played ignored'),
 ('q14_ordnance.py', 'test_q14', "pst['name'] == ks['state'], 'product %r' % pst['name'])", "True, 'product %r' % pst['name'])", 'Q14.7 drill state name ignored'),
 ('q14_ordnance.py', 'test_q14', 'roles_ok = bool(segs) and all(v == order for v in segs.values())', 'roles_ok = True', 'Q14.7 drill step order ignored'),
 ('q14_ordnance.py', 'test_q14', "float(st['w']) == float(mc.group(1))", 'True', 'Q14.7 drill motion count ignored'),
 ('q14_ordnance.py', 'test_q14', "(bool(pst.get('src')) or ks.get('tier') == 'documented')", 'True', 'Q14.7 drill uncited state accepted'),
 ('q14_ordnance.py', 'test_q14', "all(phr[i] == 'found' for i in pst.get('src', [])) and (bool", 'True and (bool', 'Q14.7 drill manual phrase ignored'),
 ('q14_ordnance.py', 'test_q14', "    elif fails:\n        rec.item('Q14/Q14.7/drill-state-machine/default', 'FAIL'", "    elif False:\n        rec.item('Q14/Q14.7/drill-state-machine/default', 'FAIL'", 'Q14.7 drill failing states ignored in the machine'),
 ('q14_ordnance.py', 'test_q14', "fails = results.count('FAIL') + (1 if extra else 0)", "fails = results.count('FAIL')", 'Q14.7 drill state outside the plan ignored'),
 ('q14_ordnance.py', 'test_q14', '    if len(kit_states) != 12:', '    if False:', 'Q14.7 drill fewer than twelve states ignored'),
 ('q14_ordnance.py', 'test_q14', "if bad and unfound and pst['status'] == 'driven' and", "if False and bad and unfound and pst['status'] == 'driven' and", 'Q14.7 drill missing text counted as a pass'),
 ('q14_ordnance.py', 'test_q14', "    if dr is None:\n        rec.item('Q14/Q14.7/drill-state-machine/default', 'NOT-RUN'", "    if dr is None:\n        rec.item('Q14/Q14.7/drill-state-machine/default', 'PASS'", 'Q14.7 drill without machine list passes'),
 ('q20_cavalry.py', 'test_q20', "elif not u['drawn']:\n            mk('Q20.2', uid, 'default', 'FAIL'", "elif False:\n            mk('Q20.2', uid, 'default', 'FAIL'", 'Q20.2 undrawn ignored'),
 ('q20_cavalry.py', 'test_q20', "any(r != 'private' for r in (f.get('rank') or {}))", "True", 'Q20.3 officers ignored'),
 ('q20_cavalry.py', 'test_q20', "cond('a manifest exists for every one of the %d figures' % n, f.get('with_manifest') == n and bool(s)", "cond('a manifest exists for every one of the %d figures' % n, True", 'Q20.3 manifest coverage ignored'),
 ('q20_cavalry.py', 'test_q20', "cond('one horse for every drawn trooper (the point of the horse range is the number of riders)', (hz.get('horses') or {}).get('point') == n and (u['world'] or {}).get('mounted') == n", "cond('one horse for every drawn trooper (the point of the horse range is the number of riders)', True", 'Q20.4 horses ignored'),
 ('q20_cavalry.py', 'test_q20', "cond('its gap is a register entry that is open, complete and has a dated search log (a gap passes only as a flagged value, GATE-SPEC Q20)', ok_gap", "cond('its gap is a register entry that is open, complete and has a dated search log (a gap passes only as a flagged value, GATE-SPEC Q20)', True", 'Q20.4 gap register ignored'),
 ('q20_cavalry.py', 'test_q20', "cond('Spencers only in the 5th Michigan (all) and the 6th Michigan (part), from July 3', (not spen) or", "cond('Spencers only in the 5th Michigan (all) and the 6th Michigan (part), from July 3', True or", 'Q20.5 spencer ignored'),
 ('q20_cavalry.py', 'test_q20', "cond('no Henry', not henry", "cond('no Henry', True", 'Q20.5 henry ignored'),
 ('q20_cavalry.py', 'test_q20', "elif gait.get('exit') != 0 or gait.get('fail'):", "elif False:", 'Q20.6 gait failure ignored'),
 ('q20_cavalry.py', 'test_q20', "elif gait.get('skipped') or gait.get('cancelled')", "elif False and gait.get('cancelled')", 'Q20.6 skipped gait test passes'),
 ('q20_cavalry.py', 'test_q20', "cond('every state of B.6.15.7 is in the kit list', not miss_kit", "cond('every state of B.6.15.7 is in the kit list', True", 'Q20.6 kit states ignored'),
 ('q20_cavalry.py', 'test_q20', "        elif K.get('actions') is None:\n            mk('Q20.2', uid, 'default', 'BLOCKED-INPUT'", "        elif K.get('actions') is None:\n            mk('Q20.2', uid, 'default', 'PASS'", 'Q20.2 without action table passes'),
 ('q20_cavalry.py', 'test_q20', "arr.get('default') is not None and arr['default'] <= first['start_latest']", "True", 'Q20.2 late arrival ignored'),
 ('q20_cavalry.py', 'test_q20', "arr.get('earliest') is not None and arr['earliest'] >= r['start_earliest']", "True", 'Q20.2 early arrival ignored'),
 ('q20_cavalry.py', 'test_q20', "if kid not in seen_cards:", "if False:", 'Q20.1 unmatched card ignored'),
 ('q01_oob.py', 'test_q01_shared', "fig = {k: entry_figure(by, m) for k, m in sh_keys.items()}", "fig = {}", 'Q01.3 shared entry: a member is compared alone with the whole entry'),
 ('q01_oob.py', 'test_q01_shared', "'pt': sum(pts) if pts else None", "'pt': max(pts) if pts else None", 'Q01.3 shared entry: the largest member stands for the sum (a copy for each member passes)'),
 ('q01_oob.py', 'test_q01_shared', "'lo': sum(los) if ranged else None, 'hi': sum(his) if ranged else None", "'lo': max(los) if ranged else None, 'hi': max(his) if ranged else None", 'Q01.3 shared entry: the largest range stands for the sum of the ranges'),
 ('q01_oob.py', 'test_q01_shared', "carried = [k for k, r in effm.items() if fig_of(k)[0] == r['low'] and fig_of(k)[1] == r['high']]", "carried = [k for k, r in effm.items() if lo == r['low'] and hi == r['high']]", 'Q01.3 shared entry: a member must carry the whole entry range'),
 ('q01_oob.py', 'test_q01_shared', "    return (r['low'] <= lo and hi <= r['high']) if lo is not None else (pt is not None and r['low'] <= pt <= r['high'])", "    return True", 'Q01.3 shared entry: the sum is never compared'),
 ('q01_oob.py', 'test_q01_shared', "            if mem in entries:\n", "            if False:\n", 'Q01.4 shared entry: counted for each member'),
 ('q01_oob.py', 'test_q01_shared', "            if not set(mem) <= set(leaves):", "            if False:", 'Q01.4 shared entry: summed when only some members are under the unit'),
 ('q01_oob.py', 'test_q01_shared', "                if entries[mem] != (a, b):", "                if False:", 'Q01.4 shared entry: members that read different dates are not told apart'),
 ('q01_oob.py', 'test_q01_shared', "        if shared_sw(r):\n            mem = tuple(entry_members(x, r))", "        if False:\n            mem = tuple(entry_members(x, r))", 'Q01.4 shared entry: marker ignored'),
 ('q01_oob.py', 'test_q01_shared', "if not mem or sorted({uid, *sw}) != sorted(mem):\n                    bad.append", "if False:\n                    bad.append", 'Q01.1 shared entry: a marker that is not the entry\'s members accepted'),
 ('q01_oob.py', 'test_q01_shared', "if not any(_core(g) == _core(fg) and sorted({m, *shared_sw(g)}) == sorted(mem) for g in holders(tm, f)):", "if not any(_core(g) == _core(fg) for g in holders(tm, f)):", 'Q01.1 shared entry: a member that does not name the entry back accepted'),
 ('q01_oob.py', 'test_q01_shared', "if not any(_core(g) == _core(fg) and sorted({m, *shared_sw(g)}) == sorted(mem) for g in holders(tm, f)):", "if not any(sorted({m, *shared_sw(g)}) == sorted(mem) for g in holders(tm, f)):", 'Q01.1 shared entry: a member that holds another figure accepted'),
 ('q01_oob.py', 'test_q01_shared', "                    if tm is None:\n                        bad.append", "                    if False:\n                        bad.append", 'Q01.1 shared entry: a marker naming a unit that is not a row accepted'),
 ('q01_oob.py', 'test_q01_shared', "            if sw and not all(", "            if False and not all(", 'Q01.1 shared entry: a member that holds other ends of the range accepted'),
 ('q01_oob.py', 'test_q01_shared', "        if bases != {ent.get('printed')}:", "        if False:", 'Q01.1 shared entry: members that print different designations accepted as one entry'),
 ('q01_oob.py', 'test_q01_shared', "        if len(cites) > 1:", "        if False:", 'Q01.1 shared entry: members that cite different pages accepted as one entry'),
 ('q01_oob.py', 'test_q01_shared', "        if uid not in mem or len(mem) < 2:", "        if False:", 'Q01.1 shared entry: an entry of one unit accepted'),
]
only = sys.argv[1] if len(sys.argv) > 1 else None
res = []
for fn, tm, old, new, label in MUT:
    if only and not label.startswith(only): continue
    d = tempfile.mkdtemp(prefix='gate-mutation-')
    shutil.copytree(SRC, d, dirs_exist_ok=True)
    p = os.path.join(d, fn); s = open(p, encoding='utf-8').read()
    if old not in s:
        res.append((label, 'MUTATION NOT APPLICABLE (text not found)')); continue
    open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))
    env = dict(os.environ, BT_GATES_DIR=d, PYTHONDONTWRITEBYTECODE='1')
    # only the synthetic classes: the real-data classes need the node children (they run against the unmutated python anyway)
    classes = {'test_q01': ['CleanFixture', 'TableMissing', 'UnitSet', 'Strength', 'StrengthOneCondition', 'Rollups', 'Presence', 'OneToOne', 'Commanders', 'TableItself'],
               'test_q01_shared': ['Strength', 'Rollup', 'Table'],
               'test_q14': ['CleanFixture', 'WeaponsTable', 'Ranges', 'Bands', 'Rates', 'Counts', 'Expenditure', 'Crew', 'Emplacements', 'DrillStates'],
               'test_q20': ['CleanFixture', 'TheSet', 'Times', 'Manifest', 'Horses', 'Arms', 'States']}[tm]
    cmd = [sys.executable, '-m', 'unittest', 'discover', '-s', os.path.join(ROOT, 'tests/governance/gates'), '-p', tm + '.py'] + sum([['-k', c] for c in classes], [])
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=ROOT)
    tail = (r.stderr.strip().splitlines() or [''])[-1]
    res.append((label, 'CAUGHT (red: %s)' % tail if r.returncode != 0 else 'NOT CAUGHT (tests stayed green)'))
    shutil.rmtree(d, ignore_errors=True)
w = max(len(l) for l, _ in res)
for l, r in res: print(l.ljust(w), '|', r)
n_ok = sum(1 for _, r in res if r.startswith('CAUGHT'))
print('caught', n_ok, 'of', len(res))
sys.exit(0 if n_ok == len(res) else 1)
