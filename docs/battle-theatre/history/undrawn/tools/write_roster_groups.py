"""Writes the roster part of the 20 research groups that had no file yet (DEC-RECON-ROSTER-1).

    python3 -I docs/battle-theatre/history/undrawn/tools/write_roster_groups.py

Writes `<group>.jsonl` (the `unit` records and the `gap` records of the roster words), `<group>.REPORT.md`, `kit-links.json` (which kit record is which roster unit, with the evidence of the link
and the records of the file that carry the unit) and `GOVERNANCE/horde/ws-units/proposed-register/<group>-*.md` for the gap records. Deterministic: no clock, no network.

How the records are made. The quote of every entry of roster-gaps.json was found by code in the held Official Records text at the offset given (build_roster_gaps.py). This script (a) finds, by code,
the heading under which the table prints the line (backwards from the quote in the same text), (b) writes the statement of each record by hand (below: one template for the batteries, one statement per
other entry; every statement says only what the quote and the heading passed over say) and (c) leaves the re-match of every quote and every offset to the checker (check_undrawn.py). Where the text
layer cannot tie a list to its heading (the two columns of the Artillery Reserve of the Second Corps run together) the record is tier `inferred` with the reasoning, never `documented`.

It covers the ROSTER words only. Arrival, road, position, strength and departure of the 24 groups are NOT done here (each REPORT says what is owed).
"""
import os, re, sys, json, collections

HERE = os.path.dirname(os.path.abspath(__file__))
UND = os.path.abspath(os.path.join(HERE, '..'))
BT = os.path.abspath(os.path.join(UND, '..', '..'))
ROOT = os.path.abspath(os.path.join(BT, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, HERE)
import or27_lib as L  # noqa: E402
import check_undrawn as CU  # noqa: E402

J = lambda p: json.load(open(p, encoding='utf-8'))
DONE = {'us-hq-artres', 'us-1c-1d-art', 'us-1c-2d-3d', 'us-2c-1d-art'}
REG_DIR = os.path.join(BT, 'GOVERNANCE', 'horde', 'ws-units', 'proposed-register')
REG_REL = 'docs/battle-theatre/GOVERNANCE/horde/ws-units/proposed-register'
TEXT = {n: L.load_text(n) for n in (1, 2)}
IDX = {r['id']: r for r in J(os.path.join(BT, 'library', 'or27_index.json'))['records']}
PAGE_BASIS = 'running heads printed inside the table (a number alone on its line); a range where a head is unreadable; the first page from the head that follows'
TABLE = {'OR27-1-R009': 1, 'OR27-2-R424': 2}
REPO = CU.Repo()
ws = lambda s: re.sub(r'\s+', ' ', s)

# heading under which the table prints a list of batteries: parent id -> (the heading in words, a regex of the heading as the text layer prints it, tier of the parent assignment)
HEAD = {
    'cs-2c-rodes-carter': ("Lieut. Col. Thomas H. Carter's artillery of Rodes' division", r'Lieut\.\s+Col\.\s+Thomas\s+H\.\s+Carter', 'documented'),
    'cs-2c-res-art-1vaartbn': ("the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; the First Virginia Artillery, Capt. Willis J. Dance)", r'First\s+Virginia\s+Artillery', 'inferred'),
    'cs-2c-res-art-nelson': ("the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; Nelson's Battalion, Lieut. Col. William Nelson)", r"Nelson's\s+Battalion", 'inferred'),
    'cs-1c-mclaws-cabell': ("Col. H. C. Cabell's artillery of McLaws' division", r'Col\.\s+H\.\s+C\.\s+Cabell', 'documented'),
    'cs-1c-pickett-dearing': ("Maj. James Dearing's artillery of Pickett's division", r'Maj\.\s+James\s+Dearing', 'documented'),
    'cs-1c-hood-henry': ("Maj. M. W. Henry's artillery of Hood's division", r'Maj\.\s+M\.\s+W\.\s+Henry', 'documented'),
    'cs-1c-res-art-washington': ("the Washington (Louisiana) Artillery of the Artillery Reserve of the First Corps (Maj. B. F. Eshleman)", r'Washington\s+\{?Louisiana\)?\s+Artillery', 'documented'),
    'cs-2c-early-jones': ("Lieut. Col. H. P. Jones's artillery of Early's division", r'Lieut\.\s+Col\.\s+H\.\s+P\.\s+Jones', 'documented'),
    'cs-2c-johnson-andrews': ("the artillery of Johnson's division (Maj. J. W. Latimer, Capt. C. I. Raine)", r'Maj\.\s+J\.\s+W\.\s+Latimer', 'documented'),
    'cs-3c-anderson-cutts': ("the Sumter Battalion, the artillery of Anderson's division (Maj. John Lane)", r'Maj\.\s+John\s+Lane', 'documented'),
    'cs-3c-heth-garnett': ("Lieut. Col. John J. Garnett's artillery of Heth's division", r'Lieut\.\s+Col\.\s+John\s+J\.\s+Garnett', 'documented'),
    'cs-3c-pender-poague': ("Maj. William T. Poague's artillery of Pender's division", r'Maj\.\s+Wi\S+\s+T\.\s+POAGUE', 'documented'),
    'cs-3c-res-art-pegram': ("Pegram's Battalion of the Artillery Reserve of the Third Corps", r"Pegram's\s+Battalion", 'documented'),
    'cs-3c-res-art-mcintosh': ("Mcintosh's Battalion of the Artillery Reserve of the Third Corps", r"Mcintosh's\s+Battalion", 'documented'),
    'cs-cav-horse-art': ("the Stuart Horse Artillery (Maj. R. F. Beckham)", r'Stuart\s+Horse\s+Artillery', 'documented'),
    'cs-cav-jenkins': ("Jenkins' Brigade of Stuart's cavalry division", r"Jenkins'\s+Brigade", 'documented'),
    'us-cav-art': ("the Horse Artillery (First Brigade, Capt. James M. Robertson; Second Brigade, Capt. John C. Tidball)", r'horse\s+artillery', 'documented'),
}

KITLINK = {kid: [rid] for kid, rid in {
    'CS.ART.1st_Md': 'cs-2c-johnson-andrews-1mdbattery', 'CS.ART.1st_NC_A': 'cs-1c-mclaws-cabell-1ncarta', 'CS.ART.1st_Richmond_Howitzers': 'cs-1c-mclaws-cabell-1richmondhowitzers',
    'CS.ART.2nd_Rockbridge': 'cs-3c-res-art-mcintosh-2rockbridge', 'CS.ART.Alleghany': 'cs-2c-johnson-andrews-alleghany', 'CS.ART.Amherst': 'cs-2c-res-art-nelson-amherst',
    'CS.ART.Blount_s': 'cs-1c-pickett-dearing-blount', 'CS.ART.Branch_NC': 'cs-1c-hood-henry-branchnc', 'CS.ART.Breathed': 'cs-cav-horse-art-breathed',
    'CS.ART.Charleston_German_SC': 'cs-1c-hood-henry-germansc', 'CS.ART.Charlottesville': 'cs-2c-early-jones-charlottesville', 'CS.ART.Chesapeake': 'cs-2c-johnson-andrews-chesapeake',
    'CS.ART.Chew': 'cs-cav-horse-art-chew', 'CS.ART.Courtney': 'cs-2c-early-jones-courtney', 'CS.ART.Crenshaw': 'cs-3c-res-art-pegram-crenshaw', 'CS.ART.Danville': 'cs-3c-res-art-mcintosh-danville',
    'CS.ART.Donaldsonville': 'cs-3c-heth-garnett-donaldsonville', 'CS.ART.Fauquier': 'cs-1c-pickett-dearing-fauquier', 'CS.ART.Fluvanna': 'cs-2c-res-art-nelson-fluvanna',
    'CS.ART.Fredericksburg': 'cs-3c-res-art-pegram-fredericksburg', 'CS.ART.Griffin': 'cs-cav-horse-art-griffin', 'CS.ART.HURT': 'cs-3c-res-art-mcintosh-hardawayal',
    'CS.ART.Hampden': 'cs-1c-pickett-dearing-hampden', 'CS.ART.Hart': 'cs-cav-horse-art-hart', 'CS.ART.Huger': 'cs-3c-heth-garnett-huger', 'CS.ART.Jefferson_Davis_AL': 'cs-2c-rodes-carter-jeffdavisal',
    'CS.ART.Johnson_s': 'cs-3c-res-art-mcintosh-johnson', 'CS.ART.King_William': 'cs-2c-rodes-carter-kingwilliam', 'CS.ART.Lee': 'cs-2c-johnson-andrews-lee', 'CS.ART.Letcher': 'cs-3c-res-art-pegram-letcher',
    'CS.ART.Lewis': 'cs-3c-heth-garnett-lewis', 'CS.ART.Louisiana_Guard': 'cs-2c-early-jones-louisianaguard', 'CS.ART.McGregor': 'cs-cav-horse-art-mcgregor', 'CS.ART.Milledge_GA': 'cs-2c-res-art-nelson-milledge',
    'CS.ART.Miller': 'cs-1c-res-art-washington-3co', 'CS.ART.Moorman': 'cs-cav-horse-art-moorman', 'CS.ART.Morris': 'cs-2c-rodes-carter-morris', 'CS.ART.Norcom': 'cs-1c-res-art-washington-4co',
    'CS.ART.Norfolk_Blues': 'cs-3c-heth-garnett-norfolkblues', 'CS.ART.Orange': 'cs-2c-rodes-carter-orange', 'CS.ART.Palmetto_SC': 'cs-1c-hood-henry-palmettosc', 'CS.ART.Pee_Dee': 'cs-3c-res-art-pegram-peedeesc',
    'CS.ART.Powhatan': 'cs-2c-res-art-1vaartbn-powhatan', 'CS.ART.Pulaski_GA': 'cs-1c-mclaws-cabell-pulaskiga', 'CS.ART.Purcell': 'cs-3c-res-art-pegram-purcell', 'CS.ART.Richardson': 'cs-1c-res-art-washington-2co',
    'CS.ART.Richmond_Fayette': 'cs-1c-pickett-dearing-richmondfayette', 'CS.ART.Rockbridge': 'cs-2c-res-art-1vaartbn-rockbridge', 'CS.ART.Rowan_NC': 'cs-1c-hood-henry-rowannc',
    'CS.ART.Salem': 'cs-2c-res-art-1vaartbn-salem', 'CS.ART.Squires': 'cs-1c-res-art-washington-1co', 'CS.ART.Staunton': 'cs-2c-early-jones-staunton', 'CS.ART.Troup_GA': 'cs-1c-mclaws-cabell-troupga',
    'US.ART.1st_US_E_G': 'us-cav-art-1useg', 'US.ART.1st_US_K': 'us-cav-art-1usk', 'US.ART.2nd_US_A': 'us-cav-art-2usa', 'US.ART.2nd_US_B_L': 'us-cav-art-2usbl', 'US.ART.2nd_US_M': 'us-cav-art-2usm',
    'US.ART.4th_US_E': 'us-cav-art-4use', 'US.ART.6th_NY': 'us-cav-art-6ny', 'US.ART.9th_Mich': 'us-cav-art-9mi', 'US.CAV.PURNELL_A': 'us-cav-2d-mcintosh-purnell-a', 'US.MN_CO_L': 'us-2c-2d-harrow-mnss-co',
}.items()}
KITLINK['CS.ART.2nd_and_3rd_Richmond_Howitzers'] = ['cs-2c-res-art-1vaartbn-2and3rh']      # the kit holds ONE record for the two batteries and its lines (guns, casualties) state them together: one roster unit until the lines are split


def head_offset(part, off, rx, back=3500):
    seg = TEXT[part][max(0, off - back):off]
    m = None
    for m in re.finditer(rx, seg):
        pass
    return None if m is None else max(0, off - back) + m.start()


def hit_of(sid, quote, off=None):
    hits = CU.find_quote(REPO, sid, quote)
    if off is not None:
        hits = [h for h in hits if h['offset'] == off]
    if len(hits) != 1:
        raise SystemExit('quote not unique at the offset in %s: %r (%d hits)' % (sid, quote, len(hits)))
    return hits[0]


def or_source(report_id, quote, off, head_rx=None, page=None, back=None):
    part = TABLE.get(report_id) or int(report_id.split('-')[1])
    sid = 'OR27-%d' % part
    h = hit_of(sid, quote, off)
    a = head_offset(part, h['offset'], head_rx) if head_rx else None
    if a is None:
        a = max(0, h['offset'] - (back or 200))
    rec = IDX[report_id]
    author = re.sub(r'\s+', ' ', rec['body_title']).strip()
    role = 'official_table' if report_id in TABLE else 'unit_commander'
    pg = str(page if page is not None else h['page'])
    s = {'source_id': sid, 'report_id': report_id, 'author': author, 'author_role': role, 'printed_page': pg, 'quote': quote, 'quote_offset': h['offset'], 'passage': [a, h['end'] + 120], 'cite': 'OR Ser. I vol. 27 pt. %d, %s %s, p. %s' % (part, report_id, author, pg)}
    if report_id in TABLE:
        s['page_basis'] = PAGE_BASIS
    return s


class Writer:
    def __init__(self, gid):
        self.gid, self.n, self.rows, self.regs = gid, 0, [], []

    def add(self, kind, uid, tier, statement, source=None, ocr=False, note=None, reasoning=None, **kw):
        self.n += 1
        r = collections.OrderedDict([('claim_id', 'U-%s-%04d' % (self.gid, self.n)), ('group', self.gid), ('kind', kind), ('unit_id', uid), ('tier', tier),
                                      ('render_flag', {'documented': 0, 'inferred': 1, 'open gap': None}[tier]), ('claim_support_verified', tier != 'open gap'), ('fidelity_check', 'passed_full_read'),
                                      ('ocr_uncertain', bool(ocr)), ('flag_single_source', True), ('conflicts_with', []), ('corroborates', []), ('conflict_key', None), ('timeline', []), ('statement', statement)])
        if reasoning:
            r['reasoning'] = reasoning
        if source:
            r['source'] = source
        r.update(kw)
        if note:
            r['note'] = note
        self.rows.append(r)
        return r

    def gap(self, uid, statement, searched, what, name, register_text, covers=None):
        g = {'what': what, 'searched': searched, 'register': '%s/%s-%s.md' % (REG_REL, self.gid, name)}
        if covers:
            g['covers'] = covers
        r = self.add('gap', uid, 'open gap', statement, gap=g)
        r['claim_support_verified'] = False
        r['render_flag'] = None
        self.regs.append((name, uid, statement, searched, register_text))
        return r


def split_name(e):
    m = re.search(r'\s*\(([A-Z][A-Za-z\.\' ]+)\)\s*$', e['name'])
    return (e['name'][:m.start()], m.group(1)) if m else (e['name'], None)


def damaged(e, nm):
    q = e['quote'].lower()
    skip = {'united', 'states', 'battery', 'batteries', 'company', 'virginia', 'artillery', 'light', 'battalion', 'north', 'south', 'carolina', 'georgia', 'alabama', 'louisiana', 'mississippi', 'maryland', 'horse', 'brigade', 'first', 'second'}
    toks = [t for t in re.findall(r"[a-z]{4,}", nm.lower()) if t not in skip]
    return bool(e.get('ocr_uncertain')) or any(t not in q for t in toks[:2])


def battery_record(w, e):
    part = TABLE[e['source']['report_id']]
    hd = HEAD[e['parent']]
    nm, cap = split_name(e)
    dmg = damaged(e, nm)
    capt = (', Capt. %s,' % cap) if (cap and cap.split()[-1].lower() in e['quote'].lower() and not cap.startswith('Lieut')) else ''
    st = 'The organization table prints the %s%s in the list of batteries under %s; the roster holds that formation as one unit and has no unit of this battery.' % (nm, capt if capt else '', hd[0])
    src = or_source(e['source']['report_id'], e['quote'], e['source']['quote_offset'], hd[1], e['source']['printed_page'])
    note = 'The text layer prints "%s" for the battery line.' % ws(e['quote']) if dmg else None
    reasoning = None
    if hd[2] == 'inferred':
        reasoning = ('The text layer runs the two columns of the Artillery Reserve of the Second Corps together: the headings of the First Virginia Artillery and of Nelson\'s Battalion come first and the eight batteries follow in two lists, '
                     'so the line is one of the batteries of the Reserve; which battalion it belongs to is read from its place in the lists (five, then three) and agrees with the kit table\'s parent.')
    return w.add('unit', e['id'], hd[2], st, src, ocr=dmg, note=note, reasoning=reasoning, unit={'action': 'add', 'parent': e['parent'], 'name': e['name'], 'level': e['level'], 'arm': e['arm'], 'status': 'on_field'})


def special(w, e, ctx):
    i = e['id']
    off = e['source']['quote_offset']
    rid = e['source']['report_id']
    pg = e['source']['printed_page']
    src = lambda rx=None, **k: or_source(rid, e['quote'], off, rx, pg, **k)
    U = lambda **k: dict({'action': 'add', 'parent': e['parent'], 'name': e['name'], 'level': e['level'], 'arm': e['arm'], 'status': 'on_field'}, **k)
    S = lambda tier, st, source, **k: w.add('unit', i, tier, st, source, **k)
    if i == 'us-5c-hq-12ny-d-e':
        return S('documented', 'The organization table prints the 12th New York Infantry, Companies D and E, Capt. Henry W. Rider, under "General Headquarters" of the Fifth Army Corps.', src(r'FIFTH\s+ARMY\s+CORPS'), unit=U(), note='The roster has no unit of its own for the headquarters guard of the Fifth Corps.')
    if i == 'us-5c-hq-17pacav-d-h':
        return S('documented', 'The organization table prints the 17th Pennsylvania Cavalry, Companies D and H, Capt. William Thompson, under "General Headquarters" of the Fifth Army Corps.', src(r'FIFTH\s+ARMY\s+CORPS'), unit=U())
    if i == 'us-6c-hq-1njcav-l':
        return S('documented', 'The organization table prints the 1st New Jersey Cavalry, Company L, under "General Headquarters" of the Sixth Army Corps, bracketed with the 1st Pennsylvania Cavalry, Company H, under Capt. William S. Craft.', src(r'SIXTH\s+ARMY\s+CORPS'), unit=U(), ocr=True,
                 note='The text layer prints the bracket as ")^ , ■,„■,,■ u r^ cj." after the first line; the captain\'s name stands after the second line.')
    if i == 'us-6c-hq-1pacav-h':
        return S('documented', 'The organization table prints the 1st Pennsylvania Cavalry, Company H (the OCR damages the number), under "General Headquarters" of the Sixth Army Corps, bracketed with the 1st New Jersey Cavalry, Company L, under Capt. William S. Craft.', src(r'SIXTH\s+ARMY\s+CORPS'), unit=U(), ocr=True,
                 note='The text layer prints "%s".' % ws(e['quote']))
    if i == 'us-6c-1d-provost-4nj':
        return S('documented', 'The organization table prints the 4th New Jersey (three companies), Capt. William R. Maxwell, under a heading that the text layer damages (Provost Chmrd), between the heading of the First Division of the Sixth Army Corps and its First Brigade.', src(r'FIBST\s+DIVISION'), unit=U(), ocr=True,
                 note='The heading is read as Provost Guard from the damaged letters ("Provost Chmrd") and its place before the First Brigade.')
    if i == 'us-11c-hq-1incav-i-k':
        return S('documented', 'The organization table prints the 1st Indiana Cavalry (the OCR prints Cavaby), Companies I and K, Capt. Abram Sharra, under "General Headquarters" of the Eleventh Army Corps.', src(r'ELEVENTH\s+ARMY\s+CORPS'), unit=U(), ocr=True)
    if i == 'us-11c-hq-8ny-co':
        return S('documented', 'The organization table prints one company of the 8th New York Infantry, Lieut. Hermann Foerster, under "General Headquarters" of the Eleventh Army Corps.', src(r'ELEVENTH\s+ARMY\s+CORPS'), unit=U())
    if i == 'us-12c-provost-10me':
        return S('documented', 'The organization table prints four companies of the 10th Maine, Capt. John D. Beardsley, as the "Provost Guard" of the Twelfth Army Corps.', src(r'TWELFTH\s+ARMY\s+CORPS'), unit=U())
    if i == 'us-cav-2d-hq-1oh-a':
        return S('documented', 'The organization table prints the 1st Ohio, Company A, Capt. Noah Jones, as the "Headquarters Guard" of the Second Cavalry Division, before the First Brigade.', src(r'second\s+division'), unit=U())
    if i == 'us-cav-3d-hq-1oh-c':
        return S('documented', 'The organization table prints the 1st Ohio, Company C, Capt. Samuel N. Stanford, as the "Headquarters Guard" of the Third Cavalry Division, before the First and Second Brigades.', src(r'THIRD\s+DIVISION'), unit=U())
    if i == 'us-cav-2d-mcintosh-purnell-a':
        return S('documented', 'The organization table prints the Purnell (Maryland) Legion, Company A (the OCR prints Pumell), Capt. Robert E. Duvall, in the First Brigade of the Second Cavalry Division, after the 1st Maryland.', src(r'Col\.\s+-John\s+B\.\s+McIntosh'), unit=U(), ocr=True,
                 note='The text layer prints "%s"; the captain\'s name stands on the next line.' % ws(e['quote']))
    if i == 'us-cav-2d-mcintosh-3paheavy-h':
        return S('documented', 'The organization table prints a section of Battery H, 3d Pennsylvania Heavy Artillery, Capt. W. D. Rank, in the First Brigade of the Second Cavalry Division, with a footnote "Serving as light artillery".', src(r'Col\.\s+-John\s+B\.\s+McIntosh'), unit=U(), note='The text layer prints "%s".' % ws(e['quote']))
    if i == 'cs-2c-escort-randolph':
        return S('documented', 'The organization table prints Randolph\'s Company Virginia Cavalry, Capt. William F. Randolph, as the "Escort" of the Second Army Corps, before the division of Early.', src(r'SECOND\s+ARMY\s+CORPS'), unit=U(), note='The roster has no unit of its own for the escort of the Second Corps.')
    if i == 'cs-cav-jenkins-jacksonbattery':
        return battery_record(w, e)
    if i == 'us-2c-2d-harrow-mnss-co':
        return S('inferred', 'The organization table prints, at the end of the list of Smyth\'s Second Brigade of Hays\' division, the line "Company Minnesota Sharpshooters attached" (the OCR prints the company number as 3d); it names no regiment to which the company is attached.', src(r'108th\s+New\.'), ocr=True,
                 reasoning='The table names the company as attached and no regiment; the kit evidence (us-2c-2d3d:0327, 0328) reads the history of the First Minnesota and its regiment\'s report as putting Company L of the First Minnesota, the Second Company Minnesota Sharpshooters, with the First Minnesota of Harrow\'s brigade; the roster parent follows the kit.',
                 unit=U(), note='CONFLICT carried, none chosen: the position of the line in the table (after the 108th New York, in Smyth\'s brigade) differs from the First Minnesota texts (Harrow\'s brigade). The roster parent is the kit table\'s, us-2c-2d-harrow, and the table position is kept in this note and in the register entry of the group.')
    if i == 'us-5c-1d-sweitzer-32ma':
        return S('documented', 'The organization table prints "33d Massachusetts" (the OCR damages the number), Col. G. L. Prescott, among the regiments of the First Division of the Fifth Army Corps, between the 9th Massachusetts and the 4th Michigan: a regiment of the division with a colonel, not a company.', src(r'FIFTH\s+ARMY\s+CORPS'), ocr=True,
                 unit={'action': 'fix', 'fix': 'The roster holds the 32d Massachusetts as a formation whose only child is Company C, which is not on the field, so the layer draws nothing of the regiment; the table prints the regiment as a regiment of the division, so the roster entry is a leaf regiment less Company C.'},
                 note='Company C is the headquarters guard of the Artillery Reserve (records of group us-hq-artres). The text layer prints "33d Massachusetts, Col. G. L. Prescott"; the number is read as 32d from the roster and the position between the 9th Massachusetts and the 4th Michigan.')
    if i == 'us-6c-3d-wheaton-102pa':
        w.gap(i, 'The organization table prints the 102d Pennsylvania (the OCR damages the number), Col. John W. Patterson, in Wheaton\'s Third Brigade, with a mark after the regiment; the text layer does not show which of the three footnotes of the page the mark points to, so the table does not support "not engaged" for this regiment.',
              [{'source_id': 'OR27-1', 'where': 'OR27-1-R009 the Sixth Corps list, printed page 164', 'terms': '102d Pennsylvania, Patterson, footnote marks', 'result': 'the line reads "10:M Pennisylvania.it Col. John W. Patterson": the mark is damaged (comma and dagger, or a stray stop)'},
               {'source_id': 'OR27-1', 'where': 'OR27-1-R009 the footnotes of printed page 164', 'terms': 'Westminster, not engaged, foot note (g)', 'result': 'three footnotes stand at the foot of the page: "No First Brigade in division", "See foot note (g), p. 155" and "Guarding wagon train at Westminster, and not engaged in the battle" (the last mark is damaged); no mark in the lists is legible enough to tie the Westminster footnote to a line'},
               {'source_id': 'OR27-1', 'where': 'the rest of the Sixth Corps table and the reports of Wheaton and Nevin of part 1', 'terms': '102d Pennsylvania', 'result': 'the table lists the regiment in the brigade as the roster does; the entry of roster-gaps.json proposed "absent" from the footnote alone, which the text layer does not support'}],
              ['roster'], '102pa-footnote', 'The roster-gaps entry proposed that the 102d Pennsylvania is printed as not engaged. The text layer shows a footnote about a wagon train at Westminster but not which line it marks; the regiment stays as the roster has it (on the field) and the entry is closed as unsupported, with this record as the failed lookup.')
        return None
    if i == 'us-6c-2d':
        return S('documented', 'The organization table prints at the foot of the Sixth Corps page the footnote "No First Brigade in division" (the OCR prints Ncf); the roster lists a First Brigade (Howe) of the Second Division as never on the field, and the table says the division had none.', src(r'artillery\s+brigade'), ocr=True,
                 unit={'action': 'status', 'status': 'on_field'}, note='The status of the Second Division itself is unchanged (on the field); the footnote is the non-lead source that the roster unit us-6c-2d-1brig (never on the field) was a place in the division that did not exist. The text layer prints "%s".' % ws(e['quote']))
    if i == 'us-12c-1d-lockwood':
        return S('documented', 'The organization table prints Brig. Gen. Henry H. Lockwood\'s brigade (the 1st Maryland Potomac Home Brigade, the 1st Maryland Eastern Shore and the 150th New York) with a mark and a footnote "Unassigned during progress of battle; afterward attached to First Division, as Second Brigade" (the OCR prints progi\'ess and Fir^t); the text layer sets the brigade after the heading of the Second Division.', src(r'Second\s+Brigade\.\]\s+Brig\.\s+Gen\.\s+Henry\s+H\.\s+Lockwood'), ocr=True,
                 unit={'action': 'status', 'status': 'on_field'}, note='The roster puts the brigade in the First Division for the whole battle; the table says it was unassigned during the battle and attached to the First Division afterwards. The brigade stays on the field; its parent during the battle is a conflict between the roster and the table that no record here resolves (round 2). The text layer sets the brigade under the heading of the Second Division (the columns run together) and the footnote mark is damaged ("]"): the tie of mark and footnote is read from their order.')
    if i == 'us-cav-2d-mcintosh-1ma':
        return S('documented', 'The organization table prints the 1st Massachusetts Cavalry, Lieut. Col. Greely S. Curtis, in McIntosh\'s First Brigade with a footnote "Served with the Sixth Army Corps, and on the right flank".', src(r'Col\.\s+-John\s+B\.\s+McIntosh'), unit={'action': 'status', 'status': 'on_field'},
                 note='The roster places the regiment with McIntosh\'s brigade; the footnote says it served with the Sixth Corps and on the right flank. It does not say the regiment was away from the field, so the status is unchanged; where it stood is a word of the group still owed.')
    if i == 'us-cav-2d-huey':
        return S('documented', 'The organization table prints, at the foot of the Second Cavalry Division, a footnote "At Westminster, etc., and not engaged in the battle" (the OCR prints WeBumiaster) for the Second Brigade, Col. Pennock Huey.', src(r'Second\s+Brigade\.X\s+Col\.\s+Pennock\s+Huey'), ocr=True,
                 unit={'action': 'status', 'status': 'never_on_field'}, note='This is the non-lead source for the roster status never_on_field of Huey\'s brigade (the plan cites a weak key). The text layer prints "%s"; the footnote mark after "Second Brigade" is damaged (X).' % ws(e['quote']))
    if i == 'us-cav-art-3usc':
        fn = ctx['us-cav-art']
        s2 = or_source(rid, fn['quote'], fn['source']['quote_offset'], r'Second\s+Brigade\.\s+Capt\.\s+John\s+C\.\s+Tidball', fn['source']['printed_page'])
        return S('documented', 'The organization table prints the 3d United States, Battery C, Lieut. William D. Fuller, in the Second Brigade of the Horse Artillery, with a footnote mark; the footnote reads "With Huey\'s Cavalry Brigade, and not engaged in the battle".', s2,
                 unit={'action': 'absent', 'parent': e['parent'], 'name': e['name'], 'level': e['level'], 'arm': e['arm'], 'status': 'never_on_field'})
    if i == 'us-cav-art':
        return None
    if i == 'cs-cav-flee-1mdbn':
        return S('documented', 'The organization table prints the 1st Maryland Battalion, Maj. Harry Gilmor, in Fitz. Lee\'s Brigade with a footnote mark; the footnote reads "Serving with Ewell\'s corps".', src(r"Fitz\.\s+Lee's\s+Brigade"), unit={'action': 'status', 'status': 'on_field'},
                 note='The roster draws the battalion with Fitz. Lee\'s brigade; the table says it served with Ewell\'s (Second) corps. The battalion stays on the field; its parent (the Second Corps, not the brigade) is a conflict between the roster and the table left to round 2. The text layer prints the mark as "f" and the footnote mark as a backslash.')
    if i in ('cs-cav-robertson', 'cs-cav-jones', 'cs-cav-imboden'):
        return None      # written by cavalry_status below
    if i == 'cs-1c-mclaws-wofford-3gasharpshooters':
        w.gap(i, 'The organization table prints five units under Wofford\'s Brigade (the 16th, 18th and 24th Georgia, Cobb\'s Legion and Phillips Legion) and no sharpshooter battalion; it prints the 3d Georgia Battalion (Maj. George W. Ross) under Wright\'s Brigade of Anderson\'s division, so the roster\'s 3rd Georgia Sharpshooters under Wofford has no support in the table.',
              [{'source_id': 'OR27-2', 'where': 'OR27-2-R424 the list of Wofford\'s Brigade, printed page 283', 'terms': 'Wofford\'s Brigade, units listed', 'result': 'five units: 16th, 18th and 24th Georgia, Cobb\'s Legion, Phillips Legion; no battalion'},
               {'source_id': 'OR27-2', 'where': 'OR27-2-R424 the list of Wright\'s Brigade, printed page 288', 'terms': '3d Georgia Battalion', 'result': 'prints "3d Georgia Battalion: Maj. George W. Ross. Capt. Charles J. Moffett." under Wright\'s Brigade (the roster has cs-3c-anderson-wright-3ga as the 3rd Georgia of that brigade and no battalion there)'},
               {'source_id': 'OR27-2', 'where': 'the whole of part 2 of the Official Records (full-text search)', 'terms': '3d Georgia Sharpshooters / Third Georgia Battalion / 3d Georgia Battalion', 'result': 'two hits only: the table line of Wright\'s Brigade and the casualty return of Wright\'s Brigade (R427, 3d Georgia Battalion); none under Wofford'}],
              ['roster'], '3gasharpshooters-parent', 'The roster lists a 3rd Georgia Sharpshooters under Wofford\'s brigade; no held text prints it there, and the one battalion of that number the table prints belongs to Wright\'s brigade of the Third Corps. The roster unit is kept as it is (nothing is removed) and carried as an open gap: the unit may be the 3d Georgia Battalion of Wright\'s Brigade filed under the wrong brigade.')
        return None
    if i == 'cs-1c-mclaws-semmes':
        return S('documented', 'The organization table prints, under Semmes\' Brigade of McLaws\' division, the footnote "No reports on file for this brigade".', src(r"Semmes'\s+Brigade"), unit={'action': 'status', 'status': 'on_field'},
                 note='The footnote says that the Official Records hold no report of the brigade; it does not say the brigade was away from the field, so the roster status is unchanged.')
    raise SystemExit('no handler for %s' % i)


# ------------------------------------------------------------------------------------------------ the kit-only records no entry names
# (kit id, roster id, group, parent, name, level, arm, status, report id, quote, heading regex, statement, tier, reasoning, note)
EXTRA = [
    ('CS.CAV.4NC', 'cs-cav-robertson-4nc', '4th North Carolina Cavalry', "4th North Carohna, Col. D. D. Ferebec.", r"Robertson's\s+Brigade", 'The organization table prints the 4th North Carolina (the OCR prints Carohna), Col. D. D. Ferebee, as the first regiment under "Robertson\'s Brigade, Brig. Gen. Beverly H. Robertson" of Stuart\'s cavalry division.', 'documented', None, ''),
    ('CS.CAV.5NC', 'cs-cav-robertson-5nc', '5th North Carolina Cavalry', "Dtli North Carolina.", r"Robertson's\s+Brigade", 'The organization table prints a second North Carolina regiment, with no colonel, after the 4th North Carolina under "Robertson\'s Brigade"; the OCR prints the number as Dtli.', 'inferred',
     'The number is damaged (Dtli): 5th is read from the position, the line after the 4th North Carolina under the brigade of Robertson, and from the kit evidence read on the page image (cs-cav:0034); the table prints no colonel.', ''),
    ('CS.CAV.6VA', 'cs-cav-jones-6va', '6th Virginia Cavalry', "6th Virginia, Maj.C. E. Flournoy.", r"Jones'\s+Brigade", 'The organization table prints the 6th Virginia, Maj. C. E. Flournoy, as the first regiment under "Jones\' Brigade, Brig. Gen. William E. Jones" of Stuart\'s cavalry division.', 'documented', None, ''),
    ('CS.CAV.7VA', 'cs-cav-jones-7va', '7th Virginia Cavalry', "7tli Virginia, Lieut. Col. Thomas Mar- shall.", r"Jones'\s+Brigade", 'The organization table prints the 7th Virginia (the OCR prints 7tli), Lieut. Col. Thomas Marshall, as the second regiment under "Jones\' Brigade".', 'documented', None, ''),
    ('CS.CAV.11VA', 'cs-cav-jones-11va', '11th Virginia Cavalry', "11th Virginia, Col. L. L. Lomax.", r"Jones'\s+Brigade", 'The organization table prints the 11th Virginia, Col. L. L. Lomax, as the third regiment under "Jones\' Brigade".', 'documented', None, ''),
    ('CS.CAV.18VA', 'cs-cav-imboden-18va', '18th Virginia Cavalry (Imboden)', "18th Virginia Cavalry, Col. George W. Imboden.", r"IMBODEN'S\s+COMMAND", 'The organization table prints the 18th Virginia Cavalry, Col. George W. Imboden, first under "Imboden\'s Command, Brig. Gen. J. D. Imboden".', 'documented', None, ''),
    ('CS.CAV.62VA', 'cs-cav-imboden-62va', '62nd Virginia Mounted Infantry', "62d Virginia Infantry,* Col. George H. Smith.", r"IMBODEN'S\s+COMMAND", 'The organization table prints the 62d Virginia Infantry, with a footnote sign, Col. George H. Smith, under "Imboden\'s Command".', 'documented', None,
     'The table prints the regiment as infantry with a footnote sign; the kit evidence (cs-cav:0093) reads the footnote of page 291 as Mounted, so the kit holds it at arm cavalry.'),
    ('CS.CAV.MCNEILL', 'cs-cav-imboden-mcneill', "McNeill's Partisan Rangers", "Virginia Partisan Rangers, Capt. Jolm H. McNeOl.", r"IMBODEN'S\s+COMMAND", 'The organization table prints the Virginia Partisan Rangers, Capt. John H. McNeill (the OCR prints Jolm and McNeOl), under "Imboden\'s Command".', 'documented', None,
     'The table prints a command under a captain; the kit holds the record at the level regiment and the roster follows it so that table and layer agree.'),
]


def cavalry_status(w, extra_ids):
    j = or_source('OR27-2-R580', 'by way of Williamsport and Chambersburg, arriving at Cashtown July 3.', 2787650, None, 752)
    j['passage'] = [2786700, 2788700]
    w.add('unit', 'cs-cav-jones', 'inferred', 'W. E. Jones reports that on 29 June the 6th, 7th and 11th Virginia left Snickersville and joined Robertson, and that the three remaining regiments of the brigade accompanied Robertson by way of Williamsport and Chambersburg, arriving at Cashtown on 3 July, from where he was ordered toward Fairfield.', j, ocr=True,
          reasoning='The report puts the three regiments at Cashtown on 3 July and then at Fairfield, away from the main field; it does not say the brigade never stood on the main field of 1 and 2 July, which is read from the absence of any passage that puts it there.',
          unit={'action': 'status', 'status': 'never_main_field'}, note='The roster status never_main_field of the group rested on weak keys (EG-CAV); this report of the brigade commander is a non-lead source for 3 July. The text layer prints "accompaniea u-en- eral Robertson" for "accompanied General Robertson".')
    w.add('unit', 'cs-cav-robertson', 'inferred', 'W. E. Jones reports that the three remaining regiments of his brigade accompanied General Robertson, by way of Williamsport and Chambersburg, arriving at Cashtown on 3 July; the report does not say which regiments Robertson commanded.', j, ocr=True,
          reasoning='The report names Robertson as the commander the three regiments accompanied by that road and puts the party at Cashtown on 3 July; it does not name Robertson\'s regiments or say where his command stood on 1 and 2 July, which is read from the absence of any passage that puts it on the main field.', unit={'action': 'status', 'status': 'never_main_field'},
          note='The text layer prints "accompaniea u-en- eral Robertson"; the report of Robertson himself is not in the part 2 index.')
    l1 = or_source('OR27-2-R426', 'the rest by way of Cashtown, guarded by General Imboden.', 1172848, None, 309)
    l1['passage'] = [1172400, 1173400]
    w.add('unit', 'cs-cav-imboden', 'inferred', 'Lee\'s report says that on the retreat part of the train moved through Fairfield and the rest by way of Cashtown, guarded by General Imboden.', l1,
          reasoning='Lee puts Imboden\'s command at Cashtown with the train on the retreat; no passage read puts the command on the main field on 1 to 3 July, which is read from the absence of one.', unit={'action': 'status', 'status': 'never_main_field'},
          note='No report of Imboden is in the part 2 index. The sentence concerns the retreat (4 July); the days 1 to 3 July are a word still owed (positions).')


def main(argv=None):
    gaps = J(os.path.join(UND, 'roster-gaps.json'))
    by_group = collections.defaultdict(list)
    ent = {e['id']: e for e in gaps['entries']}
    for e in gaps['entries']:
        if e['group'] not in DONE:
            by_group[e['group']].append(e)
    writers, kit_links, merged = {}, {}, []
    ctx = ent
    for gid in sorted(by_group):
        w = Writer(gid)
        writers[gid] = w
        for e in by_group[gid]:
            r = battery_record(w, e) if (e['action'] == 'add' and e['arm'] == 'artillery' and e['parent'] in HEAD and e['id'] != 'us-cav-art-3usc') else special(w, e, ctx)
    # the cavalry group: the kit-only regiments, the status of the three commands, the 12th Virginia
    w = writers['cs-cav-hq']
    cavalry_status(w, [])
    for kid, rid, name, quote, hx, st, tier, reasoning, note in EXTRA:
        parent = rid.rsplit('-', 1)[0]
        h = CU.find_quote(REPO, 'OR27-2', quote)
        if len(h) != 1:
            raise SystemExit('extra quote %r: %d hits' % (quote, len(h)))
        src = or_source('OR27-2-R424', quote, h[0]['offset'], hx, None)
        ocr = any(x in quote for x in ('Carohna', 'Dtli', '7tli', 'Jolm', 'McNeOl', 'Maj.C.'))
        w.add('unit', rid, tier, st, src, ocr=ocr, reasoning=reasoning, note=note or None,
              unit={'action': 'add', 'parent': parent, 'name': name, 'level': 'regiment', 'arm': 'cavalry', 'status': 'never_main_field'})
    # 12th Virginia Cavalry: left on picket toward Harper's Ferry when the brigade left (Jones)
    q12 = "Twelfth Virginia Cavalry having been sent to picket toward Harper's Ferry"
    h12 = CU.find_quote(REPO, 'OR27-2', q12)[0]
    s12 = or_source('OR27-2-R580', q12, h12['offset'], None, None)
    s12['passage'] = [2786700, 2788000]
    w.add('unit', 'cs-cav-jones-12va', 'inferred', 'W. E. Jones reports that the Twelfth Virginia Cavalry, sent to picket toward Harper\'s Ferry, was left on that duty when the brigade (the 6th, 7th and 11th) left Snickersville on 29 June; the table prints only those three regiments under his brigade.', s12, ocr=True,
          reasoning='The report says the regiment was left on picket duty toward Harper\'s Ferry on 29 June (the text layer prints "Jett" for "left") and names the three other regiments as those that went on to Cashtown; it does not say where the regiment stood on 1 to 3 July.',
          unit={'action': 'add', 'parent': 'cs-cav-jones', 'name': '12th Virginia Cavalry', 'level': 'regiment', 'arm': 'cavalry', 'status': 'never_main_field'},
          note='The kit holds the 12th Virginia Cavalry in W. E. Jones\' brigade from the reports of Brandy Station (R584, R585); the table of the Gettysburg organization does not print it.')
    # the 2d and 3d Richmond Howitzers: the table prints two batteries; the kit evidence holds them as one record
    w = writers['cs-2c-rodes-resart']
    e2 = ent['cs-2c-res-art-1vaartbn-2richmondhowitzers']
    qj = '2(1 Riclimond (Virginia) Howitzers, Capt, David Watson. 3d Richmond (Virginia) Howitzers.'
    hj = hit_of('OR27-2', qj, e2['source']['quote_offset'])
    sj = or_source('OR27-2-R424', qj, hj['offset'], HEAD['cs-2c-res-art-1vaartbn'][1], e2['source']['printed_page'])
    w.add('unit', 'cs-2c-res-art-1vaartbn-2and3rh', 'inferred', 'The organization table prints two batteries one after the other, the 2d Richmond (Virginia) Howitzers (Capt. David Watson) and the 3d Richmond (Virginia) Howitzers (Capt. B. H. Smith, jr.), in the lists of the Artillery Reserve of the Second Corps; the kit holds them as one record, so the roster carries one unit for the two.', sj, ocr=True,
          reasoning='The two batteries stand together in the list that the text layer sets under the headings of the First Virginia Artillery and of Nelson\'s Battalion; the roster unit joins them because the kit evidence lines (roster, guns, casualties) state the pair together and the evidence format holds one unit per line.',
          unit={'action': 'add', 'parent': 'cs-2c-res-art-1vaartbn', 'name': '2d and 3d Richmond (Virginia) Howitzers (Watson, Smith)', 'level': 'battery', 'arm': 'artillery', 'status': 'on_field'},
          note='Split owed: the table prints two batteries; the roster carries one unit until the evidence lines that state both together are split (register EG-RECON-ROSTER-2). The entries cs-2c-res-art-1vaartbn-2richmondhowitzers and -3richmondhowitzers above confirm the two printed batteries and are not merged separately.')
    # Blackford's sharpshooters, Haskell's sharpshooter battalion, the 5th New York
    w = writers['cs-2c-rodes-resart']
    qb = 'the corps of sharpshooters under my command'
    hb = CU.find_quote(REPO, 'OR27-2', qb)[0]
    sb = or_source('OR27-2-R527', qb, hb['offset'], None, None)
    sb['passage'] = [2220700, 2222700]
    w.add('unit', 'cs-2c-rodes-blackford', 'documented', 'Maj. Eugene Blackford, Fifth Alabama, reports "the action of the corps of sharpshooters under my command" on 1 to 3 July, after instructions from General Rodes.', sb,
          unit={'action': 'add', 'parent': 'cs-2c-rodes', 'name': "Blackford's sharpshooter battalion (Rodes' division)", 'level': 'battalion', 'arm': 'infantry', 'status': 'on_field'},
          note='The kit record CS.5ALBN names this body "5th Alabama Battalion (Blackford\'s sharpshooters)"; the roster\'s 5th Alabama Battalion stands in Archer\'s brigade (cs-3c-heth-archer-5albn) and is another unit. If the men of the corps were detailed from the regiments of the division, as such bodies were, the layer draws them twice, because the regiments are drawn at their full figures (a marked reconstruction of this unit\'s figure is the builder\'s; EG-RECON-ROSTER-3). No held text says how the corps was made up.')
    w = writers['cs-3c-pender-resart']
    qh = 'Capt. William T. Haskell, in command of a select batialion of sharpshooters'
    hh = CU.find_quote(REPO, 'OR27-2', qh)[0]
    sh = or_source('OR27-2-R557', qh, hh['offset'], None, None)
    sh['passage'] = [2470600, 2472200]
    w.add('unit', 'cs-3c-pender-mcgowan-haskell', 'documented', 'Col. Abner Perrin, commanding McGowan\'s brigade, reports Capt. William T. Haskell "in command of a select battalion of sharpshooters" (the OCR prints batialion) that charged the enemy skirmishers on 2 July, Haskell being mortally wounded.', sh, ocr=True,
          unit={'action': 'add', 'parent': 'cs-3c-pender-mcgowan', 'name': "Haskell's sharpshooter battalion (McGowan's brigade)", 'level': 'battalion', 'arm': 'infantry', 'status': 'on_field'},
          note='The kit record CS.SCSSBN (a South Carolina sharpshooter battalion, brigade unknown) is this battalion: R557 is the report of the brigade commander and names it. The kit evidence line of the record (army-hq:0151) stood in the group army-hq, which does not hold McGowan\'s brigade; DEC-RECON-ROSTER-2 moved it to the group cs-pender (tools/bt/roster_relink_scssbn.py: the same quote, offset, tier and note, a new id cs-pender:0215, the unit id of this unit) and the kit record is linked to this unit. If its men were detailed from the regiments of the brigade, the layer would draw them twice (EG-RECON-ROSTER-3); no held text says how the battalion was made up.')
    w = writers['us-5c']
    q5 = 'receiving additions from the old Fifth New York (Duryea Zouaves)'
    h5 = CU.find_quote(REPO, 'NY3', q5)[0]
    w.add('unit', 'us-5c-5ny', 'inferred', 'The New York volume of 1902 says the 146th New York received additions from "the old Fifth New York (Duryea Zouaves)", and the organization table prints no Fifth New York in the Fifth Corps: the regiment of Duryee Zouaves is not a regiment of the Fifth Corps at Gettysburg.',
          {'source_id': 'NY3', 'section': h5['section'], 'author': 'New York at Gettysburg (1902) vol. 3, the sketch of the 146th New York', 'author_role': 'compiler', 'printed_page': str(h5['page']), 'quote': q5, 'quote_offset': h5['offset'], 'passage': [h5['offset'] - 200, h5['end'] + 200],
           'cite': 'New York at Gettysburg (1902) vol. 3, %s, p. %s' % (h5['section'], h5['page'])},
          reasoning='The sketch calls the regiment "old" and says its men were added to the 146th; together with the absence of the regiment from the table of the Fifth Corps this puts it off the field, but no held text states the date of its muster-out (the term of the two-year regiments ran out in the spring of 1863, which the volume of 1900 describes for the Duryee Zouaves but its text layer is too damaged to quote).',
          unit={'action': 'add', 'parent': 'us-5c', 'name': '5th New York Infantry (Duryee Zouaves)', 'level': 'regiment', 'arm': 'infantry', 'status': 'never_on_field'},
          note='RECONSTRUCTED, not documented: the status never_on_field is read from the silence of the table and from the word "old" in a compilation of 1902; it is entered so that the kit record US.5NY_INF has a roster unit that is not drawn, and it is marked in the register (EG-RECON-ROSTER-1).')
    return writers, ent


if __name__ == '__main__':
    import write_roster_out
    write_roster_out.run(main)
