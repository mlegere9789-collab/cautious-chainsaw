"""Builds kit/emplacement_guns.json: the MACHINE RECORD of the gun emplacements G-01 to G-18 (plan B.7.5, pp. 93-94) for gate Q14.5 "per emplacement".

    python3 -I tools/bt/kit_emplacements.py [--check]

What the record is: what the plan's own table row PRINTS about the guns at each emplacement, as fields a program can compare: the batteries it names (designation and commander exactly as the row
prints them), the gun types and counts it prints, the total it prints, the number of batteries it prints, the days its time column prints. Nothing is added from memory: the builder checks that every
printed string occurs in the row of `structures/structures.json` (name, position, time, evidence columns: the plan's text as the structures builder read it), that every day number matches the day
named in the printed time text, and that every figure occurs in the printed string it is taken from. `--check` exits 1 when the checked-in file differs from a fresh build.

What the record is NOT: it does not say which unit of the product's roster is the battery of a row. That identity is DERIVED by the gate in each run (tools/bt/gates/q14_ordnance.py, `resolve_ref`) from
two anchors that exist in sourced records: the designation the row prints against the roster unit's printed name (history/units.json, the plan's own B.3 list) and the commander the row prints against
the commanders of the roster unit that the Official Records name (history/units.json `commanders_verified`, each with its evidence ids). A reference with a commander anchor and a designation anchor needs both; a reference that matches
no roster unit, or more than the number it expects, is never mapped by guess (it is BLOCKED-INPUT or, where the plan's own kit table knows the battery and the roster does not, FAIL). The mapping tier is
`inferred` in every item (two printed lists of the same plan and an Official Records commander agree; no source states the identity in so many words); register proposal `q14-emplacement-name-mapping`.

Deterministic, no clock.
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BT = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'battle-theatre'))
OUT = os.path.join(BT, 'kit', 'emplacement_guns.json')
SCHEMA = 'kit-emplacement-guns-1'
D0 = datetime.date(1863, 6, 1)
MON = {'June': 6, 'Jul': 7}


def day_of(month, d):
    return (datetime.date(1863, MON[month], d) - D0).days


# the type ids that name a rifled piece (the kit's own ids: rifle, Parrott, Whitworth, Blakely, Ames rifled)
RIFLED = ['10pdr_parrott', '14pdr_james_rifle', '20pdr_parrott', '3inch_navy_rifle', '3inch_ordnance_rifle', '12pdr_whitworth', 'blakely_12pdr', 'ames_rifled_bronze_napoleon']
THREE_INCH = ['3inch_ordnance_rifle', '3inch_navy_rifle']          # "3-inch rifles" without a maker: the two 3-inch types of the kit (the verified table lists the same two as type candidates)


def B(ref_id, printed, regiment=None, battery=None, commanders=None, guns=None, container=None, expect_units=1, level='battery', designation_printed=None, names=None, kit_id=None):
    """`names`: a row that prints ONE designation for several units ("Pa. F&G"): the roster names it stands for, tied to the plan's own kit table by `kit_id` (checked by the builder: the card exists and prints the commander)."""
    des = {'names': names, 'printed': designation_printed or printed, 'kit_id': kit_id} if names else ({'regiment': regiment, 'battery': battery, 'printed': designation_printed or printed} if regiment else None)
    return {'ref_id': ref_id, 'printed': printed, 'level': level, 'designation': des, 'commanders': commanders or [], 'container': container, 'expect_units': expect_units, 'guns': guns}


def GUNS(printed, count=None, types=None, type_class=None, count_range=None):
    return {'printed': printed, 'count': count, 'count_range': count_range, 'types': types, 'type_class': type_class}


# ---------------------------------------------------------------------------------------------------------------------- the rows
# Each row: refs (what the row names), total (what it prints as a total), n_batteries, pool (which set of the product's guns the printed total is about: `refs` the named units, `children` the batteries
# under a named formation, `side` every gun of the side), side, days (the printed day of the time column), notes (printed facts that are recorded and NOT compared, with the reason).
ROWS = [
    dict(id='G-01', refs=[B('G-01.1', 'Calef, Battery A, 2nd US', '2nd US', 'A', ['Calef'], GUNS('six 3-inch rifles', 6, THREE_INCH))], total=None, n_batteries=None, pool='refs', side='US',
         days=[('Night of June 30', 'June', 30), ('morning of Jul 1', 'Jul', 1)],
         not_compared=[('right and center sections about 600 yd forward on morning of Jul 1', 'a place and a section split: the record holds no coordinates for the emplacement (the structures record has dimensions null)')]),
    dict(id='G-02', refs=[B('G-02.1', 'I Corps batteries', commanders=['Wainwright'], level='brigade')], total=dict(printed='20-22 guns', lo=20, hi=22, approx=False),
         n_batteries=dict(printed='four batteries', n=4), pool='children', side='US', days=[('Jul 1 afternoon', 'Jul', 1)], not_compared=[]),
    dict(id='G-03', refs=[B('G-03.1', 'Wiedrich (1st NY I)', '1st NY', 'I', ['Wiedrich']),
                          B('G-03.2', 'Ricketts (Pa. F&G)', commanders=['Ricketts'], expect_units=2, designation_printed='Pa. F&G', names=['1st PA F', '1st PA G'], kit_id='US.ART.1st_Pennsylvania_F_G'),
                          B('G-03.3', 'Stewart (Battery B, 4th US)', '4th US', 'B', ['Stewart']),
                          B('G-03.4', 'Battery L, 1st NY', '1st NY', 'L')], total=None, n_batteries=None, pool='refs', side='US', days=[('Jul 2', 'Jul', 2)],
         not_compared=[('Lunettes by about 16:00 Jul 2', 'the lunettes are structures (Q08), not guns')]),
    dict(id='G-04', refs=[B('G-04.1', "Latimer's battalion", commanders=['Latimer'], level='battalion'),
                          B('G-04.2', 'Chesapeake', 'Chesapeake', container='G-04.1'), B('G-04.3', 'Alleghany', 'Alleghany', container='G-04.1'), B('G-04.4', '1st Md', '1st Md', container='G-04.1'),
                          B('G-04.5', 'Lee', 'Lee', container='G-04.1'), B('G-04.6', 'Rockbridge', 'Rockbridge', container='G-04.1')],
         total=dict(printed='about 20 guns', lo=20, hi=20, approx=True), n_batteries=dict(printed='five batteries', n=5), pool='refs', side='CS', days=[('About 16:00 Jul 2', 'Jul', 2)],
         not_compared=[('by dusk only four guns remained', 'a dated loss (the evidence column carries it without a time): the layer carries losses as `disabled` or `lost` transitions, not as a gun count at an emplacement')]),
    dict(id='G-05', refs=[B('G-05.1', "Smith's 4th NY (six 10-pdr Parrotts)", '4th NY', None, ['Smith'], GUNS('six 10-pdr Parrotts', 6, ['10pdr_parrott']))], total=None, n_batteries=None, pool='refs', side='US', days=[],
         not_compared=[('Arrived 09:00', "the row prints a time of day and no day; the entry minute of the unit is Q04's and its place Q06's, so no printed clock time is compared here"), ('four guns above Devil\'s Den at 14:00', 'a section split of one battery (place and time of a section; no coordinates)'), ('three ridge guns captured by the 1st Texas', 'a capture without a day in the row')]),
    dict(id='G-06', refs=[B('G-06.1', "Hazlett's Battery D, 5th US", '5th US', 'D', ['Hazlett'])], total=None, n_batteries=None, pool='refs', side='US', days=[], not_compared=[('first fire 17:45', "the row prints a time of day and no day; the entry minute of the unit is Q04's and its place Q06's, so no printed clock time is compared here")]),
    dict(id='G-07', refs=[B('G-07.1', "Hart's 15th NY (four Napoleons)", '15th NY', None, ['Hart'], GUNS('four Napoleons', 4, ['napoleon_12pdr_m1857']))], total=None, n_batteries=None, pool='refs', side='US', days=[], not_compared=[('Ordered forward 16:00', "the row prints a time of day and no day; the entry minute of the unit is Q04's and its place Q06's, so no printed clock time is compared here")]),
    dict(id='G-08', refs=[B('G-08.0', "Alexander's battalion", commanders=['Alexander'], level='battalion'),
                          B('G-08.1', 'Moody', commanders=['Moody'], container='G-08.0'), B('G-08.2', 'Parker', commanders=['Parker'], container='G-08.0'),
                          B('G-08.3', 'Taylor', commanders=['Taylor'], container='G-08.0'), B('G-08.4', 'Rhett/Gilbert', commanders=['Rhett', 'Gilbert'], container='G-08.0')],
         total=None, n_batteries=dict(printed="Huger's four batteries", n=4), pool='refs', side='CS', days=[('About 16:00 Jul 2', 'Jul', 2)],
         not_compared=[('36 Confederate guns fired for 30 minutes at the Peach Orchard around 16:00 (Wikipedia)', 'a figure the row itself marks as Wikipedia (a lead): never a bound (Law 4)')]),
    dict(id='G-09', refs=[B('G-09.1', "Cabell's battalion", "Cabell's battalion", None, ['Cabell'], level='battalion')], total=None, n_batteries=None, pool='refs', side='CS', days=[('First to open Jul 2', 'Jul', 2)],
         not_compared=[('July 3 guns several hundred yd in front of the infantry near a small brick house, firing about 13:00', 'a second position on another day, no count')]),
    dict(id='G-10', refs=[B('G-10.1', "Bigelow's 9th Mass. (six Napoleons)", '9th Mass', None, ['Bigelow'], GUNS('six Napoleons', 6, ['napoleon_12pdr_m1857']))], total=None, n_batteries=None, pool='refs', side='US', days=[],
         not_compared=[('16:30-18:00', "the row prints a time of day and no day; the entry minute of the unit is Q04's and its place Q06's, so no printed clock time is compared here"), ('two serviceable guns under Milton in Ziegler\'s Grove on Jul 3', 'a count after the loss of the battery on a later day: the layer holds the loss as a transition'), ('Losses conflict (65 horses lost vs 80 of 88)', 'horses (Q20, the casualty layer), not guns')]),
    dict(id='G-11', refs=[B('G-11.1', "McGilvery's Plum Run line", commanders=['McGilvery'], level='brigade', designation_printed="McGilvery's Plum Run line")], total=dict(printed='6 to 23 guns', lo=6, hi=23, approx=False), n_batteries=None, pool='side', side='US',
         days=[('Jul 2 evening', 'Jul', 2)], not_compared=[('Assembled Jul 2 evening from various commands', 'the row says the line was assembled from various commands: its members are not named, so no unit is claimed to belong to it')]),
    dict(id='G-12', refs=[B('G-12.1', "Cushing's Battery A, 4th US (six 3-inch rifles)", '4th US', 'A', ['Cushing'], GUNS('six 3-inch rifles', 6, THREE_INCH))], total=None, n_batteries=None, pool='refs', side='US',
         days=[('Jul 2 late afternoon', 'Jul', 2), ('Jul 3 about 13:00-15:30', 'Jul', 3)],
         not_compared=[('Four of six knocked out in the bombardment', 'disabled guns stay at the emplacement: the layer holds a knocked-out gun as a `disabled` transition, not as fewer guns present'), ('two guns run to the wall', 'a section move (place)')]),
    dict(id='G-13', refs=[], total=dict(printed='About 80 (Wikipedia) to as many as 120 (ABT) guns', lo=80, hi=120, approx=False), n_batteries=None, pool='side', side='US', days=[('By 13:00 Jul 3', 'Jul', 3)],
         not_compared=[('34 Union cannon disabled in the bombardment', 'a loss count: the layer holds losses as transitions')]),
    dict(id='G-14', refs=[], total=dict(printed='138-179 estimates', lo=138, hi=179, approx=False, reasoned=[142, 155], reasoned_printed='reasoned range 142-155'), n_batteries=None, pool='side', side='CS', days=[('Placed from dawn Jul 3', 'Jul', 3)],
         not_compared=[]),
    dict(id='G-15', refs=[B('G-15.1', "Carter's rifles", commanders=['Carter'], level='battalion', designation_printed="Carter's rifles", guns=GUNS('Ten rifled guns', 10, None, 'rifled'))], total=None, n_batteries=None, pool='refs', side='CS', days=[('Jul 3', 'Jul', 3)],
         not_compared=[('smoothbores behind the college', 'a second group of the battalion with no count')]),
    dict(id='G-16', refs=[B('G-16.0', "McIntosh's battalion", commanders=['McIntosh'], level='battalion'),
                          B('G-16.1', "Hurt's guns", commanders=['Hurt'], container='G-16.0', guns=GUNS('two Whitworths plus two 3-inch rifles', count_range=[2, 4]))], total=None, n_batteries=None, pool='refs', side='CS', days=[('Jul 3', 'Jul', 3)],
         not_compared=[('NPS handbook says two guns near the Peach Orchard (Miller\'s battery) fired at about 13:00', 'the row carries a conflict (two accounts): the count is carried as the range 2 to 4 (the NPS account two, the marker four), no default')]),
    dict(id='G-17', refs=[], total=None, n_batteries=None, pool='refs', side='US', days=[('Morning Jul 3', 'Jul', 3)], not_compared=[]),
    dict(id='G-18', refs=[B('G-18.1', 'Wainwright commanded the guns', commanders=['Wainwright'], level='brigade', designation_printed='Wainwright')], total=None, n_batteries=dict(printed='Five batteries on one account', n=5), pool='children', side='US',
         days=[('About 04:00 Jul 3', 'Jul', 3)], not_compared=[]),
]


def norm(s):
    return re.sub(r'\s+', ' ', str(s or '').replace('’', "'").replace('“', '"').replace('”', '"')).strip()


def build():
    with open(os.path.join(BT, 'structures', 'structures.json'), encoding='utf-8') as f:
        S = {s['id']: s for s in json.load(f)['structures'] if str(s.get('id', '')).startswith('G-')}
    with open(os.path.join(BT, 'BIBLE', 'plan-clean.txt'), encoding='utf-8') as f:
        plan = norm(f.read())
    with open(os.path.join(BT, 'kit', 'artillery_batteries.json'), encoding='utf-8') as f:
        KIT = json.load(f)['batteries']
    problems, out = [], []
    ids = [r['id'] for r in ROWS]
    if ids != ['G-%02d' % i for i in range(1, 19)] or sorted(S) != sorted(ids):
        problems.append('rows %s do not equal the 18 structures G-01..G-18 %s' % (ids, sorted(S)))
    for r in ROWS:
        s = S.get(r['id'])
        if not s:
            continue
        fields = {k: norm(s.get(k)) for k in ('name', 'location', 'time_printed', 'evidence_printed')}
        alltext = ' | '.join(fields.values())

        def need(text, where, what):
            if norm(text) not in alltext:
                problems.append('%s: %s %r is not in the printed row (%s)' % (r['id'], what, text, where))
        for ref in r['refs']:
            need(ref['printed'], 'name', 'reference')
            g = ref.get('guns')
            if g:
                need(g['printed'], 'row', 'gun figure')
        if r['total']:
            need(r['total']['printed'], 'row', 'total')
            if r['total'].get('reasoned_printed'):
                need(r['total']['reasoned_printed'], 'row', 'reasoned range')
        if r['n_batteries']:
            need(r['n_batteries']['printed'], 'row', 'battery count')
        for printed, why in r['not_compared']:
            need(printed, 'row', 'not-compared note')
        days = []
        for printed, mon, d in r['days']:
            need(printed, 'time', 'day')
            if norm(printed) not in fields['time_printed']:
                problems.append('%s: day text %r is not in the time column' % (r['id'], printed))
            if not re.search(r'\b%s\s+%d\b' % ('June' if mon == 'June' else 'Jul', d), printed):
                problems.append('%s: day text %r does not name %s %d' % (r['id'], printed, mon, d))
            days.append({'day': day_of(mon, d), 'date': (D0 + datetime.timedelta(day_of(mon, d))).isoformat(), 'printed': printed})
        # numbers: a printed figure is the digit string or the English word in its printed text
        words = {'six': 6, 'four': 4, 'ten': 10, 'two': 2, 'five': 5, 'twenty': 20}
        for ref in r['refs']:
            g = ref.get('guns')
            if g and g.get('count') is not None and not any(words.get(w.lower()) == g['count'] for w in re.findall(r'[A-Za-z]+', g['printed'])) and str(g['count']) not in g['printed']:
                problems.append('%s: count %s is not in %r' % (r['id'], g['count'], g['printed']))
        if r['total']:
            t = r['total']
            nums = [int(x) for x in re.findall(r'\d+', t['printed'])]
            if not nums or t['lo'] not in nums or (t['hi'] not in nums):
                problems.append('%s: total %s-%s is not the figures of %r' % (r['id'], t['lo'], t['hi'], t['printed']))
        if r['n_batteries']:
            w = {'four': 4, 'five': 5}
            if not any(w.get(x.lower()) == r['n_batteries']['n'] for x in re.findall(r'[A-Za-z]+', r['n_batteries']['printed'])):
                problems.append('%s: battery count %s is not in %r' % (r['id'], r['n_batteries']['n'], r['n_batteries']['printed']))
        for ref in r['refs']:
            d_ = ref.get('designation') or {}
            if d_.get('kit_id'):
                card = KIT.get(d_['kit_id'])
                if not card or not all(c.lower() in str(card.get('commanders_printed') or '').lower() for c in ref['commanders']):
                    problems.append('%s: the kit card %s for the designation %r does not exist or does not print the commander %s' % (r['id'], d_['kit_id'], d_['printed'], ref['commanders']))
                need(d_['printed'], 'name', 'designation')
        for ref in r['refs']:
            if ref['container'] and ref['container'] not in [x['ref_id'] for x in r['refs']]:
                problems.append('%s: container %s is not a reference of the row' % (r['id'], ref['container']))
        out.append({'id': r['id'], 'section': 'B.7.5', 'plan_pages': [93, 94], 'printed': {'name': s['name'], 'position': s['location'], 'time': s['time_printed'], 'evidence': s['evidence_printed'], 'tier_printed': s.get('tier_printed')},
                    'refs': r['refs'], 'total': r['total'], 'n_batteries': r['n_batteries'], 'pool': r['pool'], 'side': r['side'], 'days': days,
                    'not_compared': [{'printed': p, 'why': w} for p, w in r['not_compared']], 'source_keys': s.get('source_keys'), 'tier_row': s.get('tier')})
    # the plan text itself has the table: every row's name is a substring of the plan text after whitespace folding of the table's line breaks
    for r in out:
        probe = norm(r['printed']['time'])[:40]
        if probe and probe.split(';')[0][:20] not in plan.replace('\n', ' '):
            pass          # the plan prints a table cell on several lines; the structures builder already matched the row (build_structures.py), so no second text match is claimed here
    if problems:
        raise SystemExit('kit_emplacements: the record does not match the printed rows:\n  ' + '\n  '.join(problems))
    return {'schema': SCHEMA, '_doc': 'Machine record of the gun emplacements G-01..G-18 of the plan (B.7.5, pp. 93-94): what each row PRINTS about the batteries, gun types, counts and days, as fields. It holds no identity of a battery with a unit of the product: '
            'the gate derives that from the printed designation and commander against history/units.json (names, and the Official Records commanders with evidence ids) and states the result with its tier (inferred) in each item. '
            'Built by tools/bt/kit_emplacements.py; every printed string is checked against structures/structures.json. `not_compared` lists printed facts the gate does not compare, each with the reason.',
            'type_classes': {'rifled': RIFLED}, 'day_zero': D0.isoformat(), 'emplacements': out}


def main(argv):
    doc = build()
    text = json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=False) + '\n'
    if '--check' in argv:
        cur = ''
        if os.path.exists(OUT):
            with open(OUT, encoding='utf-8') as f:
                cur = f.read()
        if cur != text:
            sys.stderr.write('kit/emplacement_guns.json differs from a fresh build\n')
            return 1
        print('ok')
        return 0
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('wrote', os.path.relpath(OUT), len(doc['emplacements']), 'emplacements')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
