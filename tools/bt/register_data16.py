"""Cinema round 16, R16-2: the register entries that the open-gap data of the product link to (gate Q23.8 `open-gaps-no-usable-register-entry`).

    python3 -I tools/bt/register_data16.py [--check] [--root DIR]

Writes (idempotently) `GOVERNANCE/register/<id>.md`, the records in `GOVERNANCE/register_index.json` and the dated search logs `register/search_logs/<id>.json` of:
  EG-D16-01 .. 11   gap classes that no entry held: the kit of a formation above the regiment (165 records), units with no stated gun count (26), units listed as not on the field with
                    no strength figure (6), the start of Johnson's attack on Culp's Hill (C-019, the only conflict with open-gap values and no entry), the open-gap rows of the position ledgers A, B, C and D (63),
                    the bridge type at three Stevens Run crossings (3), burial details (1), two building records with no data (2)
  EG-D16-KIT-*      the PDF B.6.13 kit gaps G1, G2, G5, G6, G7, G9, G10, G11, G15, G16 and the open items of the Iron Brigade that carry no gap id (read from kit/kit_specs.json `pdf_open_items_G1_G21`)
  EG-VEG-G01..G25   the 25 register proposals of the vegetation lane (horde/ws-world/proposed-register/ws-world-veg-G*.md), filed with their own text
Every fact below is read from a file of the repository (kit_specs.json, the ledgers, conflicts/resolutions/C-019.json, the proposals) or is a count that the layer prints; nothing is added. Where no search exists the entry says
that the dated log is owed; a search that the repository records (the failed lookups of the conflict dossier of C-019, 2026-11-24) is written as the log. Ids carry their own prefix so that a filing of the proposed entries by
`register_from_proposed.py` (sequential EG-NNNN) cannot collide with them. --check exits 1 when a file differs from what this script writes (nothing is written)."""
import argparse, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OWED = ('No dated search log exists for this entry yet (GATE-SPEC 1.4, register/search_logs/<id>.json is owed): the entry names the gap that the data states; it is not a finding that a source does not exist. '
        'The files it was read from are named in the description.')
NOTE_REV = 'internal review only (DEC-006: no public review label)'


def E(id_, title, cat, desc, why, searched, subst, recon, tier, marking, impact='-', competing='-', owner_q='None; work continues', rec='-', rids=('R03', 'R17'), rows=None):
    return {'id': id_, 'proposed_id': None, 'status': 'open', 'proposed_file': None, 'title': title, 'rows': rows or [], 'rids': list(rids), 'cat': cat, 'desc': desc, 'why': why, 'searched': searched,
            'subst': subst, 'recon': recon, 'tier': tier, 'competing': competing, 'marking': marking, 'impact': impact, 'owner_q': owner_q, 'rec': rec}


def read_json(root, rel):
    with open(os.path.join(root, *rel.split('/')), encoding='utf-8') as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------------------------------ fixed lists (counts and ids that the history layer prints, 2026-12-24)
GUN_UNITS = ['cs-1c-art', 'cs-1c-hood-henry', 'cs-1c-pickett-dearing', 'cs-1c-res-art-alexander-ashland', 'cs-1c-res-art-alexander-bedford', 'cs-1c-res-art-alexander-brookssc', 'cs-1c-res-art-alexander-richmond',
             'cs-2c-early-jones', 'cs-2c-res-art-1vaartbn', 'cs-3c-heth-garnett', 'cs-3c-res-art-pegram', 'us-11c-art-1ohk', 'us-11c-art-4usg', 'us-12c-art-pae', 'us-1c-art-1nye', 'us-1c-art-2me', 'us-6c-art-1maa',
             'us-6c-art-1ric', 'us-6c-art-1rig', 'us-6c-art-2usd', 'us-6c-art-2usg', 'us-6c-art-3ny', 'us-6c-art-5usf', 'us-art-reserve-taft-1ctheavy-b', 'us-art-reserve-taft-1ctheavy-m', 'us-cav-art']
NOT_ON_FIELD = ['cs-13va-winchester', 'cs-44nc-hanover-junction', 'cs-58va-winchester', 'cs-corse-hanover-junction', 'cs-cav-imboden', 'us-4nj-train-guard']


def fixed_entries(root):
    out = []
    out.append(E('EG-D16-01', 'No kit record for a formation above the regiment: the kit is held per regiment, battery and support group',
        'evidence missing (kit of a formation)',
        'The history layer (app/src/history/kit.mjs) answers the kit of a unit that has children (a brigade, division, corps or army) with one item, tier open gap: "no kit record for a formation above the regiment" '
        '(165 records, e.g. us-aop, us-1c). The kit tables (kit/kit_specs.json, artillery_batteries.json, cavalry_units.json, from PDF B.6) hold records for regiments, batteries and support groups and the defaults of each army and arm; the plan prints no kit for a '
        'brigade, division or corps. The kit that the man in a formation wears is the kit of the regiment he belongs to (the leaf unit); the formation has no kit of its own to state.',
        'No source prints a kit for a formation as such, and none is expected to: a brigade has no uniform. The record exists at the level of the regiment.', OWED,
        'The formation card names this entry and states that the kit is that of the regiments below it; no kit is drawn for the formation.',
        'The regiment records of kit/kit_specs.json (each with its own tier) are the kit of the men; the formation stands for them.', 'inferred',
        'Tier mark open gap on the formation kit record; the register id is carried on the item (field `register`).', 'None on the field: the men are drawn with the kit of their regiment.'))
    out.append(E('EG-D16-02', 'Units with no stated gun count: gun types are stated for 29 of 125 batteries, no default count is applied',
        'evidence missing (gun count of a battery or an artillery group)',
        '26 artillery units of the roster have no gun count in the kit table and none in the verified table that the layer reads: ' + ', '.join(GUN_UNITS) + '. The layer states "no stated gun count (PDF B.6.14 gap: gun types '
        'are stated for 29 of 125 batteries); no default count is applied" and draws no gun for them (status not_drawn, tier open gap). Subsets are also held by EG-0968 (14 batteries with status gap or unverified in '
        'kit/verified_batteries.json), EG-0973 (cs-1c-art and us-cav-art, whose batteries are not roster units) and EG-0165 (2nd Maine B, whose count the Official Records give).',
        'The plan prints no gun count for these batteries and the Official Records reports read for the verified table do not state it; the 4-gun-per-battery Confederate default is not applied (PDF: usable only as a total check).', OWED,
        'No gun is drawn for the unit and none is counted in the army totals; the card says why. No default count is applied.',
        'None: a count is shown only where a source states it (kit/verified_batteries.json, Official Records vol. 27 part 1 Hunt p. 229-238 for some).', 'inferred',
        'Tier mark open gap on the unit\'s guns block; the register id is carried on the block (field `register`).', 'Fewer guns are drawn than the batteries had; the smoke and the sound of the missing guns are absent.',
        rids=('R13', 'R03')))
    out.append(E('EG-D16-03', 'Units listed as never or only partly on the field have no strength figure: none is drawn, none is counted',
        'evidence missing (strength of a unit listed as not on the field)',
        '6 units of the roster stand in the ledger as never or only partly on the field (PDF B.2.4 gating rule 2): ' + ', '.join(NOT_ON_FIELD) + '. The strength block of each says "not on the field (PDF B.2.4 gating rule 2): no figure is drawn" '
        '(tier open gap, kind none: min and max are null).',
        'The ledger lists them as not on the field and the roster prints no figure for them; none is drawn and none is counted.', OWED,
        'The unit is not drawn and no figure is counted in the field totals; its card says it is not on the field.', 'None.', 'inferred',
        'Tier mark open gap on the strength block; the register id is carried on the block (field `register`).', 'None on the field (the units are not drawn).', rids=('R04', 'R10')))
    # ------------------------------------------------------------------------------------------------------ C-019
    d = read_json(root, 'docs/battle-theatre/GOVERNANCE/conflicts/resolutions/C-019.json')
    p3 = [p for p in d['positions'] if p['id'] == 'C-019-P3'][0]
    out.append(E('EG-D16-04', "Start of Johnson's attack on Culp's Hill (C-019): the plan's value 20:00 has no source",
        'source conflict (clock of an attack): plan value with no source',
        'The plan gives 19:00, 19:30 and 20:00 for the start of the attack of Johnson\'s division on Culp\'s Hill on 2 July 1863 and recommends 19:00. The conflict dossier (GOVERNANCE/conflicts/resolutions/C-019.json, researched '
        + d['researched'] + ') found no clock reading for the start of the attack: Moseley (21st Virginia, OR27-2 p. 535) has the regiment advance about 6 p. m. and fall back about 8; Steuart has his pickets relieved at about 5 and the '
        'brigade formed and moved forward "shortly afterward"; Ewell (p. 447) puts the attack "about dusk", sunset being 19:32 by the plan\'s computed value; Jones blames "the lateness of the hour". The only 8 o\'clock readings are '
        'the 21st Virginia falling back and the flank attack on Greene, later events listed apart. Of the plan\'s values only 20:00 is an open gap in the product (position C-019-P3, scenario C-019-S3); 19:30 (C-019-S2) is inferred and 19:00 documented.',
        'No report, diary or signal message of 1863 gives the hour of the first contact; the plan\'s third figure is from a web page that could not be identified.',
        'The failed lookups of the dossier, dated 2026-11-24, are the log of this entry (register/search_logs/EG-D16-04.json): the local non-lead texts of the ledger (negative), the Joint Committee volume JCCW-1865-C012 (negative), the Park Service texts (negative), '
        'and the Greene papers, Geary letters and Twelfth Corps journals (not local, not read).',
        'Every value is carried as a selectable scenario of C-019; the default (about 19:00, Greene, documented) is a delegated default, reversible by the owner (Law cl. 6); the open-gap value 20:00 stays selectable and marked.',
        'The delegated default of the dossier (about 19:00, documented by Greene\'s report); 20:00 stays selectable and marked open gap.', 'inferred',
        'The scenario panel shows the tier open gap on the value and its reason; the register id is carried on the value (field `register`).', 'The hour of the first contact on Culp\'s Hill on the evening of 2 July.',
        competing='19:00 / 19:30 / 20:00 (plan); default about 19:00 (delegated)', owner_q='The default view of the start hour is the owner\'s (Law cl. 6): recorded as a delegated default, reversible.', rids=('R03', 'R10')))
    # ------------------------------------------------------------------------------------------------------ position ledgers
    led = {}
    for p in sorted(glob.glob(os.path.join(root, 'docs', 'battle-theatre', 'history', 'positions', 'positions_[ABCD].jsonl'))):
        k = os.path.basename(p)[10]
        for line in open(p, encoding='utf-8'):
            if line.strip():
                r = json.loads(line)
                if r.get('tier') == 'open gap':
                    led.setdefault(k, []).append(r)
    texts = {
        'A': ('positions_A.jsonl: regiments and two brigades (First, Eleventh Corps and cavalry) with no report of their own or no stated position, hour or road in the Official Records index', 'The rows POS-A-EXT-nnn record, for a regiment (and for Coster\'s and von Gilsa\'s brigades), that no report of it is in the Official Records index of vol. 27, or that its position, hour or road of arrival is not stated; each row\'s own note records the searches tried (regexes over Parts 1 to 3, the organization table) and where the brigade\'s position is taken from instead.'),
        'B': ('positions_B.jsonl: units of the Second, Third and Twelfth Corps for which the Official Records give no report, road, position or hour', 'The rows POS-B-... record, for a corps, division, brigade, regiment or battery of the Second, Third or Twelfth Corps, a statement the reports do not make: no report of its own, a road of approach not named, a position, movement or hour not stated, a report that cannot be read, or a source not found; each row\'s own note says which reports were read and what they do not say.'),
        'C': ('positions_C.jsonl: units of the Sixth Corps, the Artillery Reserve and Army headquarters with no report, position or movement in the reports searched', 'The rows POS-C-nnnn record, for a battery, regiment, brigade, division or headquarters of the Sixth Corps, the Artillery Reserve or the Army of the Potomac, that no report, position or movement is stated in the reports searched (the unit is listed only in the organization table or in a later report); each row\'s own note gives the reports read.'),
        'D': ('positions_D.jsonl: headquarters and artillery groups with no passage that places them', 'The rows PD-... record that no Official Records passage places a headquarters on the three nights (PD-anv-hq-11), or that a group has no commander or report of its own (PD-1c-res-art-01, PD-1c-art-01).'),
    }
    for k in 'ABCD':
        rows = led.get(k, [])
        ids = [r['claim_id'] for r in rows]
        title, what = texts[k]
        out.append(E('EG-D16-0%d' % (5 + 'ABCD'.index(k)), 'Position ledger ' + k + ': ' + title, 'evidence missing (position, road or report of a unit)',
            '%d rows of docs/battle-theatre/history/positions/positions_%s.jsonl have tier open gap: %s. %s' % (len(rows), k, ', '.join(ids), what),
            'The reports read give no statement for the unit and the point of each row; a position is not drawn from a row that records its absence.',
            'The searches are recorded in each row (field note: "OPEN GAP. Searches tried: ..." or the re-check line) and are not dated in the row; the dated per-entry log (register/search_logs/EG-D16-0%d.json) is owed. %s' % (5 + 'ABCD'.index(k), 'The ledger is hash-linked to app/data/placement-claims.json and claim-dispositions.json (build-claim-placement.mjs).'),
            'The unit takes a place only from another row (a brigade report, a troop-map sheet) or is shown as an open gap (the gap tray); no place is drawn from these rows.', 'None.', 'inferred',
            'Each row has tier open gap and render_flag; the register id is carried on the row (field `register`).', 'Units whose only statement is one of these rows have no place of their own.', rids=('R04', 'R17')))
    # ------------------------------------------------------------------------------------------------------ bridges, hospitals, buildings
    out.append(E('EG-D16-09', 'Bridge type unknown at three crossings of Stevens Run (BR-004, BR-009, BR-013)',
        'evidence missing (type of a crossing)',
        'app/data/structures3d.json holds the crossings of the catalogued 1863 road centrelines with Stevens Run as points (kind crossing, subtype "crossing (type unknown)", tier open gap): BR-004 (Chambersburg Pike, road RD-002), BR-009 (Carlisle Road, RD-008) and BR-013 (Hagerstown Road, RD-010). '
        'Their source is NPS-TREAT-2004 (the treatment report) and it does not say whether a bridge, a culvert or a ford stood there in July 1863; the point is the crossing of the road line with the stream, not a structure outline.',
        'The treatment report names the crossings and not the structure; no period source for the type is held for these three.', OWED,
        'The crossing is marked on the structure layer as an open gap; no bridge is modelled.', 'None.', 'inferred',
        'Tier mark open gap on the point; the register id is carried on the point (field `register`).', 'Whether the road crossed the run on a bridge, a culvert or a ford.', rids=('R12', 'R03')))
    out.append(E('EG-D16-10', 'Burial details and the burning of horse carcasses after 4 July: who did it and how is not retrieved',
        'evidence missing (burial details)',
        'structures/hospitals.json casualty_behaviours row "Burial details bury dead; horse carcasses burned with kerosene" (actors Details, from 4 July on) states tier "documented (burning, 3,000-5,000 horses and mules); open gap (details)" with basis HN-Storm: '
        'the burning is stated by one source, the details (who the burial parties were, how they worked, the order of the work) are an open gap. EG-0124 holds the burial returns of the corps (Meade\'s circular of 4 July), which were not found; this entry holds the details of the work.',
        'No source retrieved states the composition or the method of the burial details.', OWED,
        'The behaviour is listed in the hospital data with its tier; no burial detail is animated beyond the stated burning.', 'None.', 'inferred',
        'Tier mark open gap on the row; the register id is carried on the row (field `register`).', 'Burial work after the battle.', rids=('R12', 'R16')))
    out.append(E('EG-D16-11', 'Building data of the Henry Culp farm and of the poorhouse, Christ Lutheran Church and Wills house rows is an open gap',
        'evidence missing (building record)',
        'structures/structures.json holds two records whose building data the plan prints as an open gap: bld-henry-culp-farm (B.8.2 row "Henry Culp farm", description "Hill owned by Henry Culp", state "open gap") and '
        'bld-poorhouse-christ-lutheran-wills (B.8.2 row naming the Adams County poorhouse, Christ Lutheran Church and the Wills house; "No source retrieved": one printed row names three buildings, all cells n/a or an open gap). '
        'The record of bld-henry-culp-farm has no schedule row (DEC-CIN16-SCHED-5).',
        'The plan prints no state, damage or dimension for these buildings and none was retrieved for the record.', OWED,
        'The records keep tier open gap; no building is drawn from them.', 'None.', 'inferred',
        'Tier mark open gap on the record; the register id is carried on the record (field `register`).', 'Three of the buildings of the plan\'s B.8.2 table are not drawn.', rids=('R12', 'R03')))
    return out, led, d, p3


def kit_entries(root):
    k = read_json(root, 'docs/battle-theatre/kit/kit_specs.json')
    gt = {g['id']: g for g in k['pdf_open_items_G1_G21']}
    used = ['G1', 'G2', 'G5', 'G6', 'G7', 'G9', 'G10', 'G11', 'G15', 'G16']
    out = []
    for gid in used:
        g = gt[gid]
        aff = g['affected']
        out.append(E('EG-D16-KIT-' + gid, 'Kit gap %s (PDF B.6.13): %s' % (gid, g['open_item_printed']), 'evidence missing (kit)',
            'The plan (%s) lists as open: "%s". Source that would settle it, as printed: %s. Affected in kit/kit_specs.json (field pdf_open_items_G1_G21): open items %s; units %s; weapon assignments %s.' % (
                g['pdf_section'], g['open_item_printed'], g['source_that_would_settle_it_printed'], ', '.join(aff.get('open_items') or []) or 'none', ', '.join(aff.get('units') or []) or 'none', ', '.join(aff.get('assignments') or []) or 'none'),
            'The plan marks it open, and the kit table carries it as open: nothing in the kit data settles it.',
            'Where a unit has a not-found gap line in kit/evidence (type gap, result not_found) it records a search of the held texts for that (unit, field) pair (tools/bt/kit_gap_search2.py); this entry has no log of its own: the dated per-entry log (register/search_logs/EG-D16-KIT-%s.json) is owed. %s' % (gid, 'Status as printed in the table: ' + str(g['status']) + '.'),
            'The unit takes the default kit of its army and arm, marked by the tier of the field; the open part stays open.', 'None beyond the default.', 'plausible-procedural',
            'Tier mark open gap on the unit record\'s printed block; the register id is carried on it (field `register`).', 'Dress or equipment details of the units named.', rids=('R20', 'R03')))
    ib = [(o['id'], o['text']) for o in (k['open_items'] if isinstance(k['open_items'], list) else []) if o['id'].startswith('OPEN-IB-')]
    out.append(E('EG-D16-KIT-IB', 'Iron Brigade dress: leggings, hat condition and the 24th Michigan are open items with no PDF gap id',
        'evidence missing (kit)',
        'kit/kit_specs.json lists open items of the Iron Brigade (2nd, 6th, 7th Wisconsin, 19th Indiana, 24th Michigan) whose gap_ids are empty: %s. The units\' printed block says "hats and coats documented; leggings and 24th MI open; rest plausible-procedural".' % '; '.join('%s: %s' % x for x in ib),
        'The plan prints these as open and assigns no G id to them.',
        'Sources named on the open items: Wiki-IronBde, BGE-Dispatch, WisVets (secondary, one a lead). The dated log (register/search_logs/EG-D16-KIT-IB.json) is owed.',
        'The default kit of the Union infantry with the documented hat and coat; the open parts stay open.', 'None beyond the default.', 'plausible-procedural',
        'Tier mark open gap on the unit record\'s printed block; the register id is carried on it (field `register`).', 'The dress of five regiments.', rids=('R20', 'R03')))
    return out


def veg_entries(root):
    import importlib.util
    spec = importlib.util.spec_from_file_location('rfp', os.path.join(HERE, 'register_from_proposed.py'))
    rfp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rfp)
    out = []
    for p in sorted(glob.glob(os.path.join(root, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-world', 'proposed-register', 'ws-world-veg-G*.md'))):
        pid = os.path.basename(p)[:-3]
        gid = pid.split('-')[-1]
        h1, f, raw = rfp.parse(p)
        title = re.sub(r'^' + re.escape(pid) + r':\s*', '', h1)
        e = E('EG-VEG-' + gid, title, f.get('Category') or 'evidence missing', f['Description'], f.get('Why literal 100% is not possible or blocked') or '-', f.get('Evidence searched / action') or f.get('Evidence searched') or '-',
              f.get('Autonomous substitute applied') or '-', f.get('Strongest evidence-based reconstruction') or '-', rfp.tier_of(f.get('Confidence tier')), f.get('Product marking') or '-', rids=tuple(rfp.rids_of(f.get('Requirement IDs')) or ['R20']),
              owner_q=f.get('Owner decision requested') or '-', rec=f.get('Agent recommendation') or '-', competing=f.get('Competing values') or '-', impact=f.get('Visual and audio impact') or '-')
        e['proposed_id'] = pid
        e['proposed_file'] = 'horde/ws-world/proposed-register/' + pid + '.md'
        e['tier_as_stated'] = f.get('Confidence tier') or ''
        out.append(e)
    return out


def md(e):
    tier = e['tier'] + (' (proposal wording: %s; tier is the weakest named, never promoted)' % e['tier_as_stated'] if e.get('tier_as_stated') and e['tier_as_stated'] != e['tier'] else '')
    rows = [('ID', e['id'])]
    if e.get('proposed_id'):
        rows.append(('Proposed id (shard)', '%s (%s)' % (e['proposed_id'], e['proposed_file'])))
    rows += [('Requirement IDs', ', '.join(e['rids'])), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']), ('Evidence searched', e['searched']),
             ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', tier), ('Competing values', e['competing']), ('Product marking', e['marking']),
             ('Visual and audio impact', e['impact']), ('Review status', NOTE_REV), ('Owner decision requested', e['owner_q']), ('Agent recommendation', e['rec']), ('Status', e['status']),
             ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + ''.join('| %s | %s |\n' % r for r in rows)


def index_row(e):
    keep = ('id', 'proposed_id', 'status', 'proposed_file', 'title', 'rows', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec')
    r = {k: e[k] for k in keep}
    if r['proposed_id'] is None:
        del r['proposed_id'], r['proposed_file']
    return r


def c019_log(d):
    out = []
    ids = {'all local non-lead texts of the ledger': 'LEDGER-NONLEAD-LOCAL', 'JCCW-1865-C012 (Joint Committee volume)': 'JCCW-1865-C012', 'Greene papers, Geary letters, the Twelfth Corps journals, Walker 1870s': 'GREENE-GEARY-XII-PAPERS'}
    res = {'not_found': 'negative', 'not_read': 'unreachable', 'found': 'found'}
    for s in d['failed_searches']:
        sid = ids.get(s['where']) or ('NPS-TEXTS' if s['where'].startswith('NPS texts') else re.sub(r'[^A-Z0-9]+', '-', s['where'].upper())[:40])
        out.append({'source_id': sid, 'locator': s['where'] + ' (GOVERNANCE/conflicts/resolutions/C-019.json, failed_searches)', 'date_searched': s['at'], 'result': res[s['outcome']], 'note': s['query']})
    return out


def build(root):
    fixed, led, d019, p3 = fixed_entries(root)
    entries = fixed + kit_entries(root) + veg_entries(root)
    logs = {'EG-D16-04': c019_log(d019)}
    return entries, logs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--root', default=ROOT)
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    G = os.path.join(root, 'docs', 'battle-theatre', 'GOVERNANCE')
    entries, logs = build(root)
    idx_p = os.path.join(G, 'register_index.json')
    idx = json.load(open(idx_p, encoding='utf-8'))
    by = {e['id']: i for i, e in enumerate(idx)}
    changed = []
    for e in entries:
        row = index_row(e)
        if e['id'] in by:
            if idx[by[e['id']]] != row:
                idx[by[e['id']]] = row
                changed.append(e['id'] + ' (index)')
        else:
            idx.append(row)
            changed.append(e['id'] + ' (index)')
        p = os.path.join(G, 'register', e['id'] + '.md')
        want = md(e)
        if not os.path.exists(p) or open(p, encoding='utf-8', newline='').read() != want:
            changed.append(e['id'] + '.md')
            if not a.check:
                open(p, 'w', encoding='utf-8', newline='\n').write(want)
    for eid, rows in logs.items():
        p = os.path.join(G, 'register', 'search_logs', eid + '.json')
        want = json.dumps(rows, indent=1, ensure_ascii=False) + '\n'
        if not os.path.exists(p) or open(p, encoding='utf-8', newline='').read() != want:
            changed.append(eid + ' (search log)')
            if not a.check:
                open(p, 'w', encoding='utf-8', newline='\n').write(want)
    if any('(index)' in c for c in changed) and not a.check:
        open(idx_p, 'w', encoding='utf-8', newline='\n').write(json.dumps(idx, indent=1, ensure_ascii=False))
    print(('would change' if a.check else 'changed') if changed else 'current', len(changed), changed[:6], '...' if len(changed) > 6 else '')
    return 1 if (a.check and changed) else 0


if __name__ == '__main__':
    sys.exit(main())
