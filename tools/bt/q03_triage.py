"""Classifies every FAIL, BLOCKED-INPUT and NOT-RUN item of gate Q03 (anachronism) by sub-gate and cause and writes horde/Q03-TRIAGE.md.

    python3 -I tools/bt/q03_triage.py --snapshot-before   # first: store the tallies of the record as it is now as the "before" column
    python3 -I tools/bt/q03_triage.py                     # then: the table of the record now against the stored "before"

Reads GOVERNANCE/gate_results/Q03.json only. Deterministic, no clock, nothing guessed: an item that no class matches is `unclassified` (the test wants zero). Nothing is lowered: a class that is
a record gap or an owner decision stays FAIL / BLOCKED-INPUT / NOT-RUN, has a register proposal (tools/bt/propose_q03_gaps.py, integrated by register_from_proposed.py) and a request in
GOVERNANCE/horde/requests/; a class that was a product defect is listed with the product change that closed it."""
import argparse, collections, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GOV = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
RESULT = os.path.join(GOV, 'gate_results', 'Q03.json')
BEFORE = os.path.join(GOV, 'horde', 'q03-triage-before.json')
OUT = os.path.join(GOV, 'horde', 'Q03-TRIAGE.md')
BAD = ('FAIL', 'BLOCKED-INPUT', 'NOT-RUN')

# cause -> (kind, meaning, what was done or what is owed)
#   kind: product (a product defect the repository's own evidence settles), record (a record gap: register entry and research), owner (an owner decision or owner-only act)
CAUSE = collections.OrderedDict([
    # ---- Q03.1 (the kit validator and its flags)
    ('flag-kepi-unregistered', ('record', 'FLAG_KEPI_PRIVATE_PURCHASE: the validator flags a kepi worn by Confederate cavalry as a private purchase (B.6.15.4, plausible-procedural); a flag is acceptable only with an open, complete register entry that names it, and none did.',
        'register entry q03-flag-kepi-private-purchase (proposal), mapped in gates/q03_flags.json; the flag stays marked on the manifest and the card. Research owed: a Confederate cavalry source for the kepi')),
    ('flag-badge-incomplete-record', ('record', 'FLAG_BADGE_UNRESOLVED: the register entry the flag maps to (EG-0015) lacks the substitute and the owner question, so it does not count as registered (L1).',
        'register entry q03-flag-badge-unresolved (proposal) with the substitute and the owner question; EG-0015 is the earlier, thinner entry and is kept. Research owed: Dyer, Bates, NPS badge sources')),
    ('flag-140ny-incomplete-record', ('record', 'DISPUTED_FLAGGED, DISP-140NY-DRESS: EG-0009 names the dispute but has no owner question.',
        'register entry q03-disputed-140ny-dress (proposal) with the owner question; EG-0009 is kept. Owner decision: which dress is the default view of the 140th NY (PENDING OWNER)')),
    ('flag-berdan-unregistered', ('record', 'DISPUTED_FLAGGED, DISP-BERDAN-GREEN-BLUE: no register entry names the Berdan Sharpshooters\' green or blue uniform dispute.',
        'register entry q03-disputed-berdan-green-blue (proposal). Owner decision: the default view (PENDING OWNER)')),
    ('flag-rollup', ('record', 'The flag-class roll-up of a flag whose per-unit items fail (one item per flag class).', 'closes with the per-unit items of its class')),
    ('turntable-audit-not-run', ('owner', 'Q03.1 class 7: the seeded turntable sample audit of soldiers against the unit spec image references was not run: no kit unit carries an image reference list, and a person must look at the saved frames (U-10).',
        'owner act (looking at frames) and kit data (image references) owed: request bt-q03-turntable-audit-and-ground.md; register entry q03-turntable-audit-owed (proposal)')),
    # ---- Q03.2 (kit items valid on each scene date)
    ('star-count-constant', ('product', 'The national colour drew 34 stars on every day; the statute gives 35 from 4 July 1863 (West Virginia).',
        'product defect fixed in app/src/figures3d/flags.mjs: starsOn(dateISO) = unionStarsOn, flagPattern takes { date } and draws that many stars (35 arranged 5 x 7, plausible-procedural). Test: tests/figures3d-evidence.test.mjs')),
    ('kit-validity-missing', ('record', 'K.9: 248 of 249 kit items (items, weapons, artillery pieces) carry no valid_from and valid_to; a validity the data does not state cannot be shown to include a scene date.',
        'research owed for every item (a non-lead source for each window; none is invented): register entry q03-kit-validity-windows (proposal), request bt-q03-kit-validity-and-vehicles.md. The census stays FAIL')),
    ('cavalry-badge-wrong-corps', ('record', 'CLOSED IN THE CODE (DEC-DELEG-K6): the crossed-sabers badge ("UNSOURCED, memory only") was dropped from the default Union cavalry kit, so the validator no longer meets it; any item that reappears is still a record gap (the validator refuses WRONG_BADGE_CORPS).',
        'research owed (a source for a Cavalry Corps badge in July 1863, then the option may return): register entry q03-cavalry-badge-unsourced stays open for that source. The validator is not changed')),
    ('epilogue-no-manifest', ('record', 'No manifest exists for the epilogue crowd or Lincoln on 18 and 19 November 1863: the kit has no civilian dress class and no Lincoln record.',
        'new kit content with evidence owed (civilian dress and Lincoln, from sources): register entry q03-epilogue-dress-no-kit (proposal), request bt-q03-kit-validity-and-vehicles.md')),
    # ---- Q03.3 (structures)
    ('borough-mass-existence', ('record', 'A borough mass (schematic extent of the 1868-69 building symbols): existence in July 1863 is not established (the plate cannot separate buildings erected between July 1863 and 1869) and it has no schedule.',
        'research owed: date each building from sources of 1863 or earlier (Hopkins 1858, 1863 newspapers) or an owner decision to draw the town as a marked schematic; register entry q03-structures-borough-masses (proposal)')),
    ('marker-existence-unestablished', ('record', 'A marker (a point from a plate symbol or review) whose existence in July 1863 is not established by the registry (machine detection, reviewed symbol, unknown fate) and which has no schedule.',
        'research owed per marker; register entry q03-structures-markers-existence (proposal)')),
    ('marker-no-schedule', ('record', 'A marker whose existence is stated but which has no state schedule row (the plan prints no scheduled state for it).',
        'the schedule is PDF B.8.7 (printed rows); a row for an unscheduled object is new content: owner decision on the reading of "state schedule" for unscheduled objects (request), register entry q03-structures-no-schedule (proposal)')),
    ('fence-existence-unestablished', ('record', 'A fence line whose 1863 type is not read from the sheet (the geometry is the modern line) and which has no schedule.',
        'research owed (period fence type per line); register entry q03-structures-fences-existence (proposal)')),
    ('road-existence-unestablished', ('record', 'A road or lane catalogued without a statement that it stood in July 1863 and without a record or schedule.',
        'research owed; register entry q03-structures-roads-no-record (proposal)')),
    ('road-no-schedule', ('record', 'A road whose existence is stated but which has no state schedule row.', 'owner decision on unscheduled objects (request), register entry q03-structures-no-schedule (proposal)')),
    ('building-no-schedule-row', ('record', 'A drawn pre-existing building linked to a record that no schedule row names (the plan prints no state for it; initial state unspecified in B.8.7).',
        'owner decision: whether a pre-existing building with no printed transition is read as standing throughout (request), register entry q03-structures-no-schedule (proposal)')),
    ('building-no-record', ('record', 'A drawn pre-existing building with no structures.json record, so no schedule can name it.',
        'a structures.json record owed (built year and source) and the owner decision above; register entry q03-structures-no-schedule (proposal)')),
    ('later-building-outline', ('product', 'A drawn building whose only geometry is the outline of a later building (the barn of 1935 on the old foundation; the church rebuilt after 1863).',
        'product defect fixed in app/tools/build-structures3d.mjs: such a footprint is not drawn and is listed as a marked gap (group `later building`) with the record and its schedule kept; the 1863 footprint is not invented. Test: tests/structures3d.test.mjs')),
    ('record-no-schedule-row', ('record', 'A fence, road or building record (drawn or not) that no row of state_schedule.json names.', 'as building-no-schedule-row: owner decision on unscheduled objects; register entry q03-structures-no-schedule (proposal)')),
    ('record-existence-unstated', ('record', 'A railroad record that does not say the structure existed before the battle.', 'research owed; register entry q03-structures-no-schedule (proposal)')),
    ('hospital-no-use-window', ('record', 'A hospital site whose use interval has no start or no end in hospitals.json.', 'research owed (setup and closing times from the medical sources); register entry q03-hospital-use-windows (proposal)')),
    # ---- Q03.4 (modern objects, the ground)
    ('ground-is-modern', ('owner', 'The product states that its ground is the modern landscape (2022 aerial, 2017 lidar bare earth); a disclosure is not a pass.',
        'terrain workstream plus owner decisions: request bt-q03-turntable-audit-and-ground.md (the ground audit contract is bt-gates-q03-ground-audit-contract.md); register entry q03-ground-modern-landscape (proposal)')),
    ('ground-audit-missing', ('owner', 'The ground audit file (GOVERNANCE/ground_audit/audit.json) that classifies the terrain and aerial layers does not exist.', 'as ground-is-modern; the contract is in requests/bt-gates-q03-ground-audit-contract.md')),
    # ---- Q03.7 (vehicles)
    ('vehicle-type-no-validity', ('record', 'The battery wagon and the forge carry no valid_from, valid_to or army (limber and caisson were given their windows by DEC-DELEG-K6 from the printed manual); the wagon and forge rest on forum quotes only.',
        'research owed: a non-lead source for the battery wagon and the forge (the printed manual FIELDART-1863 is the source of the limber and caisson only); no window is written without a source. Register entry q03-vehicle-validity (proposal) stays open for these two types and for a Confederate source')),
    ('unclassified', ('-', 'No class matches: add one.', '-')),
])


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def classify(it):
    """The cause of one non-passing item of the Q03 record."""
    c, r, ev = it['check'], it.get('reason') or '', it.get('evidence') or {}
    parts = it['id'].split('/')
    sub = parts[2] if len(parts) > 2 else ''
    if c == 'Q03.1':
        if sub == 'class7-turntable-audit':
            return 'turntable-audit-not-run'
        if sub == 'flag':
            return 'flag-rollup'
        if 'no register entry names this flag class' in r:
            return 'flag-berdan-unregistered' if 'DISP-BERDAN' in r or 'DISPUTED_FLAGGED' in r else 'flag-kepi-unregistered' if 'KEPI' in r else 'unclassified'
        if 'the record is incomplete' in r:
            return 'flag-140ny-incomplete-record' if 'EG-0009' in r else 'flag-badge-incomplete-record' if 'EG-0015' in r or 'BADGE' in r else 'unclassified'
        return 'unclassified'
    if c == 'Q03.2':
        if sub == 'validity-census':
            return 'kit-validity-missing'
        if sub == 'stars':
            return 'star-count-constant'
        if sub == 'date':
            if it['result'] == 'BLOCKED-INPUT' and 'epilogue' in r:
                return 'epilogue-no-manifest'
            fails = ev.get('first_entry_failures') or []
            if fails and all('badge_CAV_crossed_sabers' in x and 'WRONG_BADGE_CORPS' in x for x in fails) and ev.get('entries_failing') == len(fails):
                return 'cavalry-badge-wrong-corps'
        return 'unclassified'
    if c == 'Q03.3':
        failing = {k for k, v in (ev.get('checks') or {}).items() if not v}
        cls = ev.get('class')
        if sub == 'object':
            has_rec = bool(ev.get('record'))
            if failing == {'start'}:
                return 'later-building-outline' if cls == 'buildings' else 'unclassified'
            if cls == 'masses' and failing == {'schedule', 'start'}:
                return 'borough-mass-existence'
            if cls == 'markers':
                return 'marker-existence-unestablished' if failing == {'schedule', 'start'} else 'marker-no-schedule' if failing == {'schedule'} else 'unclassified'
            if cls == 'fences' and failing == {'schedule', 'start'}:
                return 'fence-existence-unestablished'
            if cls == 'roads':
                return 'road-existence-unestablished' if failing == {'schedule', 'start'} else 'road-no-schedule' if failing == {'schedule'} else 'unclassified'
            if cls == 'buildings' and failing == {'schedule'}:
                return 'building-no-schedule-row' if has_rec else 'building-no-record'
            return 'unclassified'
        if sub == 'record':
            if 'no setup window' in r or 'no closing window' in r:
                return 'hospital-no-use-window'
            if 'no state schedule' in r:
                return 'record-no-schedule-row'
            if 'does not say the structure existed' in r:
                return 'record-existence-unstated'
        return 'unclassified'
    if c == 'Q03.4':
        if sub == 'ground-disclosure':
            return 'ground-is-modern'
        if sub == 'ground-audit':
            return 'ground-audit-missing'
        if sub == 'registry' and (parts[3:4] == ['buildings']):
            return 'later-building-outline'
        return 'unclassified'
    if c == 'Q03.7':
        return 'vehicle-type-no-validity' if 'valid_from and valid_to' in r or 'which army' in r else 'unclassified'
    return 'unclassified'


def tally(res):
    rows = collections.OrderedDict()
    for it in res['items']:
        if it['result'] in BAD:
            k = '%s|%s|%s' % (it['check'], it['result'], classify(it))
            rows[k] = rows.get(k, 0) + 1
    return rows


def snapshot():
    res = load(RESULT)
    return {'run_id': res['run_id'], 'counts': res['counts'], 'rows': tally(res)}


def fmt_counts(c):
    return ', '.join('%s %d' % kv for kv in sorted(c.items()) if kv[1])


def render(now, before):
    L = ['# Q03 triage: every FAIL, BLOCKED-INPUT and NOT-RUN item by sub-gate and cause', '',
         'Generated by `python3 -I tools/bt/q03_triage.py` from `GOVERNANCE/gate_results/Q03.json`; deterministic, no clock. The "before" column is the stored tally of the record before the product fixes of this task '
         '(`horde/q03-triage-before.json`). Nothing was lowered: no check, threshold or gate file was changed; a class that is a record gap or an owner decision stays failing, has a register proposal '
         '(`register/proposed/q03-triage/`, from `tools/bt/propose_q03_gaps.py`) and a request under `horde/requests/`.', '',
         'Kinds: **product** = a product defect that the repository\'s own evidence settles (fixed through the builder or code that owns it, with a test); **record** = a record gap (research and a register entry); '
         '**owner** = an owner decision or an owner-only act.', '',
         'Counts before (`%s`): %s.' % (before['run_id'] if before else '-', fmt_counts(before['counts']) if before else '-'),
         'Counts now (`%s`): %s.' % (now['run_id'], fmt_counts(now['counts'])), '',
         '## By sub-gate, result and cause', '', '| sub-gate | result | cause | before | now |', '|---|---|---|---|---|']
    order = list(CAUSE)
    keys = {tuple(k.split('|')) for k in now['rows']} | {tuple(k.split('|')) for k in (before or {}).get('rows', {})}
    for chk, res, cause in sorted(keys, key=lambda k: (k[0], k[1], order.index(k[2]))):
        key = '|'.join((chk, res, cause))
        L.append('| %s | %s | `%s` | %s | %d |' % (chk, res, cause, (before['rows'].get(key, 0) if before else '-'), now['rows'].get(key, 0)))
    L += ['', '## By cause', '', '| cause | kind | before | now | what it is | what was done or what is owed |', '|---|---|---|---|---|---|']
    tot_b = tot_a = 0
    for cause, (kind, meaning, fix) in CAUSE.items():
        a = sum(v for k, v in now['rows'].items() if k.split('|')[2] == cause)
        bb = sum(v for k, v in ((before or {}).get('rows', {})).items() if k.split('|')[2] == cause)
        tot_a += a
        tot_b += bb
        if a or bb:
            L.append('| `%s` | %s | %d | %d | %s | %s |' % (cause, kind, bb, a, meaning.replace('|', '/'), fix.replace('|', '/')))
    L.append('| **total** | | **%d** | **%d** | | |' % (tot_b, tot_a))
    by_kind = collections.OrderedDict((k, [0, 0]) for k in ('product', 'record', 'owner'))
    for cause, (kind, _, _) in CAUSE.items():
        if kind in by_kind:
            by_kind[kind][0] += sum(v for k, v in ((before or {}).get('rows', {})).items() if k.split('|')[2] == cause)
            by_kind[kind][1] += sum(v for k, v in now['rows'].items() if k.split('|')[2] == cause)
    L += ['', '## By kind', '', '| kind | before | now |', '|---|---|---|'] + ['| %s | %d | %d |' % (k, v[0], v[1]) for k, v in by_kind.items()]
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--snapshot-before', action='store_true', help='store the tallies of the record as it is now as the before column, then stop')
    ap.add_argument('--out', default=OUT)
    a = ap.parse_args(argv)
    if a.snapshot_before:
        with open(BEFORE, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(snapshot(), f, indent=1, sort_keys=True)
            f.write('\n')
        print('before snapshot written:', BEFORE)
        return 0
    now = snapshot()
    before = load(BEFORE) if os.path.isfile(BEFORE) else None
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(render(now, before))
    un = sum(v for k, v in now['rows'].items() if k.split('|')[2] == 'unclassified')
    print('triage written: %s; unclassified %d' % (a.out, un))
    return 0 if un == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
