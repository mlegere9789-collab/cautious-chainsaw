"""Proposes one register entry per record-gap or owner-decision class of the Q14 triage (tools/bt/q14_triage.py) that no open entry covers by its own words.

    python3 -I tools/bt/propose_q14_gaps.py

Output: GOVERNANCE/register/proposed/q14-triage/q14-<class>.md, the shape of the other proposals (integrate with register_from_proposed.py, then link_subreqs.py; the owner of the register decides).
Weapon ids, battery ids, emplacement ids and counts are copied from the gate record GOVERNANCE/gate_results/Q14.json; each proposal states what the record lacks, never a value.
A search log is NOT written here. A log row (GATE-SPEC 1.4) records a search somebody made: tools/bt/q14_search_logs.py runs real regex searches of the pinned manual texts and writes the logs of the
entries those searches bear on; an entry it does not cover says `search log owed`. Rewrites its own files; touches no entry of another owner."""
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import q14_triage as T
from propose_q03_gaps import entry, IDS

OUT = os.path.join(T.GOV, 'register', 'proposed', 'q14-triage')
OWED = ('No source search has been made for this entry by the proposing tool: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker '
        'found in the repository, not what a source says.')
LOGGED = ('A real search of the pinned manual texts was run by tools/bt/q14_search_logs.py (dated, regexes and counts in register/search_logs/<id>.json). The search is of the manuals read for this project '
          '(Hardee, Casey, Gibbon 1860, the Ordnance Manual 1861, the Instruction for Field Artillery 1863); the Official Records and battery histories were not searched for this entry.')

# cause -> proposal id (the test wants every record or owner cause mapped)
MAP = collections.OrderedDict([
    ('weapon-row-gap-or-placeholder', 'q14-weapons-gap-rows'),
    ('weapon-row-gap-and-unsupported-tier', 'q14-weapons-gap-rows'),
    ('documented-tier-no-claim-support', 'q14-weapons-documented-tier-unsupported'),
    ('weapon-conflict-one-position', 'q14-weapons-conflict-one-position'),
    ('per-elevation-table-gap', 'q14-per-elevation-tables'),
    ('no-projectile-events', 'q14-projectile-events-no-targets'),
    ('rifle-rate-no-documented-maximum', None),            # EG-ANIM-01 is the entry; its search log is written by q14_search_logs.py
    ('verified-count-gap', 'q14-battery-guns-gap'),
    ('verified-count-unverified', 'q14-battery-guns-gap'),
    ('emplacement-machine-record-missing', 'q14-emplacement-guns'),
    ('emplacement-battery-not-in-roster', 'q14-emplacement-guns'),
    ('emplacement-battery-not-drawn', 'q14-emplacement-guns'),
    ('emplacement-one-entry-two-units', 'q14-emplacement-guns'),
    ('emplacement-side-guns-below-printed', 'q14-emplacement-guns'),
    ('emplacement-membership-not-named', 'q14-emplacement-guns'),
    ('emplacement-row-nothing-comparable', 'q14-emplacement-guns'),
    ('formation-total-not-split', 'q14-formation-guns-not-split'),
    ('count-differs-by-date', 'q14-guns-by-date'),
    ('inferred-count-not-adopted', 'q14-guns-by-date'),
    ('undated-figure-vs-dated-figure', 'q14-guns-by-date'),
    ('conflict-count-not-adopted', 'q14-guns-by-date'),
    ('count-stated-battery-not-drawn', 'q14-battery-not-drawn-no-place'),
    ('army-total-outside-printed-range', 'q14-army-gun-totals'),
    ('crew-size-not-selectable', 'q14-crew-size-scenario'),
    ('drill-state-machine-not-run', 'q14-drill-state-timing'),
    ('drill-state-canister-variant-absent', 'q14-drill-state-timing'),
    ('drill-state-not-in-scenario', 'q14-drill-state-timing'),
])
NOT_PROPOSED = {'drill-state-clips-not-played', 'drill-state-casualty-absent', 'rifle-rate-over-lead-ceiling', 'table-row-in-formations-not-read', 'table-explicit-type-ignored', 'fired-pieces-without-drawn-count', 'ammunition-over-allowance', 'crew-post-name-mismatch'}   # product defects closed in code


def collect(res):
    by = collections.defaultdict(list)
    bat, form = T.vb_tables()
    for it in res['items']:
        if it['result'] in T.BAD:
            by[T.classify(it, bat, form)].append(it)
    return by


def subj(by, *causes):
    return sorted({s for c in causes for it in by.get(c, []) for s in it['subjects']})


def build(res):
    by = collect(res)
    out = []
    A = out.append
    gaps = subj(by, 'weapon-row-gap-or-placeholder', 'weapon-row-gap-and-unsupported-tier')
    A(entry('q14-weapons-gap-rows', 'Weapons the product can fire whose weapons-table row is a gap or a placeholder', 'evidence missing (weapons table rows without sources)',
        '%d weapon id(s) of the FX catalogue or of a drawn battery have a row of kit/weapons.json that is a gap (tier gap, gap id G17, G13, G1 or G2) or a placeholder, so the weapon the product fires has no sourced table row (gate Q14.1). Weapons: %s.' % (len(gaps), IDS(gaps)),
        'No source read for the kit table gives the specification, issue window or numbers of these arms; the table rows say so themselves (gap ids of kit/weapons.json). The row is the kit pipeline\'s (kit_*.py modules and kit/overrides), not edited by this task.',
        LOGGED, 'The product draws the unspecified weapon marked as a gap (the kit card names the gap id); no specification is invented for it.',
        'Each weapon is a gap row until a non-lead source for its specification and window is read; the generic stand-in is shown as plausible-procedural where the table says so.', 'plausible-procedural',
        'A non-lead source (an ordnance return, a manual, an arms-purchase record) per weapon for its model, calibre and issue window, or the owner\'s decision to drop the weapon from the catalogue the product can fire.',
        'Whether a weapon with no sourced row stays in the FX catalogue as a marked gap, or is withdrawn until it has a source.', ['R10', 'R17'],
        'The kit card shows the weapon with its gap id; the manifest carries the flag.'))
    unsup = subj(by, 'documented-tier-no-claim-support', 'weapon-row-gap-and-unsupported-tier')
    A(entry('q14-weapons-documented-tier-unsupported', 'Weapons-table rows that say documented on sources that are not non-lead (claim support not verified)', 'tier above its evidence (kit table)',
        '%d weapons-table row(s) are marked tier `documented` with `claim_support_verified` false: their sources are Wikipedia, society sites or the plan\'s own source list and no manual item of drill/*.json confirms the claim (gate Q14.1). Weapons: %s.' % (len(unsup), IDS(unsup)),
        'CLAUDE.md Law 4: nothing is documented without a non-lead source that supports exactly that claim; Wikipedia, forums and society sites are leads. No non-lead source has been read for these rows.',
        LOGGED + ' The search found passages that name some arms of the list (Colt, Burnside, musketoon and others) in Gibbon 1860 and the Ordnance Manual of 1861, which are non-lead printed sources; whether any supports the specific claim of a row (calibre, rate, dates) was not read for this entry.',
        'None applied here: the tier is the kit pipeline\'s to show as inferred until a non-lead source is read (tools/bt/kit_overrides.py carries evidence into the table).', 'Each row shows the tier its evidence carries: inferred, weak source, until a non-lead source supports the claim.',
        'inferred', 'A non-lead source per row, read and quoted (under 15 words) in the kit evidence pass, or the kit pipeline owner lowers the tier shown.',
        'None: this is the Law, not a choice. The kit owner decides how the rows are corrected.', ['R10', 'R17'], 'The kit card shows the tier and the weak-source mark.'))
    A(entry('q14-weapons-conflict-one-position', 'Weapon source conflicts carried with a single position (James rifle material, Spencer rate)', 'source conflict not yet a range',
        'Two conflicts of the weapons table are carried with one position each: CONF-JAMES-MATERIAL (bronze, Wikipedia table not independently verified) and CONF-SPENCER-RATE (14 to 20 a minute, Wikipedia). A conflict is a range of at least two positions (gate Q14.1); with one position it is a single unverified statement.',
        'No second source has been read that states the James rifle material or the Spencer rate of fire.', LOGGED + ' The James rifle is absent from the Ordnance Manual of 1861 and from Gibbon 1860 (search counts in the log).',
        'The single statement stays as it is, marked secondary; no second position is invented.', 'Both rows stay open in the kit table with their single position and the weak-source mark.', 'plausible-procedural',
        'A non-lead source for each (an ordnance return, a contemporary manual) that gives a value, whether it agrees or differs.', 'None until a second position exists.', ['R10', 'R17'], 'The kit card marks the row as open.'))
    el = sorted({s for it in res['items'] if it['id'].startswith('Q14/Q14.2/') and it['id'].endswith('/gap') and it['result'] in ('COVERED',) + tuple(T.BAD) for s in it['subjects']})      # the gate now says COVERED (its register entry covers the gap), which the triage does not count as bad: read the items themselves
    A(entry('q14-per-elevation-tables', 'No documented per-elevation range table for the 10-pdr and 20-pdr Parrott, the 3-inch ordnance rifle and the 14-pdr James rifle (plan W.1)', 'evidence missing (no per-elevation table in the manuals read)',
        'The product draws batteries of %s, and the manuals read for this project print no per-elevation range table for them (gate Q14.2; the plan\'s W.1 gap). The 24-pdr howitzer, which the gate also listed, has its table in Gibbon 1860 and now stands in the product\'s range table.' % IDS(el),
        'The Ordnance Manual of 1861, Gibbon 1860 and the Instruction for Field Artillery 1863 name no Parrott, no 3-inch ordnance rifle and no James rifle (drill/ordnance_tables.json negative_findings, and the search log). Their range tables are in later or other documents not read.',
        LOGGED, 'The product has no per-elevation table for these pieces: it emits no impact for them (the range table returns nothing beyond a documented point). No range is derived from another piece.',
        'The pieces are drawn and their fire is shown without a computed impact; the card says no table is documented.', 'plausible-procedural',
        'A primary table of ranges for each piece (Parrott\'s and the Ordnance Department\'s tables of 1862-63, a battery report that states a range at an elevation), read and quoted under 15 words.',
        'Whether a calibrated model labelled inferred may stand in for a missing table (the gate allows it only if its output at each documented point equals the figure).', ['R13'],
        'The card of a battery with these pieces states that no range table is documented.'))
    ev = by.get('no-projectile-events', [])
    A(entry('q14-projectile-events-no-targets', 'Shots of the crowd driver carry no target, round or range', 'product scope (no projectile events to check)',
        'No fire plan of the crowd driver carries a target, a round or a range (%d gate item(s): Q14.2 projectile events, Q14.3 ammunition by band), so the shell emits no projectile event whose range or round the gate could check.' % len(ev),
        'A shot with a target needs a documented target (the opposing position fired at, the range, the round) and none is invented; the record gives targets for few shots (Pickett\'s charge, Culp\'s Hill) and not as machine data.',
        OWED, 'The shell draws smoke, flash and sound without a projectile; nothing is claimed about where a shot fell.', 'Shots are marked plausible-procedural (a battery fires; the target is not shown).', 'plausible-procedural',
        'Owner decision on scope; then, per documented engagement, a machine record of the target and the range from the reports.', 'Whether the shell is to draw projectiles with targets, and for which engagements the record supports that.', ['R13'], 'The fire tier is marked on the card.'))
    bg = subj(by, 'verified-count-gap', 'verified-count-unverified')
    A(entry('q14-battery-guns-gap', 'Batteries of the roster with no verified gun count (status gap or unverified in the verified battery table)', 'evidence missing (gun count not found)',
        '%d battery(ies) of the roster have status `gap` or `unverified` in kit/verified_batteries.json: no non-lead source read for the table states their guns (gate Q14.5): %s. The kit evidence pass records its searches as `gap` lines in kit/evidence (for example us-art-corps:0311 for the VI Corps batteries).' % (len(bg), IDS(bg)),
        'The Official Records (vol. 27) and the state volumes read by the kit evidence pass name these batteries without a count of guns.', OWED + ' The kit evidence pass\'s own searches are in its gap lines (kit/evidence/*.jsonl, type gap); they carry no date, so they are not copied into a dated log here.',
        'The layer draws no guns for them and says so on the card; the plan\'s 4-gun Confederate default is a total check only and is never applied.', 'The battery is drawn without guns and marked: the count is an open gap.', 'plausible-procedural',
        'Battery histories, the state volumes (New York at Gettysburg, Pennsylvania at Gettysburg), Hunt\'s report tables or the Union artillery returns of 30 June or 30 July 1863, each read and quoted.', 'None: a count found by research.', ['R03', 'R13'], 'Card: gun count not stated.'))
    em = subj(by, 'emplacement-machine-record-missing', 'emplacement-battery-not-in-roster', 'emplacement-battery-not-drawn', 'emplacement-one-entry-two-units', 'emplacement-side-guns-below-printed', 'emplacement-membership-not-named', 'emplacement-row-nothing-comparable')
    A(entry('q14-emplacement-guns', 'Gun emplacements G-01 to G-18: rows the machine record cannot settle (battery not in the roster, guns not drawn, membership not named, nothing comparable)', 'evidence missing (units of the emplacement not in the roster, counts not found, membership not named in the plan)',
        'kit/emplacement_guns.json (tools/bt/kit_emplacements.py) records what the plan prints for each emplacement (batteries, guns, types, dates) with every printed string checked against structures.json, and gate Q14.5 compares it with the layer. Open rows (%s): G-01, G-04 and G-16 name batteries that the plan\'s own kit table lists and the roster lacks (2nd US A; Chesapeake, Alleghany, 1st Maryland; Hurt\'s guns); G-03 names Ricketts\' F and G, one consolidated battery (Hunt, p. 234, prints one entry of six guns; the Pennsylvania volume says "consolidated Battery F & G"): the layer shares the entry\'s six between the two roster units, so the product draws six (register entry q14-consolidated-entry-split) and G-03 passes on the sum of the two units; G-08 and G-15 name batteries the product draws no guns for; G-14 prints a count for the whole Confederate line that the drawn guns do not reach; G-02, G-11, G-13 and G-18 print totals and do not name the members; G-17 prints nothing comparable.' % ', '.join(em),
        'The plan\'s own sources for these rows are weak (Stone Sentinels, forums) and the roster and counts of the missing batteries are record work that the Official Records and battery histories must settle; the plan does not name the members of the assembled lines.',
        OWED, 'None: the rows stay FAIL or BLOCKED-INPUT; nothing is added to the roster and no membership is chosen.', 'The emplacement is drawn as the plan prints it, tier as in structures.json.', 'inferred',
        'Roster entries (owner decision on the roster) for the batteries the plan\'s table lists; counts found for batteries without one (q14-battery-guns-gap, q14-guns-by-date); a source naming the members of the assembled lines (Official Records: Hunt\'s Artillery Reserve, the corps brigades); counts the plan does not print stay gaps.',
        'The roster additions are the owner\'s (request bt-q14-targets-and-per-date-guns.md).', ['R13'], 'The structure card shows the printed description and the tier.'))
    A(entry('q14-emplacement-name-mapping', 'Emplacement rows map to roster units by designation and commander: the mapping is inferred', 'identification inferred (plan row to roster unit)',
        'The plan prints each emplacement\'s batteries as text (designation and commander); the roster has ids. The gate derives the identity of a plan row to a roster unit per run from two anchors that must both agree where both are printed (designation against the unit name; commander surname against the verified commanders of the unit); an ambiguous or absent match is never guessed (BLOCKED-INPUT) and a battery the plan\'s own kit table lists but the roster lacks is a FAIL. The identity is not a sourced list: every Q14.5 emplacement item that rests on it says so (mapping_tier inferred).',
        'No source states "this plan row is this roster unit": the mapping is the checker\'s reading of two printed anchors. It is stored nowhere, so no stale mapping can underlie a later PASS.',
        OWED, 'None: the tier of the mapping is marked inferred in every item; a PASS names the anchors it used per reference and says `single anchor` where a row printed only one.', 'Designation and commander as printed, both required where both are printed, the commander only from the Official Records (the plan\'s own printed list is no second record), ambiguity blocks.', 'inferred',
        'Where the roster and the kit carry an explicit link (app/data/battery-guns.json links history ids and kit ids for the matched batteries), a sourced id link could replace the derived anchors; not available for 2nd US A and Hurt\'s guns.', 'None.', ['R13'], 'Items name the anchors; tier inferred.'))
    ft = subj(by, 'formation-total-not-split')
    A(entry('q14-formation-guns-not-split', 'Group or brigade leaves of the roster whose guns are a total of batteries the roster does not hold', 'roster structure (batteries not in the roster)',
        'The roster has %s as a single leaf; the verified table gives a total for it but its batteries are not roster units, so the layer cannot draw guns for each battery (gate Q14.5).' % IDS(ft),
        'The reports name the batteries of the group; the roster (history/units.json) has no unit for them. Adding units is the owner\'s decision on the roster.', OWED,
        'The leaf is drawn without guns and the table total is stated on the card.', 'Marked: guns not drawn, total stated.', 'plausible-procedural', 'The batteries added to the roster with their own rows in the verified table.',
        'Whether the missing batteries are added to the roster.', ['R03', 'R13'], 'Card: total stated, guns not drawn.'))
    gd = subj(by, 'count-differs-by-date', 'conflict-count-not-adopted')
    A(entry('q14-guns-by-date', 'Guns by date: batteries whose documented count changes by date, or is a conflict, have no single drawn count', 'product scope and source conflict (guns by date)',
        '%d battery(ies) have counts in the verified table that differ by date (guns lost, disabled, detached or a smaller count later) or are a source conflict, while the layer holds one gun count per battery (gate Q14.5): %s.' % (len(gd), IDS(gd)),
        'A single count cannot equal every date of the table. Guns by date (a count that changes on documented dates, guns lost on screen) is new product behaviour; where the table is a conflict no default may be chosen (Law cl.6).', OWED,
        'The layer adopts a count only where one count lies inside every date and the table is verified; otherwise it draws no guns for the battery and says so.', 'The battery is drawn without guns and marked: the count differs by date or is a conflict.', 'plausible-procedural',
        'Owner decision on scope; if guns by date are wanted, a per-date gun schedule in the layer, drawn on screen on the documented dates, and a per-date comparison in the runner. Conflicts stay scenarios.',
        'Whether the page is to show guns changing by date; and the default view of the conflict batteries (PENDING OWNER).', ['R03', 'R13'], 'Card: count differs by date.'))
    nd = subj(by, 'count-stated-battery-not-drawn')
    A(entry('q14-battery-not-drawn-no-place', 'Batteries with a verified gun count that are not drawn because they have no place', 'position gap (battery has no documented place)',
        '%d battery(ies) have a verified gun count that the layer adopted but they are not drawn (no place), so no guns are drawn (gate Q14.5): %s.' % (len(nd), IDS(nd)),
        'The battery has no documented position in the loaded ground (Q05/Q06 position gaps). No place is invented.', OWED, 'None: not drawn.', 'The unit is listed as not drawn with the reason.', 'plausible-procedural',
        'The unit\'s place from reports; the Q06 position entries.', 'None.', ['R03', 'R13'], 'Card: not drawn, no place.'))
    A(entry('q14-army-gun-totals', 'Army totals of guns drawn against the plan\'s printed totals (366 to 372 Union, 281 to 282 Confederate)', 'evidence missing (counts not found for most batteries)',
        'The layer draws fewer guns than the plan prints for the field (gate Q14.5): batteries with no stated count, with counts that differ by date, or not drawn draw none. The closing counts are in the gate record (army-total items).',
        'The plan\'s totals are a check only: no default count per battery is applied, so the drawn total reaches the range only as counts are found.', OWED, 'None: no default count is applied.', 'The drawn total is shown as a lower bound beside the plan\'s printed range.', 'plausible-procedural',
        'Counts found for the batteries in q14-battery-guns-gap and the owner decision in q14-guns-by-date.', 'None.', ['R03', 'R13'], 'The total is marked as a lower bound.'))
    A(entry('q14-crew-size-scenario', 'Crew of eight or nine at the piece: not a registered conflict and not a selectable scenario value', 'source conflict not carried',
        'The plan prints eight at the piece; the manuals print nine (gunner and Nos. 1 to 8, the Instruction for Field Artillery para 94, ART-FA-01, with the higher numbers struck out when fewer are present). conflicts_structured.json has no conflict about the crew and no scenario value reaches the world builder (gate Q14.7). EG-0018 names the Confederate crew size as a gap.',
        'The two positions are known; the default view is the owner\'s (Law cl.6) and the conflict content is new work in the conflicts register.', OWED, 'The product draws nine (the manuals\' detachment); the plan\'s eight is not selectable.', 'Nine at the piece, marked documented for the manual and inferred for its use at Gettysburg.', 'documented',
        'A conflict row (eight against nine, both citations) in conflicts_structured.json and a scenario value that sets the crew; no default chosen.', 'The default view of the crew size (PENDING OWNER).', ['R03', 'R13'], 'The crew size appears in the scenario panel once it is a conflict.'))
    A(entry('q14-drill-state-timing', 'Timing of the states of a gun detachment is inferred (plan B.6.14.3)', 'timing inferred (no documented seconds per state)',
        'The plan lists the states of one gun detachment (the kit holds twelve) and calls their timing inferred; the manuals print the sequence of commands and the motion counts for sponging and ramming, not seconds per state. The gate compares the twelve states with a machine list derived from the product\'s own clip set AND with what the pieces of the real scenario play (app/src/anim3d/gun-drill-states.mjs, app/src/crowd/gun-play.mjs): the 14 guns of XII Corps that serve on 3 July play states 1 to 10 (unlimber, the cycle steps, the recoil, the canister slice chosen by the range to the nearest enemy unit, inferred); the product can also play state 11 (prolonge retire) and state 12 (casualty, melee) but no piece of the real layer retires, is overrun or loses a man (the layer holds no such event; the plan documents Bigelow at Trostle\'s and the fight with the 21st Mississippi), so both stay FAIL (gate Q14.7). The double canister band is a source conflict: the manual prints 150 to 160 yd as an emergency use, the plan about 100 (the product uses the manual\'s figure until the owner decides).',
        'No manual read prints the duration of each state; Gibbon and the Instruction give only a cycle (two shot or three canister a minute).', OWED, 'The product\'s clips follow the printed sequence with the cycle from the fire plan (30 to 60 s).', 'The cycle is marked inferred.', 'inferred',
        'Dated retreat and loss events for a detachment from the sources (Bigelow at Trostle\'s, the 21st Mississippi), so that a real piece plays states 11 and 12; the owner\'s default view of the double canister band (150 or about 100 yd); documented timing only if a report gives it.', 'None.', ['R13'], 'Card: gun cycle tier inferred.'))
    return out


def main(argv=None):
    res = T.load(T.RESULT)
    es = build(res)
    os.makedirs(OUT, exist_ok=True)
    for fn in os.listdir(OUT):
        if fn.startswith('q14-') and fn.endswith('.md'):
            os.remove(os.path.join(OUT, fn))
    for e in es:
        e['rows'][-1] = ('Status', 'open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched')
        with open(os.path.join(OUT, e['id'] + '.md'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + ''.join('| %s | %s |\n' % (k, str(v).replace('|', '/').replace('\n', ' ')) for k, v in e['rows']))
    print('q14 proposals written', len(es))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
