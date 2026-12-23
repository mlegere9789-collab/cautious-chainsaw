"""Builds app/data/ordnance-expenditure.json: the rounds each battery of the roster is documented to have fired, from the accepted `ammunition` lines of the kit evidence (gate Q14.6).

    python3 -I tools/bt/build_expenditure.py [--check]

Reads (never writes) kit/evidence/*.jsonl through the evidence checker (tools/bt/kit_evidence_check.py: only a line whose quote was found again in the local source text is accepted), groups.json and
history/units.json. A line counts when it is of field `ammunition`, tier `documented`, its unit is an artillery battery of the roster and it states an integer `rounds_expended`. A battery that has
several lines gets a total only when their dates do not overlap (the lines are then different days); lines that overlap are listed and give no total (nothing is summed that may count a round twice).
Lines of a unit that is not a roster battery (a group, a kit-only id) are listed under `not_roster` and applied to nothing. Deterministic, no clock. `--check` exits 1 when the checked-in file differs.
The product reads the figure through app/tools/build-guns.mjs (battery-guns.json `expenditure`) and stops a battery's fire plan at it (app/src/crowd/anim.mjs)."""
import collections, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_shared_entries as SH
BT = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'battle-theatre'))
OUT = os.path.join(BT, 'app', 'data', 'ordnance-expenditure.json')


def days(as_of):
    """The set of days of an as_of ('1863-07-02' or '1863-07-01/1863-07-03'); None when it has no date."""
    try:
        parts = [datetime.date.fromisoformat(p[:10]) for p in str(as_of or '').split('/') if p[:10]]
    except ValueError:
        return None
    if not parts:
        return None
    lo, hi = min(parts), max(parts)
    return {lo + datetime.timedelta(d) for d in range((hi - lo).days + 1)}


def build():
    import kit_evidence_check as C
    import kit_evidence_lib as K
    roster = {u['id'] for u in json.load(open(os.path.join(BT, 'history', 'units.json'), encoding='utf-8'))['units'] if u.get('arm') == 'artillery' and u.get('level') == 'battery'}
    by, not_roster, files, accepted = collections.defaultdict(list), [], {}, []
    for g in K.groups_doc()['groups']:
        p = os.path.join(K.EV, g['id'] + '.jsonl')
        if not os.path.exists(p):
            continue
        R = C.check_group(g['id'], p)
        files[g['id']] = K.sha256_file(p)[:16]
        if os.environ.get('KIT_LOW_MEM'):                       # dry-run helper: drop the held source texts after each group (they are re-read when the next group needs them), peak RSS stays under the 6 GB the OOM killer allows
            K._SRC.clear()
        for lid in sorted(R.accepted):
            o = R.lines[lid]
            accepted.append(o)
            v = o.get('value') or {}
            if o.get('field') != 'ammunition' or o.get('tier') != 'documented' or not isinstance(v.get('rounds_expended'), int) or isinstance(v.get('rounds_expended'), bool):
                continue
            line = {'evidence_id': o['id'], 'as_of': o.get('as_of'), 'rounds_expended': v['rounds_expended'], 'by_type': v.get('by_type') or {}, 'source_id': o.get('source_id'), 'part': o.get('part'),
                    'report_id': o.get('report_id'), 'printed_page': o.get('printed_page'), 'offset': o.get('offset')}
            line = {k: x for k, x in line.items() if x is not None and x != {}}
            if o.get('unit_id') in roster:
                by[o['unit_id']].append(line)
            else:
                not_roster.append(dict(line, unit_id=o.get('unit_id')))
    # a figure that a report prints once for a consolidated battery (Ricketts: "I expended 1,200 rounds" for Batteries F and G) is held once per roster unit by the evidence: it is the entry's, so each member takes
    # its share of it (even, the remainder to the first member: plausible-procedural) and the members together never exceed what the report prints
    shared = SH.shared_lines(accepted, 'ammunition')
    for uid in by:
        for ln in by[uid]:
            if ln['evidence_id'] in shared:
                mem = list(shared[ln['evidence_id']])
                ln['shared_with'] = [m for m in mem if m != uid]
                ln['share'] = SH.split(ln['rounds_expended'], len(mem), mem.index(uid))
    batteries = collections.OrderedDict()
    for uid in sorted(by):
        lines = sorted(by[uid], key=lambda x: x['evidence_id'])
        ds = [days(x.get('as_of')) for x in lines]
        overlap = any(d is None for d in ds) or any(ds[i] & ds[j] for i in range(len(ds)) for j in range(i + 1, len(ds)))
        own = lambda x: x.get('share', x['rounds_expended'])          # the share of a line that belongs to a consolidated entry, else the figure
        if len(lines) == 1:
            total, basis = own(lines[0]), 'one documented line'
        elif overlap:
            total, basis = None, 'several lines whose dates overlap or are missing: no total (a round may be counted twice)'
        else:
            total, basis = sum(own(x) for x in lines), 'the sum of lines on different days'
        extra = []
        if total is not None and any('share' in x for x in lines):
            sw = sorted({m for x in lines for m in x.get('shared_with', [])})
            extra = [('shared_with', sw), ('entry_rounds', sum(x['rounds_expended'] for x in lines))]
            basis += ('; the report prints it once for the consolidated battery (%s together): this unit takes its even share, plausible-procedural, the figure of the entry is documented' % ', '.join(sorted([uid] + sw)))
        batteries[uid] = collections.OrderedDict([('rounds_expended', total), ('basis', basis)] + extra + [('lines', lines)])
    return collections.OrderedDict([
        ('schema', 'ordnance-expenditure-1'),
        ('_doc', 'Rounds documented as fired by a battery of the roster (Official Records and state volumes), from the accepted `ammunition` lines of the kit evidence; built by tools/bt/build_expenditure.py. '
                 'A fire plan of the product stops at the figure (gate Q14.6: expenditure does not exceed the documented stock or the documented expenditure).'),
        ('round_cap', collections.OrderedDict([
            ('tier', 'inferred'),
            ('per_gun_war_establishment', 224),
            ('per_gun_ceiling', 448),
            ('basis', 'The ceiling of 448 rounds a gun, used where no expenditure is documented for a battery, is derived: 2 x 224 (war establishment of a light-12 battery, Instruction for Field Artillery, ORD-BATT-WAR). '
                      'The source for the campaign allowance (ART-FA-116) says "about 400 rounds per piece"; 448 is not a printed figure and is marked inferred. Only the per-battery figures under `batteries` are documented.')])),
        ('inputs', {'evidence_files': files}), ('batteries', batteries), ('not_roster', sorted(not_roster, key=lambda x: x['evidence_id']))])


def text(doc):
    return json.dumps(doc, indent=1, ensure_ascii=False) + '\n'


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    doc = build()
    if '--check' in argv:
        cur = open(OUT, encoding='utf-8', newline='').read() if os.path.isfile(OUT) else None
        same = cur == text(doc)
        print('ordnance-expenditure.json is current (%d batteries)' % len(doc['batteries']) if same else 'ordnance-expenditure.json is stale: run python3 -I tools/bt/build_expenditure.py')
        return 0 if same else 1
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text(doc))
    print('%d batteries with a documented expenditure, %d lines of units that are not roster batteries -> %s' % (len(doc['batteries']), len(doc['not_roster']), OUT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
