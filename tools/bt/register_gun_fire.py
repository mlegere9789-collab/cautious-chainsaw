"""Adds (idempotently) the register entries EG-GUN-01..04 of the gun fire-record lane (decision K8) to register_index.json and register/EG-GUN-0n.md, and updates the wording of EG-0971.

    python3 -I tools/bt/register_gun_fire.py [--check]

Every figure below is copied from app/data/gun-fire-record.json (tools/bt/build_gun_record.py) or the layer; no value is added here. --check exits 1 when a file differs from what this script writes."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, '..', '..', 'docs', 'battle-theatre', 'GOVERNANCE')
REC = json.load(open(os.path.join(HERE, '..', '..', 'docs', 'battle-theatre', 'app', 'data', 'gun-fire-record.json'), encoding='utf-8'))
WIN_UNITS = sorted({u for w in REC['windows'] for u in w['units']} - {'us-12c-art-pae'})
N_WIN, N_CONF, N_GAP = len(REC['windows']), len(REC['conflicts']), len(REC['gaps'])
GAP_GUNS = sum(g['guns'] for g in REC['gaps'])
PARTIAL = [w['id'] for w in REC['windows'] if w.get('partial')]
OWED = ('Searched with tools/bt/or27_find.py (the pinned text of Official Records vol. 27 part 1) for the passages named in the description; every quoted string was verified by or27_find.verify '
        'in tools/bt/build_gun_record.py. The Official Records parts 2 and 3, the battery histories and the ledgers positions_A..E were not read line by line for firing times (see the open list).')

def E(id_, title, cat, desc, why, searched, subst, recon, tier, competing, marking, impact, owner_q, rec, rids):
    return {'id': id_, 'proposed_id': None, 'status': 'open', 'proposed_file': None, 'title': title, 'rows': [], 'rids': rids, 'cat': cat, 'desc': desc, 'why': why, 'searched': searched,
            'subst': subst, 'recon': recon, 'tier': tier, 'competing': competing, 'marking': marking, 'impact': impact, 'owner_q': owner_q, 'rec': rec, 'id_label': id_}

ENTRIES = [
 E('EG-GUN-01', 'Double canister range: the manual prints 150 or 160 yd, the plan about 100 yd',
   'source conflict (range band of a round)',
   'Two positions on the range inside which a piece fires double canister: the Instruction for Field Artillery 1863 prints "150 or 160 yards" (the manual itself gives two figures) and the plan, B.6.14, says about 100 yd. The product carries the conflict as the selectable scenario value CF-GUN-DOUBLE-CANISTER (app/data/gun-conflicts.json; options recommended = the plan\'s about 100 yd, opt0 = manual 150 yd, opt1 = manual 160 yd, opt2 = plan 100 yd). Decision K8: no default is picked; an unset choice draws the plan\'s figure, which is the convention of every other carried conflict (the plan\'s recommended value, logged PENDING OWNER). NOTE: commit 18d9e829 had drawn the manual\'s 150 yd; K8 replaces that with the unset = plan convention, so a viewer who never opens the panel now sees 100 yd.',
   'The two sources differ by 50 to 60 yd and no report names the range at which a given battery changed to double canister.', OWED,
   'chooseRound(rangeYd, pieceId, {doubleInsideYd}) reads the choice; the layer lists CF-GUN-DOUBLE-CANISTER among linkedConflicts.',
   'Both positions selectable; none preferred.', 'documented',
   'recommended (plan, 100 yd) PENDING OWNER; opt0 150; opt1 160; opt2 100.', 'Scenario panel (conflict list) and the gun card show the round basis and the band source.',
   'Which gun switches from canister to double canister, and when.', 'The default view of the band (150, 160 or about 100 yd) is the owner\'s (Law cl. 6).', 'Owner decision; no report is expected to settle it.', ['R13']),
 E('EG-GUN-02', 'Rounds in the chest by kind: no sourced chest for the rifle, 3-inch, 12-pounder howitzer or type-open pieces',
   'evidence missing (stock by round kind)',
   'A per-piece total (448 for a 12-pounder Napoleon: ORD-BATT-WAR 1,344 per light-12 battery over 6 guns) cannot say how many of the rounds are canister. The product derives a per-kind stock only where a printed chest exists (drill/ordnance_tables.json: ORD-CHEST-LT12 = 12 shot, 12 case, 4 shell, 4 canister = 32; ORD-CHEST-6 = 25/20/0/5 = 50), scaled to the piece total (448 -> 168 shot, 168 case, 56 shell, 56 canister; arithmetic on documented figures, tier inferred), or from the expended-by-kind lines of a report (app/data/ordnance-expenditure.json by_type, e.g. 1st NY Light 52 canister; carried into data/battery-guns.json by tools/build-guns.mjs). A double canister round spends two canister. For the 10-pounder Parrott, the 3-inch rifle, the 12-pounder howitzer and every piece whose type the record leaves open (4th US F, 5th US K: candidates 12pdr howitzer / Napoleon; the printed "light 12-pounder" of the Muhlenberg report is an uncertain OCR reading) NO chest figure is held; the piece keeps only the total cap (gap shown on the card), and nothing is invented.',
   'The ordnance manuals print chests for the 6-pounder and the light 12-pounder only; no chest of the rifled pieces is in the held texts.', OWED + ' The ordnance tables, the manuals in tmp/library and the ledgers were searched for a chest of the Parrott, 3-inch and howitzer.',
   'Total cap (448 for a Napoleon) with the gap marked; canister is not capped separately for those pieces.', 'Per-kind stock for Napoleon and 6-pounder pieces; expended-by-kind lines where a report has them.', 'inferred',
   'Chest scaling (inferred) against a report\'s own count (documented); where both exist the report count is the cap.', 'Gun card: "stock by kind" row names the basis, or the gap.',
   'Pieces that are not Napoleons can still run on canister beyond a plausible chest; the card says so.', 'None; a sourced chest for the rifled pieces would close it.', 'Find the Ordnance Manual 1861 table of rounds per chest of the 3-inch and the 10-pounder Parrott and the howitzer, read and quote it.', ['R13']),
 E('EG-GUN-03', 'Firing windows: read from the reports for 21 batteries; the other batteries with drawn guns have none in the layer',
   'evidence missing (when and at what range a battery fired)',
   ('Of 54 batteries with guns drawn (335 pieces) the layer holds fire windows that play for 21 (127 pieces) in the real scenario: the XII Corps batteries (Muhlenberg R314 p. 869-870: "At 4.30 a. m. the two rifle batteries (ten guns) and the two light 12-pounder batteries (ten guns) opened, and fired for fifteen minutes without intermission at a range of from 600 to 800 yards"; "Commenced at 5.30 a. m., and continued firing at intervals until 10 a. m."), Cabell\'s battalion (the placement table, 2 July 16:00) and 17 further batteries whose own reports print a start and an end that one rule places '
    '(DEC-DELEG-K K9; tools/bt/gun_fire_windows.py; %d windows in all in app/data/gun-fire-record.json, every quote re-found in the Official Records text). The tier of a window is the weakest of its start and its end; an end that is a bound or a labelled convention (dusk 19:32, night 20:04) is plausible-procedural and says so. '
    'NOT given a time: %d batteries (%d pieces) whose reports were read and print only a start, only the clock of an arrival, an order or a position, only a brigade\'s clock, or no clock (each with its reason and the reports read in the `gaps` of the record: e.g. 5th Maine, the 2nd Corps batteries of Brown and Cushing, 5th US C, the Huntington brigade batteries, Poague, Lane, McIntosh); and the fires inside windowed batteries that print no end (Clark at 2 p. m., Seeley at 5.30 p. m., Rigby at 2 p. m., the 3 July fires of the 9th Massachusetts and the Sixth Maine). '
    'Partial windows are recorded and not played because the layer serves a battery whole (%s). Open items that remain: the round fired by the XII Corps batteries is named by no report (shell and case are the manuals\' use at 600 to 800 yd; inferred); the pause 04:45 to 05:30 and the "at intervals" cadences are plausible-procedural; '
    'the 9th Massachusetts battery stands at the Artillery Reserve park in the layer, not at Trostle\'s, so Bigelow\'s documented retirement by prolonge (McGilvery R318 p. 882: "Captain Bigelow retired by prolonge, firing canister", about a quarter to 6 p. m.; Milton R320 p. 886) is recorded as an event and not played, and its casualties (McGilvery: "one officer killed and the others wounded, and more than half his men either killed or wounded") are an undated aggregate, so states 11 and 12 of the gate Q14.7 stay FAIL; '
    'the clocks of the reports differ for seven fires (EG-GUN-05); "daylight" is a convention (EG-GUN-06). The OCR reads two clocks wrongly or not at all (Dow R331 "7.80" read 7.30; Andrews R505 "-1 o\'clock" read from Brown R468 "about 4 o\'clock"; Ruger R273 "4. .30"): each is flagged in its window.') % (N_WIN, N_GAP, GAP_GUNS, ', '.join(PARTIAL)),
   'The reports of artillery commanders give clock times for some engagements only; the others say "afternoon", give the clock of an order or a position, or name no hour; no report here gives per-gun times.', OWED.replace('Official Records parts 2 and 3, the battery histories and the ledgers positions_A..E were not read line by line for firing times (see the open list)', 'battery histories were not read; the reports of the 50 batteries of the ledgers positions_A..E (parts 1 and 2 of the Official Records, vol. 27) were read for firing times (tmp/gunfire2/NOTES.md); part 3 (correspondence) was not'),
   'Windows from the batteries\' own reports and the reports the claims cite; every other battery stays without a window, shown as a gap in the card with its reason.',
   'Where a start and an end are both printed (or the end is the start plus a printed duration) the window is documented; an order or an arrival clock gives an inferred start; a bound or a convention gives a plausible-procedural end; the round and the cadence stay inferred.', 'plausible-procedural',
   'Seven fires have alternatives from different reports (EG-GUN-05); the unset view takes the rule range_end of C-028.', 'Tier per part: start and end each have their own (the event of the layer carries it); a battery with no window shows the gap, not a firing pose; a window with `partial` is recorded and not played.',
   'Fewer guns fire than the history had (127 of 335 pieces serve); the smoke and the sound of the others are missing until their windows can be read.', 'None; the reading of the remaining reports is work, not a decision.', 'Search the remaining reports of the gap list for clocks (the battery histories, part 3 correspondence), one report at a time, with verified quotes.', ['R13', 'R03']),
 E('EG-GUN-05', 'Reports disagree on when a battery fired: seven conflicts carried as selectable alternatives',
   'source conflict (clock of a fire)',
   ('Seven fires have different clocks in different reports of the Official Records (app/data/gun-fire-record.json `conflicts`): the 3 July XII Corps first fire at Culp\'s Hill (Geary R293 3.30 a. m. for ten minutes; Candy R294 3.45 a. m., one battery; Slocum R271 4 a. m.; Williams R272 at daylight for fifteen minutes; Muhlenberg R314, Hunt R028 and Ruger R273 4.30 a. m. for fifteen minutes; the plan\'s register row C-028); the First Corps duel on Cemetery Hill on 2 July (Breck R074 about four hours; Cooper R075 two and a half hours of heavy fire and occasional shots to about 7 p. m.; Wainwright R071 an hour and a half); the end of the peach orchard fire (the batteries\' own reports against McGilvery R318 "about a quarter to 6"); the Sixth Maine on the evening of 2 July (Dow R331 about 6 to 7.30 p. m. against McGilvery R318 "just before sundown" to "about 8 o\'clock"); Rigby on the morning of 3 July (Rigby R332 and Tyler R315 at daylight, about three hours; Hunt R028 with all the batteries from 5.30 a. m. to 10 a. m.); the Washington Artillery signal (Eshleman R466 "between 1 and 2 p. m."); and Andrews\' battalion on 2 July (Brown R468 and Andrews R505 about 4 o\'clock until near night; Ewell R467 about 5 p. m. for an hour). '
    'Each is a selectable value of the scenario panel (CF-GUN-XII-START, CF-GUN-1C-2JUL-DUEL, CF-GUN-PEACH-END, CF-GUN-6ME-2JUL, CF-GUN-RIGBY-3JUL, CF-GUN-WASH-3JUL, CF-GUN-ANDREWS-2JUL). No default is picked: an unset choice takes the rule range_end of the delegated resolution of C-028 (the latest printed start and, of those, the earliest end).'),
   'The reports were written by different officers weeks apart, from memory and from watches that were not synchronised; no report fixes the hour of another.', OWED,
   'Every alternative is a window with its own quotes; the scenario choice selects it (src/history/fire-windows.mjs); the rule view is the conservative one (no battery fires before any report has it begin or after any report has it stop).',
   'Both positions selectable; none preferred.', 'documented',
   'Per conflict: see the description.', 'Scenario panel (conflict list), the gun card (window id and alternative).',
   'Which batteries fire at which minute; the smoke and the sound follow.', 'The default view of each (the rule view or one report) is the owner\'s (Law cl. 6).', 'Owner decision; no further report is expected to settle them.', ['R13', 'R03']),
 E('EG-GUN-06', '"At daylight" has no clock: the convention is the civil dawn of the ephemeris',
   'precision (convention for a word with no printed hour)',
   ('Reports of the 3 July morning place fires "at daylight" (Rigby R332 p. 899; Tyler R315; Williams R272 p. 775) without an hour. The record places such a start at the civil dawn of that date from the ephemeris of the app (environment/ephemeris_1863.json: 04:03 on 3 July) through the layer helper civilDawn, which the arrival ledger already reads for "dawn" (history/arrivals.mjs); the end is that start plus the duration the same report prints (Rigby "about three hours", Williams "fifteen minutes"). Sunrise (04:36) is the later bound of the same word and is not used. The window is tier inferred and says in its start_basis that the clock is a convention; with no civil dawn in the helpers the window is not placed.'),
   'The word has no hour; first light is a physical quantity of the date and the place, not a printed time.', OWED,
   'Civil dawn of the date from the ephemeris table of the app.', 'Convention (civil dawn), tier inferred.', 'inferred',
   'Civil dawn 04:03 or sunrise 04:36 on 3 July (33 minutes apart).', 'Window start_basis names the convention; the card shows tier inferred.',
   'Rigby\'s battery and the Williams alternative start 27 minutes before the 04:30 window if chosen.', 'None; a different reading of "daylight" is a one-line change of the helper.', 'None.', ['R13', 'R03']),
 E('EG-GUN-04', 'Range between a battery and the nearest enemy unit is an estimate of two uncertain positions',
   'precision (positional uncertainty of the range basis)',
   'The old range basis was the distance between the guns on the stage and the nearest enemy unit centre. The XII Corps batteries are placed at the gazetteer place "Culp\'s Hill" with an uncertainty (sigma) of 490 m and the 32nd NC (Daniel\'s brigade, 125 m) stands 101 to 135 m from the guns, so the distance is far below the combined uncertainty of about 506 m: the computed range was an artefact and every round came out canister or double canister for six hours. The rule now: a documented range of a window (600 to 800 yd for the XII Corps batteries) wins; otherwise the computed range counts only when it exceeds the combined sigma of the two positions; inside the sigma the range is marked unresolved, no round is named by the range and no melee is drawn. The sigma values are the stage\'s own (unitSegments). The shape of the uncertainty is an assumption (plausible-procedural).',
   'The record places the batteries on a hill and a brigade on a slope, not at metres.', OWED, 'Range from the window where one is documented; "unresolved" otherwise.', 'Combined sigma (root of the sum of squares) as the resolution limit.', 'plausible-procedural',
   '-', 'Card: range basis (documented / computed / unresolved) with the sigma.', 'Guns with an unresolved range keep the cycle but name no round.', 'None.', 'Refine the gun placements from the positions ledgers and the Culp\'s Hill batteries\' own reports.', ['R13', 'R03']),
]

def md(e):
    rows = [('ID', e['id']), ('Requirement IDs', ', '.join(e['rids'])), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']), ('Evidence searched', e['searched']),
            ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', e['tier']), ('Competing values', e['competing']), ('Product marking', e['marking']),
            ('Visual and audio impact', e['impact']), ('Review status', 'internal review only (DEC-006: no public review label)'), ('Owner decision requested', e['owner_q']), ('Agent recommendation', e['rec']),
            ('Status', e['status']), ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + '\n'.join('| %s | %s |' % r for r in rows) + '\n'

# EG-0971: states 11 and 12 and the double canister band
EG971_OLD = ('the 14 guns of XII Corps that serve on 3 July play states 1 to 10 (unlimber, the cycle steps, the recoil, the canister slice chosen by the range to the nearest enemy unit, inferred); the product can also play state 11 (prolonge retire) and state 12 (casualty, melee) but no piece of the real layer retires, is overrun or loses a man (the layer holds no such event; the plan documents Bigelow at Trostle\'s and the fight with the 21st Mississippi), so both stay FAIL (gate Q14.7). The double canister band is a source conflict: the manual prints 150 to 160 yd as an emergency use, the plan about 100 (the product uses the manual\'s figure until the owner decides).')
EG971_NEW = ('the 29 guns that serve in the real scenario (XII Corps 1st NY M, 4th US F, 5th US K on 3 July from the Muhlenberg report; Cabell\'s battalion on 2 July) play states 1 to 10 (unlimber, the cycle steps, the recoil, and a canister slice only where a range is documented or exceeds the combined position uncertainty; EG-GUN-04, inferred); the product can also play state 11 (prolonge retire, from a dated record event) and state 12 (casualty, melee) but no piece of the real layer retires on the field in the real scenario (Bigelow\'s retirement by prolonge, McGilvery R318 p. 882, is recorded as an event of the 9th Massachusetts battery, which the layer places at the Artillery Reserve park on 2 July, not at Trostle\'s) and none loses a man at a minute (McGilvery\'s casualties are an undated aggregate), so both stay FAIL (gate Q14.7; EG-GUN-03). The double canister band is a source conflict carried as the selectable CF-GUN-DOUBLE-CANISTER with no default (EG-GUN-01).')

EG971_K9 = ('the 127 guns that serve in the real scenario (21 batteries: XII Corps 1st NY M, 4th US F and 5th US K on 3 July, Cabell\'s battalion on 2 July, and 17 batteries whose reports print a start and an end, DEC-DELEG-K K9) play states 1 to 9 (unlimber, the cycle steps, the recoil, a round named only where the range is documented or exceeds the combined position uncertainty; EG-GUN-04, inferred); no piece has a resolved range inside 350 yd, so state 10 (canister) is not played in the real scenario; the product can also play state 11 (prolonge retire, from a dated record event) and state 12 (casualty, melee) but no piece of the real layer retires on the field in the real scenario (Bigelow\'s retirement by prolonge, McGilvery R318 p. 882, is recorded as an event of the 9th Massachusetts battery, which the layer places at the Artillery Reserve park on 2 July, not at Trostle\'s) and none loses a man at a minute (McGilvery\'s casualties are an undated aggregate), so both stay FAIL (gate Q14.7; EG-GUN-03). The double canister band is a source conflict carried as the selectable CF-GUN-DOUBLE-CANISTER with no default (EG-GUN-01).')


def main(argv):
    check = '--check' in argv
    idx_p = os.path.join(G, 'register_index.json'); idx = json.load(open(idx_p, encoding='utf-8'))
    by = {e['id']: i for i, e in enumerate(idx)}
    changed = []
    for e in ENTRIES:
        row = {k: v for k, v in e.items() if not (k in ('proposed_id', 'proposed_file') and v is None)}
        if e['id'] in by:
            if idx[by[e['id']]] != row: idx[by[e['id']]] = row; changed.append(e['id'])
        else: idx.append(row); changed.append(e['id'])
        p = os.path.join(G, 'register', e['id'] + '.md')
        if not os.path.exists(p) or open(p, encoding='utf-8').read() != md(e):
            changed.append(p)
            if not check: open(p, 'w', encoding='utf-8', newline='\n').write(md(e))
    i = by.get('EG-0971')
    p = os.path.join(G, 'register', 'EG-0971.md'); t = open(p, encoding='utf-8').read()
    t2 = t
    for a, b in ((EG971_OLD, EG971_NEW), (EG971_NEW, EG971_K9)):
        t2 = t2.replace(a, b)
    if i is not None:
        want = [l for l in t2.splitlines() if l.startswith('| Description |')][0][len('| Description | '):-2]
        if idx[i]['desc'] != want: idx[i]['desc'] = want; changed.append('EG-0971 index')
    if t2 != t:
        changed.append(p)
        if not check: open(p, 'w', encoding='utf-8', newline='\n').write(t2)
    if changed and not check: json.dump(idx, open(idx_p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1); 
    print('changed' if changed else 'current', changed)
    return 1 if (check and changed) else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
