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
PART_IDS = {'cs-3c-heth-garnett': 'cs-art-3c:0064'}
AFTER_IDS = {'cs-3c-heth-garnett': 'cs-art-3c:0057'}
SECTION = {'us-6c-art-1ric': {
    'evidence': 'us-art-corps:0317', 'as_of': '1863-06-30/1863-07-09', 'printed': 'Four pieces', 'count': 4,
    'why': ('Waterman (OR27-1-R241, p. 694) prints "Section under command of Lieutenant Rich attached to General Torbert\'s brigade" on 30 June and "Two pieces, under command of Lieutenant Rich, joined the battery" on 10 July; '
            'on 9 July "Four pieces moved at 3 a. m.": the battery proper had four pieces from 30 June to 9 July, six after the section rejoined. The report does not print the battery\'s establishment')}}
FORMATION = {'us-cav-art': {'split': ['US.ART.1st_US_E_G', 'US.ART.1st_US_K', 'US.ART.2nd_US_A', 'US.ART.2nd_US_B_L', 'US.ART.2nd_US_M', 'US.ART.4th_US_E', 'US.ART.6th_NY', 'US.ART.9th_Mich'],
                            'why': 'the table prints one total for the Horse Artillery ("44 3-inch guns") and the roster holds no battery under it; the eight batteries are those the kit names for it (the batteries of the formation\'s strength reconstruction, EG-RECON-STR-1)'}}


def dates(key):
    return re.findall(r'\d{4}-\d\d-\d\d', key or '')


def statement(rule, what):
    return 'RECONSTRUCTED, not documented: %s (rule %s, register %s). The figure itself is printed in the held source; what is reconstructed is how it is placed in time or among units.' % (what, rule, RID)


def mark(row, rule, tier, what, **extra):
    r = row.setdefault('reconstructions', [])
    if any(x.get('rule') == rule for x in r):
        return False
    r.append(dict({'id': RID, 'rule': rule, 'tier': tier, 'statement': statement(rule, what)}, **extra))
    return True


def rebuild_range(row):
    by = {}
    for g in row['guns']:
        if g.get('outside_scene') or g.get('part_of_total') or g.get('total') is None:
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
