"""Verified tables of the kit evidence pass: the order of battle (gate Q01, Q20) and the batteries (gate Q14).

    python -I tools/bt/kit_verified.py build [--ev-dir DIR] [--out-dir DIR]     writes kit/verified_oob.json and kit/verified_batteries.json
Built from the accepted evidence lines (kit_evidence_check.py: quote re-matched in the local source text) and from groups.json; never from the kit tables, which may still hold the PDF's values.
Every unit of groups.json has an entry; a unit or battery for which no non-lead source was found is listed as unverified and nothing is filled in. Deterministic: no clock.
Field status: verified (at least one documented line), inferred (only inferred lines), conflict (alternatives of a conflict set, none chosen), gap (a gap line and no evidence), unverified.
Unit status: verified when roster, commander and strength (the fields of its required set among them) are verified; partly when any field has evidence; unverified otherwise."""
import argparse, collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_check as C
import kit_shared_entries as SH

KIT = os.path.join(K.BT, 'kit')
SCHEMA_OOB, SCHEMA_BAT = 'kit-verified-oob-1', 'kit-verified-batteries-1'
CORE = ('roster', 'commander', 'strength')
CROSSWALK = os.path.join(K.BT, 'app', 'data', 'kit-crosswalk.json')


def crosswalk_aliases(roster_ids):
    """kit id -> roster unit id for the kit records that the crosswalk (tools/bt/kit_crosswalk.py) names as the same unit under another spelling (how == 'alias').
    Only an alias to a unit that is in the roster counts; a regiment that merely takes its brigade's record is not the same unit."""
    try:
        cw = json.load(open(CROSSWALK, encoding='utf-8'))['units']
    except (OSError, ValueError, KeyError):
        return {}
    return {v['kit']: u for u, v in sorted(cw.items()) if v.get('kit') and v.get('how') == 'alias' and u in roster_ids}


def presence_engaged(values):
    """The engagement of a unit from its roster values: a line whose engaged is not_stated (a table row that prints the unit and its commander) says nothing a line stating it could contradict, so it is left out
    when any line states yes, no or partly (the checker reads the lines the same way, kit_evidence_check.values_differ); the lines that state it must agree, yes with partly is partly, anything else is a conflict."""
    eng = sorted({x.get('engaged') or 'not_stated' for x in values})
    stated = [e for e in eng if e != 'not_stated']
    eng = stated or eng
    return eng[0] if len(eng) == 1 else 'partly' if set(eng) <= {'yes', 'partly'} else 'conflict'


def cite_of(o):
    d = {'id': o['id'], 'source_id': o.get('source_id'), 'part': o.get('part'), 'report_id': o.get('report_id'), 'printed_page': o.get('printed_page'), 'offset': o.get('offset')}
    return {k: v for k, v in d.items() if v is not None}


def cas_total(v):
    """The aggregate loss of a casualties value, or None when the line does not give it.
    The printed aggregate when there is one; otherwise the sum of the three kinds when every kind is stated, as officers and enlisted men
    or as a kind total (a state volume that prints 11 killed, 62 wounded, 159 missing). A kind left blank, or half stated, makes the aggregate
    unknown: a partial sum is never presented as the total, and unknown is never 0."""
    if v.get('total') is not None:
        return v['total']
    parts = []
    for k in ('killed', 'wounded', 'missing'):
        c = v.get(k) or {}
        if c.get('total') is not None:
            parts.append(c['total'])
        elif c.get('officers') is not None and c.get('enlisted') is not None:
            parts.append(c['officers'] + c['enlisted'])
        else:
            for cb in v.get('combined') or []:                  # a statement of all three kinds together (officers and men lost) is the aggregate
                if set(cb['kinds']) == {'killed', 'wounded', 'missing'}:
                    return cb['total']
            return None
    return sum(parts)


def basis_text(field, basis, extra, lines):
    meaning = K.BASES[field].get(basis, basis)
    dates = sorted({l.get('as_of') for l in lines if l.get('as_of')})
    reports = sorted({l.get('report_id') for l in lines if l.get('report_id')})
    return '%s; %s%s; %d line%s%s' % (meaning, extra + '; ' if extra else '', ('as of ' + ' to '.join([dates[0], dates[-1]] if len(dates) > 1 else dates)) if dates else 'date not stated', len(lines), '' if len(lines) == 1 else 's', (' (' + ', '.join(reports[:6]) + ')') if reports else '')


def field_status(lines, gap):
    if any(o.get('conflict') for o in lines):
        return 'conflict'
    if any(o['tier'] == 'documented' for o in lines):
        return 'verified'
    if lines:
        return 'inferred'
    return 'gap' if gap else 'unverified'


def tier_of(lines):
    return 'documented' if lines and all(o['tier'] == 'documented' for o in lines) else 'inferred'


def sw_of(sh, o, uid):
    """The other members of the entry that holds this very line (`sh`: line id -> members, kit_shared_entries.shared_lines), or None for a line of the unit alone."""
    m_ = sh.get(o['id'])
    return [x for x in m_ if x != uid] if m_ else None


def range_sw(sh, lines, uid, field='figure'):
    """shared_with of a range: that of its lines when every line is the entry's, None when none is. A range that mixes the entry's figure with a figure of the unit alone cannot say whose count it is: refuse, never guess."""
    sw = {tuple(sw_of(sh, o, uid) or ()) for o in lines}
    if len(sw) > 1:
        raise SystemExit('kit_verified: %s %s: a range mixes a figure of a consolidated entry with another figure: resolve it in the evidence before building' % (uid, field))
    return list(next(iter(sw))) or None


def _recon_rows():
    """unit id -> the marked reconstruction of its row, for the units the roster merge added with no kit record (history/undrawn/roster-additions.json, flag reconstructed_roster_row; DEC-RECON-ROSTER-2, register EG-RECON-ROSTER-6)"""
    p = os.path.join(os.path.dirname(KIT), 'history', 'undrawn', 'roster-additions.json')
    if not os.path.exists(p):
        return {}
    out = {}
    for u in json.load(open(p, encoding='utf-8')).get('units', []):
        if 'reconstructed_roster_row' in (u.get('flags') or []):
            out[u['id']] = collections.OrderedDict([('id', 'EG-RECON-ROSTER-6'), ('rule', 'RQ-ROSTER-ROW'), ('tier', 'plausible-procedural' if u.get('tier') not in ('documented', 'inferred') else 'inferred'),
                ('statement', 'RECONSTRUCTED, not documented: the unit is carried from the unit record %s of the group file %s (tier %s, an Official Records quote); no evidence line of the kit pass names it, so no commander, strength, arms or dress is verified for it, and its row of this table says so (register EG-RECON-ROSTER-6)' % (', '.join(u.get('claims') or []), u.get('group'), u.get('tier')))])
    return out


def build(ev_dir=K.EV, out_dir=KIT, write=True):
    gdoc = K.groups_doc()
    lines_by_unit = collections.defaultdict(list)
    gaps_by = collections.defaultdict(list)
    extra_units, recon, issues = [], [], []
    inputs = {'groups_json_sha256_16': K.sha256_file(os.path.join(K.EV, 'groups.json'))[:16], 'evidence_files': {}}
    rejected = 0
    for g in gdoc['groups']:
        p = os.path.join(ev_dir, g['id'] + '.jsonl')
        if not os.path.exists(p):
            continue
        R = C.check_group(g['id'], p)
        inputs['evidence_files'][g['id']] = K.sha256_file(p)[:16]
        rejected += len(R.rejected)
        for lid in R.accepted:
            o = R.lines[lid]
            if o.get('unit_id') is None:
                extra_units.append({'id': o['id'], 'unit_name': o.get('unit_name'), 'parent_unit_id': o.get('parent_unit_id'), 'field': o['field'], 'value': o['value'], 'tier': o['tier'], 'cite': cite_of(o), 'quote': o.get('quote')})
            elif o['tier'] == 'plausible-procedural':
                recon.append({'id': o['id'], 'unit_id': o['unit_id'], 'field': o['field'], 'value': o['value'], 'note': o.get('note'), 'register_proposal': o.get('register_proposal')})
            else:
                lines_by_unit[o['unit_id']].append(o)
        for lid, o in R.lines.items():
            if o['type'] == 'gap' and lid not in R.rejected:
                for u in (o.get('unit_ids') if o.get('unit_ids') is not None else [o.get('unit_id')]):
                    for f in (o.get('fields') if o.get('fields') is not None else [o.get('field')]):
                        gaps_by[(u, f)].append({'id': o['id'], 'result': o['result'], 'searched': o['searched'], 'note': o.get('note'), 'register_proposal': o.get('register_proposal')})
    # a figure that a report prints once for a consolidated battery (Ricketts' F and G) is held by the evidence once per roster unit: it is the ENTRY's, carried once with its members (kit_shared_entries.py)
    all_lines = [o for ls_ in lines_by_unit.values() for o in ls_]
    groups = SH.entry_groups(all_lines)
    shared = SH.shared_lines(all_lines, 'guns', groups)
    OOB_SHARED = ('strength', 'casualties', 'officer', 'horses', 'ammunition', 'detachment')         # the figures of the order of battle table that a report can print once for an entry (gate Q01: summed over the members)
    sh_oob = {f: SH.shared_lines(all_lines, f, groups) for f in OOB_SHARED}
    entry_rows = SH.entries(all_lines)
    entry_of = {u: e for e in entry_rows for u in e['units']}
    shared_entries = {}
    for o in all_lines:
        if o['id'] in shared:
            v = o['value']
            e = shared_entries.setdefault((shared[o['id']], o.get('as_of'), v['state'], o.get('quote')), {'units': list(shared[o['id']]), 'field': 'guns', 'as_of': o.get('as_of'), 'state': v['state'], 'scope': v.get('scope', 'battery'), 'total': v.get('total'),
                                                                                                           'printed': ' + '.join(str(p_.get('printed')) for p_ in v['pieces']), 'quote': o.get('quote'), 'cite': cite_of(o), 'evidence_ids': {}})
            e['evidence_ids'][o['unit_id']] = o['id']
    shared_entries = [dict(e, evidence_ids=dict(sorted(e['evidence_ids'].items()))) for _, e in sorted(shared_entries.items(), key=lambda kv: (kv[0][0], str(kv[0][1]), kv[0][2]))]
    oob_shared = {}                                         # (members, field, signature) -> one line of the order of battle table's `shared_entries`
    for f, m_ in sh_oob.items():
        for o in all_lines:
            if o['id'] in m_:
                e = oob_shared.setdefault((m_[o['id']], f, SH._sig(o)), {'units': list(m_[o['id']]), 'field': f, 'as_of': o.get('as_of'), 'basis': o.get('basis'), 'value': o['value'], 'tier': o['tier'], 'quote': o.get('quote'), 'cite': cite_of(o), 'evidence_ids': {}})
                e['evidence_ids'][o['unit_id']] = o['id']
    oob_shared = [dict(e, evidence_ids=dict(sorted(e['evidence_ids'].items()))) for _, e in sorted(oob_shared.items(), key=lambda kv: (kv[0][0], kv[0][1], str(kv[1]['as_of']), kv[1]['evidence_ids'][kv[0][0][0]]))]


    RECON_ROWS = _recon_rows()
    roster_ids = {e['unit_id'] for g in gdoc['groups'] for e in g['units'] if e['in_roster']}
    aliases = crosswalk_aliases(roster_ids)
    kit_art = json.load(open(os.path.join(KIT, 'artillery_batteries.json'), encoding='utf-8'))['batteries']
    units, bats, formations = collections.OrderedDict(), collections.OrderedDict(), collections.OrderedDict()
    for g in gdoc['groups']:
        for e in g['units']:
            uid = e['unit_id']
            ls = lines_by_unit.get(uid, [])
            by = collections.defaultdict(list)
            for o in ls:
                by[o['field']].append(o)
            rec = collections.OrderedDict([('name', e['name']), ('army', e['army']), ('level', e['level']), ('arm', e.get('arm')), ('parent', e.get('parent')), ('group', g['id']), ('in_roster', e['in_roster']), ('kit_ids', [k['id'] for k in e.get('kit', [])]), ('required', e['required'])])
            st = {}
            for f in e['required']:
                st[f] = field_status(by.get(f, []), gaps_by.get((uid, f)))
            rec['fields'] = st
            if not e['in_roster']:                              # a kit-only row that is the same unit as a roster unit under another id: recorded, so a gate does not count it as a unit the roster lacks
                same = sorted({aliases[k['id']] for k in e.get('kit', []) if k['id'] in aliases})
                if len(same) == 1 and same[0] != uid:
                    rec['same_as'] = collections.OrderedDict([('unit_id', same[0]), ('how', 'alias'), ('crosswalk', 'app/data/kit-crosswalk.json')])
            core = [f for f in CORE if f in e['required']]
            if core and all(st[f] == 'verified' for f in core):
                rec['status'] = 'verified'
            elif any(st.get(f) in ('verified', 'inferred', 'conflict') for f in e['required']) or ls:
                rec['status'] = 'partly'
            else:
                rec['status'] = 'unverified'
            if uid in entry_of:                                  # the roster expands one printed entry into one unit per battery: the unit is a member of the entry, whose figures are the members' together
                rec['entry'] = collections.OrderedDict([('members', entry_of[uid]['units']), ('printed', entry_of[uid]['printed'])])
            ro = by.get('roster', [])
            if ro:
                v = [o['value'] for o in ro]
                rec['presence'] = {'engaged': presence_engaged(v), 'designations': sorted({x['designation'] for x in v}), 'tier': tier_of(ro), 'evidence_ids': [o['id'] for o in ro], 'cite': [cite_of(o) for o in ro[:3]]}
            cm = sorted(by.get('commander', []), key=lambda o: (o['value']['order'], (o.get('conflict') or {}).get('alt', ''), o['id']))
            if cm:
                rec['commanders'] = [dict({'order': o['value']['order'], 'name': o['value']['name'], 'rank': o['value']['rank'], 'tier': o['tier'], 'evidence_ids': [o['id']], 'cite': cite_of(o)}, **{k: o['value'][k] for k in ('rank_printed', 'role', 'change', 'from', 'to') if o['value'].get(k) is not None},
                                      **({'alt': o['conflict']['alt']} if o.get('conflict') else {})) for o in cm]
            sg = by.get('strength', [])
            if sg:
                figs = [dict({'basis': o['basis'], 'men': o['value']['men'], 'low': o['value']['low'], 'high': o['value']['high'], 'as_of': o.get('as_of'), 'tier': o['tier'], 'evidence_ids': [o['id']], 'cite': cite_of(o)},
                             **{k: o['value'][k] for k in ('officers', 'enlisted', 'companies', 'scope') if o['value'].get(k) is not None}, **({'alt': o['conflict']['alt']} if o.get('conflict') else {}), **({'shared_with': sw_of(sh_oob['strength'], o, uid)} if sw_of(sh_oob['strength'], o, uid) else {})) for o in sorted(sg, key=lambda x: (x['basis'], x.get('as_of') or '', x['id']))]
                ranges = collections.OrderedDict()
                bounds = collections.OrderedDict()                  # QC 12: a lower bound ("over 4,000": high null) is a bound, never a range: it has no upper end to take the maximum of
                for key in sorted({(o['basis'], o['value']['men']) for o in sg}):
                    ks_all = [o for o in sg if (o['basis'], o['value']['men']) == key]
                    open_ = [o for o in ks_all if o['value']['high'] is None]
                    if open_:
                        bb = [o for o in open_ if o['tier'] == 'documented'] or open_
                        bounds['%s|%s' % key] = {'kind': 'lower', 'low': min(o['value']['low'] for o in bb), 'tier': tier_of(bb), 'lines': len(bb), 'evidence_ids': [o['id'] for o in bb], 'basis': basis_text('strength', key[0], key[1].replace('_', ' '), bb)}
                    ks_ = [o for o in ks_all if o['value']['high'] is not None]
                    if not ks_:
                        continue
                    best = [o for o in ks_ if o['tier'] == 'documented'] or ks_
                    by_date = collections.OrderedDict()               # figures of one kind at different moments (men marching in the morning, men left in the evening) are not one range
                    for o in sorted(best, key=lambda x: (x.get('as_of') or '', x['id'])):
                        r = by_date.setdefault(o.get('as_of') or 'undated', {'low': o['value']['low'], 'high': o['value']['high'], 'lines': 0})
                        r['low'], r['high'], r['lines'] = min(r['low'], o['value']['low']), max(r['high'], o['value']['high']), r['lines'] + 1
                    ranges['%s|%s' % key] = {'low': min(o['value']['low'] for o in best), 'high': max(o['value']['high'] for o in best), 'tier': tier_of(best), 'lines': len(best), 'basis': basis_text('strength', key[0], key[1].replace('_', ' '), best),
                                             'by_as_of': by_date, 'spans_dates': len(by_date) > 1, **({'shared_with': range_sw(sh_oob['strength'], best, uid, 'strength')} if range_sw(sh_oob['strength'], best, uid, 'strength') else {})}
                rec['strength'] = {'figures': figs, 'ranges': ranges, **({'bounds': bounds} if bounds else {})}
            cs = by.get('casualties', [])
            if cs:
                tot = lambda o: cas_total(o['value'])
                figs = [dict({'basis': o['basis'], 'period': o['value']['period'], 'killed': o['value']['killed'], 'wounded': o['value']['wounded'], 'missing': o['value']['missing'], 'total': tot(o), 'tier': o['tier'], 'evidence_ids': [o['id']], 'cite': cite_of(o)},
                             **({'combined': o['value']['combined']} if o['value'].get('combined') else {}), **({'shared_with': sw_of(sh_oob['casualties'], o, uid)} if sw_of(sh_oob['casualties'], o, uid) else {})) for o in sorted(cs, key=lambda x: (x['basis'], x['id']))]
                ranges = collections.OrderedDict()
                for key in sorted({(o['basis'], o['value']['period']) for o in cs}):
                    ks_ = [o for o in cs if (o['basis'], o['value']['period']) == key and tot(o) is not None]   # a line that gives no aggregate makes no range
                    if ks_:
                        ranges['%s|%s' % key] = {'total': {'low': min(tot(o) for o in ks_), 'high': max(tot(o) for o in ks_)}, 'tier': tier_of(ks_), 'lines': len(ks_), 'basis': basis_text('casualties', key[0], key[1], ks_),
                                                 **({'shared_with': range_sw(sh_oob['casualties'], ks_, uid, 'casualties')} if range_sw(sh_oob['casualties'], ks_, uid, 'casualties') else {})}
                rec['casualties'] = {'figures': figs, 'ranges': ranges}
            for f in ('officer', 'horses', 'ammunition', 'detachment'):
                if by.get(f):
                    rec[f + ('s' if f == 'officer' else '')] = [{'value': o['value'], 'basis': o['basis'], 'as_of': o.get('as_of'), 'tier': o['tier'], 'evidence_ids': [o['id']], 'cite': cite_of(o), **({'shared_with': sw_of(sh_oob[f], o, uid)} if sw_of(sh_oob[f], o, uid) else {})} for o in sorted(by[f], key=lambda x: x['id'])]
            for f, key in (('arms', 'arms'), ('dress', 'dress')):
                if by.get(f):
                    d = collections.OrderedDict()
                    for o in sorted(by[f], key=lambda x: (x['kit_field'], x['id'])):
                        d.setdefault(o['kit_field'], []).append({'items': o['value'].get('weapons') or o['value'].get('items'), 'basis': o['basis'], 'as_of': o.get('as_of'), 'tier': o['tier'], 'evidence_ids': [o['id']], 'cite': cite_of(o)})
                    rec[key] = d
            sets = collections.defaultdict(list)
            for o in ls:
                if o.get('conflict'):
                    sets[o['conflict']['key']].append(o)
            if sets:
                rec['conflicts'] = [{'key': k, 'field': v[0]['field'], 'alternatives': [{'alt': o['conflict']['alt'], 'value': o['value'], 'tier': o['tier'], 'evidence_ids': [o['id']], 'cite': cite_of(o)} for o in sorted(v, key=lambda x: x['conflict']['alt'])]} for k, v in sorted(sets.items())]
            gl = [dict(x, field=f) for (u, f), xs in sorted(gaps_by.items()) if u == uid for x in xs]
            if gl:
                rec['gaps'] = gl
            if uid in RECON_ROWS:                                   # DEC-RECON-ROSTER-2: a unit the roster merge added with no kit record: its row is a marked reconstruction (register EG-RECON-ROSTER-6), never a verified one
                rec['reconstruction'] = RECON_ROWS[uid]
                read = sorted({o['field'] for o in ls if o['field'] not in ('strength_gap',)})
                if read:                                            # DEC-RECON-ROSTER-3: the kit pass wrote lines for this unit before the roster held it (tools/bt/roster_attach_pending.py): the row says which fields they read and that no other field is verified
                    rec['reconstruction'] = collections.OrderedDict(RECON_ROWS[uid], statement=RECON_ROWS[uid]['statement'].replace(
                        'no evidence line of the kit pass names it, so no commander, strength, arms or dress is verified for it, and its row of this table says so',
                        'the evidence lines that the kit pass wrote for it before the roster held it read only its %s; every other field of its row (strength, arms, dress and what the lines do not read) is not verified, and its row of this table says so' % ', '.join(read)))
            units[uid] = rec
            gl_lines = by.get('guns', [])
            if e.get('arm') == 'artillery' and (e['level'] in ('battery', 'artillery_battalion', 'artillery_brigade', 'artillery_group') or uid.startswith(('US.ART.', 'CS.ART.'))):
                b = collections.OrderedDict([('name', e['name']), ('army', e['army']), ('level', e['level']), ('parent', e.get('parent')), ('group', g['id']), ('kit_ids', [k['id'] for k in e.get('kit', [])])])
                cards = [kit_art[k['id']] for k in e.get('kit', []) if k['id'] in kit_art] or ([kit_art[uid]] if uid in kit_art else [])
                if cards:
                    b['kit_card'] = [{'id': c['id'], 'guns_printed': c['guns_printed'], 'guns_status': c['guns_status'], 'tier': c['tier'], 'weak_source': c['weak_source'], 'source_keys': c['source_keys']} for c in cards]
                b['status'] = field_status(gl_lines, gaps_by.get((uid, 'guns')))
                figs = [{'as_of': o.get('as_of'), 'state': o['value']['state'], 'scope': o['value'].get('scope', 'battery'), 'pieces': o['value']['pieces'], 'total': o['value'].get('total'), 'tier': o['tier'], 'evidence_ids': [o['id']], 'cite': cite_of(o),
                         **({'alt': o['conflict']['alt']} if o.get('conflict') else {}), **({'shared_with': [x for x in shared[o['id']] if x != uid]} if o['id'] in shared else {})} for o in sorted(gl_lines, key=lambda x: (x.get('as_of') or '', x['value']['state'], x['id']))]
                b['guns'] = figs
                by_date = collections.OrderedDict()
                for fg in figs:
                    if fg['total'] is not None:
                        r = by_date.setdefault(fg['as_of'] or 'undated', {}).setdefault(fg['state'], {'low': fg['total'], 'high': fg['total'], 'lines': 0})
                        r['low'], r['high'], r['lines'] = min(r['low'], fg['total']), max(r['high'], fg['total']), r['lines'] + 1
                        sw = fg.get('shared_with') or None
                        if r['lines'] == 1:
                            r['shared_with'] = sw
                        elif r['shared_with'] != sw:              # a bucket that mixes the entry's figure with a figure of the unit alone cannot say whose count it is: refuse, never guess
                            raise SystemExit('kit_verified: %s %s %s mixes a figure of a consolidated entry with another figure: resolve it in the evidence before building' % (uid, fg['as_of'], fg['state']))
                for st_ in by_date.values():
                    for r in st_.values():
                        if not r['shared_with']:
                            del r['shared_with']
                b['range_by_date'] = by_date
                b['unverified'] = b['status'] in ('unverified', 'gap')
                (formations if e['level'] != 'battery' and not uid.startswith(('US.ART.', 'CS.ART.')) else bats)[uid] = b
    counts = collections.Counter(u['status'] for u in units.values())
    n_ev = sum(len(v) for v in lines_by_unit.values())
    oob = collections.OrderedDict([('schema', SCHEMA_OOB), ('_doc', 'Verified order of battle: what the Official Records and the printed state volumes say, per unit, with tier, citation ids and the basis of every range. A unit without a non-lead source is unverified; nothing is filled in. Evidence ids resolve in kit/evidence_index.json.'),
        ('rules', {'ranges': 'low is the lowest and high the highest figure of one kind (basis and men) among its documented lines (inferred lines only when no documented line exists); kinds are never mixed', 'casualty_total': 'the printed aggregate, else the sum of the three kinds when each is stated, else a statement of all three kinds together (officers and men lost), else null (never a partial sum, never 0); a combined statement of two kinds (killed and wounded) is carried in the figures as combined and makes no aggregate; a basis whose lines give no aggregate has figures and no range', 'status': 'verified = roster, commander and strength each verified; partly = some evidence; unverified = none',
                   'comparison': 'proposed for gate Q01: a layer figure passes when it lies inside the range of one kind of its unit; a unit with no verified range is reported unverified (neither pass nor failure). '
                                 'A range with spans_dates true holds figures dated differently (by_as_of gives each date its own low and high): a gate that knows the date of the figure compares it with the by_as_of entry that holds that date, and never passes it on the wide span',
                   'shared_entries': 'the Official Records print a consolidated battery ONCE ("1st Pennsylvania Light, Batteries F and G") and the roster expands the printed token into one unit per battery: `entries` lists each such printed entry, a unit row names it in `entry`, and a figure line or range that the evidence holds identically for every member carries `shared_with` (the other members) and is listed once in `shared_entries`. The figure is the ENTRY\'s: a comparison sums the layer over the members and compares the sum with it; it is never the figure of each member (tools/bt/kit_shared_entries.py)',
                   'strength_by_as_of': 'by_as_of: each as_of of the lines of one kind with its own low, high and number of lines (undated lines under "undated"); spans_dates is true when there is more than one'}),
        ('inputs', inputs), ('totals', dict(units=len(units), evidence_lines_used=n_ev, rejected_lines=rejected, entries=len(entry_rows), shared_entries=len(oob_shared), **{k: counts[k] for k in ('verified', 'partly', 'unverified')})), ('entries', entry_rows), ('shared_entries', oob_shared), ('units', units), ('roster_additions', extra_units), ('reconstructions_not_verified', recon)])
    bc = collections.Counter(b['status'] for b in bats.values())
    bat = collections.OrderedDict([('schema', SCHEMA_BAT), ('_doc', 'Verified batteries: guns by date and state as the record states them, with tier and citation ids. A battery without a non-lead source is unverified. kit_card shows what the kit tables hold now, for comparison only.'),
        ('rules', {'comparison': 'proposed for gate Q14: a drawn battery passes when its gun count equals a total of its figures for the date asked (state present or engaged), or the battery is unverified', 'status': 'verified, inferred, conflict, gap or unverified (as for the order of battle)',
                    'shared_entries': 'a figure that a report prints ONCE for a consolidated battery (Ricketts\' Batteries F and G: "six 3-inch") is held once per roster unit by the evidence; here it is the ENTRY\'s: every line and every range_by_date bucket of it carries shared_with (the other units of the entry), and `shared_entries` lists each such entry once. A comparison sums the figure over the members: it is never the count of each (tools/bt/kit_shared_entries.py)'}),
        ('inputs', inputs), ('totals', dict(batteries=len(bats), formations=len(formations), shared_entries=len(shared_entries), **{k: bc[k] for k in ('verified', 'inferred', 'conflict', 'gap', 'unverified')})), ('shared_entries', shared_entries), ('batteries', bats), ('formations', formations)])
    if write:
        os.makedirs(out_dir, exist_ok=True)
        for name, doc in (('verified_oob.json', oob), ('verified_batteries.json', bat)):
            with open(os.path.join(out_dir, name), 'w', encoding='utf-8', newline='\n') as f:
                json.dump(doc, f, ensure_ascii=False, indent=1)
                f.write('\n')
    return oob, bat


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['build'])
    ap.add_argument('--ev-dir', default=K.EV)
    ap.add_argument('--out-dir', default=KIT)
    a = ap.parse_args(argv)
    oob, bat = build(a.ev_dir, a.out_dir)
    print('verified_oob: %s' % json.dumps(oob['totals']))
    print('verified_batteries: %s' % json.dumps(bat['totals']))
    t = oob['totals']; n = t['evidence_lines_used'] + t['rejected_lines']
    if t['verified'] == 0 or t['rejected_lines'] > 0.05 * max(n, 1):   # a tree without tmp/ (the held source texts) rejects nearly every line and used to write a garbage table with exit 0
        print('FAIL: %d of %d lines rejected, %d units verified: the held source texts are probably missing (symlink tmp/, see tools/horde/mkwt.sh); the tables just written are not valid' % (t['rejected_lines'], n, t['verified']), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
    sys.exit(main(sys.argv[1:]))
