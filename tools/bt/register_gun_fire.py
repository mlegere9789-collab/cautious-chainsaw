"""Adds (idempotently) the register entries EG-GUN-01..04 of the gun fire-record lane (decision K8) to register_index.json and register/EG-GUN-0n.md, and updates the wording of EG-0971.

    python3 -I tools/bt/register_gun_fire.py [--check]

Every figure below is copied from app/data/gun-fire-record.json (tools/bt/build_gun_record.py) or the layer; no value is added here. --check exits 1 when a file differs from what this script writes."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, '..', '..', 'docs', 'battle-theatre', 'GOVERNANCE')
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
 E('EG-GUN-03', 'Firing windows are documented for the XII Corps batteries only; other batteries with drawn guns have none in the layer',
   'evidence missing (when and at what range a battery fired)',
   'Of 54 batteries with guns drawn (335 pieces) the layer now holds fire windows for 4 (29 pieces): 1st NY Light M, 4th US F and 5th US K of XII Corps (Muhlenberg, OR27-1 R314 p. 869-870: "At 4.30 a. m. the two rifle batteries (ten guns) and the two light 12-pounder batteries (ten guns) opened, and fired for fifteen minutes without intermission at a range of from 600 to 800 yards"; "Commenced at 5.30 a. m., and continued firing at intervals until 10 a. m."; Hunt R028 p. 238 and Williams R272 p. 775 agree on the 600 to 800 yd and the fifteen minutes) and, by the placement table, Cabell\'s battalion on 2 July at 16:00 (15 guns). Before this lane only 14 pieces fired because the placement clause for XII Corps was unbounded and Cabell\'s clause was dropped by two defects in the clause code (a clause at exactly the start of a march leg, and an inherited corps double-quick clause that outranked the battalion\'s own). The remaining 50 batteries (306 pieces) are NOT given a firing time: 29 batteries (167 pieces) have a clocked engagement or fire claim in the ledgers positions_A..E that is not yet read into a window (e.g. 5th Maine, 1st NY Light L, 5th US C, the McGilvery, Taft, Huntington and FitzHugh groups, Poague) and each needs a per-report reading; 19 batteries (131 pieces) have only unclocked claims; 2 (8 pieces: Alexander\'s Madison Light and Bath batteries) have none. Other open items: the round fired by the XII Corps batteries is not named in any report (shell and case are the manuals\' use at 600 to 800 yd; tier inferred); the start of the 3 July bombardment differs between Slocum 4 a.m., Geary 3.30, Ruger 4.30 and Candy 3.45 (carried, not resolved; the window uses Muhlenberg\'s 04:30); the pause 04:45 to 05:30 and the "at intervals" cadence to 10:00 are plausible-procedural; Rigby\'s Maryland A is documented as firing from daylight on 3 July (R332 p. 899: 211 shell rounds, "about three hours") but its stage position is unverified and daylight has no clock convention, so it is not wired; the 9th Massachusetts battery stands at the Artillery Reserve park (Spangler) on 2 July in the layer, not at Trostle\'s, so Bigelow\'s documented retirement by prolonge (McGilvery R318 p. 882: "Captain Bigelow retired by prolonge, firing canister", about a quarter to 6 p. m.; Milton R320 p. 886: "prolonges were fixed ... we retired 300 yards") is recorded as an event but cannot play on the field; its casualties (McGilvery: "one officer killed and the others wounded, and more than half his men either killed or wounded") are an undated aggregate and name no gunner at a minute, so states 11 and 12 of the gate Q14.7 stay FAIL.',
   'The reports of artillery commanders give clock times for some engagements only; the others say "afternoon" or name no hour; no report here gives per-gun times.', OWED,
   'Windows for the XII Corps batteries from the Muhlenberg report; the Cabell clause from the placement table; every other battery stays without a window, shown as a gap in the card.',
   'Where a clocked engagement is read from a report the window is documented; the round and the cadence stay inferred.', 'plausible-procedural',
   'Start of the 3 July fire: Slocum 4 a.m., Geary 3.30, Ruger 4.30, Candy 3.45 (not resolved).', 'Tier per part: windows and Bigelow\'s retirement documented, round inferred, cadence and pause plausible-procedural (the entry shows the weakest). Windows carry a source id and a tier; a battery with no window shows the gap, not a firing pose.',
   'Fewer guns fire than the history had; the smoke and the sound of the others are missing until their windows are read.', 'None; the reading of the remaining reports is work, not a decision.', 'Read the 29 clocked ledger claims into windows, one report at a time, with verified quotes; then the 19 unclocked.', ['R13', 'R03']),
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
    t2 = t.replace(EG971_OLD, EG971_NEW)
    if i is not None:
        want = [l for l in t2.splitlines() if l.startswith('| Description |')][0][len('| Description | '):-2]
        if idx[i]['desc'] != want: idx[i]['desc'] = want; changed.append('EG-0971 index')
    if EG971_OLD in t:
        changed.append(p)
        if not check: open(p, 'w', encoding='utf-8', newline='\n').write(t.replace(EG971_OLD, EG971_NEW))
    if changed and not check: json.dump(idx, open(idx_p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1); 
    print('changed' if changed else 'current', changed)
    return 1 if (check and changed) else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
