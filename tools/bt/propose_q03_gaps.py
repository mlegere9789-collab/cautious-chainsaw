"""Proposes one register entry per real record-gap or owner-decision class of the Q03 triage (tools/bt/q03_triage.py) that no open entry covers by its own words.

    python3 -I tools/bt/propose_q03_gaps.py

Output: GOVERNANCE/register/proposed/q03-triage/q03-<class>.md, the shape of the other proposals (integrate with register_from_proposed.py, then link_subreqs.py; the owner of the register decides).
Counts, unit ids and object ids are copied from the gate record GOVERNANCE/gate_results/Q03.json; each proposal states what the record lacks, never a value. A search log is NOT written here: a log
row (GATE-SPEC 1.4) records a search somebody made, and none was made for these entries, so each says `search log owed`. A flag entry (FLAG_*, DISPUTED_FLAGGED) is complete at link level L1
(owner question present), which is all the Q03.1 flag rule asks. Rewrites its own files; touches no entry of another owner."""
import collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import q03_triage as T

OUT = os.path.join(T.GOV, 'register', 'proposed', 'q03-triage')
IDS = lambda xs, n=40: ', '.join(sorted(xs)[:n]) + (' (and %d more)' % (len(xs) - n) if len(xs) > n else '')
SEARCH_OWED = ('No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the '
               'repository, not what a source says.')

# cause -> proposal id (the test wants every record or owner cause mapped; a product cause that leaves an open gap is mapped too)
MAP = collections.OrderedDict([
    ('flag-kepi-unregistered', 'q03-flag-kepi-private-purchase'),
    ('flag-badge-incomplete-record', 'q03-flag-badge-unresolved'),
    ('flag-140ny-incomplete-record', 'q03-disputed-140ny-dress'),
    ('flag-berdan-unregistered', 'q03-disputed-berdan-green-blue'),
    ('flag-rollup', None),
    ('turntable-audit-not-run', 'q03-turntable-audit-owed'),
    ('kit-validity-missing', 'q03-kit-validity-windows'),
    ('cavalry-badge-wrong-corps', 'q03-cavalry-badge-unsourced'),
    ('epilogue-no-manifest', 'q03-epilogue-dress-no-kit'),
    ('borough-mass-existence', 'q03-structures-borough-masses'),
    ('marker-existence-unestablished', 'q03-structures-markers-existence'),
    ('marker-no-schedule', 'q03-structures-no-schedule'),
    ('fence-existence-unestablished', 'q03-structures-fences-existence'),
    ('road-existence-unestablished', 'q03-structures-roads-no-record'),
    ('road-no-schedule', 'q03-structures-no-schedule'),
    ('building-no-schedule-row', 'q03-structures-no-schedule'),
    ('building-no-record', 'q03-structures-no-schedule'),
    ('later-building-outline', 'q03-later-building-footprints'),
    ('record-no-schedule-row', 'q03-structures-no-schedule'),
    ('record-existence-unstated', 'q03-structures-no-schedule'),
    ('hospital-no-use-window', 'q03-hospital-use-windows'),
    ('ground-is-modern', 'q03-ground-modern-landscape'),
    ('ground-audit-missing', 'q03-ground-modern-landscape'),
    ('vehicle-type-no-validity', 'q03-vehicle-validity'),
])
NOT_PROPOSED = {'star-count-constant'}      # a product defect closed in the code: no gap remains (the arrangement of the stars is plausible-procedural and already marked: TIERS F-STAR-COUNT)


def entry(eid, title, cat, desc, why, searched, subst, recon, tier, closed, ownerq, reqs, marking, competing='-'):
    return {'id': eid, 'title': title, 'rows': [('ID', eid), ('Requirement IDs', ', '.join(reqs)), ('Category', cat), ('Description', desc), ('Why literal 100% is not possible or blocked', why),
            ('Evidence searched', searched), ('Autonomous substitute applied', subst), ('Strongest evidence-based reconstruction', recon), ('Confidence tier', tier), ('Competing values', competing),
            ('Product marking', marking), ('How it would be closed', closed), ('Owner decision requested', ownerq),
            ('Status', 'open (proposed by tools/bt/propose_q03_gaps.py; not yet in register/); search log owed')]}


def collect(res):
    by = collections.defaultdict(list)
    for it in res['items']:
        if it['result'] in T.BAD:
            by[T.classify(it)].append(it)
    flags = {it['id'].rsplit('/', 1)[1]: it for it in res['items'] if '/Q03.1/flag/' in it['id']}
    return by, flags


def units_of(flags, code):
    it = flags.get(code)
    return sorted((it or {}).get('evidence', {}).get('units') or [])


def build(res):
    by, flags = collect(res)
    out = []
    A = out.append
    # ---------------------------------------------------------------- Q03.1 flags (the entries stay when the items pass)
    ku = units_of(flags, 'FLAG_KEPI_PRIVATE_PURCHASE')
    A(entry('q03-flag-kepi-private-purchase', 'Kepi worn by a Confederate cavalryman as a private purchase (validator flag FLAG_KEPI_PRIVATE_PURCHASE)', 'plausible-procedural exception (validator flag)',
        'The kit validator (B.6.15.4) allows a kepi on a Confederate enlisted man only as a flagged private-purchase exception and raises FLAG_KEPI_PRIVATE_PURCHASE. %d Confederate unit(s) carry it on the manifests the scene draws. Units: %s.' % (len(ku), IDS(ku)),
        'No source read for this entry states that Confederate cavalrymen of these units wore a kepi at Gettysburg; the exception is the PDF\'s own plausible-procedural allowance. EG-0016 is the general entry for Confederate dress below brigade and does not name the kepi.',
        SEARCH_OWED, 'Each affected manifest carries the flag; the figure card lists it (app/src/ui/card-sections.mjs reads the manifest flags). Nothing is hidden: the soldier is drawn with the flagged item and the card says it is a plausible-procedural exception.',
        'The kepi is a flagged, marked exception on a share of the men; no unit is shown with it as a documented fact.', 'plausible-procedural',
        'A source for Confederate cavalry headgear in the Gettysburg campaign (a dated description, a photograph caption, a return of clothing issued) that names the kepi, or the owner\'s decision to drop the exception.',
        'Whether the private-purchase kepi stays a flagged, marked exception on Confederate cavalry in the default view, or becomes a selectable variant only.', ['R10', 'R17'],
        'Glyph for plausible-procedural on the figure card with this id; the manifest flag FLAG_KEPI_PRIVATE_PURCHASE.'))
    bu = units_of(flags, 'FLAG_BADGE_UNRESOLVED')
    A(entry('q03-flag-badge-unresolved', 'Corps badge colour unresolved where the division is not printed (validator flag FLAG_BADGE_UNRESOLVED)', 'evidence missing (division badge colour not printed)',
        'The kit validator raises FLAG_BADGE_UNRESOLVED when the badge colour of a unit\'s division is not printed in the plan (B.6). %d Union unit(s) carry it. Units: %s. EG-0015 holds the earlier, general question (badge shapes from a forum-quoted table, weak; XII Corps star; cavalry sabers) and is kept.' % (len(bu), IDS(bu)),
        'The plan prints the badge shape per corps but not the colour of every division; Dyer, Bates and the NPS pages that could settle it were not read for this entry (EG-0015 says the same).',
        SEARCH_OWED, 'The badge is drawn in the colour the plan prints where it prints one; where it does not, the manifest carries the flag and the card names it. No colour is invented for a division the plan leaves open.',
        'The corps badge shape is drawn on a minority of the men (as the plan\'s positions say), the division colour only where printed; the rest is marked unresolved.', 'plausible-procedural',
        'Read the division badge colours from Dyer or the corps histories for each unit listed, then record them with their sources.',
        'Whether a division colour may be shown, marked inferred, where the plan prints none and no source has been read.', ['R10'],
        'The manifest flag FLAG_BADGE_UNRESOLVED and the card line; the tier glyph stays plausible-procedural.'))
    A(entry('q03-disputed-140ny-dress', '140th New York dress: regulation blue or Zouave (flag DISPUTED_FLAGGED, DISP-140NY-DRESS)', 'evidence conflicting (selectable scenario)',
        'The kit carries DISP-140NY-DRESS: the plan says regulation blue with the Zouave outfit issued in January 1864; a reading of the 146th NY history states Zouave dress from 3 June 1863 and has not been re-verified (EG-0009 holds the conflict; its owner question is "none", so it does not count as registered at L1 and is kept). Both variants are allowed and flagged on the units that carry the dispute.',
        'Neither primary source has been read for the 140th; the ws9 library pass found no dress statement for the 140th in the 146th NY text (EG-0009 history).',
        SEARCH_OWED, 'Both variants are carried as selectable scenarios and every manifest of the unit carries the flag DISPUTED_FLAGGED; the card names the dispute. No default is picked (Law cl.6).',
        'Each variant is shown with its own source; nothing is merged.', 'inferred',
        'A primary source (regimental history of the 140th NY, an Official Record, a clothing return) that states the dress of the regiment in June and July 1863.',
        'Which variant is the default view of the 140th New York (PENDING OWNER; the plan\'s recommended default is logged, not applied).', ['R10', 'R17'],
        'The scenario selector shows both variants; the card carries the dispute id.', competing='regulation blue (plan) against Zouave from 3 June 1863 (reading of the 146th NY history, unverified)'))
    A(entry('q03-disputed-berdan-green-blue', 'Berdan\'s Sharpshooters: green or modified blue uniform by the Gettysburg campaign (flag DISPUTED_FLAGGED, DISP-BERDAN-GREEN-BLUE)', 'evidence conflicting (selectable scenario)',
        'The kit carries DISP-BERDAN-GREEN-BLUE: sources that describe dark green dress (Smithsonian, History Net, American Rifleman) do not date their descriptions to 1863; Wikipedia says most men wore modified blue by the campaign. The plan\'s recommended default (mostly green with some blue replacement items) is logged as PENDING OWNER. No register entry named the dispute (EG-0301 is about rounds fired).',
        'The sources that describe the green uniform do not date it to 1863, and the claim of blue rests on a secondary source; no return of clothing of the 1st and 2nd U.S. Sharpshooters for June 1863 has been read.',
        SEARCH_OWED, 'Both variants are carried as selectable scenarios with the plan\'s share as a seeded parameter; every manifest carries DISPUTED_FLAGGED. No default is picked.',
        'Each variant shown with its own source; the green and blue shares are marked plausible-procedural.', 'inferred',
        'A dated clothing return or a regimental account of the 1st and 2nd U.S. Sharpshooters for the Gettysburg campaign.',
        'The default view of the Berdan uniform (PENDING OWNER; the plan\'s recommended default is logged).', ['R10', 'R17'],
        'The scenario selector shows both variants; the card carries the dispute id.', competing='green (Smithsonian, History Net, American Rifleman; undated) against modified blue (Wikipedia)'))
    # ---------------------------------------------------------------- Q03.1 turntable
    its = by.get('turntable-audit-not-run')
    if its:
        ev = its[0]['evidence']
        A(entry('q03-turntable-audit-owed', 'Q03.1 class 7: the turntable sample audit of soldiers against the unit spec image references was not run', 'owner-only act and missing input',
            'The gate asks for a seeded sample of soldiers rendered on a turntable and looked at against the unit spec image references (U-10). %d kit unit(s) exist; %d carry an image reference list; the frames have not been looked at by a person.' % (ev.get('kit_units', 0), ev.get('units_with_image_references', 0)),
            'Looking at saved frames is a person\'s act (U-10), and no kit unit carries image references to compare with.', SEARCH_OWED,
            'None: the item stays NOT-RUN. Nothing is claimed about the unseen frames.', 'The runner renders the sample headless with a seeded draw and saves the frames; the comparison needs the references.', 'plausible-procedural',
            'Image references for the kit units (photographs or period plates with their sources) and an owner or reviewer session that looks at the saved frames.',
            'Who looks at the saved frames, and which image references (with sources) the kit units are compared with.', ['R10', 'R17'],
            'The gate record states NOT-RUN; the figure card makes no claim of a visual audit.'))
    # ---------------------------------------------------------------- Q03.2 kit validity
    its = by.get('kit-validity-missing')
    if its:
        ev = its[0]['evidence']
        mem = (ev.get('members') or {}).get('members') or []
        kinds = collections.Counter(m['kind'] for m in mem)
        A(entry('q03-kit-validity-windows', 'K.9: kit items without valid_from and valid_to', 'evidence missing (dates of validity)',
            '%d of %d kit items (catalogue items, weapons, artillery pieces) carry no valid_from and valid_to; by kind: %s (the census lists the first %d members; the rest are in the stored set of the gate record). The one that states a date is the Spencer (valid_from 1863-07-03).' % (
                ev.get('without_validity', 0), ev.get('kit_items', 0), ', '.join('%s %d' % kv for kv in sorted(kinds.items())), len(mem)),
            'K.9 (p. 135) wants a valid_from and valid_to for every item so the build can reject an item outside July 1863. The sources the kit cites give production years for some weapons (for example the Springfield armory output from January 1861) but not a window of use by Union or Confederate units; a date is written only where a non-lead source supports exactly that claim (Law cl.4).',
            SEARCH_OWED, 'None applied: no date is guessed. The validator already reads valid_from, valid_to and only_on of spec entries, and the census stays FAIL until every item states its window.',
            'The strongest statement the repository supports is the item\'s kind and the army that used it; windows are written item by item as a source is read.', 'plausible-procedural',
            'For each item: a dated source (a manual edition, an Ordnance report, a clothing regulation, a patent or contract date with evidence of issue) giving the first and last date of use; recorded through tools/bt/build_kit_data.py with validity_source_keys and a tier.',
            'Whether an item whose window no source gives may carry an open window (valid_to open) marked plausible-procedural, or stays failing the census until a source is read.', ['R10', 'R17'],
            'The census item names the missing members; the kit card marks an item without a window.'))
    # DEC-DELEG-K6 dropped the unsourced crossed-sabers option from the default Union cavalry kit, so the gate record holds no item of this class any more; the source is still owed, so the entry stays open
    A(entry('q03-cavalry-badge-unsourced', 'The crossed-sabers Cavalry Corps badge in the default Union cavalry kit is unsourced and refused by the validator', 'evidence missing (badge not sourced)',
        'The kit item badge_CAV_crossed_sabers is labelled "UNSOURCED, memory only". It was offered to the default Union cavalry unit as a minority option and the validator refused it (WRONG_BADGE_CORPS: the default cavalry unit has no corps; two spec entries failed on 19 scene days). DEC-DELEG-K6 dropped the option from the default Union cavalry kit: no cavalry badge is drawn and the gate record holds %d item(s) of this class now.' % len(by.get('cavalry-badge-wrong-corps') or []),
        'No source read gives a Cavalry Corps badge for July 1863 (EG-0015 lists "cavalry sabers" among its open questions). A badge that is memory only cannot be shown as valid on a date (Law cl.4).',
        SEARCH_OWED, 'DEC-DELEG-K6: the unsourced option is dropped from the default Union cavalry kit (kit_src_union.py); the catalogue item stays as the record of the dropped option; the validator is not changed.', 'The default cavalry soldier is drawn without a badge until a Cavalry Corps badge of July 1863 is sourced.', 'plausible-procedural',
        'A source for a cavalry badge in 1863 (a General Order, Dyer, a surviving badge with its dating); only then may the option return to the kit.',
        'None open: the option is dropped (DEC-DELEG-K6); the owner may reverse that once a source is read.', ['R10', 'R17'],
        'No cavalry badge is drawn; the catalogue card marks the dropped item unsourced.'))
    its = by.get('epilogue-no-manifest')
    if its:
        A(entry('q03-epilogue-dress-no-kit', 'The epilogue (18 and 19 November 1863): no civilian dress class and no Lincoln record in the kit', 'evidence missing (no kit class)',
            '%d BLOCKED-INPUT item(s) of Q03.2: no manifest exists for the epilogue crowd or Lincoln on 18 and 19 November 1863; the kit holds no civilian dress class and no Lincoln record, and every figure the shell draws is dated before those days.' % len(its),
            'Civilian dress of the Pennsylvania crowd and the descriptions of Lincoln\'s dress and horse on the day have not been read; a figure cannot be shown valid on a date it has no kit for.',
            SEARCH_OWED, 'None: no epilogue figure is drawn from an invented kit.', 'A civilian class (men, women, boys, soldiers on duty at the cemetery) built from dated descriptions and photographs of the day, with Lincoln as a named individual.', 'plausible-procedural',
            'Dated sources for the dedication day (photographs of the crowd, eyewitness accounts) and a kit class for them recorded with evidence rows.',
            'Whether the epilogue figures are in scope of the current build, and if so which sources stand for the crowd.', ['R10', 'R17'],
            'The epilogue shows no people until the kit has them; the gap is listed in the Evidence-Gap Register.'))
    # ---------------------------------------------------------------- Q03.3 structures
    def ids_of(cause):
        return sorted({i['id'].rsplit('/', 1)[1] for i in by.get(cause, [])})
    if by.get('borough-mass-existence'):
        n = len(by['borough-mass-existence'])
        A(entry('q03-structures-borough-masses', 'Borough masses: existence in July 1863 is not established for the schematic town blocks', 'evidence missing (buildings not dated)',
            '%d borough mass object(s) (STR-BORO-MASS-nnn): the registry note says "Standing at the 1868-69 survey; most borough blocks were built up before 1863 but individual buildings are not dated" and the record notes say that buildings erected between July 1863 and 1869 cannot be separated from those of July 1863 using the plate alone. No record, so no schedule.' % n,
            'The only geometry is the extent of the building symbols of the 1868-69 plate (Warren); no source of 1863 or earlier has been read for the individual buildings.',
            SEARCH_OWED, 'The masses are drawn as schematic extents, marked as not buildings (groups `mass` in the inventory).', 'A schematic extrusion of the extent of the symbols with a large error and the tier inferred.', 'inferred',
            'Date each building from the Hopkins map of 1858, the 1863 newspapers and the Warren/Bachelder notes and link it to a record with a schedule; or replace the masses by dated buildings only where dated.',
            'Whether the town is drawn as a marked schematic mass until its buildings are dated, or only the dated buildings are drawn.', ['R02', 'R13'],
            'The mass is labelled schematic on the object card.'))
    if by.get('marker-existence-unestablished'):
        A(entry('q03-structures-markers-existence', 'Markers whose existence in July 1863 is not established (machine detection, reviewed symbols, unknown fate)', 'evidence missing (existence undated)',
            '%d marker object(s): points from the plate symbols or review whose registry note does not state that they stood in July 1863 (machine detection on the 1868-69 plate not reviewed, "probable" but not independently dated, unknown fate) and which no schedule names.' % len(by['marker-existence-unestablished']),
            'A plate symbol of 1868-69 does not say what stood in July 1863; no 1863-or-earlier source is linked.', SEARCH_OWED, 'Each is drawn as a labelled marker, not a building.', 'A labelled point with its confidence.', 'inferred',
            'Date each from a source of 1863 or earlier, or remove the marker from the drawn set with a listed reason.', 'Whether a marker whose existence is only probable is drawn as marked inferred or not drawn.', ['R02', 'R13'], 'The marker card says existence is not established.'))
    if by.get('fence-existence-unestablished'):
        A(entry('q03-structures-fences-existence', 'Fence lines drawn on the modern fence line: the 1863 fence type is not read from the sheet', 'evidence missing (1863 type and existence)',
            '%d fence line(s): the geometry is the modern line (NPS fence); the period sheet confirms a drawn fence at the place but the fence type of 1863 is not read from it, and the line is linked to no record.' % len(by['fence-existence-unestablished']),
            'The period sheet shows that a fence stood; it does not give the type; no 1863 profile is taken from modern rebuilt walls (standing rule).', SEARCH_OWED, 'The line is drawn with the style the sheet allows (rail), marked inferred.', 'A rail-fence line along the confirmed place.', 'inferred',
            'A dated description of each fence (Gettysburg Discovery accounts, claims, Warren notes) giving type and state.', 'Whether an unlinked fence line is drawn with the default rail style, marked inferred.', ['R02', 'R13'], 'The line is marked inferred on the object card.'))
    if by.get('road-existence-unestablished'):
        A(entry('q03-structures-roads-no-record', 'Roads and lanes without a statement that they stood in July 1863', 'evidence missing (no record)',
            '%d road or lane object(s) catalogued with no statement of July 1863 existence and no structures.json record, so no schedule.' % len(by['road-existence-unestablished']),
            'The catalogue gives the line from a plate or map; the record that would say the road existed in 1863 is not linked.', SEARCH_OWED, 'Drawn as ground ribbons with their surface tier.', 'The ribbon with the catalogue tier.', 'inferred',
            'A record per road with a dated source (Warren, Bachelder, the 1858 map) and a schedule row or a statement of standing throughout.', 'Whether a road with only a map line is drawn as inferred.', ['R02', 'R13'], 'The tier shows on the object card.'))
    nos = ['marker-no-schedule', 'road-no-schedule', 'building-no-schedule-row', 'building-no-record', 'record-no-schedule-row', 'record-existence-unstated']
    if any(by.get(c) for c in nos):
        cnt = {c: len(by.get(c, [])) for c in nos}
        A(entry('q03-structures-no-schedule', 'Pre-existing structures with no printed state schedule (B.8.7 prints rows only for the transitions)', 'owner decision (reading of the schedule requirement)',
            'Q03.3 asks for a state schedule for every drawn building, fence, wall, work, road, bridge and hospital. Items whose existence is stated but which no row of state_schedule.json names: %s. The plan (B.8.7) prints rows for transitions only, and "initial state unspecified in B.8.7" is what the engine answers for the rest.' % ', '.join('%s %d' % kv for kv in cnt.items() if kv[1]),
            'A schedule row for an object the plan leaves out would be new content; a pre-existing building with no printed transition could be read as standing throughout (a single state), but the plan does not say so.',
            SEARCH_OWED, 'The engine answers "no scheduled state, initial state unspecified in B.8.7"; the object is drawn in its standing state and the card says the state is unscheduled.', 'Standing throughout from the first frame, no construction (a pre-existing feature is never given one).', 'inferred',
            'An owner decision on the reading, then rows (or a single-state convention) added through tools/bt/structures_data_schedule.py; records for the unlinked buildings from their sources (built year and source).',
            'May a pre-existing building with no printed transition be scheduled as standing throughout, marked inferred? Or must each such object wait for a dated source?', ['R02', 'R13'],
            'The card says the state is unscheduled.'))
    if by.get('hospital-no-use-window'):
        hs = sorted({i['id'].rsplit('/', 1)[1] for i in by['hospital-no-use-window']})
        A(entry('q03-hospital-use-windows', 'Hospital sites without a setup or a closing time', 'evidence missing (use interval)',
            '%d hospital site(s) with no setup window or no closing window in hospitals.json: %s.' % (len(hs), IDS(hs)),
            'The record prints a place and a day but not when the site set up or closed; the medical sources have not been read for those times.', SEARCH_OWED, 'The site is shown only where the record states a window; the open end is marked.', 'An open interval marked plausible-procedural.', 'plausible-procedural',
            'Set-up and closing times from the medical records and the hospital reports of the Corps medical directors.', 'Whether an open end may be drawn to a stated bound (for example the last printed day) marked plausible-procedural.', ['R08', 'R13'], 'The hospital card marks the open end.'))
    inv = os.path.join(T.ROOT, 'docs', 'battle-theatre', 'app', 'data', 'structures3d-inventory.json')       # the gap stays after the product fix: the inventory lists what is not drawn
    later = sorted(r['id'] for r in (json.load(open(inv, encoding='utf-8')).get('features') or []) if r.get('group') == 'later building') if os.path.isfile(inv) else []
    later = sorted(set(later) | {i['id'].rsplit('/', 1)[1] for i in by.get('later-building-outline', [])})
    if later:
        A(entry('q03-later-building-footprints', 'The 1863 footprints of the Spangler barn and the Presbyterian Church (Baltimore Street) are not documented', 'evidence missing (no 1863 footprint)',
            'The registry holds only the outline of a later building for these two (the barn of 1935 on the old foundation; the church rebuilt after the battle). The product no longer draws the later outline as the 1863 structure (app/tools/build-structures3d.mjs; group `later building` in the inventory); the 1863 structure is therefore a marked gap. Objects: %s.' % IDS(later),
            'The record says the barn stood on the old foundation (NPS) and the church site dates from 1842; the 1863 dimensions and outline are not documented.', SEARCH_OWED,
            'The record and its schedule are kept (the Spangler farm hospital and the church hospital stay in the schedule); no footprint is drawn.', 'A labelled point at the site would be the strongest drawn statement; it is not drawn yet.', 'plausible-procedural',
            'HABS drawings or 1863 descriptions that give the 1863 footprint.', 'Whether a labelled site marker is drawn at each while the footprint is unknown.', ['R02', 'R13'], 'The inventory lists the object as a gap with its reason.'))
    # ---------------------------------------------------------------- Q03.4 ground
    if by.get('ground-is-modern') or by.get('ground-audit-missing'):
        A(entry('q03-ground-modern-landscape', 'The ground is the modern landscape (2022 aerial photograph, 2017 lidar bare earth), with no ground audit', 'physics against record (the ground of 1863 is not recorded as a raster)',
            'Q03.4(b) asks for an audit that classifies the terrain and aerial layers and records every modern feature removed, painted out or replaced by the 1863 reconstruction layer (G.3, p. 134); a disclosure that the ground is the modern landscape is not a pass (A-33, X-11). The product states the ground is modern (app/src/config.mjs GROUND_NOTE); the audit file GOVERNANCE/ground_audit/audit.json does not exist.',
            'No 1863 aerial exists; the 1863 ground must be reconstructed from the period maps (Warren 1868-69, Bachelder) and the 1863 vegetation and roads layers, and every modern feature of the aerial and the terrain classified and corrected with a record.',
            SEARCH_OWED, 'The ground note discloses that the ground is modern, and the 1863 structures, roads and fences are drawn on it from the 1863 layers.', 'The terrain with its modern features classified and corrected layer by layer (the terrain workstream).', 'plausible-procedural',
            'The terrain workstream produces the audit (contract: requests/bt-gates-q03-ground-audit-contract.md) and the corrected layers; the audit is then the gate input.',
            'Whether the correction of the aerial (painting out modern roads, parking and buildings) is in scope and by which method.', ['R02', 'R12'], 'The ground note stays on screen until the audit passes.'))
    # ---------------------------------------------------------------- Q03.7 vehicles
    if by.get('vehicle-type-no-validity'):
        ks = sorted({i['id'].split('/')[3] for i in by['vehicle-type-no-validity']})
        A(entry('q03-vehicle-validity', 'Artillery train vehicles: no valid_from, valid_to or army on the type records', 'evidence missing (validity of the vehicle types)',
            '%d Q03.7 item(s): the train draws %s for both armies; those type records of app/data/artillery-train.json carry no valid_from, valid_to or army. The limber and caisson were given their window and army by DEC-DELEG-K6 (valid_from 1860-03-06, the date the Union Instruction for Field Artillery was approved, documented; valid_to open, plausible-procedural; Confederate use inferred) and pass; the battery wagon and forge rest on forum quotes (weak), no non-lead source has been read, so no window is written.' % (len(by['vehicle-type-no-validity']), ', '.join(ks)),
            'The approval date of the manual shows the limber and caisson types were in the Union\'s book from 1860 but states no last date of use and nothing about the Confederate army; no source read gives the battery wagon or forge types, nor any Confederate vehicle source.',
            SEARCH_OWED, 'DEC-DELEG-K6: limber and caisson carry valid_from (documented), an open end marked plausible-procedural and army union (documented) plus confederate (inferred). The battery wagon and forge get no window without a source.', 'The battery wagon and forge are drawn from the manual\'s rules, marked inferred; the army is not stated.', 'inferred',
            'A non-lead source for the battery wagon and forge (the Ordnance Manual of the United States, or equivalent) and an ordnance source of the Confederate States for the Confederate vehicles.',
            'Open only for the battery wagon, the forge and a Confederate source: the Union-only type may be drawn for the Confederate army, marked inferred (DEC-DELEG-K6).', ['R04', 'R17'],
            'The vehicle type is marked inferred on the battery card.'))
    return out


def main(argv=None):
    res = T.load(T.RESULT)
    es = build(res)
    os.makedirs(OUT, exist_ok=True)
    for fn in os.listdir(OUT):
        if fn.startswith('q03-') and fn.endswith('.md'):
            os.remove(os.path.join(OUT, fn))
    for e in es:
        with open(os.path.join(OUT, e['id'] + '.md'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + ''.join('| %s | %s |\n' % (k, str(v).replace('|', '/').replace('\n', ' ')) for k, v in e['rows']))
    print('q03 proposals written', len(es))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
