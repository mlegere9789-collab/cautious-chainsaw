"""DEC-RECON-Q14-2, gate Q14.5: marked readings of the verified battery table (kit/verified_batteries.json) where a figure's date or scope, read again in the held source, does not compare with the layer as it stands.

    python3 -I tools/bt/recon_q14_guns.py [--apply] [--check] [--root DIR]

Run AFTER `kit_verified.py build` (like recon_q14_weapons.py after build_kit_data.py): the rules read and rewrite the derived table; the evidence files are not touched (every line keeps its evidence ids).
Five rules, deterministic (no clock, no random number); a row they change carries `reconstruction` {id EG-RECON-Q14-2, rule, tier, statement beginning "RECONSTRUCTED, not documented"}:

  RQ-GUN-PRESCENE   a line whose whole date lies before the first day of the scene (26 June 1863: DEC-RECON-EXISTENCE-1, RX-KIT; no unit of the product exists before its arrival, which is a march) is kept in
                    `guns` with `outside_scene` true, and its bucket moves from `range_by_date` to `range_outside_scene` (visible, never deleted). A row left with no figure of the scene has no count of the scene:
                    it is a visible gap (gate: BLOCKED-INPUT, "no verified gun count"), not a count drawn from a day before the unit was on the field.
  RQ-GUN-AFTER      the undated "Artillery in the Army of Northern Virginia, after Gettysburg" table (OR27-2, p. 355-356: "from a statement in General William N. Pendleton's handwriting, but undated") is dated by what the held
                    text prints: after the battle (the table's own title; its losses row names guns lost on 4 to 14 July) and in the file indorsed on 19 January 1864. Applied only where a dated figure of the battle days
                    for the same battalion differs from it (Garnett: 15 on 2-3 July, nine rifled pieces and the remaining six, and 11 after two guns captured near Falling Waters and two turned over). Tier inferred.
  RQ-GUN-PART       a line that the report itself prints as a part of another figure of the same day (Garnett, OR27-2 p. 653: "The remaining six guns (four Napoleons and two howitzers) bore no part in these actions", beside
                    the nine rifled pieces: 9 + 6 = 15, the battalion's line of the same days) is kept with `part_of_total` true and is not counted as a rival figure of the guns present: the range of the day is the total's.
  RQ-GUN-SECTION    a report that prints the battery's pieces apart from its own section (Waterman, 1st RI C: a section of two under Lieutenant Rich attached to Torbert's brigade on 30 June, rejoined 10 July) gives the
                    count of the battery proper for the days of the detachment (four pieces on 9 July), beside the existing figure of 10 July (six). Inferred; one quote, split by day.
  RQ-GUN-FORMATION  a formation (here the Horse Artillery of the Cavalry Corps) whose total is printed and whose batteries are not units of the roster: the total is drawn at the formation, and its division among the batteries the
                    kit names for it is stated beside it (even split, the remainder to the first; plausible-procedural). The split is a statement, not a drawing: no battery is added to the roster.
DEC-RECON-ROSTER-2 (the batteries that the roster merge made units under the battalions and formations that were leaves; rules apply ONLY to those batteries and their formations, listed in history/undrawn/roster-additions.json):
  RQ-GUN-ARRIVAL    a firing figure whose whole date ends before the earliest documented gate of the battery's line of command (history/arrivals.json) counts guns on a day on which the unit is not on the field
                    (arrival is a march): kept with `outside_scene` true and `outside_basis` "before_arrival", out of the dates compared, like RQ-GUN-PRESCENE.
  RQ-GUN-LATER      a `present` figure wholly after 3 July beside an `engaged` figure of the battle days (Salem Artillery: two engaged on 1-3 July, two present on 4 July) is kept, marked `outside_scene`
                    (`outside_basis` "after_battle_days"), out of the dates compared: the engaged figure is then the count of the scene instead of a floor under a figure of another day.
  RQ-GUN-STATE      a date key that holds only figures of a state other than present or engaged (disabled, lost, detached, captured) states how many guns changed state, not how many were on the field: its lines stay in `guns`
                    (the layer reads them as transitions), flagged `state_only`, and the bucket is kept in `range_state_only`, out of the dates compared.
  RQ-GUN-BATTALION  a battalion (or formation) whose total of guns present on the scene days is printed ONCE and whose batteries the roster now holds: a battery whose own figure of the scene days is printed keeps it; the
                    guns that the total leaves over (total less the printed figures) are shared EVENLY among the batteries that have no figure of the scene days, the remainder to the first (order of the unit ids), as the
                    division of a printed entry between its members is shared elsewhere (kit_shared_entries.split). Tier plausible-procedural; the row says "RECONSTRUCTED, not documented", names the total and the formation, and its
                    status is set to inferred (it was gap) so that the layer may draw the share. Not applied where the batteries' printed figures already exceed the total or leave less than one gun for each battery without a figure
                    (the batteries stay visible gaps and the log says so). Register EG-RECON-ROSTER-5.
DEC-RECON-Q14-3 (EG-RECON-Q14-3):
  RQ-GUN-GROUPSUM   a group whose one printed total is the sum of the printed figures of its members (I Corps artillery: 83 = Alexander 22 + Washington Artillery 10 + Cabell 15 + Dearing 18 + Henry 18, each a unit of the roster with its
                    own line) restates its members and is no count of a unit of its own; the line is kept, flagged `sum_of_members`, out of the dates compared (drawing it at the group would draw the same guns twice). The row is then a visible gap
                    (gate: BLOCKED-INPUT, no verified gun count), never a FAIL and never a PASS; the rule fires only where the sum is exact.
Plus one rule on kit/weapons.json (gate Q14.1, a conflict is a range of at least two printed positions):
  RQ-WPN-CONF       CONF-JAMES-MATERIAL carries a second position, as PRINTED: OR27-3, p. 259 (report of 22 June 1863 on the Occoquan line): "four James rifled brass guns, two 12-pounder howitzers" (the Connecticut battery) beside the
                    table's "bronze" (Wikipedia, NPS Historical Handbook 9, p. 49 "four bronze James guns"). The two words name the copper alloys of the period: the position is a wording, not a rival metal, and the row says so;
                    no held source prints another metal. CONF-SPENCER-RATE: the held texts print the magazine ("seven shooters"), no rate of fire: no second position exists in them and none is added.
HONEST LIMIT: none of these adds a figure the held texts do not print; each changes the date, the scope or the place of a figure that is printed. They do not close a source conflict (4th US G, 2nd Maine B: carried selectable, no default)."""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
RID = 'EG-RECON-Q14-2'
SCENE_START = '1863-06-26'
AFTER_KEY = '1863-07-04/1864-01-19'
RID_ROSTER = 'EG-RECON-ROSTER-5'
UNDRAWN = os.path.join('docs', 'battle-theatre', 'history', 'undrawn', 'roster-additions.json')
SCENE_DAYS = ('1863-07-01', '1863-07-03')
FIRING = ('present', 'engaged')
PART_IDS = {'cs-3c-heth-garnett': 'cs-art-3c:0064'}
AFTER_IDS = {'cs-3c-heth-garnett': 'cs-art-3c:0057'}
SECTION = {'us-6c-art-1ric': {
    'evidence': 'us-art-corps:0317', 'as_of': '1863-06-30/1863-07-09', 'printed': 'Four pieces', 'count': 4,
    'why': ('Waterman (OR27-1-R241, p. 694) prints "Section under command of Lieutenant Rich attached to General Torbert\'s brigade" on 30 June and "Two pieces, under command of Lieutenant Rich, joined the battery" on 10 July; '
            'on 9 July "Four pieces moved at 3 a. m.": the battery proper had four pieces from 30 June to 9 July, six after the section rejoined. The report does not print the battery\'s establishment')}}
# RQ-GUN-GROUPSUM: a group whose one printed total is the sum of the printed figures of its members (each member a unit of the roster with its own line) restates its members and is no count of a unit of its own.
GROUPSUM = {'cs-1c-art': ['cs-1c-res-art-alexander', 'cs-1c-res-art-washington', 'cs-1c-mclaws-cabell', 'cs-1c-pickett-dearing', 'cs-1c-hood-henry']}
RID3 = 'EG-RECON-Q14-3'
FORMATION = {'us-cav-art': {'split': ['US.ART.1st_US_E_G', 'US.ART.1st_US_K', 'US.ART.2nd_US_A', 'US.ART.2nd_US_B_L', 'US.ART.2nd_US_M', 'US.ART.4th_US_E', 'US.ART.6th_NY', 'US.ART.9th_Mich'],
                            'why': 'the table prints one total for the Horse Artillery ("44 3-inch guns") and the roster holds no battery under it; the eight batteries are those the kit names for it (the batteries of the formation\'s strength reconstruction, EG-RECON-STR-1)'}}


def dates(key):
    return re.findall(r'\d{4}-\d\d-\d\d', key or '')


def statement(rule, what, rid=None):
    return 'RECONSTRUCTED, not documented: %s (rule %s, register %s). The figure itself is printed in the held source; what is reconstructed is how it is placed in time or among units.' % (what, rule, rid or RID)


def mark(row, rule, tier, what, rid=None, **extra):
    r = row.setdefault('reconstructions', [])
    if any(x.get('rule') == rule for x in r):
        return False
    r.append(dict({'id': rid or RID, 'rule': rule, 'tier': tier, 'statement': statement(rule, what, rid)}, **extra))
    return True


def rebuild_range(row):
    by = {}
    for g in row['guns']:
        if g.get('outside_scene') or g.get('part_of_total') or g.get('state_only') or g.get('sum_of_members') or g.get('total') is None:
            continue
        r = by.setdefault(g.get('as_of') or 'undated', {}).setdefault(g['state'], {'low': g['total'], 'high': g['total'], 'lines': 0})
        r['low'], r['high'], r['lines'] = min(r['low'], g['total']), max(r['high'], g['total']), r['lines'] + 1
        if g.get('shared_with'):
            r['shared_with'] = g['shared_with']
    return by


JAMES = {'value': 'brass', 'source': 'Official Records, vol. 27, part 3, p. 259 (report of 22 June 1863 on the line of the Occoquan: "four James rifled brass guns, two 12-pounder howitzers", the Connecticut battery)',
         'source_class': 'official_records', 'kind': 'wording',
         'note': 'RECONSTRUCTED, not documented as a rival: "bronze" and "brass" are the period words for the copper alloy of the gun; no held source prints another metal (register %s)' % RID}
NPS_BRONZE = 'NPS Historical Handbook 9 (1962), p. 49: "four bronze James guns" (class: government publication; the Wikipedia table is a lead)'


def run_weapons(root, kit_dir=None):
    path = os.path.join(kit_dir or os.path.join(root, 'docs', 'battle-theatre', 'kit'), 'weapons.json')
    raw = open(path, 'rb').read().decode('utf-8')
    d = json.loads(raw)
    row = d['artillery']['pieces']['14pdr_james_rifle']
    for c in row['conflicts']:
        if c['id'] == 'CONF-JAMES-MATERIAL' and len(c['positions']) == 1:
            c['positions'][0]['also_printed_by'] = NPS_BRONZE
            c['positions'].append(dict(JAMES))
            c['status'] = 'open (two printed wordings of one alloy; no rival metal found)'
            c['reconstruction'] = {'id': RID, 'rule': 'RQ-WPN-CONF', 'tier': 'inferred', 'statement': statement('RQ-WPN-CONF', 'the second position of the conflict is the word the Official Records print for the same guns')}
    return raw, json.dumps(d, indent=1, ensure_ascii=False) + '\n'


# ---------------------------------------------------------------------------------------------------------------------------------- DEC-RECON-ROSTER-2: the batteries of the roster merge
def roster_context(root):
    """(set of the battery ids that the roster merge added, parent map and children map of history/units.json, arrivals gates), all read from the tree at `root`"""
    base = os.path.join(root, 'docs', 'battle-theatre')
    p = os.path.join(root, UNDRAWN)
    added = {u['id'] for u in json.load(open(p, encoding='utf-8'))['units'] if u.get('arm') == 'artillery' and u.get('level') == 'battery'} if os.path.exists(p) else set()
    units = json.load(open(os.path.join(base, 'history', 'units.json'), encoding='utf-8'))['units']
    parent = {u['id']: u.get('parent') for u in units}
    kids = {u['id']: list(u.get('children') or []) for u in units}
    gates = json.load(open(os.path.join(base, 'history', 'arrivals.json'), encoding='utf-8'))['gates']
    return added, parent, kids, gates


def earliest_gate(uid, parent, gates):
    """the earliest documented gate (ISO minute) of the unit or of the nearest formation above it that has one"""
    while uid:
        g = gates.get(uid)
        if g and g.get('earliest'):
            return g['earliest']
        uid = parent.get(uid)
    return None


def overlaps_scene_days(key):
    ds = dates(key)
    return (not key) or key == 'undated' or (bool(ds) and min(ds) <= SCENE_DAYS[1] and max(ds) >= SCENE_DAYS[0])


def firing_lines(row, scene_only=True):
    return [g for g in row.get('guns') or [] if g.get('state') in FIRING and isinstance(g.get('total'), int) and not g.get('outside_scene') and not g.get('part_of_total') and not g.get('state_only')
            and (not scene_only or overlaps_scene_days(g.get('as_of')))]


def run_roster(d, root, log):
    """The three roster rules over `d` (verified_batteries.json as a dict); returns the set of row ids changed. Deterministic."""
    added, parent, kids, gates = roster_context(root)
    if not added:
        return set()
    touched = set()
    bat = d['batteries']
    # RQ-GUN-ARRIVAL and RQ-GUN-STATE: the rows of the added batteries
    for bid in sorted(added):
        row = bat.get(bid)
        if not row:
            continue
        gate = earliest_gate(bid, parent, gates)
        before = []
        for g in row['guns']:
            ds = dates(g.get('as_of'))
            if gate and ds and g.get('state') in FIRING and not g.get('outside_scene') and (max(ds) + 'T23:59') < gate:
                g['outside_scene'] = True
                g['outside_basis'] = 'before_arrival'
                before.append(g['as_of'])
        if before:
            row.setdefault('range_outside_scene', {})
            for a in before:
                if a in (row.get('range_by_date') or {}):
                    row['range_outside_scene'][a] = row['range_by_date'][a]
            mark(row, 'RQ-GUN-ARRIVAL', 'inferred', 'a figure dated before the earliest documented gate of the battery\'s line of command (%s) is a count of a day on which the unit is not on the field (arrival is a march); it is kept, marked, outside the dates compared' % gate,
                 rid=RID_ROSTER, dates_outside=sorted(set(before)), gate=gate)
            touched.add(bid)
        # RQ-GUN-LATER: a `present` figure wholly after the battle days, beside an `engaged` figure of the battle days, would make the engaged figure a mere floor and leave no count of the battle days
        if any(g.get('state') == 'engaged' and isinstance(g.get('total'), int) and not g.get('outside_scene') and overlaps_scene_days(g.get('as_of')) and dates(g.get('as_of')) for g in row['guns']):
            later = [g for g in row['guns'] if g.get('state') == 'present' and not g.get('outside_scene') and dates(g.get('as_of')) and min(dates(g.get('as_of'))) > SCENE_DAYS[1]]
            if later:
                for g in later:
                    g['outside_scene'] = True
                    g['outside_basis'] = 'after_battle_days'
                row.setdefault('range_outside_scene', {})
                for g in later:
                    if g['as_of'] in (row.get('range_by_date') or {}):
                        row['range_outside_scene'][g['as_of']] = row['range_by_date'][g['as_of']]
                mark(row, 'RQ-GUN-LATER', 'inferred', 'a figure of the guns present dated after the battle days (%s) is a count of another day; the guns engaged on the battle days are the count of the scene; the later figure is kept, marked, outside the dates compared'
                     % ', '.join(sorted({g['as_of'] for g in later})), rid=RID_ROSTER, dates_outside=sorted({g['as_of'] for g in later}))
                touched.add(bid)
        keys_firing = {g.get('as_of') or 'undated' for g in row['guns'] if g.get('state') in FIRING and isinstance(g.get('total'), int) and not g.get('outside_scene') and not g.get('part_of_total')}
        state_only = [g for g in row['guns'] if g.get('state') not in FIRING and isinstance(g.get('total'), int) and not g.get('outside_scene') and not g.get('part_of_total') and (g.get('as_of') or 'undated') not in keys_firing and not g.get('state_only')]
        if state_only:
            for g in state_only:
                g['state_only'] = True
            row.setdefault('range_state_only', {})
            for g in state_only:
                a = g.get('as_of') or 'undated'
                r = row['range_state_only'].setdefault(a, {}).setdefault(g['state'], {'low': g['total'], 'high': g['total'], 'lines': 0})
                r['low'], r['high'], r['lines'] = min(r['low'], g['total']), max(r['high'], g['total']), r['lines'] + 1
            mark(row, 'RQ-GUN-STATE', 'inferred', 'a date on which the report prints only guns lost, disabled, detached or captured (%s) states how many guns changed state, not how many were on the field; the line is kept (the layer reads it as a transition), marked, outside the dates compared'
                 % ', '.join(sorted({g['state'] for g in state_only})), rid=RID_ROSTER, states=sorted({g['state'] for g in state_only}))
            touched.add(bid)
    # RQ-GUN-BATTALION: a formation whose total is printed once and whose batteries the roster now holds
    for fid in sorted({parent[b] for b in added if parent.get(b)}):
        frow = d['formations'].get(fid)
        ch = kids.get(fid) or []
        if not frow or not ch or not all(c in bat for c in ch) or not any(c in added for c in ch):
            continue
        tl = [g for g in firing_lines(frow) if g['state'] == 'present']
        totals = sorted({g['total'] for g in tl})
        if len(totals) != 1:
            log.append('%s: not allocated (%s)' % (fid, 'the formation prints no total of the guns present on the scene days' if not totals else 'its totals differ: %s' % totals))
            continue
        T = totals[0]
        known = {c: max(g['total'] for g in firing_lines(bat[c])) for c in ch if firing_lines(bat[c])}
        unknown = [c for c in sorted(ch) if c not in known and c in added]
        if not unknown:
            continue
        R = T - sum(known.values())
        if R < len(unknown):
            log.append('%s: not allocated (total %d, printed figures of %d batteries sum to %d, %d battery(ies) without a figure)' % (fid, T, len(known), sum(known.values()), len(unknown)))
            continue
        src = tl[0]
        cand = sorted({c for g in frow.get('guns') or [] for pc in g.get('pieces') or [] for c in (pc.get('type_candidates') or [])})
        for i, c in enumerate(unknown):
            share = R // len(unknown) + (1 if i < R % len(unknown) else 0)
            row = bat[c]
            row['guns'].append({'as_of': None, 'state': 'present', 'scope': 'battery', 'pieces': [{'printed': 'a share of the %d guns that %s prints once for the formation' % (T, frow.get('name')), 'count': share, 'type_id': None, 'type_candidates': cand}],
                                'total': share, 'tier': 'plausible-procedural', 'evidence_ids': list(src.get('evidence_ids') or []), 'cite': dict(src.get('cite') or {}), 'reconstruction_rule': 'RQ-GUN-BATTALION'})
            if row.get('status') in ('gap', 'unverified', None):
                row['status_before_reconstruction'] = row.get('status')
                row['status'] = 'inferred'
            mark(row, 'RQ-GUN-BATTALION', 'plausible-procedural', 'the printed total of %d guns of %s is drawn by its batteries: the %d printed figures (%s) are kept and the %d guns left over are shared evenly among the %d batteries that have no figure of the scene days, the remainder to the first (order of the unit ids); this battery draws %d'
                 % (T, frow.get('name'), len(known), ', '.join('%s %d' % (k, known[k]) for k in sorted(known)) or 'none', R, len(unknown), share), rid=RID_ROSTER, formation=fid, formation_total=T, share=share, split_rule='even, the remainder to the first (order of the unit ids)')
            touched.add(c)
    for bid in touched:
        row = bat[bid]
        row['guns'].sort(key=lambda x: (x.get('as_of') or '', x['state'], (x.get('evidence_ids') or [''])[0]))
        row['range_by_date'] = rebuild_range(row)
        row['unverified'] = row.get('status') in ('unverified', 'gap') or not row['range_by_date']
        log.append(bid)
    return touched


def run(root, apply_):
    path = os.path.join(root, 'docs', 'battle-theatre', 'kit', 'verified_batteries.json')
    raw = open(path, 'rb').read().decode('utf-8')
    d = json.loads(raw)
    rows = dict(d['formations']); rows.update(d['batteries'])
    log = []
    for sec in ('formations', 'batteries'):
        for k, row in sorted(d[sec].items()):
            changed = False
            # RQ-GUN-AFTER
            if k in AFTER_IDS:
                for g in row['guns']:
                    if g['evidence_ids'] == [AFTER_IDS[k]] and not g.get('as_of'):
                        g['as_of'] = AFTER_KEY
                        g['as_of_origin'] = 'undated'
                        g['as_of_basis'] = ('OR27-2 p. 355-356, "Artillery in the Army of Northern Virginia, after Gettysburg": "From a statement in General William N. Pendleton\'s handwriting, but undated"; the table is "after Gettysburg" '
                                            'and stands after the indorsement of 19 January 1864 in the held volume; the row\'s own losses (guns captured near Falling Waters, guns turned over) are of 4 July and after')
                        g['tier'] = 'inferred'
                        changed = mark(row, 'RQ-GUN-AFTER', 'inferred', 'the undated figure of the table "after Gettysburg" is placed after the battle (4 July 1863 to 19 January 1864), where the held text puts it', evidence_ids=[AFTER_IDS[k]]) or changed
            # RQ-GUN-PART
            if k in PART_IDS:
                for g in row['guns']:
                    if g['evidence_ids'] == [PART_IDS[k]] and not g.get('part_of_total'):
                        g['part_of_total'] = True
                        changed = True
                if any(g.get('part_of_total') for g in row['guns']):
                    mark(row, 'RQ-GUN-PART', 'inferred', 'the six guns that "bore no part in these actions" are a part of the battalion\'s fifteen of 2 and 3 July (nine rifled pieces and the remaining six), not a second count of the guns present', evidence_ids=[PART_IDS[k]])
            # RQ-GUN-SECTION
            if k in SECTION:
                s = SECTION[k]
                if not any(g.get('as_of') == s['as_of'] for g in row['guns']):
                    base = next(g for g in row['guns'] if g['evidence_ids'] == [s['evidence']])
                    row['guns'].insert(0, {'as_of': s['as_of'], 'state': 'present', 'scope': 'battery', 'pieces': [{'printed': s['printed'], 'count': s['count'], 'type_id': None, 'type_candidates': []}], 'total': s['count'],
                                           'tier': 'inferred', 'evidence_ids': [s['evidence']], 'cite': dict(base['cite']), 'reconstruction_rule': 'RQ-GUN-SECTION'})
                    changed = mark(row, 'RQ-GUN-SECTION', 'inferred', 'the battery proper is counted apart from its detached section: ' + s['why'], evidence_ids=[s['evidence']]) or True
            # RQ-GUN-PRESCENE
            moved = {}
            for g in row['guns']:
                a = g.get('as_of')
                ds = dates(a)
                if ds and max(ds) < SCENE_START and not g.get('outside_scene'):
                    g['outside_scene'] = True
                    moved[a] = True
            if moved:
                row.setdefault('range_outside_scene', {})
                for a in moved:
                    if a in (row.get('range_by_date') or {}):
                        row['range_outside_scene'][a] = row['range_by_date'][a]
                changed = mark(row, 'RQ-GUN-PRESCENE', 'inferred', 'a figure dated before the first day of the scene (%s) is a count of a day on which no unit of the product is on the field; it is kept, marked, outside the dates compared' % SCENE_START,
                               dates_outside=sorted(moved)) or True
            # RQ-GUN-GROUPSUM
            if k in GROUPSUM and sec == 'formations':
                mem = GROUPSUM[k]
                tot = [g for g in row['guns'] if g.get('state') == 'present' and isinstance(g.get('total'), int)]
                mt = []
                for m in mem:
                    mr = d['batteries'].get(m) or d['formations'].get(m)
                    ml = [g['total'] for g in (mr or {}).get('guns') or [] if g.get('state') == 'present' and g.get('as_of') in (None, '1863-07-03') and isinstance(g.get('total'), int)]
                    mt.append(ml[0] if ml else None)
                if len(tot) == 1 and None not in mt and sum(mt) == tot[0]['total']:
                    if not tot[0].get('sum_of_members'):
                        tot[0]['sum_of_members'] = True
                    changed = mark(row, 'RQ-GUN-GROUPSUM', 'inferred', 'the one printed total of %d guns of %s is the sum of the printed figures of its %d members (%s: %s); it restates them and is no count of a unit of its own, so it is kept, marked, outside the dates compared (drawing it at the group would draw the same guns twice)'
                                   % (tot[0]['total'], row.get('name'), len(mem), ', '.join(mem), ' + '.join(str(x) for x in mt)), rid=RID3, members=mem, member_figures=mt) or True
            # RQ-GUN-FORMATION
            if k in FORMATION and sec == 'formations':
                f = FORMATION[k]
                tot = max(g['total'] for g in row['guns'] if g['state'] == 'present' and g.get('total'))
                n = len(f['split'])
                split = [{'kit_id': kid, 'guns': tot // n + (1 if i < tot % n else 0)} for i, kid in enumerate(f['split'])]
                assert sum(x['guns'] for x in split) == tot
                changed = mark(row, 'RQ-GUN-FORMATION', 'plausible-procedural', 'the printed total of %d guns is drawn at the formation; its division among %d batteries is stated beside it, not drawn: %s' % (tot, n, f['why']),
                               total=tot, split_by_battery=split, split_rule='even, the remainder to the first (order of the kit ids)') or changed
            if changed or moved:
                row['guns'].sort(key=lambda x: (x.get('as_of') or '', x['state'], (x.get('evidence_ids') or [''])[0]))
                if k in rows:
                    row['range_by_date'] = rebuild_range(row)
                    row['unverified'] = row.get('status') in ('unverified', 'gap') or not row['range_by_date']
                log.append(k)
    run_roster(d, root, log)
    out = json.dumps(d, indent=1, ensure_ascii=False) + '\n'
    return raw, out, log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true'); ap.add_argument('--check', action='store_true'); ap.add_argument('--root', default=ROOT)
    a = ap.parse_args()
    raw, out, log = run(a.root, a.apply)
    wraw, wout = run_weapons(a.root)
    if a.check:
        ok = raw == out and wraw == wout
        print('verified_batteries.json and weapons.json carry the reconstructions' if ok else 'would change: %d battery rows, weapons %s' % (len(log), wraw != wout))
        sys.exit(0 if ok else 1)
    print('rows touched: %s' % ', '.join(log))
    if a.apply:
        for fn, r, o in (('verified_batteries.json', raw, out), ('weapons.json', wraw, wout)):
            if r != o:
                open(os.path.join(a.root, 'docs', 'battle-theatre', 'kit', fn), 'w', encoding='utf-8', newline='\n').write(o)
                print('written', fn)


if __name__ == '__main__':
    main()
