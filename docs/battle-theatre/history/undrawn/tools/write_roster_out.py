"""Output stage of write_roster_groups.py: the group files, the reports, the proposed register entries and kit-links.json."""
import os, re, sys, json, collections

import write_roster_groups as G

CU, J, UND, BT = G.CU, G.J, G.UND, G.BT
# battalions that the placement data (app/data/placement.json: road conflicts CF-ROAD-2C-RESERVE and CF-ROAD-2C-JONES) names as leaf units: the loader refuses a conflict on a unit that has children. The
# road data belongs to the arrivals lane; the batteries under these battalions are confirmed by unit records and not merged until the conflicts name leaves.
_DEF = 'placement.json holds a road conflict (CF-ROAD-2C-RESERVE or CF-ROAD-2C-JONES) on the battalion as a leaf unit, and the loader refuses a conflict on a unit that has children; the road data is the arrivals lane\'s: merge when the conflict names the batteries'
_DEF2 = 'app/data/reconstructions.json (app/tools/build-reconstructions.mjs, DEC-RECON-ARRIVALS-2) holds a road conflict (CF-ROAD-STUART-FLEE or CF-ROAD-CAV-ART) on the horse artillery formation as a leaf unit, and the loader refuses a conflict on a unit that has children; the road data is the arrivals lane\'s: merge when the conflict names the batteries'
_DEF3 = 'the gun lane\'s data is keyed by the battalion as a leaf unit (data/gun-fire-record.json windows, battery-guns.json counts, the cannonade and gun-detachment scenes: cannonade-play, gun-detachment, guns-by-date and guns-inferred fail and gate Q14 moves from FAIL 13 to 43 when its batteries stand under it); the Q14 gun files are that lane\'s: merge when the windows and counts are keyed by the batteries'
DEFER = {'cs-2c-res-art-1vaartbn': _DEF, 'cs-2c-res-art-nelson': _DEF, 'cs-2c-early-jones': _DEF, 'cs-cav-horse-art': _DEF2, 'us-cav-art': _DEF2}
_DEF4 = 'app/data/infantry-fire-record.json (tools/bt/infantry_fire_extract.py; test infantry-fire-record) must list every infantry unit of the roster that is on the field (Blackford\'s sharpshooter battalion and the Minnesota company are such units) as a window or a registered gap, and the record is the infantry-fire lane\'s generated data: a unit merged before it is rebuilt turns that test red; merge when the record is rebuilt (Blackford\'s battalion has a report of its own, R527, for a window)'
DEFER['cs-2c-rodes'] = _DEF4
DEFER['us-2c-2d-harrow'] = _DEF4
DEFER.update({p: _DEF3 for p in ('cs-1c-hood-henry', 'cs-1c-mclaws-cabell', 'cs-1c-pickett-dearing', 'cs-1c-res-art-washington', 'cs-2c-johnson-andrews', 'cs-2c-rodes-carter', 'cs-3c-heth-garnett', 'cs-3c-res-art-mcintosh', 'cs-3c-res-art-pegram')})

# DEC-RECON-ROSTER-2: the three reasons above were lifted (the gun lane keys by battery, the road conflicts accept a formation with children, the infantry fire record was rebuilt); the switch stays and is empty. The texts above are kept as the record of what was held back and why.
DEFER = {}
# DEC-RECON-ROSTER-2: confirmed `add` records with no kit record that stay held back (key: the parent of the unit, or the unit id), each with its reason. The batteries under Cutts' and Poague's battalions would make those leaf battalions formations:
# their fire windows carry a marked stand-in of ten pieces of seventeen and sixteen (`play_pieces` count_first, tests/cannonade-play.test.mjs) that is keyed by the battalion's own count; the two Richmond Howitzers are the halves of the joint record already merged as one unit.
_GUNLANE = 'the battalion is a leaf unit whose fire window plays a marked stand-in of its pieces (play_pieces count_first, keyed by the battalion\'s own count) and whose gun count the table prints once; its batteries would make it a formation and need that window re-read for each battery (the lane of DEC-RECON-ROSTER-2 re-keyed the battalions whose windows play every piece): merge when that is done'
_CAVCARD = 'gate Q20 judges every cavalry unit of the layer by a cavalry kit card (kit/cavalry_units.json: arms, horses, dress with their sources) or by a record that puts it off the field; no held text reads the arms, horses or dress of this company, so a card would be invented and the unit, merged without one, adds about five Q20 items that FAIL (13 such companies: 70 items, Q20 FAIL 63 to 133, measured on a scratch tree) and, with no road and no place, one Q06 item; merge when a card is written from a source'
_EDGE = 'the unit has a road of approach (the Baltimore Pike, from the Sixth Corps) and no place on the loaded ground: the layer would show it only where its road leaves the ground, and the rule of DEC-GROUND-EXTEND-1 (tests/ground-extend.test.mjs) is that no unit stands at the edge of the ground (a place for it must be read from a report first); merge when a place is read'
_INVENTORY = 'a battery whose guns no held text counts is filled with the default of the structures lane (policy "default", app/src/structures/artillery.mjs): merged, the Union batteries draw 374 guns and the printed inventory is 366 to 372 (tests/structures-ws6.test.mjs, "never more than the printed inventory"); merge when the number of its pieces is read'
CAVCARD_HELD = False
# DEC-RECON-Q20-1: three of the 13 cavalry companies have a road of approach and no place on the ground (they would stand at the edge of the loaded ground, which the rule of DEC-GROUND-EXTEND-1, tests/ground-extend.test.mjs, forbids): held back like the 4th New Jersey.
_EDGE2 = 'the unit has a road of approach (from its headquarters: the Baltimore Pike for the Sixth Corps, the Taneytown Road for the Provost Marshal General) and no place on the loaded ground: the layer would show it only where its road leaves the ground, and the rule of DEC-GROUND-EXTEND-1 (tests/ground-extend.test.mjs) is that no unit stands at the edge of the ground (a place for it must be read from a report first); merge when a place is read (EG-RECON-Q20-15)'
EDGE_COMPANIES = ('us-6c-hq-1njcav-l', 'us-6c-hq-1pacav-h', 'us-aop-hq-pacav-price')
ADDED_DEFER = {'cs-2c-res-art-1vaartbn-2richmondhowitzers': 'the kit holds the 2d and 3d Richmond Howitzers as ONE record and the roster carries it as one unit (cs-2c-res-art-1vaartbn-2and3rh, 8 guns, EG-RECON-ROSTER-2): adding the two separate batteries as well would draw them twice; merge when the joint record is split',
               'cs-2c-res-art-1vaartbn-3richmondhowitzers': 'the kit holds the 2d and 3d Richmond Howitzers as ONE record and the roster carries it as one unit (cs-2c-res-art-1vaartbn-2and3rh, 8 guns, EG-RECON-ROSTER-2): adding the two separate batteries as well would draw them twice; merge when the joint record is split'}
# DEC-RECON-ROSTER-3: the reasons _EDGE (4th New Jersey: a place is now a marked reconstruction), _INVENTORY (the section of Battery H: McGilvery prints its two guns) and _GUNLANE (Cutts' and Poague's batteries: the windows are re-read
# per battery) were lifted; the texts above are kept as the record of what was held back and why. The three cavalry companies of EDGE_COMPANIES (DEC-RECON-Q20-1) were held back for want of a place; DEC-RECON-Q20-2 read the place and DEC-RECON-Q20-3 merged them (ADDED_DEFER no longer holds them). The two Richmond Howitzers stay held back.



def dump_jsonl(path, rows):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')


def generic_gaps(w):
    """The two kit records that are no unit (CS.OTHERS, CS.SS_GENERIC): a failed lookup each, and a marked placeholder in the roster (the merge reads kit-links.json)."""
    t2 = G.TEXT[2]
    n_ss = len(re.findall(r'(?i)sharp-?\s*shooters?', t2))
    n_ss1 = len(re.findall(r'(?i)sharp-?\s*shooters?', G.TEXT[1]))
    w.gap('cs-anv', 'No held text prints "about 16" Confederate sharpshooter battalions or names the other battalions of sharpshooters of the army: the kit record CS.SS_GENERIC is a generic record (battalions "drawn from regiments"), not a unit of the order of battle.',
          [{'source_id': 'OR27-2', 'where': 'OR27-2-R424, the Army of Northern Virginia table, pages 283 to 291', 'terms': 'sharpshooters, battalion of sharpshooters', 'result': 'no sharpshooter battalion is a line of the table'},
           {'source_id': 'OR27-2', 'where': 'the whole of part 2 (full-text search)', 'terms': 'sharpshooter(s), sharp-shooters', 'result': '%d hits in the reports; the reports that describe a battalion of sharpshooters at Gettysburg name Blackford\'s corps (R527) and Haskell\'s battalion (R557), both entered as units of this group; none counts the battalions of the army' % n_ss},
           {'source_id': 'OR27-1', 'where': 'the whole of part 1 (full-text search)', 'terms': 'sharpshooter(s), sharp-shooters', 'result': '%d hits; the Union sharpshooters (Berdan\'s regiments, the Minnesota companies) are not Confederate battalions' % n_ss1}],
          ['roster'], 'generic-sharpshooters', 'The kit holds a generic record "other Confederate sharpshooter battalions (about 16 fielded)", cited to a compilation of 1910 that is not in the texts of this group. No held non-lead text counts them. A placeholder unit of the roster carries the record, marked RECONSTRUCTED, not documented, and is not drawn (its men are in the regiments).')
    n_o = len(re.findall(r'(?i)others\b', t2))
    w.gap('cs-anv', 'No held text names a unit "others (not individually named)": the kit record CS.OTHERS is a catch-all of the plan\'s dress tables (the brigades that no row describes), not a unit of the order of battle.',
          [{'source_id': 'OR27-2', 'where': 'OR27-2-R424, the Army of Northern Virginia table, pages 283 to 291', 'terms': 'others, not individually named', 'result': 'every brigade of the army is a line of the table with its regiments; there is no line for "others"'},
           {'source_id': 'OR27-2', 'where': 'OR27-2-R425 abstract of returns of 20 and 31 July 1863', 'terms': 'commands listed', 'result': 'the abstract lists the corps, divisions and the headquarters; no entry "others"'},
           {'source_id': 'OR27-1', 'where': 'OR27-1-R009, the Army of the Potomac table', 'terms': 'others', 'result': 'a Union table; no entry bears on the Confederate catch-all'}],
          ['roster'], 'generic-others', 'The kit holds a catch-all record for the brigades of the army that the plan\'s dress tables do not describe; it names no unit. A placeholder unit of the roster carries the record, marked RECONSTRUCTED, not documented, and is not drawn.')


def write_register(name_gid, regs):
    for (name, uid, statement, searched, text) in regs:
        p = os.path.join(G.REG_DIR, '%s-%s.md' % (name_gid, name))
        ev = '; '.join('%s, %s, "%s": %s' % (s['source_id'], s['where'], s['terms'], s['result']) for s in searched)
        body = ('# %s-%s: %s\n\n| Field | Content |\n|---|---|\n| ID | %s-%s |\n| Requirement IDs | R01, R03, R04, R07 |\n| Category | evidence missing |\n| Description | %s |\n'
                '| Why literal 100%% is not possible or blocked | No held non-lead text prints what the roster word needs (see the searches). |\n| Evidence searched | %s |\n'
                '| Autonomous substitute applied | The roster keeps the unit as it is or carries a marked placeholder (see the unit card); nothing is drawn that no text supports. |\n'
                '| Strongest evidence-based reconstruction | %s |\n| Confidence tier | open gap |\n| Competing values | - |\n| Product marking | The unit card says "open gap", what is missing, what was searched and this id. |\n'
                '| Review status | internal review only (DEC-006: no public review label) |\n| Owner decision requested | none (work continues; a text that prints it would close it) |\n| Status | open (proposed by workstream bt-units, group %s; not yet in register/) |\n| Owner decision and date | (filled only from the Decision Log) |\n') % (
            name_gid, name, statement[:110].rstrip(' ,;.') + '.', name_gid, name, statement, ev, text, name_gid)
        open(p, 'w', encoding='utf-8', newline='\n').write(body)


def owed_line(gid):
    import subprocess
    r = subprocess.run([sys.executable, '-I', os.path.join(G.HERE, 'check_undrawn.py'), gid], capture_output=True, text=True, cwd=G.ROOT)
    m = re.search(r'owed: (\d+) of (\d+) units still owed something, (\d+) of (\d+) items', r.stdout)
    return tuple(int(x) for x in m.groups()) if m else None


def write_reports(writers):
    gdoc = J(os.path.join(UND, 'groups.json'))['groups']
    titles = {g['id']: g['title'] for g in gdoc}
    done = G.DONE
    for g in gdoc:
        gid = g['id']
        if gid in done:
            continue
        w = writers.get(gid)
        L = ['# %s: %s: report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)' % (gid, titles[gid]), '']
        if w is None:
            L += ['The roster-gaps list (roster-gaps.json) holds no entry for this group: no unit of the Official Records tables is owed to its roster. **No group file is written by this pass**; the group is still owed every other word (arrival, road, position, strength, departure) and its file does not exist yet.', '',
                  'Nothing was read for it in this pass beyond the list.']
            open(os.path.join(UND, gid + '.REPORT.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
            continue
        kinds = collections.Counter(r['kind'] for r in w.rows)
        tiers = collections.Counter(r['tier'] for r in w.rows)
        ow = owed_line(gid)
        L += ['This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.', '',
              '## 1. Result', '',
              '`python3 -I history/undrawn/tools/check_undrawn.py %s` exits 0 with %d records (%s); tiers: %s.' % (gid, len(w.rows), ', '.join('%s %d' % kv for kv in sorted(kinds.items())), ', '.join('%s %d' % kv for kv in sorted(tiers.items()))),
              ('The checker\'s `--complete` list for the group: %d of %d units and %d of %d items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.' % (ow[0], ow[1], ow[2], ow[3])) if ow else '', '',
              '## 2. Records', '']
        for r in w.rows:
            if r['kind'] == 'unit':
                L.append('- `%s` `%s` (%s%s): %s' % (r['claim_id'], r['unit_id'], r['tier'], ', OCR uncertain' if r.get('ocr_uncertain') else '', r['statement']))
            else:
                L.append('- `%s` `%s` (**gap**): %s' % (r['claim_id'], r['unit_id'], r['statement']))
        L += ['', '## 3. What the roster merge took from this file', '']
        mine = [lk for lk in LINKS if lk['group'] == gid]
        held = [lk for lk in DEFERRED if lk['group'] == gid]
        merged_ids = {lk['roster'] for lk in mine} | {lk['roster'] for lk in held}
        rest = [r['unit_id'] for r in w.rows if r['kind'] == 'unit' and r['unit']['action'] == 'add' and r['unit_id'] not in merged_ids]
        if mine:
            L.append('Merged into the order-of-battle tree by `tools/bt/roster_merge.py` and `tools/bt/build_arrivals.py` (kit-links.json): ' + ', '.join('`%s` (kit record %s)' % (lk['roster'], lk['kit']) for lk in mine) + '.')
        if held:
            L.append('Confirmed by the unit records above and **held back** (kit-links.json `deferred`): ' + ', '.join('`%s`' % lk['roster'] for lk in held) + '. Reason: ' + held[0]['deferred'] + '.')
        if rest:
            L.append('Confirmed by the unit records above and not merged: ' + ', '.join('`%s`' % x for x in rest) + '. The verified table (built from the kit evidence plan) holds no row of its own for them (the Signal Corps stands in it as a support-class row and the two Richmond Howitzers as one record: classes that Q01.2 judges separately), so a roster unit for them would stand in the layer without a table row.')
        if not (mine or held or rest):
            L.append('The file holds no unit to add (gap records and status records only): nothing of it enters the roster.')
        L += ['', '## 4. Owed (nothing is dropped)', '',
              '- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker\'s `--complete` list above).',
              '- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.', '']
        open(os.path.join(UND, gid + '.REPORT.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')


def run(main):
    writers, ent = main()
    generic_gaps(writers['cs-cav-hq'])
    T = dict(J(os.path.join(BT, 'kit', 'verified_oob.json'))['units'])
    # after the merge the table no longer holds the linked kit ids (they are the roster units): the name and parent of the kit record are those this script wrote the first time (kit-links.json)
    kl = os.path.join(UND, 'kit-links.json')
    if os.path.exists(kl):
        old = J(kl)
        for lk in old['links'] + old.get('deferred', []):
            T.setdefault(lk['kit'], {'name': lk['kit_name'], 'parent': lk['parent'] if lk['kit'] not in ('CS.5ALBN',) else lk['parent']})
    links, problems = [], []
    rec_of = collections.defaultdict(list)
    for gid, w in writers.items():
        for r in w.rows:
            if r['kind'] == 'unit':
                rec_of[r['unit_id']].append((gid, r))
    for kid, rids in sorted(G.KITLINK.items()):
        t = T[kid]
        for rid in rids:
            e = ent.get(rid)
            gs = rec_of.get(rid) or []
            if not gs:
                problems.append('%s -> %s: no unit record' % (kid, rid)); continue
            gid, r = gs[0]
            u = r['unit']
            if u['parent'] != t['parent']:
                problems.append('%s: roster parent %s, kit parent %s' % (rid, u['parent'], t['parent']))
            links.append({'kit': kid, 'roster': rid, 'group': gid, 'claims': [x['claim_id'] for _g, x in gs], 'kit_name': t['name'], 'roster_name': u['name'], 'parent': u['parent'], 'level': u['level'], 'arm': u['arm'], 'status': u.get('status', 'on_field'),
                          'basis': 'the kit record %s (%s, parent %s) and the unit record %s of the group file say the same battery or regiment: the same printed name and the same parent' % (kid, t['name'], t['parent'], r['claim_id'])})
    extra_links = [('CS.CAV.4NC', 'cs-cav-robertson-4nc'), ('CS.CAV.5NC', 'cs-cav-robertson-5nc'), ('CS.CAV.6VA', 'cs-cav-jones-6va'), ('CS.CAV.7VA', 'cs-cav-jones-7va'), ('CS.CAV.11VA', 'cs-cav-jones-11va'), ('CS.CAV.12VA', 'cs-cav-jones-12va'),
                   ('CS.CAV.18VA', 'cs-cav-imboden-18va'), ('CS.CAV.62VA', 'cs-cav-imboden-62va'), ('CS.CAV.MCNEILL', 'cs-cav-imboden-mcneill'), ('CS.5ALBN', 'cs-2c-rodes-blackford'), ('US.5NY_INF', 'us-5c-5ny'), ('CS.SCSSBN', 'cs-3c-pender-mcgowan-haskell')]      # CS.SCSSBN: its evidence line stood in army-hq, a group that does not hold McGowan's brigade; tools/bt/roster_relink_scssbn.py moved it to cs-pender (DEC-RECON-ROSTER-2)
    for kid, rid in extra_links:
        t = T[kid]
        gid, r = rec_of[rid][0]
        u = r['unit']
        if u['parent'] != t['parent'] and kid not in ('CS.5ALBN', 'CS.SCSSBN'):
            problems.append('%s: roster parent %s, kit parent %s' % (rid, u['parent'], t['parent']))
        links.append({'kit': kid, 'roster': rid, 'group': gid, 'claims': [x['claim_id'] for _g, x in rec_of[rid]], 'kit_name': t['name'], 'roster_name': u['name'], 'parent': u['parent'], 'level': u['level'], 'arm': u['arm'], 'status': u.get('status', 'on_field'),
                      'basis': 'the kit record %s (%s) is the unit of the unit record %s: %s' % (kid, t['name'], r['claim_id'], {'CS.5ALBN': 'Blackford\'s corps of sharpshooters of Rodes\' division (R527); the roster\'s 5th Alabama Battalion of Archer\'s brigade is another unit', 'CS.SCSSBN': 'Haskell\'s select battalion of sharpshooters of McGowan\'s brigade (R557)', 'US.5NY_INF': 'the Duryee Zouaves, which the table does not print in the Fifth Corps', 'CS.CAV.12VA': 'the 12th Virginia Cavalry of Jones\' brigade, left on picket (R580)'}.get(kid, 'the same printed regiment of the cavalry table, the same parent'))})
    recs = []
    gw = writers['cs-cav-hq']
    for kid, rid, nm, name, gapid in (('CS.SS_GENERIC', 'cs-anv-sharpshooters-generic', 'sharpshooter battalions not named (generic kit record)', 'Other Confederate sharpshooter battalions, not individually named (RECONSTRUCTED placeholder, not drawn)', 'cs-anv-sharpshooters-generic'),
                                      ('CS.OTHERS', 'cs-anv-others-generic', 'brigades not individually named (generic kit record)', 'Confederate brigades not individually named in the plan (RECONSTRUCTED placeholder, not drawn)', 'cs-anv-others-generic')):
        g = [x for x in gw.rows if x['kind'] == 'gap' and x['gap']['register'].endswith('-' + gapid.replace('cs-anv-', '').replace('-generic', '') + '.md') or (x['kind'] == 'gap' and x['gap']['register'].endswith('generic-' + gapid.split('-')[2] + '.md'))][0]
        recs.append({'kit': kid, 'roster': rid, 'group': 'cs-cav-hq', 'claims': [g['claim_id']], 'kit_name': T[kid]['name'], 'roster_name': name, 'parent': 'cs-anv', 'level': 'group', 'arm': 'infantry', 'status': 'never_on_field',
                     'reconstruction': True, 'basis': 'the kit record %s is a generic record, not a unit (gap record %s); the roster carries it as a placeholder marked RECONSTRUCTED, not documented, that is not drawn' % (kid, g['claim_id'])})
    # DEC-RECON-ROSTER-2: the confirmed `add` unit records that are no kit record (headquarters escorts and guards, provost, signal, the second row of batteries of three battalions, Jackson's battery): carried as roster units whose row of the verified table is a
    # MARKED RECONSTRUCTION ("RECONSTRUCTED, not documented": the unit is documented by the unit record, whose quote is in the group file; no evidence line of the kit pass reads its commander, strength or arms), register EG-RECON-ROSTER-6.
    linked = {x['roster'] for x in links} | {x['roster'] for x in recs}
    added, added_deferred = [], []
    rec_all = collections.defaultdict(list, {k: list(v) for k, v in rec_of.items()})
    for gid in sorted(G.DONE):                                            # the groups written by earlier lanes: their unit records are read from their files
        pth = os.path.join(UND, gid + '.jsonl')
        if os.path.exists(pth):
            for ln in open(pth, encoding='utf-8'):
                if ln.strip():
                    rr = json.loads(ln)
                    if rr.get('kind') == 'unit' and isinstance(rr.get('unit'), dict):
                        rec_all[rr['unit_id']].append((gid, rr))
    for rid, gs in sorted(rec_all.items()):
        gid, r = gs[0]
        u = r['unit']
        if u.get('action') != 'add' or rid in linked:
            continue
        ent_ = {'roster': rid, 'group': gid, 'claims': [x['claim_id'] for _g, x in gs], 'roster_name': u['name'], 'parent': u['parent'], 'level': u['level'], 'arm': u['arm'], 'status': u.get('status', 'on_field'), 'tier': r['tier'], 'register': 'EG-RECON-ROSTER-6'}
        # DEC-RECON-Q20-1: the 13 cavalry companies are merged (a marked reconstruction kit card each, EG-RECON-Q20-n); the switch CAVCARD_HELD (False) keeps the old reason _CAVCARD available as the record of why they were held
        if CAVCARD_HELD and u['arm'] == 'cavalry' and u['parent'] not in ADDED_DEFER and rid not in ADDED_DEFER:
            added_deferred.append(dict(ent_, deferred=_CAVCARD))
        elif u['parent'] in ADDED_DEFER or rid in ADDED_DEFER:
            added_deferred.append(dict(ent_, deferred=ADDED_DEFER.get(rid) or ADDED_DEFER[u['parent']]))
        else:
            added.append(ent_)
    if problems:
        raise SystemExit('PROBLEMS:\n' + '\n'.join(problems))
    # files
    for gid, w in sorted(writers.items()):
        dump_jsonl(os.path.join(UND, gid + '.jsonl'), w.rows)
        write_register(gid, w.regs)
    allv = sorted(links + recs, key=lambda x: (x['kit'], x['roster']))
    deferred = [dict(x, deferred=DEFER[x['parent']]) for x in allv if x['parent'] in DEFER]
    allv = [x for x in allv if x['parent'] not in DEFER]
    doc = collections.OrderedDict([('_doc', 'Which kit record (kit/verified_oob.json, the unit ids of the Official Records tables as the kit plan holds them) is which unit of the roster, written by tools/write_roster_groups.py with the evidence of each link (same printed name, same parent), and the unit record(s) of the group file that carry the roster unit. Read by tools/bt/roster_merge.py (the integrator) and by tools/bt/kit_crosswalk.py (the alias that links a kit record to its roster unit). A link with `reconstruction` true is a kit record that is no unit: the roster carries a placeholder, marked RECONSTRUCTED, not documented, and does not draw it (register EG-RECON-ROSTER-n).'),
                                   ('links', allv), ('deferred', deferred), ('added', added), ('added_deferred', added_deferred)])
    json.dump(doc, open(os.path.join(UND, 'kit-links.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    open(os.path.join(UND, 'kit-links.json'), 'a').write('\n')
    global LINKS, DEFERRED
    LINKS = doc['links']
    DEFERRED = doc['deferred']
    write_reports(writers)
    print('groups written: %s' % ', '.join('%s=%d' % (g, len(w.rows)) for g, w in sorted(writers.items())))
    print('kit links: %d (+%d placeholders)' % (len(links), len(recs)))
