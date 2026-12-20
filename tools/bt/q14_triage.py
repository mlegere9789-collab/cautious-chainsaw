"""Classifies every FAIL, BLOCKED-INPUT and NOT-RUN item of gate Q14 (ordnance: guns per battery, ammunition, drill) by sub-gate and cause and writes horde/Q14-TRIAGE.md.

    python3 -I tools/bt/q14_triage.py --snapshot-before   # first: store the tallies of the record as it was before the fixes as the "before" column
    python3 -I tools/bt/q14_triage.py                     # then: the table of the record now against the stored "before"

Reads GOVERNANCE/gate_results/Q14.json and kit/verified_batteries.json (read only: the status of a battery row and the rows of its `formations` block). Deterministic, no clock, nothing guessed:
an item that no class matches is `unclassified` (the test wants zero). Nothing is lowered: a class that is a record gap or an owner decision stays FAIL / BLOCKED-INPUT / NOT-RUN, has a register
proposal (tools/bt/propose_q14_gaps.py, integrated by register_from_proposed.py) and a request under GOVERNANCE/horde/requests/; a product class is listed with the change that closed it."""
import argparse, collections, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
GOV = os.path.join(BT, 'GOVERNANCE')
RESULT = os.path.join(GOV, 'gate_results', 'Q14.json')
VB = os.path.join(BT, 'kit', 'verified_batteries.json')
BEFORE = os.path.join(GOV, 'horde', 'q14-triage-before.json')
OUT = os.path.join(GOV, 'horde', 'Q14-TRIAGE.md')
BAD = ('FAIL', 'BLOCKED-INPUT', 'NOT-RUN')

# cause -> (kind, meaning, what was done or what is owed)
#   kind: product (a defect of the product or of the gate reader that the repository's own evidence settles), record (a record gap: register entry and research), owner (an owner decision)
CAUSE = collections.OrderedDict([
    # ---- Q14.1 (weapons table)
    ('weapon-row-gap-or-placeholder', ('record', 'A weapon the FX catalogue can fire (or a drawn battery names) has a weapons-table row that is a gap (tier gap, gap id G17/G13/G1/G2) or a placeholder: the product fires something the table cannot source.',
        'kit data (kit/weapons.json is built by build_kit_data.py from the kit_*.py modules and the evidence overrides; not edited here): register entry q14-weapons-gap-rows (proposal), request bt-q14-kit-weapons-table.md. Research owed per weapon: a non-lead source and a date window')),
    ('weapon-row-gap-and-unsupported-tier', ('record', 'As above, and the row also says `documented` although its only sources are society sites, Wikipedia or the plan\'s own list and no manual item confirms it (claim support not verified).',
        'same entry (q14-weapons-gap-rows) and request: either read a non-lead source for the claim or show the tier the evidence carries (CLAUDE.md Law 4); not changed in the kit table here')),
    ('documented-tier-no-claim-support', ('record', 'A weapons-table row says `documented` but names no manual item that confirms it and its sources are Wikipedia, society sites or the plan\'s source list (`claim_support_verified` false): a tier above its evidence.',
        'register entry q14-weapons-documented-tier-unsupported (proposal), request bt-q14-kit-weapons-table.md: the kit pipeline owner reads a non-lead source per row or shows the tier the evidence carries. The gate is not lowered')),
    ('weapon-conflict-one-position', ('record', 'A source conflict of a weapon row is carried with one position only (CONF-JAMES-MATERIAL, CONF-SPENCER-RATE): a range needs two.',
        'register entry q14-weapons-conflict-one-position (proposal): the second position needs a source; none is invented')),
    # ---- Q14.2 / Q14.3 (ranges, ammunition by band)
    ('per-elevation-table-gap', ('record', 'The product draws a piece (10-pdr Parrott, 20-pdr Parrott, 3-inch ordnance rifle, 14-pdr James, 24-pdr howitzer) for which no per-elevation range table is documented (the plan\'s W.1 gap) and no register entry names that gap at link level L3.',
        'register entry q14-per-elevation-tables (proposal): the manuals read for this project (Instruction for Field Artillery, the ordnance tables) print no per-elevation table for these pieces. The search log lists only searches that were run')),
    ('no-projectile-events', ('owner', 'No fire plan of the crowd driver carries a target, a round or a range, so the shell emits no projectile event whose range or round the gate could check (empty domain).',
        'owner decision on scope (request bt-q14-targets-and-per-date-guns.md): shots with targets need documented targets (opposing positions, the battery the shot is aimed at) and a documented round per range band; none is invented')),
    # ---- Q14.4 (rates)
    ('rifle-rate-over-lead-ceiling', ('product', 'A rifle-musket figure of a fire plan fires four shots inside a 60-second window although the product\'s own declared cycle is 20 to 30 s a round (2 to 3 a minute): the pace spread and the jitter let single intervals fall under 20 s.',
        'product defect fixed in app/src/anim3d/fire-plan.mjs: for a muzzle-loading long arm no interval between two shots of one man is under the declared minimum cycle (pace clamped at the minimum, jitter bounded by (C - min)/2). Test: app/tests/anim3d.test.mjs')),
    ('rifle-rate-no-documented-maximum', ('record', 'The plans now stay inside the ceiling (3 a minute) but no manual prints a maximum rate for a muzzle-loading long arm (Hardee and Casey print a minimum drill standard, "at least three rounds in a minute"): the ceiling is the plan\'s typical figure, a lead, so the gate holds the item until the gap entry EG-ANIM-01 has a dated search log.',
        'EG-ANIM-01 is open and complete; its dated search log (register/search_logs/EG-ANIM-01.json) is written by tools/bt/q14_search_logs.py from a real search of the pinned manual texts; the item is then COVERED and the verdict stays INCOMPLETE (a lead is never a documented maximum)')),
    # ---- Q14.5 (gun counts)
    ('table-row-in-formations-not-read', ('product', 'The battery of the roster is a battalion, group or brigade leaf (no batteries of its own in the roster); the verified table holds its guns in the `formations` block, which the gate reader did not read ("no row for this battery").',
        'product defect of the gate reader and the layer: q14_ordnance.py reads `formations` rows of a roster leaf; app/tools/build-guns.mjs adopts a battalion\'s verified count under the same rule as a battery\'s (one count inside every date) and a date-less row compares as the unit\'s stated figure at any time it is on the field')),
    ('verified-count-gap', ('record', 'The verified table has the battery with status `gap`: the Official Records and state volumes read for the table state no gun count for it.',
        'register entry q14-battery-guns-gap (proposal): search of other reports (state volumes, battery histories) owed; the layer draws no guns for it and says so')),
    ('verified-count-unverified', ('record', 'The verified table has the battery with status `unverified` (no non-lead source for its figure).', 'register entry q14-battery-guns-gap (proposal); research owed')),
    ('emplacement-machine-record-missing', ('record', 'No machine record of the batteries, gun types and counts at emplacement G-01 to G-18 is loaded (kit/emplacement_guns.json or the roster is missing): the item cannot be compared.',
        'kit/emplacement_guns.json is built by tools/bt/kit_emplacements.py from the printed text of B.7.5 (every printed string is checked against structures.json); the register entry q14-emplacement-guns records what the plan prints and what it does not')),
    ('emplacement-battery-not-in-roster', ('record', 'The plan names a battery at the emplacement and the plan\'s own kit table (kit/artillery_batteries.json, plan B.6.14 order of battle) lists it, but the product\'s roster (history/units.json) has no such unit (2nd US A, the Chesapeake, Alleghany and 1st Maryland batteries, Hurt\'s guns): the emplacement names a unit the product does not field.',
        'roster gap (an owner decision on the roster, not made here: request bt-q14-targets-and-per-date-guns.md; register entry q14-emplacement-guns). Nothing is added to the roster and no unit is invented; the gate FAILs because the plan\'s own table lists a unit the roster lacks')),
    ('emplacement-battery-not-drawn', ('record', 'The emplacement row names a battery that the roster has (mapped by designation and commander, tier inferred) but the product draws no guns for it, or draws a count that the verified battery table refutes (Parker, Rhett/Gilbert, Carter\'s rifles): the per-battery comparison FAILs and the emplacement with it.',
        'follows the per-battery causes (verified-count-gap, count-stated-battery-not-drawn, count-differs-by-date): research for the count (register entries q14-battery-guns-gap and q14-guns-by-date); the gate is not loosened')),
    ('emplacement-one-entry-two-units', ('record', 'The plan names two batteries under one designation (Ricketts, Pa. F&G), the verified battery table attributes ONE printed entry of the Official Records (Hunt, p. 234, "six 3-inch"; the plan\'s own kit table prints one battery of six) to both roster units, and the product draws the figure for each: twice the printed guns.',
        'roster and verified-table gap (the roster splits one printed battery in two: the owner\'s decision on the roster and the table builder that credits the entry to each unit; kit/evidence is not edited here): register entry q14-emplacement-guns; the gate FAILs and is not loosened')),
    ('emplacement-side-guns-below-printed', ('record', 'The row prints a count for a whole line (the Confederate line 138-179 guns) and the guns the product draws for every unit of that side on the day are fewer than the lowest printed figure: the batteries without a stated count draw none.',
        'closes only as counts are found for the batteries (register entries q14-battery-guns-gap, q14-army-gun-totals); no default count is applied')),
    ('emplacement-membership-not-named', ('record', 'The row prints a total (I Corps guns, McGilvery\'s assembled line, the Union line, Wainwright\'s five batteries) but names no unit, so the total cannot be compared with an unnamed membership: which of the units of the army were at the emplacement is not in the plan.',
        'a record of the membership from a source (the Official Records name the batteries of Hunt\'s Artillery Reserve and the corps brigades): register entry q14-emplacement-guns; no membership is chosen here')),
    ('emplacement-row-nothing-comparable', ('record', 'The row prints no battery, gun type, count or total (G-17): there is nothing in it to compare with the product.',
        'register entry q14-emplacement-guns: the row stays a marked gap until a source gives the content; nothing is invented')),
    ('formation-total-not-split', ('record', 'The roster has a group or brigade (I Corps artillery, Horse Artillery of the cavalry) as one leaf with no batteries under it; the table gives its total (83, 44 guns) but the layer cannot split a total between batteries it does not have.',
        'register entry q14-formation-guns-not-split (proposal): the batteries of the group are named in the reports but not in the roster; adding them is an owner decision on the roster (request bt-q14-targets-and-per-date-guns.md). Nothing is split or invented')),
    ('count-differs-by-date', ('owner', 'The verified table gives a count that the layer does not adopt: guns by date is implemented (DEC-DELEG-K7: the layer holds a count per documented date and draws a battery\'s guns only where every date the table gives for it agrees), but the figures of these batteries disagree with one another (a dated figure against an undated one, or a different count at different times of one day), so no count is adopted and the gate compares 0 with the table.',
        'the disagreement is in the verified record (no figure is averaged or chosen): the owner\'s reading of which figure governs, or a source that settles it (request bt-q14-targets-and-per-date-guns.md; register entry q14-guns-by-date). The gate is not changed')),
    ('conflict-count-not-adopted', ('owner', 'The verified table marks the battery `conflict` (two or more documented counts at one date): no default is chosen and the layer draws no guns for it (DEC-DELEG-K7: conflict batteries carry no default).',
        'carried as a conflict; the selectable scenario value (a count per source) and the default view are PENDING OWNER: request bt-q14-targets-and-per-date-guns.md')),
    ('count-stated-battery-not-drawn', ('record', 'The layer adopted the verified count but the battery is not drawn (it has no place), so no guns are drawn and the gate compares 0 with the table.',
        'closes when the battery has a documented place (the Q06 position gaps: register entries of Q05/Q06); no place is invented here')),
    ('table-explicit-type-ignored', ('product', 'The gate reader took the types the verified table allows from `type_candidates` only and ignored the explicit `type_id` of a piece (4 James rifles of 2nd Connecticut), so a type the table names was refused.',
        'product defect of the gate reader: the allowed types are the explicit `type_id` of every piece and every `type_candidates` entry. The comparison itself is not loosened (a type the table does not name still fails). Test: tests/governance/gates/test_q14.py')),
    ('fired-pieces-without-drawn-count', ('product', 'The crowd driver built a fire plan of 33 pieces (the men of the battery divided by nine) for a battery whose gun count is not stated and whose guns are not drawn: an invented number of pieces.',
        'product defect fixed in app/src/crowd/anim.mjs: a battery whose guns are not drawn does not serve invented pieces (its men stand); the layer\'s own card still states the clause. Test: app/tests/anim3d.test.mjs')),
    ('army-total-outside-printed-range', ('record', 'The layer draws fewer guns than the plan\'s printed army total (366 to 372 Union, 281 to 282 Confederate): batteries without a stated count, not drawn or whose counts differ by date draw none.',
        'closes only as counts are found (register entries q14-battery-guns-gap and the per-date request); no default count is applied (the 4-gun Confederate default of the plan is a total check only)')),
    # ---- Q14.6 (ammunition)
    ('ammunition-over-allowance', ('product', 'A battery\'s fire plan runs from the clause that opens fire (3 July 04:30, XII Corps artillery) to the end of the loaded window (14 July) with no end: 91,000 to 795,000 rounds against a documented stock of 224 a gun and a campaign allowance of double that.',
        'product defect fixed in app/src/crowd/anim.mjs and fire-plan.mjs: a by-piece plan stops at the documented allowance (2 x 224 rounds a gun: Instruction for Field Artillery, Part I Art. II and the campaign allowance) and at the documented expenditure of the battery where the record states one (table app/data/ordnance-expenditure.json, built by tools/bt/build_expenditure.py). Test: app/tests/anim3d.test.mjs')),
    # ---- Q14.7 (crew)
    ('crew-size-not-selectable', ('owner', 'The crew of eight or nine at the piece is neither a registered conflict in conflicts_structured.json nor a selectable scenario value: no scenario value reaches the world builder.',
        'owner decision and new conflict content (request bt-q14-targets-and-per-date-guns.md): the manuals print nine (gunner and Nos. 1 to 8) with fewer present allowed (ART-FA-01), the plan prints eight; the default view is the owner\'s. EG-0018 names the Confederate crew size as a gap')),
    ('crew-post-name-mismatch', ('product', 'The product names its ninth post `No. 8` while the kit\'s documented role is `chief of caisson` (ART-FA-07, ART-FA-55: "No. 8, the chief of the caisson"): the gate found no documented role for the post.',
        'product defect: app/src/world-from-units.mjs names the post by the kit\'s role key, `chief of caisson` (the clip label of clips-artillery.mjs still says No. 8, chief of the caisson)')),
    ('drill-state-machine-not-run', ('record', 'The dump of the product carries no machine list of the detachment states (the layer dump has no `drill` block): the twelve states of B.6.14.3 are not compared.',
        'q14_layer.mjs writes the block from app/src/anim3d/gun-drill-states.mjs; register entry q14-drill-state-timing records that the manuals print no seconds per state (the timing is inferred)')),
    ('drill-state-clips-not-played', ('product', 'The clips that act the state exist in the clip library (unlimber, recoil, prolonge) but the crowd driver neither bakes nor plays them: nothing starts them at a documented time, so the product does not step through the state.',
        'open product work (crowd driver: bake the clips, start them from the fire plan and the move to the emplacement; the manual items ART-FA-14, 70, 71, 73, 90, 93 print the actions). The gate is not loosened; the state stays FAIL until the driver plays it')),
    ('drill-state-canister-variant-absent', ('owner', 'The canister variant (state 10) needs a crew cycle that depends on the round, and nothing in the product chooses a round or a range for a detachment (the fire plan carries neither; Q14.3 has an empty domain): there is no element to compare.',
        'a round and range choice for the fire plan is a scope decision of the owner (request bt-q14-targets-and-per-date-guns.md; register entry q14-drill-state-timing); the variant is not faked with an unselected round')),
    ('drill-state-casualty-absent', ('product', 'No element of the product plays the detachment\'s casualty / melee state (the casualty clips are the figures\' falls; nothing kills a detachment member at the piece, explodes a caisson or clubs with a sponge staff).',
        'open product work (the plan\'s state 12 is documented); the gate is not loosened')),
    ('drill-state-not-in-scenario', ('record', 'The product can play the state (clips named by the crowd driver, a slice builder that produces it) but no piece of the REAL layer plays it: no serving piece is followed by a retreat (state 11) and no enemy unit reaches a piece or loses a man of a detachment (state 12). The plan documents both (Bigelow\'s retirement by prolonge and the hand-to-hand fight at Trostle\'s, B.6.14.3).',
        'scenario content, not product code: the layer has no dated retreat or loss event for a detachment; adding one needs the source row (Bigelow, the 21st Mississippi at Trostle\'s) and its position. The gate is not loosened and a constructed piece does not count; the state stays FAIL until a real piece plays it')),
    ('drill-state-machine-fails', ('-', 'The summary item of the drill machine: it fails because states of the plan are not played (the causes are those of the per-state items).',
        'follows the per-state causes')),
    ('unclassified', ('-', 'No class matches: add one.', '-')),
])


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def vb_tables(path=VB):
    try:
        v = load(path)
    except (OSError, ValueError):
        return {}, {}
    return v.get('batteries') or {}, v.get('formations') or {}


def failed_conditions(it):
    return {c.get('name', '') for c in ((it.get('evidence') or {}).get('conditions') or []) if not c.get('ok')}


def classify(it, bat=None, form=None):
    if bat is None and form is None:
        bat, form = vb_tables()
    bat, form = bat or {}, form or {}
    c, r, ev, res = it['check'], it.get('reason') or '', it.get('evidence') or {}, it['result']
    sub = it['id'].split('/')
    if c == 'Q14.1':
        f = failed_conditions(it)
        g = any(n.startswith('the row is not a gap') for n in f)
        d = any(n.startswith('a documented tier needs') for n in f)
        k = any(n.startswith('every source conflict') for n in f)
        if k:
            return 'weapon-conflict-one-position'
        if g and d:
            return 'weapon-row-gap-and-unsupported-tier'
        if g:
            return 'weapon-row-gap-or-placeholder'
        if d:
            return 'documented-tier-no-claim-support'
        return 'unclassified'
    if c in ('Q14.2', 'Q14.3'):
        if res == 'BLOCKED-INPUT' and 'empty domain' in r:
            return 'no-projectile-events'
        if res == 'FAIL' and 'no per-elevation table' in r:
            return 'per-elevation-table-gap'
        return 'unclassified'
    if c == 'Q14.4':
        if res == 'FAIL' and ('inside one' in r or 'plans exceed' in r):
            return 'rifle-rate-over-lead-ceiling'
        if 'no documented maximum rate' in r or 'a documented maximum rate for every weapon class' in r:
            return 'rifle-rate-no-documented-maximum'
        return 'unclassified'
    if c == 'Q14.5':
        bid = sub[2] if len(sub) > 2 else ''
        if re.match(r'G-\d+$', bid):
            if res == 'BLOCKED-INPUT':
                if 'no machine record' in r or 'machine record' in r and 'missing' in r:
                    return 'emplacement-machine-record-missing'
                if 'unnamed membership' in r:
                    return 'emplacement-membership-not-named'
                if 'not PASS' in r:
                    return 'emplacement-battery-not-drawn'
                if 'names no battery' in r:
                    return 'emplacement-row-nothing-comparable'
                return 'unclassified'
            if res == 'FAIL':
                if 'has no such unit' in r:
                    return 'emplacement-battery-not-in-roster'
                if 'one printed entry' in r:
                    return 'emplacement-one-entry-two-units'
                if 'fewer than the lowest figure' in r:
                    return 'emplacement-side-guns-below-printed'
                if 'draws no guns' in r or 'per-battery comparison' in r or 'guns for' in r:
                    return 'emplacement-battery-not-drawn'
            return 'unclassified'
        if bid == 'army-total':
            return 'army-total-outside-printed-range' if res == 'FAIL' else 'unclassified'
        if res == 'BLOCKED-INPUT':
            if 'no row for this battery' in r:
                return 'table-row-in-formations-not-read' if bid in form else 'unclassified'
            if 'status gap' in r:
                return 'verified-count-gap'
            if 'status unverified' in r:
                return 'verified-count-unverified'
            return 'unclassified'
        if res == 'FAIL':
            if 'the type is one the verified figures allow' in r:
                return 'table-explicit-type-ignored'
            if 'the pieces whose fire the crowd driver builds' in r:
                return 'fired-pieces-without-drawn-count'
            if 'count equals a verified total' in r:
                row = bat.get(bid) or {}
                lg = ev.get('layer_guns') or {}
                if row.get('status') == 'conflict':
                    return 'conflict-count-not-adopted'
                if not row and (form.get(bid) or {}).get('level') in ('artillery_group', 'artillery_brigade'):
                    return 'formation-total-not-split'
                if lg.get('status') == 'not_drawn' and lg.get('count') is not None:
                    return 'count-stated-battery-not-drawn'
                return 'count-differs-by-date'
        return 'unclassified'
    if c == 'Q14.6':
        return 'ammunition-over-allowance' if res == 'FAIL' and ('exceed' in r or 'rounds from' in r) else 'unclassified'
    if c == 'Q14.7':
        if res == 'FAIL' and sub[2:3] == ['crew-size']:
            return 'crew-size-not-selectable'
        if res == 'FAIL' and sub[2:3] == ['crew-posts']:
            return 'crew-post-name-mismatch'
        if res == 'NOT-RUN' and sub[2:3] == ['drill-state-machine']:
            return 'drill-state-machine-not-run'
        if res == 'FAIL' and sub[2:3] == ['drill-state-machine']:
            return 'drill-state-machine-fails'
        if res == 'FAIL' and sub[2:3] == ['drill-state'] and len(sub) > 3:
            if 'real scenario' in r.lower() and 'play' in r.lower():
                return 'drill-state-not-in-scenario'
            if sub[3] == '10':
                return 'drill-state-canister-variant-absent'
            if sub[3] == '12':
                return 'drill-state-casualty-absent'
            if 'library_only' in r:
                return 'drill-state-clips-not-played'
    return 'unclassified'


def tally(res, bat=None, form=None):
    if bat is None and form is None:
        bat, form = vb_tables()
    rows = collections.OrderedDict()
    for it in res['items']:
        if it['result'] in BAD:
            k = '%s|%s|%s' % (it['check'], it['result'], classify(it, bat, form))
            rows[k] = rows.get(k, 0) + 1
    return rows


def snapshot():
    res = load(RESULT)
    return {'run_id': res['run_id'], 'counts': res['counts'], 'rows': tally(res), 'covered': sorted(it['id'] for it in res['items'] if it['result'] == 'COVERED')}


def fmt_counts(c):
    return ', '.join('%s %d' % kv for kv in sorted(c.items()) if kv[1])


def render(now, before):
    L = ['# Q14 triage: every FAIL, BLOCKED-INPUT and NOT-RUN item by sub-gate and cause', '',
         'Generated by `python3 -I tools/bt/q14_triage.py` from `GOVERNANCE/gate_results/Q14.json` and `kit/verified_batteries.json` (read only); deterministic, no clock. The "before" column is the stored tally of the record '
         'before the fixes of this task (`horde/q14-triage-before.json`). Nothing was lowered: no threshold or gate condition was loosened; a class that is a record gap or an owner decision stays failing, has a register '
         'proposal (`register/proposed/q14-triage/`, from `tools/bt/propose_q14_gaps.py`) and a request under `horde/requests/`.', '',
         'Kinds: **product** = a defect of the product or of the gate reader that the repository\'s own evidence settles (fixed through the builder or code that owns it, with a test); **record** = a record gap '
         '(research and a register entry); **owner** = an owner decision.', '',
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
    if now.get('covered'):
        L += ['', '## Covered by a register entry (not failing, not passing: the verdict stays INCOMPLETE)', '',
              'A gap that an open, complete register entry with a dated search log holds is reported COVERED (GATE-SPEC 1.4, link level L3 b); the marking in the product (L2) is Q23\'s. Items: ' + ', '.join('`%s`' % i for i in now['covered']) + '.']
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--snapshot-before', action='store_true', help='store the tallies of the record as it is now as the before column, then stop')
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--check', action='store_true', help='exit 1 when the written triage differs from what the generator gives now')
    a = ap.parse_args(argv)
    if a.snapshot_before:
        with open(BEFORE, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(snapshot(), f, indent=1, sort_keys=True)
            f.write('\n')
        print('before snapshot written:', BEFORE)
        return 0
    now = snapshot()
    before = load(BEFORE) if os.path.isfile(BEFORE) else None
    text = render(now, before)
    un = sum(v for k, v in now['rows'].items() if k.split('|')[2] == 'unclassified')
    if a.check:
        cur = open(a.out, encoding='utf-8', newline='').read() if os.path.isfile(a.out) else None
        print('Q14-TRIAGE.md is current' if cur == text else 'Q14-TRIAGE.md is stale: run python3 -I tools/bt/q14_triage.py')
        return 0 if cur == text and un == 0 else 1
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('triage written: %s; unclassified %d' % (a.out, un))
    return 0 if un == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
