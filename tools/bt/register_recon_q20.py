#!/usr/bin/env python3
"""Register entries of DEC-RECON-Q20-1 (idempotent): the marked reconstructions made for the cavalry records of gate Q20 and the Q20 classes that stay open.

    python3 -I tools/bt/register_recon_q20.py     writes register/EG-RECON-Q20-{1..15}.md, their search logs, their rows of register_index.json and dated notes on EG-CAV-04, EG-CAV-07, EG-CAV-09 and EG-RECON-ARRIVALS-2-02

EG-RECON-Q20-1 to -10 are read from the 10 reconstruction cards of kit/cavalry_units.json (one entry per card, the number is the card's `register`). Every sentence that says a search found nothing is a statement about the
scripted search named in the entry (patterns and counts: register/search_logs/<id>.json), not a measurement of the record. No quote, name or number is written here that a held text does not print.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
REG, SL = os.path.join(G, 'register'), os.path.join(G, 'register', 'search_logs')
DATE = '2026-12-31'
MARK = '[DEC-RECON-Q20-1]'
OWNER_Q = 'none (work continues); the owner may veto a reconstruction or supply a text that replaces it'
sys.path.insert(0, os.path.dirname(__file__))
from register_recon_roster import md, S  # noqa: E402


# the counts of the scripted search of 2026-12-31 (patterns: the commander's surname or the designation as the table prints it; hits counted over OR27 parts 1 to 3; "arms" = a hit with carbine, sabre, saber, revolver, horses,
# mounted, armed, equipment or uniform within 400 characters). Zero hits mean that no OCR spelling the pattern allows was found: the search is weak for those units and says only that.
SEARCH = {'RECON_RANDOLPH': (0, 0), 'RECON_1IN_IK': (6, 0), 'RECON_1ME_L': (0, 0), 'RECON_6NY_DK': (0, 0), 'RECON_17PA_DH': (0, 0), 'RECON_1NJ_L': (0, 0), 'RECON_1PA_H': (0, 0), 'RECON_6PA_EI': (0, 0), 'RECON_ONEIDA': (7, 1),
          'RECON_PRICE': (0, 0), 'RECON_REGDET': (0, 0), 'RECON_1OH_A': (0, 0), 'RECON_1OH_C': (0, 0)}


def cards():
    c = json.load(open(os.path.join(BT, 'kit', 'cavalry_units.json'), encoding='utf-8'))['cards']
    return sorted(((x['reconstructed_company_card']['register'], k, x) for k, x in c.items() if 'reconstructed_company_card' in x), key=lambda t: int(t[0].rsplit('-', 1)[1]))


def entries():
    out = []
    for reg, kid, c in cards():
        rc = c['reconstructed_company_card']
        cmd = c['commander_printed']
        printed = rc.get('commander_claim')
        out.append((dict(
            id=reg, title='%s: a marked reconstruction card (arms, horses, dress)' % c['name'], rids=['R01', 'R04', 'R16'], cat='evidence missing (cavalry kit card)',
            desc='The Official Records organization table prints this unit (roster unit %s%s); no held text reads its arms, horses or dress, so the kit holds no card for it and gate Q20 (Q20.1, Q20.3, Q20.4, Q20.5) judges a cavalry unit by a card.' % (rc['roster_unit'], (', commander printed: %s, unit record %s' % (cmd, printed)) if printed else ', no commander printed'),
            why='No held text prints the arms, horses or dress of this company or detachment; the plan says "Specifics of Confederate cavalry arms by regiment were not found" (B.6.15.4) and the Union rows cover regiments, not escort companies.',
            searched='The unit record of the roster (history/undrawn, quote, page and offset re-matched by check_undrawn.py) and a scripted search of the held OR27 text, parts 1 to 3, on 2026-12-31 for the commander surname and designation followed by the words carbine, sabre, revolver, horses, mounted, armed, equipment and uniform within 400 characters (register/search_logs/%s.json): the hits that exist are the organization table line and index lines of the unit record; none holds a passage on arms, horses or dress; for most units the pattern found no OCR spelling at all (the search is weak and says only that).' % reg,
            subst='A card %s in kit/cavalry_units.json (tools/bt/kit_src_cavalry.py RECON_COMPANY_CARDS): tier plausible-procedural, no source key, label RECONSTRUCTED, not documented%s; its figures draw %s (flagged gap EG-CAV-11).' % (kid, (', commander %s as the table prints it' % cmd) if printed else ' (no commander printed: one officer figure of rank lieutenant, no name)', "its regiment's printed arms record (inferred)" if c.get('weapon_assignment_ids') else "the army's cavalry default"),
            recon='The unit exists, with its parent and commander, as the unit record says (tier as the record). Its arms, horses and dress are the cavalry default of its army (or, for a detached company of a regiment with a printed arms record, that record): a reconstruction, not a reading. One officer figure (the commander) and one trumpeter are drawn (EG-RECON-Q20-11).',
            tier='plausible-procedural', competing='-', marking='The unit card says RECONSTRUCTED, not documented and names this entry; the manifest flags carry RECONSTRUCTED_not_documented for the officer and the trumpeter.',
            impact='One company or detachment of headquarters escort or guard in the roster; it is drawn where the layer places it (a road of approach is needed: see EG-RECON-Q20-14 for those that have none).', owner_q=OWNER_Q,
            rec='Replace the card when a held text reads the unit\'s arms, horses or dress.', status='open'),
            [S('OR27 parts 1 to 3 (held text)', 'scripted pattern search: commander surname or designation, then arms words within 400 characters', 'not found', 'designation hits %d, of them with an arms word within 400 characters %d (for Oneida the one such hit is the table line of the Army headquarters, which prints other units; it says nothing of this company\'s arms). Zero hits mean that no OCR spelling the pattern allows was found, so the search is weak for this unit; the 400-character window is a limit of the search.' % SEARCH[kid.split('.')[-1]], date=DATE)]))
    out.append((dict(
        id='EG-RECON-Q20-11', title='Officer and trumpeter figures of the cavalry units; the officer figure has the explicit no-long-arm item; the Confederate cavalry draw a captured Federal bridle, sabre and bugle', rids=['R04', 'R16'], cat='evidence missing (rank structure of a cavalry unit)',
        desc='Every figure of a cavalry unit was rank private (PDF B.5: company officers "not sourced"); gate Q20.3 asks for a trooper, an officer and a trumpeter among the figures, a saddle and a bridle among the accoutrements and a carbine, a sabre and a revolver among the arms, and counts a `weapon` item on every figure. Seven Confederate units had a saddle but no bridle and no sabre (EG-CAV-09).',
        why='No cavalry regulation, tactics or equipment manual is held (EG-CAV-09, searched by name in tmp/library, tmp/digits2, tmp/kit-plan on 2026-12-30 and by pattern in OR27 parts 1 to 3 on 2026-11-24): the number of company officers, of trumpeters and the Confederate bridle, sabre and instrument have no held source.',
        searched='EG-CAV-09 search log (2026-11-24) and its note of 2026-12-30; OR27-1-R336 Pleasonton pp. 909 and 912 prints carbines, pistols and sabers taken from the Confederate cavalry (a lead, not a kit source). No new search was run for this entry.',
        subst='(1) ONE OFFICER FIGURE per cavalry unit, the unit\'s commander as the kit card prints him (rank word of `commander_printed`: Col, Lt Col, Maj give field officer, Capt captain; the card of the Regular detachments prints none: lieutenant, marked); a card with no printed rank gets none (nothing invented). No company officers are drawn (their number is not held). (2) ONE TRUMPETER figure (role trumpeter) carrying a bugle, plausible-procedural (captured for a Confederate unit: the Union default\'s instrument). (3) THE OFFICER-VS-Q20.3 WEAPON CONFLICT: the manifest rule gives an officer no long arm (manifest.mjs, bit-identical to the reference) while Q20.3 counts a weapon item on every figure. The route chosen changes no record and invents no weapon: the officer\'s `weapon` field is the explicit item weapon_none_officer_no_long_arm (tier inferred, owner rule:no long arm, the weapon-field counterpart of bayonet_none_not_applicable), added in app/src/history/figures.mjs after the port\'s own result and accepted by the B.6.12 validator for the officer figure of a cavalry unit only; the renderer draws no long arm for it. A sergeant is NOT drawn as the officer (the gate\'s `rank != private` would pass on one without the item being an officer). (4) CONFEDERATE FURNITURE: default.confederate.cavalry gains the captured Federal bridle (bridle_union_cav, share some) and the captured Federal M1860 light cavalry sabre (m1860_light_cav_saber, share some), each plausible-procedural, flagged, captured, RECONSTRUCTED, not documented.',
        recon='Accepted as a delegated reversible decision (DEC-RECON-Q20-1). The figures are placed in the front rank beside the colour guard (the layer\'s choice, not a record). Number of buglers, of officers beyond the commander, the share of Confederate troopers with a bridle or sabre are open (the weights are tuning parameters).',
        tier='plausible-procedural', competing='the number of trumpeters per regiment; whether a Confederate trooper carried a sabre (OR27-1-R336 prints sabres taken from the Confederate cavalry)', marking='Manifest flags RECONSTRUCTED_not_documented:officer_figure_is_the_printed_commander(EG-CAV-09) and RECONSTRUCTED_not_documented:trumpeter_figure(EG-CAV-09); kit entries say RECONSTRUCTED, not documented.',
        impact='Two figures of every cavalry unit change rank and equipment; Confederate cavalry troopers draw a bridle or sabre in a share of the figures.', owner_q=OWNER_Q,
        rec='Keep the marks until a manual or return gives the number of officers and trumpeters and the Confederate furniture.', status='open'),
        [S('EG-CAV-09 search log', 'register/search_logs/EG-CAV-09.json', 'not found', 'The earlier searches stand (no Confederate cavalry bridle, halter or sabre by regiment; no manual held); no new search for this entry.', date=DATE)]))
    out.append((dict(
        id='EG-RECON-Q20-12', title='The three dismounted fights with no printed share are drawn with a marked share: 9th New York, 6th Michigan, 1st Vermont', rids=['R04', 'R16'], cat='evidence missing (share of a cavalry regiment dismounted)',
        desc='DM-DEVIN-9NY-JUL1 ("dismounting the rest of his available force", no fraction), DM-CUSTER-6MI-JUL2 ("two squadrons dismounted", the regiment\'s company count not in the kit) and DM-FARNSWORTH-1VT-JUL3 (Companies A, D, E and I dismounted, the company count not in the kit) had share null and drew nobody dismounted (EG-CAV-04).',
        why='No held text prints the fraction of the 9th New York, the company count of the 6th Michigan or of the 1st Vermont.',
        searched='kit/cavalry_units.json cards (companies_printed), history/cavalry.mjs DISMOUNTS; no new text read.',
        subst='9th New York: share 1 ("the rest of his available force" read as the whole regiment, plausible-procedural). 6th Michigan: two squadrons of PEER_COMPANIES = 10 companies at two companies to the squadron = 0.4. 1st Vermont: 4 companies of 10 = 0.4. PEER_COMPANIES is the median of the seven company counts the kit\'s Union cavalry cards print (3rd Indiana 6, 12th Illinois 4, 6th New York 6, 1st Maryland 11, 1st Maine 10, 1st West Virginia 10, 7th Michigan 10). One man in four holds the horses (the plan\'s rule, EG-CAV-03).',
        recon='Shares are the upper readings of the printed words, marked plausible-procedural (share_tier); the card and the record say so.', tier='plausible-procedural', competing='the 9th New York share could be less than 1 ("available" may exclude men)', marking='share_tier plausible-procedural and share_basis on the record; cavalry.mjs states the rule.',
        impact='The 9th New York, 6th Michigan and 1st Vermont draw dismounted men and horse holders in their windows.', owner_q=OWNER_Q, rec='Replace the share when a report prints a fraction or the regiment\'s company count.', status='open'),
        [S('kit/cavalry_units.json', 'cards companies_printed', 'found', 'Seven Union cavalry cards print a company count; the 6th Michigan and the 1st Vermont print none.', date=DATE)]))
    out.append((dict(
        id='EG-RECON-Q20-13', title='Horse artillery batteries: the manifest (Q20.3) and horses (Q20.4) of gate Q20 are not met; the crews are drawn afoot', rids=['R04', 'R16'], cat='evidence missing / product work',
        desc='15 horse batteries (the Stuart horse artillery 6, Jackson\'s battery of Jenkins\' brigade 1 and the Union cavalry artillery 8) are judged by gate Q20.3 (every figure an item in every field, saddle and bridle, carbine, sabre and revolver, an officer and a trumpeter) and Q20.4 (one horse for every drawn trooper, mounted in the world). The product draws their crews as artillery on foot with no horse.',
        why='The plan\'s own table (B.6.14.5, a weak blog source) says horse-artillery cannoneers each rode an individual horse, with two extra men as horse-holders; no held text gives the arms of a horse battery\'s men (no carbine is assigned to them by any source), so a carbine on every figure would be invented. Drawing the crews mounted is product work of the world model (klass, crews at the pieces), not a record.',
        searched='BIBLE/plan-clean.txt B.6.14.5 (horse-artillery cannoneers; "two buglers, guidon-bearer, orderly"); the kit artillery default fields; no new text read.',
        subst='None applied: the batteries stay failing in Q20.3 and Q20.4 and the gap is visible here. NOT claimed: that horse artillery crews carried carbines.', recon='The strongest evidence-based reconstruction is mounted crews, one horse each (the plan\'s table, tier inferred, weak source) with the sabre and revolver the kit gives, and two horse-holders per gun; it needs the world model to draw a battery as mounted figures and dismounted detachments and is not built.',
        tier='plausible-procedural', competing='-', marking='The unit card lists the crews as drawn afoot.', impact='15 batteries; Q20.3 and Q20.4 FAIL (30 items).', owner_q='Authorise the product work (mounted crews and horse-holders for horse artillery), or accept the crews afoot.',
        rec='Build mounted horse-artillery crews as a separate lane; do not give them carbines.', status='open'),
        [S('BIBLE/plan-clean.txt', 'B.6.14.5 horse-artillery cannoneers', 'found', 'Lines 19496-19498 and 19545-19547: cannoneers mounted, each an individual horse, two horse-holders (weak source: a blog).', date=DATE)]))
    out.append((dict(
        id='EG-RECON-Q20-14', title='Cavalry units that are in the roster and not drawn: seven of the ten merged escort companies (no road of approach, or no strength figure); Jackson\'s battery joins the road conflict of Jenkins\' brigade', rids=['R04', 'R16'], cat='evidence missing (road of approach)',
        desc='Seven of the ten merged companies (Randolph\'s company, 1st Indiana Cos I and K, 17th Pennsylvania Cos D and H, 6th Pennsylvania Cos E and I, Oneida Cavalry, the Regular detachments, 1st Ohio Co C) are units of the roster and are not drawn: the ledger prints no road for them or any unit above them and the sibling-road rule is not applied where the siblings name different roads (EG-CAV-07), or the record gives them no strength figure.',
        why='No held text prints the road of these headquarters escorts, or their strength; no road is invented.',
        searched='history/arrivals.json, app/data/sibling-approach.json, app/data/placement.json; the OR27 unit records; no new text read.',
        subst='The units stay in the roster as visible units that are not drawn (Q20.2 FAIL, registered here). Jackson\'s battery (a unit of Jenkins\' brigade) is added to the units of the road conflict CF-ROAD-STUART-WLEE (app/tools/build-reconstructions.mjs): it is drawn on the same selectable readings as its brigade (York Pike as the starting view, RECONSTRUCTED, not documented), because a battery of the brigade marched with it; this is a reconstruction of the same tier as the brigade\'s (EG-RECON-ARRIVALS-2-02).',
        recon='Escorts and guards travel with their headquarters; where the headquarters has no printed road neither do they.', tier='plausible-procedural', competing='-', marking='The holding strip lists the units with this entry.', impact='7 units not drawn; Q20.2, Q20.3, Q20.4 FAIL for each (21 items).',
        owner_q=OWNER_Q, rec='Read a road for each headquarters in the arrivals lane; then the escorts follow it.', status='open'),
        [S('history/arrivals.json', 'entries of the seven units', 'not found', 'entry_status: no road or direction of approach is printed in the ledger for the unit or any unit above it (or: the record gives no figure).', date=DATE)]))
    out.append((dict(
        id='EG-RECON-Q20-15', title='Three headquarters escort companies stay out of the roster: the 1st New Jersey Co L, the 1st Pennsylvania Co H (Sixth Corps) and the Pennsylvania cavalry regiment of Col. R. Butler Price (Provost Marshal General)', rids=['R01', 'R04'], cat='evidence missing (place on the ground)',
        desc='The three units are confirmed by unit records of the organization table (kit-links.json `added_deferred`). Each has a road of approach and no place on the loaded ground, so the layer would show it only where its road leaves the ground; the rule of DEC-GROUND-EXTEND-1 is that no unit stands at the edge of the ground.',
        why='No held text prints a place for a Sixth Corps or provost escort on the ground; the 4th New Jersey is held for the same reason (EG-RECON-ROSTER-4).',
        searched='history/arrivals.json, app/data/sibling-approach.json, app/data/placement.json; the unit records; no new text read.', subst='None: the units are not merged, each with its reason in kit-links.json `added_deferred` (tools/bt/write_roster_out.py EDGE_COMPANIES). They are NOT dropped: they are listed here and in the register of the roster.',
        recon='Merge them when a report gives their place; their cards are built then (the kit_src_cavalry table names their commanders as the table prints them: Capt Craft for both Sixth Corps companies, Col Price).', tier='plausible-procedural', competing='-', marking='Listed in kit-links.json and here; not drawn.',
        impact='Three units of the Official Records table are missing from the roster (visible gap).', owner_q=OWNER_Q, rec='Read a place for each headquarters escort in the arrivals lane, then merge.', status='open'),
        [S('history/arrivals.json', 'entries of the three units', 'found', 'a road of approach is printed (Baltimore Pike, Taneytown Road) and no place after arrival.', date=DATE)]))
    return out


NOTES = [
    ('EG-CAV-09', 'Autonomous substitute applied', 'applied as marked reconstructions (EG-RECON-Q20-11): the captured Federal bridle and M1860 sabre for the Confederate cavalry default, an officer figure (the printed commander) and a trumpeter figure with a bugle for every cavalry unit, the officer\'s weapon field the explicit no-long-arm item. Recorded as a delegated reversible decision (DEC-RECON-Q20-1); the owner may veto.'),
    ('EG-CAV-04', 'Strongest evidence-based reconstruction', 'the three open dismounted shares (9th New York, 6th Michigan, 1st Vermont) are marked plausible-procedural shares now (EG-RECON-Q20-12).'),
    ('EG-CAV-07', 'Evidence searched', 'Jackson\'s battery is drawn on the road conflict of Jenkins\' brigade (EG-RECON-Q20-14); 7 of the 10 headquarters escort companies merged by DEC-RECON-Q20-1 are not drawn for want of a road or a strength figure (EG-RECON-Q20-14).'),
    ('EG-RECON-ARRIVALS-2-02', 'Strongest evidence-based reconstruction', 'Jackson\'s battery (cs-cav-jenkins-jacksonbattery) is a unit of CF-ROAD-STUART-WLEE as of DEC-RECON-Q20-1 (the same readings as its brigade, marked RECONSTRUCTED, not documented).'),
]
FIELD = {'Evidence searched': 'searched', 'Strongest evidence-based reconstruction': 'recon', 'Autonomous substitute applied': 'subst'}


def main():
    idx_path = os.path.join(G, 'register_index.json')
    idx = json.load(open(idx_path, encoding='utf-8'))
    items = entries()
    for e, log in items:
        with open(os.path.join(REG, e['id'] + '.md'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(md(e))
        with open(os.path.join(SL, e['id'] + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(log, f, indent=1, ensure_ascii=False)
            f.write('\n')
        row = {'id': e['id'], 'title': e['title'], 'rids': e['rids'], 'cat': e['cat'], 'desc': e['desc'], 'why': e['why'], 'searched': e['searched'], 'subst': e['subst'], 'recon': e['recon'], 'tier': e['tier'],
               'competing': e['competing'], 'marking': e['marking'], 'impact': e['impact'], 'owner_q': e['owner_q'], 'rec': e['rec'], 'status': e['status'], 'source_file': 'tools/bt/register_recon_q20.py'}
        idx = [x for x in idx if x.get('id') != e['id']] + [row]
    for eid, field, text in NOTES:
        row = next(x for x in idx if x['id'] == eid)
        key = FIELD[field]
        if text[:60] not in row[key]:
            row[key] = row[key] + ' %s %s %s' % (MARK, DATE, text)
        p = os.path.join(REG, eid + '.md')
        lines = open(p, encoding='utf-8').read().split('\n')
        for i, ln in enumerate(lines):
            if ln.startswith('| %s | ' % field):
                lines[i] = '| %s | %s |' % (field, row[key])
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(lines))
    with open(idx_path, 'w', encoding='utf-8') as f:
        json.dump(idx, f, indent=1, ensure_ascii=False)
    print('registered %d entries; index %d' % (len(items), len(idx)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
