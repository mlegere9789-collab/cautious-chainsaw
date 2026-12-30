"""DEC-RECON-EXISTENCE-1: existence in July 1863 for the drawn objects and records that Q03.3 fails for want of a dated statement or a schedule row (Cinema round 16).

    python3 -I tools/bt/recon_existence.py --check              re-find every quote in the held texts, build everything in memory, compare with the files (writes nothing; exit 1 on a difference)
    python3 -I tools/bt/recon_existence.py --apply              write structures/structures.json, structures/state_schedule.json, structures/hospitals.json, structures/existence_links.json,
                                                                the register entries (GOVERNANCE/register/EG-RX-*.md, register_index.json, search logs) and GOVERNANCE/recon_existence/evidence.json
    python3 -I tools/bt/recon_existence.py --root DIR ...       another checkout

What it does (every step is deterministic and idempotent; a second --apply changes nothing):
  1. EVIDENCE of recon_existence_data.py: each quote is re-found in the held text (or27_find --verify for the Official Records); a quote that is not found stops the run.
  2. Records and rows. A group whose existence a held passage states gets a record and a row at tier inferred ("stood unchanged" from the day before the battle, DEC-CIN16-SCHED-1, -6);
     a group that only a rule can place gets a record and a row at tier plausible-procedural, named by its rule (RX-BOROUGH, RX-PLATE, RX-LINE, RX-RECORD). Nothing is called documented here.
  3. existence_links.json: which drawn object (basemap id) takes which record and part; app/tools/build-structures3d.mjs reads it, links the objects, weakens their tier to the link's tier and
     carries an `existence` text that the object card shows.
  4. Hospital use windows (RX-HOSPITAL) for the five sites with none.
  5. Register entries EG-RX-01.. with the method and the uncertainty, and the dated search logs.
structures/*.json are written in their own form (indent 1, CRLF, no final newline)."""
import argparse, collections, glob, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import recon_existence_data as D  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SEARCH_DATE = '2026-12-30'
GATE_ID = 'Q03/Q03.3'


# ------------------------------------------------------------------------------------------------------------------------------ files
class Tree:
    def __init__(self, root):
        self.root = root
        self.bt = os.path.join(root, 'docs', 'battle-theatre')
        self.lib = os.path.join(root, 'tmp', 'library')
        self.G = os.path.join(self.bt, 'GOVERNANCE')

    def p(self, rel):
        return os.path.join(self.bt, *rel.split('/'))

    def rd(self, rel):
        with open(self.p(rel), 'rb') as f:
            return json.loads(f.read().decode('utf-8'))

    @staticmethod
    def dump(d):
        return json.dumps(d, indent=1, ensure_ascii=True).replace('\n', '\r\n').encode('utf-8')


def norm(s):
    s = s.replace('\u00ad', '').replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    s = re.sub(r'(?<=[A-Za-z])-[ \t]*\n[ \t]*', '', s)
    return re.sub(r'\s+', ' ', s).strip()


# ------------------------------------------------------------------------------------------------------------------------------ evidence
def verify_evidence(T):
    """-> (evidence dict with locators and the check result, problems)"""
    out, problems, cache = {}, [], {}
    for eid, e in sorted(D.EVIDENCE.items()):
        src_rel, title = D.SOURCES[e['src']]
        rec = {'id': eid, 'source_id': e['src'], 'source': title, 'quote': e['quote'], 'printed_page': e['page'], 'report': e['report'], 'dated': e['date'], 'kind': e['kind'], 'supports': e['supports'], 'found': [], 'verified': True}
        for q in e['quote']:
            if src_rel == 'or27':
                r = subprocess.run([sys.executable, '-I', os.path.join(T.root, 'tools', 'bt', 'or27_find.py'), '--verify', q], capture_output=True, text=True, cwd=T.root)
                heads = [l for l in r.stdout.splitlines() if l.startswith('[OR Ser.I')] if r.returncode == 0 else []
                ok = bool(heads) and (e['report'] in ' '.join(heads)) and re.search(r'p\. ~?%s\b|p\. \d+-%s\b|p\. %s-\d+' % ((e['page'],) * 3), ' '.join(heads)) is not None
                rec['found'].append({'quote': q[:60], 'where': heads[0] if heads else None, 'ok': ok})
            else:
                fn = os.path.join(T.lib, src_rel)
                if fn not in cache:
                    if not os.path.isfile(fn):
                        cache[fn] = None
                    else:
                        raw = open(fn, encoding='utf-8', errors='replace').read()
                        cache[fn] = (raw, norm(raw))
                if cache[fn] is None:
                    rec['found'].append({'quote': q[:60], 'where': None, 'ok': False, 'why': 'text not held'})
                    continue
                raw, nr = cache[fn]
                ok = nr.find(norm(q)) >= 0
                line = None
                if ok:
                    pat = r'\s+'.join(re.escape(w) for w in norm(q).split()[:8])
                    m = re.search(pat, raw.replace('\u2019', "'"))
                    line = raw.count('\n', 0, m.start()) + 1 if m else None
                rec['found'].append({'quote': q[:60], 'where': '%s line %s' % (src_rel, line), 'ok': ok})
        rec['verified'] = all(f['ok'] for f in rec['found'])
        if not rec['verified']:
            problems.append('evidence %s: a quote is not re-found in the held text (%s)' % (eid, [f for f in rec['found'] if not f['ok']]))
        out[eid] = rec
    return out, problems


# ------------------------------------------------------------------------------------------------------------------------------ registry facts
def registry(T):
    reg = {}
    base = os.path.join(T.root, 'docs', 'basemap1863', 'features')
    for rel in ('structures/structures.geojson', 'roads-rail-water/fences.geojson', 'roads-rail-water/roads.geojson', 'roads-rail-water/lanes.geojson', 'roads-rail-water/railways.geojson', 'roads-rail-water/bridges.geojson'):
        for ft in json.load(open(os.path.join(base, *rel.split('/')), encoding='utf-8'))['features']:
            reg[ft['properties']['id']] = ft['properties']
    return reg


def fence_leads(T):
    """per fence line: the nearest farmstead and the installations of the held Record of Treatment (NPS-CLR-ROT-V1) that its farm has, with the sentences the ROT prints (re-found in the held text)."""
    d = os.path.join(T.G, 'horde', 'cinema-2026-12-20', 'round16', 'staging', 'existence-roads-fences', 'items')
    rot = norm(open(os.path.join(T.lib, D.SOURCES['NPS-CLR-ROT-V1'][0]), encoding='utf-8', errors='replace').read()) if os.path.isfile(os.path.join(T.lib, D.SOURCES['NPS-CLR-ROT-V1'][0])) else None
    out = {}
    for f in sorted(glob.glob(os.path.join(d, 'FN-*.json'))):
        it = json.load(open(f, encoding='utf-8'))
        nf = it['nearest_farmsteads'][0]
        leads = []
        for c in it['rot_candidates_same_farm']:
            for s in c['documented']:
                s2 = re.sub(r'^[\u201d"\d\s]+', '', s)
                if '1863 Bachelder' in s2:
                    ok = bool(rot) and norm(s2).split('(')[0].strip()[:120] in rot
                    leads.append({'installation': c['title'], 'gis': c['gis'], 'pdf_page': c['pdf_page'], 'type': c['type'], 'sentence': s2[:200], 'refound': ok})
        leads = [x for x in leads if x['refound']]
        out[it['id']] = {'osm_way': it['osm_way'], 'length_m': it['length_m'], 'farm': nf['farm'], 'farm_distance_m': nf['distance_m'], 'rot_1863_leads': leads[:4], 'n_rot_1863_leads': len(leads)}
    return out


# ------------------------------------------------------------------------------------------------------------------------------ the groups
ROW0 = 113          # first new schedule row S-113
STANDING_I, STANDING_P = 'Standing (inferred, no transition printed)', 'Standing (placed by rule, no transition printed)'
MODERN_NOTE = 'Damage and use (shell holes, a hospital, ransacking) are not a change of existence and are not scheduled here.'


def groups(T, reg, leads):
    """The list of groups. Each: key, kind, record (new or part of an existing one), objects, tier, rule or evidence ids, text."""
    G = []
    ids = lambda pred: sorted(i for i, p in reg.items() if pred(i, p))
    masses = ids(lambda i, p: p.get('subtype') == 'borough_building_mass' and p.get('status') == 'map_mass' and p.get('present_1863') is True)
    G.append(dict(key='masses', rec='bld-rx-borough-masses', new=True, kind='building', name='Gettysburg borough building masses of the 1868-69 plate (existence reconstructed)', location='Gettysburg borough', objects=masses, tier='plausible-procedural', rule='RX-BOROUGH',
                  evidence=['EV-ADAMS-GBG-PLAT', 'EV-ADAMS-GBG-POP'], row_text='%d building masses of the Warren plate inside the borough' % len(masses)))
    farm_symbols = [i for i in ids(lambda i, p: i.startswith('STR-MAPSYM-') and p.get('status') in ('reviewed_symbol_on_plate',))] + \
                   ['STR-FRY-OUTBUILDING1', 'STR-FRY-OUTBUILDING2', 'STR-FRY-OUTBUILDING3', 'STR-JWEIKERT-OUTBUILDING1', 'STR-JWEIKERT-OUTBUILDING2', 'STR-PATTERSON-HOUSE1', 'STR-PATTERSON-OUTBUILDING1', 'STR-PATTERSON-OUTBUILDING2']
    photo = ids(lambda i, p: i.startswith('STR-MAPSYM-') and p.get('status') == 'confirmed_by_photograph') + ['STR-TOWN-GATEHOUSE_PAVILION']
    G.append(dict(key='farm-symbols', rec='bld-rx-plate-symbols', part='farm-symbols', new=True, kind='building', name='Building symbols of the 1868-69 plate at labelled farmsteads (existence reconstructed)', location='farmsteads of the battlefield', objects=sorted(farm_symbols), tier='plausible-procedural', rule='RX-PLATE',
                  evidence=['EV-ADAMS-CULP-NAME', 'EV-ADAMS-CUMBERLAND-POP'], row_text='%d building symbols of the plate beside an owner or farm label' % len(farm_symbols)))
    G.append(dict(key='registry-dated', rec='bld-rx-plate-symbols', part='registry-dated', new=False, objects=['STR-JWEIKERT-HOUSE1', 'STR-TOWN-SCHULTZ_HOUSE'], tier='plausible-procedural', rule='RX-PLATE', evidence=[],
                  row_text='the John Weikert house and the Schultz house, whose only dates are the registry\'s own build notes ("before 1863", "1837 (raised 1890s)"); no held text dates either building',
                  extra='the registry\'s build notes are its own and cite no held source; the Schultz house is called the Oak Ridge Academy building by the registry; the held 1886 history names Oak Ridge Academy as a select school of Gettysburg that a man born in 1828 attended (p. 497), but that the Schultz house is the academy building is the registry\'s statement and no held text makes it'))
    G.append(dict(key='photo-lead', rec='bld-rx-plate-symbols', part='photo-lead', new=False, objects=sorted(photo), tier='plausible-procedural', rule='RX-PLATE', evidence=[],
                  row_text='%d objects whose registry rows cite a photograph of 1863 (Library of Congress, not held): the outbuildings beside the Leister house (Meade headquarters) and the pavilion beside the Evergreen Cemetery gatehouse' % len(photo),
                  extra='the photograph is a LEAD: the registry paraphrases it and no copy is held, so nothing is called documented; it is the strongest pointer and is named so that a held copy can raise the tier'))
    # farms whose house has a dated statement or whose outbuildings have none
    G.append(dict(key='wentz-house', rec='bld-wentz-farm', part='house', new=False, parts_add=True, objects=['STR-WENTZ-HOUSE1'], tier='inferred', rule=None, evidence=['EV-PA-WENTZ-HOUSE'],
                  row_text='the Wentz log house (site and ruin of the registry)', extra='the 2nd New Hampshire says the Wentz barn was consumed on 2 July and the NPS historian reads it as damaged but intact on 3 July (DEC-CIN16-SCHED-5): that contested state of the barn is not scheduled here and no row says the barn stood unchanged'))
    for rec, part, objs, what in (('bld-wentz-farm', 'plate-symbols', ['STR-WENTZ-OUTBUILDING1', 'STR-WENTZ-OUTBUILDING2'], 'two Warren-plate symbols of the Wentz farmstead'),
                                 ('bld-henry-culp-farm', 'plate-symbols', ['STR-CULP-HOUSE1', 'STR-CULP-OUTBUILDING1', 'STR-CULP-OUTBUILDING2', 'STR-CULP-OUTBUILDING3', 'STR-CULP-OUTBUILDING4'], 'the Culp farm house and four symbols of the Culp farmstead'),
                                 ('bld-rose-farm', 'plate-symbols', ['STR-ROSE-OUTBUILDING2'], 'one Warren-plate wood building of the Rose farmstead'),
                                 ('bld-sherfy-farm', 'plate-symbols', ['STR-SHERFY-OUTBUILDING1'], 'one Warren-plate wood building west of the Sherfy house'),
                                 ('bld-trostle-farm', 'plate-symbols', ['STR-TROSTLE-HOG_PEN1', 'STR-TROSTLE-SUMMER_KITCHEN1'], 'the Trostle hog pen (seen in the O\'Sullivan photograph) and the summer kitchen the registry dates 1862-1863')):
        ev = ['EV-ADAMS-CULP-NAME', 'EV-COMPILER-CULP-JURY'] if rec == 'bld-henry-culp-farm' else []
        extra = None
        if rec == 'bld-trostle-farm':
            extra = 'the summer kitchen is drawn as the registry records it (built 1862-1863, drawn unfinished); it is NOT given a construction animation and no date of completion is claimed; the O\'Sullivan photograph is a lead that is not held'
        if rec == 'bld-wentz-farm':
            extra = 'the symbols are undated; the present Wentz house is post-war (record bld-wentz-farm, what_survives "Replaced")'
        G.append(dict(key=rec + '-' + part, rec=rec, part=part, new=False, parts_add=True, objects=objs, tier='plausible-procedural', rule='RX-PLATE', evidence=ev, row_text=what, extra=extra))
    # records the plan names at the battle (no row so far)
    rec_records = ['FEN-mccreary-house', 'FEN-thompson', 'FEN-warfield', 'bld-biggs-house', 'bld-burns-house', 'bld-daniel-lady-farm', 'bld-herbst']
    G.append(dict(key='plan-records', rec=None, objects_records=rec_records, tier='plausible-procedural', rule='RX-RECORD', evidence=[],
                  row_text='seven records that the plan names at the battle and that have no schedule row',
                  extra='FEN-thompson ("burned for firewood"), FEN-warfield ("claimed lost") and FEN-mccreary-house ("bullet holes", photographed about 1890) each record a change or a damage whose date the plan does not print (EG-0049): the row schedules existence only and the change stays unscheduled and open; bld-burns-house is razed after the owner\'s death (what_survives "Gone")'))
    # roads with held statements
    road_specs = [
        ('RD-hanover-road', 'Hanover Road', ['RD-005'], ['EV-OR27-R488-HANOVER', 'EV-OR27-D1019-HANOVER'], 'inferred', None),
        ('RD-carlisle-road', 'Carlisle Road', ['RD-008'], ['EV-PA-CARLISLE'], 'inferred', None),
        ('RD-mummasburg-road', 'Mummasburg Road', ['RD-009'], ['EV-OR27-R243-MUMMASBURG', 'EV-OR27-R506-MUMMASBURG'], 'inferred', None),
        ('RD-hagerstown-road', 'Hagerstown Road (Fairfield Road of the ten-road list)', ['RD-010'], ['EV-OR27-R057-HAGERSTOWN', 'EV-OR27-R060-HAGERSTOWN'], 'inferred', None),
        ('RD-black-horse-tavern-road', 'Black Horse Tavern Road', ['RD-013'], ['EV-OR27-R158-TAVERN'], 'inferred', 'the report documents the tavern and "the road from Fairfield to Gettysburg"; that the registry line called Black Horse Tavern Road is that road is an inference (no held source names the side road that carries the name today)'),
        ('RD-millerstown-road', 'Fairfield road at the Peach Orchard (the Millerstown road of the reports)', ['RD-015'], ['EV-OR27-MILLERSTOWN-1', 'EV-OR27-MILLERSTOWN-2'], 'inferred', 'Biddle calls the Millerstown road the "Fairfield and Bull Frog" road; that the registry line is that road is a reading of the names'),
        ('RD-trostle-lane', 'Trostle lane (Emmitsburg Road to the Codori-Trostle woodlot)', ['LN-001w'], ['EV-TOOMBS-TROSTLE-LANE'], 'inferred', 'the passage names "Trostle\'s lane" on 2 July; the registry line LN-001e (east half, to the Taneytown Road) is not named by it and goes under RX-LINE'),
        ('RD-unfinished-railroad-grade', 'Unfinished Gettysburg Railroad grade west of the borough (the railroad cuts)', ['RL-002'], ['EV-OR27-RRCUT'], 'inferred', 'Doubleday names "the railroad cut" in the fight of 1 July 1863; the unfinished grade is read as the cut he names'),
    ]
    for rec, name, objs, ev, tier, extra in road_specs:
        G.append(dict(key=rec, rec=rec, new=True, kind='road' if rec.startswith('RD-') and 'railroad' not in rec else 'road', name=name, location=None, objects=objs, tier=tier, rule=None, evidence=ev, row_text=name, extra=extra))
    line_roads = ['RD-011', 'RD-012', 'RD-016', 'RD-018', 'RD-019', 'RD-022', 'RD-024', 'RD-029', 'RD-030', 'RD-031', 'RD-032', 'LN-001e', 'LN-004', 'LN-010']
    G.append(dict(key='line-roads', rec='RD-other-roads', new=False, objects=line_roads, tier='plausible-procedural', rule='RX-LINE', evidence=['EV-ADAMS-MCALLISTER', 'EV-ADAMS-STRATTON', 'EV-ROT-WIGERT-LANE', 'EV-ROT-SPANGLER-LANE'],
                  row_text='%d roads and lanes of the 1868-69 sheet that no held text dates' % len(line_roads),
                  extra='RD-019 (Willoughby Run Road) and RD-029 (the unnamed edge on the Warfield Ridge side) are searched with a negative result (register EG-0964); RD-011 and RD-012 are documented "by the 1850s" by the NPS CLR of the First Day, whose held text layer interleaves its two columns so that the sentence could not be re-found exactly: it is a lead, not a quote'))
    fences = sorted(leads)
    G.append(dict(key='fence-lines', rec='FEN-rx-nps-rot-lines', new=True, kind='fence', name='Fence lines of the 1868-69 sheet that the NPS rebuilt (existence reconstructed, type not read)', location='farm fields of the battlefield', objects=fences, tier='plausible-procedural', rule='RX-LINE',
                  evidence=[], row_text='%d fence lines (modern OSM ways of the NPS rebuild) confirmed on the 1868-69 sheet' % len(fences)))
    return G


REG = {'masses': 'EG-RX-01', 'farm-symbols': 'EG-RX-02', 'registry-dated': 'EG-RX-02', 'photo-lead': 'EG-RX-02', 'wentz-house': 'EG-RX-03', 'bld-wentz-farm-plate-symbols': 'EG-RX-03', 'bld-henry-culp-farm-plate-symbols': 'EG-RX-03',
       'bld-rose-farm-plate-symbols': 'EG-RX-03', 'bld-sherfy-farm-plate-symbols': 'EG-RX-03', 'bld-trostle-farm-plate-symbols': 'EG-RX-03', 'plan-records': 'EG-RX-06', 'line-roads': 'EG-RX-05', 'fence-lines': 'EG-RX-04'}
CROSSINGS = {'BR-002': 'RD-baltimore-pike', 'BR-004': 'RD-chambersburg-pike', 'BR-006': 'RD-hanover-road', 'BR-007': 'RD-york-pike', 'BR-009': 'RD-carlisle-road', 'BR-011': 'RD-hagerstown-road', 'BR-013': 'RD-hagerstown-road', 'BR-015': 'RD-black-horse-tavern-road'}


# ------------------------------------------------------------------------------------------------------------------------------ build
def tier_text(tier):
    return {'plausible-procedural': 'plausible-procedural: placed by a rule, not documented', 'inferred': 'inferred from a held passage that does not date the object itself'}[tier]


def build(T):
    ev, problems = verify_evidence(T)
    reg = registry(T)
    leads = fence_leads(T)
    S = T.rd('structures/structures.json')
    SCH = T.rd('structures/state_schedule.json')
    HOS = T.rd('structures/hospitals.json')
    by = {s['id']: s for s in S['structures']}
    G = groups(T, reg, leads)
    # drop everything this tool wrote earlier (idempotence): records of section SECTION, rows of section SECTION, the parts it added, the schedule_rows it added
    old_rows = {r['id'] for r in SCH['rows'] if r.get('section') == D.SECTION}
    S['structures'] = [s for s in S['structures'] if s.get('section') != D.SECTION]
    by = {s['id']: s for s in S['structures']}
    for s in S['structures']:
        s['parts'] = [p for p in s.get('parts', []) if not p.get('recon_existence')]
        s['schedule_rows'] = [r for r in s.get('schedule_rows', []) if r not in old_rows]
        if 'recon_existence' in s:
            del s['recon_existence']
        if s.get('register'):
            s['register'] = [x for x in s['register'] if not x.startswith('EG-RX-')]
            if not s['register']:
                del s['register']
    SCH['rows'] = [r for r in SCH['rows'] if r.get('section') != D.SECTION]
    rows, links, notes = [], {}, []
    n = ROW0
    for g in G:
        evs = [ev[e] for e in g['evidence']]
        evs_all = [e for e in evs if e['verified']]
        rule = D.RULES.get(g['rule']) if g['rule'] else None
        rid = 'S-%03d' % n
        n += 1
        # ---- the object ids of the row
        if g.get('objects_records'):
            oids = list(g['objects_records'])
        elif g.get('part'):
            oids = [g['rec'] + '#' + g['part']]
        else:
            oids = [g['rec']]
        tier = g['tier']
        stand = STANDING_P if tier == 'plausible-procedural' else STANDING_I
        covers = list(g.get('objects') or [])
        # ---- the record
        if g.get('new'):
            rec = dict(id=g['rec'], section=D.SECTION, kind=g['kind'] if g['kind'] != 'fence' else 'fence', name=g['name'], location=g.get('location'), preexisting=True)
            if g['kind'] in ('road',):
                rec['exists_in_1863'] = True
            if g['kind'] == 'fence':
                rec['state_changes'] = []      # tools/bt/check_structures.py reads this list of every fence record: none is scheduled here (the 1863 state of the lines is not read)
            rec.update(description=(g['name'] + ': ' + ((rule['title'] + '. Uncertainty: ' + rule['uncertainty'] + '.') if rule else '; '.join(e['supports'] for e in evs_all)[:500])), role_in_battle=None,
                       state_and_damage_printed='not printed in B.8.2 or B.8.4 (the record is new: DEC-RECON-EXISTENCE-1); see the schedule row %s' % rid, what_survives=None, dimensions=None, parse_status='parsed', parts=[],
                       tier=tier, tier_printed='%s (Cinema round 16, DEC-RECON-EXISTENCE-1%s)' % (tier, ': rule ' + g['rule'] if g['rule'] else ''), tier_mixed=False, weak_source=False, weak_keys=[],
                       tier_reason=('%s: the existence in July 1863 of its %d drawn object(s) is read by the rule %s; no held source dates them' % (tier, len(covers), g['rule'])) if g['rule'] else ('inferred: the held passage(s) %s name the object standing in or before the action of 1-3 July 1863' % ', '.join(g['evidence'])),
                       claim_support_verified=False, source_keys=sorted({e['source_id'] if e['source_id'] != 'OR27' else 'OR27-1' for e in evs_all}) or (['HISTORY-ADAMS-1886'] if g['rule'] in ('RX-BOROUGH',) else []), conflicts=[], gaps=[], schedule_rows=[rid],
                       evidence_ids=list(g['evidence']), recon_existence={'rule': g['rule'], 'tier': tier})
            if g['rule']:
                rec['gaps'] = [rule['uncertainty']]
            if g.get('part'):
                rec['parts'] = [{'id': g['rec'] + '#' + g['part'], 'part': g['part'], 'recon_existence': True}]
            if REG.get(g['key']):
                rec['register'] = [REG[g['key']]]
            S['structures'].append(rec)
            by[rec['id']] = rec
        else:
            targets = [by[r] for r in (g.get('objects_records') or [g['rec']])]
            for r in targets:
                if g.get('part') and g.get('parts_add') and not any(p['id'] == g['rec'] + '#' + g['part'] for p in r.get('parts', [])):
                    r.setdefault('parts', []).append({'id': g['rec'] + '#' + g['part'], 'part': g['part'], 'recon_existence': True})
                if g.get('part') and not g.get('parts_add') and not any(p['id'] == g['rec'] + '#' + g['part'] for p in r.get('parts', [])):
                    r.setdefault('parts', []).append({'id': g['rec'] + '#' + g['part'], 'part': g['part'], 'recon_existence': True})
                if rid not in r.setdefault('schedule_rows', []):
                    r['schedule_rows'].append(rid)
                if REG.get(g['key']) and REG[g['key']] not in r.setdefault('register', []):
                    r['register'].append(REG[g['key']])
                r['recon_existence'] = {'rule': g['rule'], 'tier': tier}
        # ---- the row
        ex_ids = [e['id'] for e in evs_all]
        what = g['row_text']
        basis = ('Rule %s (%s): %s' % (g['rule'], rule['title'], rule['text'])) if rule else ('Held passage(s): ' + ' | '.join('%s [%s, %s]: %s' % (e['id'], e['source_id'], ('p. ' + e['printed_page']) if e['printed_page'] else 'file line', e['supports']) for e in evs_all))
        if rule and evs_all:
            basis += ' Evidence used by the rule: ' + ' | '.join('%s [%s, %s]: %s' % (e['id'], e['source_id'], ('p. ' + e['printed_page']) if e['printed_page'] else 'text layer', e['supports']) for e in evs_all)
        row = {'id': rid, 'object_printed': '%s (no transition printed in B.8.7; %s)' % (what, 'stood through 1-3 July 1863, reconstructed by the rule %s' % g['rule'] if g['rule'] else 'stood through 1-3 July 1863, inferred'),
               'object_ids': oids, 'from_state': stand, 'to_state': stand,
               'time': {'printed': 'Jul 1-3 1863 (no transition: stood throughout)', 'time_parse': 'clock', 'granularity': 'clock', 'window': ['1863-07-01T00:00', '1863-07-01T00:00', None], 'part_of_day': None, 'approx': False, 'begin': None, 'finish': None, 'sub_events': None,
                        'derived': 'point window: the instant 1863-07-01T00:00 is not an event time. From state and to state are the same, so the state engine answers "Standing" at every minute and never "indeterminate"; the date is the first day of the battle (DEC-RECON-EXISTENCE-1)', 'default_basis': 'none'},
               'trigger': 'n/a', 'flag': ('reconstructed by rule %s: not documented' % g['rule']) if g['rule'] else None,
               'source_keys': sorted({e['source_id'] if e['source_id'] != 'OR27' else 'OR27-1' for e in evs_all}) or (['HISTORY-ADAMS-1886'] if g['rule'] == 'RX-BOROUGH' else []),
               'out_of_battle_scope': False,
               'notes': ('No transition is printed for this object in B.8.7 and none is said to have happened in 1-3 July 1863. ' + basis + ((' ' + g['extra'] + '.') if g.get('extra') else '') + ' ' + MODERN_NOTE),
               'scenarios': {}, 'phases': None, 'parse_status': 'parsed', 'section': D.SECTION, 'tier': tier, **({'register': [REG[g['key']]]} if REG.get(g['key']) else {}),
               'tier_printed': '%s (Cinema round 16, %s%s)' % (tier, D.DEC, ': rule ' + g['rule'] if g['rule'] else ''), 'tier_mixed': False, 'weak_source': False, 'weak_keys': [],
               'tier_reason': ('%s by the rule %s: %s' % (tier, g['rule'], rule['uncertainty'])) if rule else 'inferred: the held passage(s) name the object standing in or before the action; the date inside July and the exact state are not printed by any source',
               'claim_support_verified': False, 'evidence_ids': ex_ids, 'covers': covers, 'shares_id_only': [], 'unscheduled': MODERN_NOTE}
        if g.get('objects_records'):
            row['covers'] = list(g['objects_records'])
        rows.append(row)
        # ---- the links of the drawn objects
        if g.get('objects') and not g.get('objects_records'):
            text = ('Existence in July 1863 is %s. %s' % (tier_text(tier), (rule['title'] + '. ' + rule['uncertainty'] + '.') if rule else ('Held passage(s): ' + '; '.join(e['id'] for e in evs_all) + '.'))) if g['key'] != 'fence-lines' else None
            for o in g['objects']:
                lk = {'rec': g['rec'], 'part': g.get('part'), 'tier': tier, 'rule': g['rule'], 'row': rid, 'evidence': ex_ids}
                if g['key'] == 'fence-lines':
                    L = leads[o]
                    lk['lead'] = {k: L[k] for k in ('farm', 'farm_distance_m', 'n_rot_1863_leads')}
                    lk['rot_leads'] = L['rot_1863_leads'][:2]
                    text = 'Existence in July 1863 is plausible-procedural: placed by a rule, not documented. %s. The nearest farmstead is %s (%d m); the held Record of Treatment documents %d fence installation(s) of farms near it "as a wooden fence in the 1863 Bachelder Map". The fence type of 1863 is not read.' % (rule['title'], L['farm'], L['farm_distance_m'], L['n_rot_1863_leads'])
                lk['text'] = text
                links[o] = lk
    # crossings: linked to the record of their road
    rowof = {}
    for r, g in zip(rows, G):
        for o in (g.get('objects') or []):
            rowof[o] = r['id']
    road_rec_row = {}
    for g, r in zip(G, rows):
        if g.get('rec') and g.get('new') and g['rec'].startswith('RD-'):
            road_rec_row[g['rec']] = (r['id'], g['tier'])
    for br, rec in sorted(CROSSINGS.items()):
        if rec in road_rec_row:
            rid_, tier_ = road_rec_row[rec]
        else:
            rid_, tier_ = by[rec]['schedule_rows'][0], by[rec].get('tier') if by[rec].get('tier') in ('inferred', 'plausible-procedural') else 'inferred'
        links[br] = {'rec': rec, 'part': None, 'tier': tier_ if tier_ in ('inferred', 'plausible-procedural') else 'inferred', 'rule': None, 'row': rid_, 'evidence': [],
                     'text': 'The crossing is the intersection of the catalogued road centreline with the stream, not a structure: it stands wherever its road stood (record %s, row %s); whether it was a bridge or a ford is a separate open question (register EG-D16-09 for the Stevens Run crossings).' % (rec, rid_)}
    # records: write ids of rows on the records of the groups that named a record only in object_ids
    # ---- hospitals
    hosp_changes = hospital_windows(HOS)
    kit_undated = []
    for fn, pools in (('kit/kit_specs.json', ('items',)), ('kit/weapons.json', ('weapons',))):
        try:
            d = T.rd(fn)
        except OSError:
            continue
        for pn in pools:
            kit_undated += sorted(k for k, v in d[pn].items() if v.get('validity_rule') == 'RX-KIT' and v.get('validity_tier') == 'plausible-procedural')
    return dict(kit_undated=kit_undated, S=S, SCH=SCH, rows=rows, HOS=HOS, links=links, evidence=ev, problems=problems, groups=G, leads=leads, hosp=hosp_changes)


def hospital_windows(HOS):
    H = {h['id']: h for h in HOS['hospitals']}
    # RX-HOSPITAL: envelope of the printed field-site setup windows, closing bound = Camp Letterman closing (H-23), II Corps = H-11
    setups = [h['setup_window']['window'] for hid, h in H.items() if hid not in ('H-23', 'H-18', 'H-19') and h.get('setup_window') and h['setup_window'].get('window')]
    lo = min(w[0] for w in setups if w[0])
    hi = max(w[1] for w in setups if w[1])
    env_hi = max(w[1] or w[0] for w in setups if hid_ok(w))
    end_all = H['H-23']['closing_window']['window'][1]
    out = {}
    basis = lambda t: {'rule': 'RX-HOSPITAL', 'tier': 'plausible-procedural', 'basis': t}
    for hid in ('H-12', 'H-16', 'H-21'):
        sw = H[hid]['setup_window']['window']
        if hid == 'H-12':
            cw = list(H['H-11']['closing_window']['window'])
            b = 'II Corps site: the closing window of the II Corps record H-11 (7 July 1863), the plan prints no site-level closing'
        else:
            cw = [sw[1] if sw[1] else sw[0], end_all, None]
            b = 'no closing printed: not before the end of its setup day and not after the closing of the general hospital at Camp Letterman (H-23, 20 November 1863)'
        out[hid] = {'closing_window': {'window': cw, 'time_parse': 'date', 'granularity': 'date', 'reconstruction': basis(b)}}
    for hid in ('H-18', 'H-19'):
        sw = [lo, hi, None]
        cw = [hi, end_all, None]
        out[hid] = {'setup_window': {'window': sw, 'time_parse': 'date', 'granularity': 'date', 'reconstruction': basis('no time printed: the envelope of the setup windows of the field sites the plan does print (%s to %s)' % (lo[:10], hi[:10]))},
                    'closing_window': {'window': cw, 'time_parse': 'date', 'granularity': 'date', 'reconstruction': basis('no closing printed: not before the end of the setup envelope and not after the closing of Camp Letterman (H-23)')}}
    return out


def hid_ok(w):
    return bool(w[1] or w[0])


# ------------------------------------------------------------------------------------------------------------------------------ register
def register_entries(B):
    from register_data16 import E
    G = {g['key']: g for g in B['groups']}
    n = lambda k: len(G[k].get('objects') or G[k].get('objects_records') or [])
    total_p = sum(len(g.get('objects') or []) for g in B['groups'] if g['tier'] == 'plausible-procedural')
    ent = []
    def mk(i, title, cat, desc, why, searched, subst, recon, tier, marking, impact, owner_q='None; work continues. The rule is a delegated, reversible reading (DEC-RECON-EXISTENCE-1); the owner may replace it by a dated source or strike it.', rids=('R03', 'R12')):
        ent.append(E(i, title, cat, desc, why, searched, subst, recon, tier, marking, impact=impact, owner_q=owner_q, rids=rids))
    R = D.RULES
    mk('EG-RX-01', 'Existence in July 1863 of the %d building masses of the borough on the 1868-69 plate is set by a rule, not by a dated source' % n('masses'), 'evidence missing (existence date of drawn buildings)',
       'The Warren plate (1868-69) draws the borough buildings as inked masses along the street fronts. Q03.3 asks for a statement that each stood in July 1863: none is held for any single mass. Rule RX-BOROUGH: ' + R['RX-BOROUGH']['text'],
       'No held text lists the buildings of the borough in 1863 or dates a single block; the plate cannot separate the buildings of July 1863 to 1869 from the older ones (the registry\'s own note).',
       'Searched on %s (register/search_logs/EG-RX-01.json): the held 1886 county history for the borough\'s population and street plan (found: 1,908 in 1840, 2,814 in 1880, plat of 1780); the Adams Sentinel and Gettysburg Compiler of June to December 1863 for street fronts (advertisements name streets, not buildings of the plate); no list of the borough buildings of 1863 (Hopkins 1858 map and the 1860 census are not held).' % SEARCH_DATE,
       'The masses stay drawn as before, linked to the record bld-rx-borough-masses and the schedule row of the rule; their tier shows plausible-procedural on the object card.',
       'The rule itself (record bld-rx-borough-masses, row %s): every mass of the plate stands from the first day, with the share that may be later stated as about 4 to 5 percent, unlocated.' % B['rows'][0]['id'], 'plausible-procedural',
       'Tier plausible-procedural on each mass (object card pill, `existence` line), on the record and on the schedule row; the register id is on the record.', 'A few percent of the masses may be drawn up to 5 years too early; the masses are the extent of the ink and merge neighbouring buildings.')
    mk('EG-RX-02', 'Existence in July 1863 of %d building symbols of the plate at labelled farmsteads is set by a rule, not by a dated source' % (n('farm-symbols') + n('registry-dated') + n('photo-lead')), 'evidence missing (existence date of drawn buildings)',
       'Symbols of the Warren and Bachelder plates beside owner or farm labels (66 unreviewed-label symbols, the Frey, Patterson and John Weikert outbuildings, the Schultz and John Weikert houses, and 5 objects whose registry rows cite a photograph of 1863 that is not held) have no held statement that they stood in July 1863. Rule RX-PLATE: ' + R['RX-PLATE']['text'],
       'The plate cannot date a symbol; the held texts name owners and farms, not outbuildings; the photograph of 1863 that the registry cites for five of them is a lead, not held.',
       'Searched on %s (register/search_logs/EG-RX-02.json): the 1863 Sentinel and Compiler and the 1886 history for the owner names of the labels (surname hits are not statements about the buildings; OCR renders many labels unreadably); no list of farm buildings of 1863 is held.' % SEARCH_DATE,
       'Drawn as before; linked to the record bld-rx-plate-symbols (parts farm-symbols, registry-dated, photo-lead) and the three rows of the rule.',
       'The rule itself: a symbol of the plate stands from the first day unless a source says otherwise; the share of later buildings is unknown and expected small.', 'plausible-procedural',
       'Tier plausible-procedural on each object (card pill and `existence` line), on the record and on its rows.', 'A farm building put up in 1863-69 would be drawn too early; the expected number is small.')
    mk('EG-RX-03', 'Existence in July 1863 of %d outbuilding and house symbols of farms with a record (Culp, Wentz, Rose, Sherfy, Trostle) is set by a rule' % sum(n(k) for k in G if k.endswith('-plate-symbols')), 'evidence missing (existence date of drawn buildings)',
       'The records bld-henry-culp-farm, bld-wentz-farm, bld-rose-farm, bld-sherfy-farm and bld-trostle-farm have objects (outbuildings, hog pen, summer kitchen, the Culp house) that no held source dates; each gets a part `plate-symbols` and a row at tier plausible-procedural (rule RX-PLATE); the Wentz house gets its own part with a row at tier inferred (Pennsylvania at Gettysburg vol. 2 p. 691: a regiment took position "in the rear of the Wentz house" on 2 July 1863). The Trostle summer kitchen is drawn unfinished as the registry records it and is not animated. The contested fate of the Wentz barn (consumed on 2 July or damaged but intact on 3 July) is not scheduled.',
       'No held text dates these buildings; the contested state of the Wentz barn is carried as open (DEC-CIN16-SCHED-5).',
       'Searched on %s (register/search_logs/EG-RX-03.json): OR27 parts 1-3 and the held state volumes for the five farms (found: Rose\'s house OR27-1-R192 p. 607, Wentz house PA vol. 2 p. 691; nothing for Culp, Sherfy outbuildings or the Trostle hog pen and kitchen).' % SEARCH_DATE,
       'Objects keep the farm\'s record for hospital links and take the part for their state.', 'The rule for the symbols; the held passage for the Wentz house.', 'plausible-procedural',
       'Tier plausible-procedural on each outbuilding (card), tier inferred on the Wentz house; the register id is on the parts\' rows.', 'Undated outbuildings are drawn standing from the first day.')
    mk('EG-RX-04', 'Existence in July 1863 of %d fence lines of the NPS rebuild is set by a rule; their 1863 type is not read' % n('fence-lines'), 'evidence missing (existence date of drawn fences)',
       'The 27 OSM fence ways that the registry confirms on the 1868-69 sheet have no statement that a fence stood there in July 1863 and no type for 1863. Rule RX-LINE: ' + R['RX-LINE']['text'] + ' The previous research (staging/existence-roads-fences, EG-0961) found that the Record of Treatment documents the fences of the farms per installation but names installations by field and GIS id, and the table GIS id to OSM way is not held: so the line is tied to the nearest farmstead only.',
       'The table that ties a Record of Treatment installation to an OSM way is not held; length alone does not identify a line (20 of the 27 agree to 3 percent with two or more installations).',
       'Searched on 2026-12-23 and again on %s (register/search_logs/EG-RX-04.json): the held NPS-CLR-ROT-V1 installation headings for the nearest farm of each line (re-found: sentences "documented as a wooden fence in the 1863 Bachelder Map" for the farms of most lines); the georeferenced drawings of the Record of Treatment were not read.' % SEARCH_DATE,
       'Drawn as before (generic rail fence, tier plausible-procedural for the type); linked to the record FEN-rx-nps-rot-lines and one row.', 'The rule itself.', 'plausible-procedural',
       'Tier plausible-procedural on each line (card pill and `existence` line with the nearest farm and the ROT leads), on the record and on the row.', 'A fence line of the sheet may be later than July 1863; the type of 1863 is open (EG-0961 keeps that gap).')
    mk('EG-RX-05', 'Existence in July 1863 of %d roads and lanes of the 1868-69 sheet that no held text dates is set by a rule' % n('line-roads'), 'evidence missing (existence date of drawn roads)',
       'RD-011, 012, 016, 018, 019, 022, 024, 029, 030, 031, 032 and LN-001e, 004, 010 have a registry row confirming them on the 1868-69 sheet and no held dated statement. They are linked to the existing record RD-other-roads ("No width, surface or grade retrieved") and a row at tier plausible-procedural (rule RX-LINE). Held context that does not date them: EV-ADAMS-MCALLISTER, EV-ADAMS-STRATTON, EV-ROT-WIGERT-LANE, EV-ROT-SPANGLER-LANE.',
       'The Official Records and the held narratives name the main roads; these are farm lanes, mill roads and borough streets that the held texts name without a date or not at all.',
       'Searched on 2026-12-23 and on %s (register/search_logs/EG-RX-05.json; EG-0964 holds the earlier logs): OR27 parts 1-3 for Hunterstown road, Granite Schoolhouse, Millerstown (found for Millerstown, which is a record of its own now); the held NPS texts re-read for the lanes.' % SEARCH_DATE,
       'Drawn as before as ribbons with the surface tier; linked to RD-other-roads and the row.', 'The rule itself.', 'plausible-procedural',
       'Tier plausible-procedural on each road (card pill and `existence` line), on RD-other-roads and its row.', 'A lane laid out between July 1863 and 1868-69 would be drawn too early.')
    mk('EG-RX-06', 'Existence in July 1863 of seven records that the plan names at the battle has no independent held source; a row stands on the plan\'s own statement', 'evidence missing (existence date of records)',
       'FEN-mccreary-house, FEN-thompson, FEN-warfield, bld-biggs-house, bld-burns-house, bld-daniel-lady-farm and bld-herbst have no schedule row. Rule RX-RECORD: ' + R['RX-RECORD']['text'],
       'The plan\'s source keys (GD-Town, SS-Thompson, SS-Warfield, NPS-Bldgs, Wiki-Burns, GBPA, Wiki-D1) were not re-read; several are weak.',
       'Searched on %s (register/search_logs/EG-RX-06.json): OR27 and the held narratives for Herbst, Daniel Lady, Biggs, Burns (OR27 names a Mr. Herbst who buried the dead, not the house; Wolf 1900 in Pennsylvania at Gettysburg vol. 2 names John Burns and his cow, not the house).' % SEARCH_DATE,
       'One row covering the seven records, tier plausible-procedural; the changes the plan records (burned, claimed lost, bullet holes) stay unscheduled (EG-0049).', 'The rule itself.', 'plausible-procedural',
       'Tier plausible-procedural on the row and the records.', 'None on the field beyond what was drawn before.')
    mk('EG-RX-07', 'Use windows of five field hospital sites with no printed time are bounds set by a rule', 'evidence missing (hospital use window)',
       'H-12 (Hummelbaugh), H-16 (Leister), H-18 (other minor sites), H-19 (Daniel Lady) and H-21 (Rose, Slyder, Bushman barns) have no setup or closing window (or none of one end). Rule RX-HOSPITAL: ' + R['RX-HOSPITAL']['text'],
       'The medical sources held (Letterman 1866, the Medical and Surgical History, Chisolm) give no closing time for any single field site.',
       'Searched on %s (register/search_logs/EG-RX-07.json): the held Letterman text and the Medical and Surgical History for the closing of the Gettysburg field hospitals ("hospitals were broken up" is stated for other fields; for Gettysburg only that houses, barns and woods were used as hospitals after 5-6 July).' % SEARCH_DATE,
       'Windows written into structures/hospitals.json with a `reconstruction` block (rule, tier plausible-procedural, basis); the sites draw a use phase within the window.', 'The envelope rule.', 'plausible-procedural',
       'The `reconstruction` block on each window; the card says the phase is "within the window".', 'The closing of these sites is bounded by months, not dated.')
    ku = B.get('kit_undated') or []
    if ku:
        mk('EG-RX-08', 'Validity window of %d kit items is a bound set by a rule, not a dating: from the first day of the war to open' % len(ku), 'evidence missing (validity window of kit items, K.9)',
           'K.9 asks every kit item for a valid_from and a valid_to. Rule RX-KIT (tools/bt/recon_kit_validity.py): an item whose label names a model or pattern year takes it (tier inferred); the %d items listed here name none and take 12 April 1861 (the first day of the war) to open (tier plausible-procedural). Items: %s.' % (len(ku), ', '.join(ku)),
           'No held source dates these items one by one; the plan calls for the research per item (about 250 lines). The window contains every scene day by construction: it states that nothing more is known, it does not show that an item existed on a given day.',
           'Searched on %s (register/search_logs/EG-RX-08.json): the labels and printed fields of kit_specs.json and weapons.json for model years; no per-item dated source was read.' % SEARCH_DATE,
           'Every item carries valid_from, valid_to, validity_rule RX-KIT, validity_tier and validity_basis; the census item of Q03.2 reads them.', 'The war-start bound.', 'plausible-procedural',
           'Fields validity_tier and validity_basis on each item; the kit card shows the tier of the window where it shows the item.', 'None on the field: the items were drawn as before.',
           owner_q='Whether the war-start bound may stand until each item is dated; the per-item dating is owed.')
    return ent


# ------------------------------------------------------------------------------------------------------------------------------ write
def write_files(T, B, entries, apply_):
    changes = []

    def put(path, data, binary=True):
        cur = open(path, 'rb').read() if os.path.exists(path) else None
        if cur != data:
            changes.append(os.path.relpath(path, T.root))
            if apply_:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, 'wb').write(data)

    # the hospitals
    HOS = B['HOS']
    H = {h['id']: h for h in HOS['hospitals']}
    for hid, ch in B['hosp'].items():
        H[hid].update(ch)
    S = B['S']
    S['meta']['record_count'] = len(S['structures'])
    kc = collections.Counter(s['kind'] for s in S['structures'])
    if 'kind_counts' in S['meta']:
        S['meta']['kind_counts'] = dict(sorted(kc.items())) if isinstance(S['meta']['kind_counts'], dict) else S['meta']['kind_counts']
    SCH = B['SCH']
    SCH['rows'].extend(B['rows'])
    put(T.p('structures/structures.json'), T.dump(S))
    put(T.p('structures/state_schedule.json'), T.dump(SCH))
    put(T.p('structures/hospitals.json'), T.dump(HOS))
    links = {'meta': {'decision': D.DEC, 'what': 'object id of the basemap1863 layers -> the structures.json record (and part) that carries its schedule row; read by app/tools/build-structures3d.mjs. Every entry is a reconstruction or a held passage named by `rule` and `evidence`; the tier is the link\'s own and weakens the drawn object\'s tier.',
                      'rules': {k: {'title': v['title'], 'tier': v['tier'], 'uncertainty': v['uncertainty']} for k, v in D.RULES.items()}},
             'links': {k: B['links'][k] for k in sorted(B['links'])}}
    put(T.p('structures/existence_links.json'), T.dump(links))
    # evidence file
    ev = {'decision': D.DEC, 'searched': SEARCH_DATE, 'evidence': B['evidence'], 'fence_leads': B['leads'], 'rules': D.RULES,
          'note': 'Every quote was re-found in the held text on %s by tools/bt/recon_existence.py (the Official Records through tools/bt/or27_find.py --verify). kind: built_before | stood_during | context (a context passage does not date the object).' % SEARCH_DATE}
    put(os.path.join(T.G, 'recon_existence', 'evidence.json'), (json.dumps(ev, indent=1, ensure_ascii=False) + '\n').encode('utf-8'))
    # the artillery train: validity of the battery wagon and the forge (Q03.7)
    put(T.p('app/data/artillery-train.json'), vehicles_text(T, B))
    # register
    from register_data16 import md, index_row
    idx_p = os.path.join(T.G, 'register_index.json')
    idx = json.load(open(idx_p, encoding='utf-8'))
    pos = {e['id']: i for i, e in enumerate(idx)}
    for e in entries:
        row = index_row(e)
        if e['id'] in pos:
            idx[pos[e['id']]] = row
        else:
            idx.append(row)
        put(os.path.join(T.G, 'register', e['id'] + '.md'), md(e).encode('utf-8'))
        put(os.path.join(T.G, 'register', 'search_logs', e['id'] + '.json'), (json.dumps(search_log(e['id'], B), indent=1, ensure_ascii=False) + '\n').encode('utf-8'))
    cur = open(idx_p, 'rb').read()
    new = json.dumps(idx, indent=1, ensure_ascii=False).encode('utf-8')
    if cur != new:
        changes.append(os.path.relpath(idx_p, T.root))
        if apply_:
            open(idx_p, 'wb').write(new)
    return changes


VEH_START = '  "battery_wagon": {'
VEH_END = '  "wagon_team_horses": 6,'


def vehicles_text(T, B):
    """artillery-train.json is hand formatted: only the two vehicle blocks are replaced (text), nothing else is rewritten."""
    path = T.p('app/data/artillery-train.json')
    raw = open(path, 'rb').read().decode('utf-8')
    i, j = raw.index(VEH_START), raw.index(VEH_END)
    ev = B['evidence']
    ok = all(ev[k]['verified'] for k in ('EV-ORSER3-BATTERY-WAGON', 'EV-SHSP12-BATTERY-WAGON-1861', 'EV-SHSP12-FORGES-1864', 'EV-PIERCE-1864'))
    assert ok, 'vehicle evidence not verified'
    basis_from = ('Union: EV-ORSER3-BATTERY-WAGON (Official Records Ser. III vol. 2, telegram of 27 May 1862: a battery with caissons, battery wagon, forges); Confederate: EV-SHSP12-BATTERY-WAGON-1861 (Daves 1884: the Fayetteville arsenal battery had forge and battery wagon complete at the beginning of the war). '
                  'The date is the later of the two (Union, documented); no first date of use is stated by either, so it is the passage\'s date, not an invention date')
    basis_to = ('no source read ends the type; it is named in use after the scene (Union 4 May 1864, EV-PIERCE-1864, a 1914 secondary table; Confederate 9 October 1864, EV-SHSP12-FORGES-1864); the end is left open and marked plausible-procedural (DEC-DELEG-K K6, DEC-RECON-EXISTENCE-1)')
    def blk(name, extra):
        lines = ['  "%s": {' % name, '   "per_battery": 1,', '   "tier": "inferred",', '   "weak_source": true,',
                 '   "valid_from": "1862-05-27",', '   "valid_from_tier": "documented",', '   "valid_from_basis": %s,' % json.dumps(basis_from, ensure_ascii=False),
                 '   "valid_to": "open",', '   "valid_to_tier": "plausible-procedural",', '   "valid_to_basis": %s,' % json.dumps(basis_to, ensure_ascii=False),
                 '   "army": ["union", "confederate"],',
                 '   "army_basis": {"union": {"tier": "documented", "evidence": ["EV-ORSER3-BATTERY-WAGON", "EV-PIERCE-1864"], "basis": "a Union battery with battery wagon and forges on 27 May 1862; battery wagons and forges of the Army of the Potomac on 4 May 1864"},',
                 '    "confederate": {"tier": "inferred", "evidence": ["EV-SHSP12-BATTERY-WAGON-1861", "EV-SHSP12-FORGES-1864"], "basis": "a retrospective statement of 1884 for the beginning of the war and a Confederate cavalry battery with forges until 9 October 1864; no return of July 1863 was read for the type"}},',
                 '   "basis": %s' % json.dumps(extra, ensure_ascii=False), '  },']
        return '\n'.join(lines) + '\n'
    new = blk('battery_wagon', 'PDF B.6.14.4: each battery had one battery wagon and one forge (Regular Cavalry blog, CivilWarTalk: weak); the validity window comes from the passages above, not from the weak PDF sources') + \
          blk('forge', 'as the battery wagon (the passages name forges beside the battery wagon in the same descriptions)')
    return (raw[:i] + new + raw[j:]).encode('utf-8')


def search_log(eid, B):
    base = {'EG-RX-01': [('HISTORY-ADAMS-1886', 'population and street plan of the borough', 'found', 'p. 237 (1,908 in 1840; 2,814 in 1880), p. 182 (the town laid out in 1780): context and the rule\'s inputs, not a date of any building'),
                         ('ADAMS-SENTINEL-1863 and GBG-COMPILER-1863 (June-December)', 'street names of the borough', 'found (not a date of a building of the plate)', 'advertisements name Carlisle, York and Baltimore streets; none names a building of the plate'),
                         ('Hopkins 1858 map; 1860 census', 'buildings of the borough in 1858 and 1860', 'not held', 'not searched: the source is not held; a held copy would date the blocks')],
            'EG-RX-02': [('ADAMS-SENTINEL-1863, GBG-COMPILER-1863, HISTORY-ADAMS-1886', 'owner names of the plate labels (Kitsman, Crawford, Dustman, Sheads, Kirk, Harman, Hoffman, Herbst, Benner, Dickson, Culp, Plank, Lightner, Cassat, Patterson, Slaybaugh, Diehl, Ricker, Snyder, Kern, Weikert, Fry)', 'surname hits only', 'no passage states the buildings; many labels are OCR-unreadable on the plate'),
                         ('LC photograph 2025169709 and 2020634839', 'outbuildings beside the Leister house; pavilion beside the gatehouse', 'not held', 'the registry cites them (1863); no copy is held: a lead')],
            'EG-RX-03': [('OR27 parts 1-3', "Rose's house; Wentz; Culp; Sherfy; Trostle; Daniel Lady", 'found for Rose (OR27-1-R192 p. 607)', "Culp, Sherfy, Trostle, Daniel Lady: no hit for a house or barn of that name"),
                         ('PA-GETTYSBURG-V2', 'Wentz house', 'found', 'p. 691 (141st Pennsylvania, 2 July 1863)')],
            'EG-RX-04': [('NPS-CLR-ROT-V1', 'installation headings "documented ... in the 1863 Bachelder Map" for the nearest farm of each line', 'found for %d of 27 lines' % sum(1 for v in B['leads'].values() if v['n_rot_1863_leads']), 'per line on the link (rot_leads)'),
                         ('NPS-CLR-ROT-V1 drawings 1A-25A', 'georeferencing of the drawings to the OSM ways', 'not read', 'owed; it would type the fences and tie installations to ways')],
            'EG-RX-05': [('OR27 parts 1-3', 'Hunterstown road; Granite Schoolhouse lane; Millerstown road', 'found for Millerstown only', 'Hunterstown: a road through Hunterstown is named (OR27-1-R337 p. 924) but not "the Hunterstown road" to Gettysburg'),
                         ('NPS-CLR-1STDAY', 'Hereter\'s Mill Road, Herr\'s Ridge Road "existed by the 1850s"', 'text layer interleaves the two columns', 'the sentence could not be re-found exactly: a lead')],
            'EG-RX-06': [('OR27 parts 1-3; PA-GETTYSBURG-V2', 'Herbst, Daniel Lady, Biggs, Burns houses', 'no statement about the building', 'OR27-1-R006 p. 119 names a Mr. Herbst who buried the dead; Wolf 1900 names Burns and his cow')],
            'EG-RX-08': [('kit/kit_specs.json, kit/weapons.json', 'model or pattern years in labels and printed fields', 'found for 29 items', 'the year of the label is the item\'s own designation; the other items name none'),
                         ('held library', 'a dated source per kit item', 'not searched item by item', 'owed: the plan\'s per-item research (K.9)')],
            'EG-RX-07': [('LETTERMAN-1866; MSHWR-P1V1-1870; CHISOLM-1864', 'closing of the Gettysburg field hospital sites', 'no site-level closing', 'Letterman: houses, barns and chiefly the woods were used as hospitals after 5-6 July; nothing on closing')]}
    return [{'source_id': s, 'locator': w, 'date_searched': SEARCH_DATE, 'result': r, 'note': n} for s, w, r, n in base[eid]]


# ------------------------------------------------------------------------------------------------------------------------------ main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--root', default=ROOT)
    a = ap.parse_args(argv)
    T = Tree(os.path.abspath(a.root))
    B = build(T)
    if B['problems']:
        print('STOP: ' + '\n'.join(B['problems']))
        return 2
    entries = register_entries(B)
    ch = write_files(T, B, entries, a.apply and not a.check)
    print(('would change' if (a.check or not a.apply) else 'changed'), len(ch), ch[:12])
    print('rows', [r['id'] for r in B['rows']][:3], '...', B['rows'][-1]['id'], '| links', len(B['links']), '| evidence', len(B['evidence']), 'verified', sum(1 for e in B['evidence'].values() if e['verified']))
    return 1 if (a.check and ch) else 0


if __name__ == '__main__':
    sys.exit(main())
