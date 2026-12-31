#!/usr/bin/env python3
"""Register entries of DEC-RECON-ROSTER-1 (idempotent): the marked reconstructions and the open items of the roster merge.

    python3 -I tools/bt/register_recon_roster.py      writes register/EG-RECON-ROSTER-{1,2,3,4}.md, their search logs and their rows of register_index.json

The unit lists are read from history/undrawn/kit-links.json and roster-additions.json, so a rebuild keeps the register in step. Every sentence that says a search found nothing is a statement about a
search whose pattern and count are in the gap record of the group file it names; nothing here is a measurement of the record.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
REG, SL = os.path.join(G, 'register'), os.path.join(G, 'register', 'search_logs')
DATE = '2026-12-30'
OWNER_Q = 'none (work continues); the owner may veto the placeholders (a unit of the roster that is not drawn) or ask for a text that would replace one'


def md(e):
    rows = ['# %s: %s' % (e['id'], e['title']), '', '| Field | Content |', '|---|---|',
            '| ID | %s |' % e['id'], '| Requirement IDs | %s |' % ', '.join(e['rids']), '| Category | %s |' % e['cat'], '| Description | %s |' % e['desc'],
            '| Why literal 100%% is not possible or blocked | %s |' % e['why'], '| Evidence searched | %s |' % e['searched'], '| Autonomous substitute applied | %s |' % e['subst'],
            '| Strongest evidence-based reconstruction | %s |' % e['recon'], '| Confidence tier | %s |' % e['tier'], '| Competing values | %s |' % e['competing'],
            '| Product marking | %s |' % e['marking'], '| Visual and audio impact | %s |' % e['impact'], '| Review status | internal review only (DEC-006: no public review label) |',
            '| Owner decision requested | %s |' % e['owner_q'], '| Agent recommendation | %s |' % e['rec'], '| Status | %s |' % e['status'], '| Owner decision and date | (filled only from the Decision Log) |', '']
    return '\n'.join(rows)


def S(src, loc, result, note, date=None):
    return {'source_id': src, 'locator': loc, 'date_searched': date or DATE, 'result': result, 'note': note}


def entries():
    doc = json.load(open(os.path.join(BT, 'history', 'undrawn', 'kit-links.json'), encoding='utf-8'))
    links = doc['links']
    dfr = doc.get('deferred', [])
    ngun = sum(1 for x in dfr if 'gun lane' in x['deferred'])
    ninf = sum(1 for x in dfr if 'infantry-fire' in x['deferred'])
    adef = doc.get('added_deferred', [])
    ncav = sum(1 for x in adef if x['arm'] == 'cavalry')
    nart = sum(1 for x in adef if x['parent'] in ('cs-3c-anderson-cutts', 'cs-3c-pender-poague'))
    nother = len(adef) - ncav - nart - sum(1 for x in adef if 'Richmond' in x['roster_name'])
    nrh = sum(1 for x in adef if 'Richmond' in x['roster_name'])
    ITEM7 = ("  (7) %d `add` records of the group files that no kit record names are still held back, each with its reason in `kit-links.json` `added_deferred`: %d cavalry companies of headquarters escorts and guards (gate Q20 judges a cavalry unit by a kit card, and no held text reads the arms, horses or dress of these companies; merged without a card they add about five FAIL items each) and %d Richmond Howitzers (the roster carries the joint unit of the kit record). The 64 batteries and two infantry units that DEC-RECON-ROSTER-1 held back are merged (DEC-RECON-ROSTER-2), CS.SCSSBN is linked (its evidence line moved to the group cs-pender), six more units with no kit record are merged with a marked reconstruction row (EG-RECON-ROSTER-6) and, by DEC-RECON-ROSTER-3, the Sumter Battalion's three companies and Poague's four batteries (windows re-read per battery: EG-RECON-ROSTER-9), the 4th New Jersey (a place read from the words of Wright and Nevin: EG-RECON-ROSTER-7) and the section of Battery H, 3d Pennsylvania Heavy Artillery (two guns printed by McGilvery) are merged." % (len(adef), ncav, nrh))
    ph = sorted(l['roster'] for l in links if l.get('reconstruction'))
    five = [l['roster'] for l in links if l['kit'] == 'US.5NY_INF']
    joint = [l['roster'] for l in links + doc.get('deferred', []) if l['kit'] == 'CS.ART.2nd_and_3rd_Richmond_Howitzers']
    blk = [l['roster'] for l in links + doc.get('deferred', []) if l['kit'] == 'CS.5ALBN']
    out = []
    out.append((dict(
        id='EG-RECON-ROSTER-1', title='Three kit records that the Official Records tables do not print as units are carried by the roster as marked placeholders that are not drawn', rids=['R01', 'R03', 'R04', 'R07'], cat='evidence missing (unit of the roster)',
        desc='The verified table holds three records that no held non-lead text prints as a unit of the Gettysburg order of battle: US.5NY_INF (the Duryee Zouaves, which the kit itself marks absent from Gettysburg), CS.SS_GENERIC ("other Confederate sharpshooter battalions, about 16 fielded", a generic record cited to a compilation of 1910 that is not among the held texts) and CS.OTHERS (the catch-all of the plan\'s dress tables for brigades it does not describe). Gate Q01.2 asks that the layer and the table agree unit by unit, so the roster carries one placeholder each: %s.' % ', '.join(five + ph),
        why='No held text counts the sharpshooter battalions of the army or names a unit "others"; the 5th New York is silent in the Fifth Corps table and called "the old Fifth New York" in a compilation of 1902, and no held text states the date of its muster-out in a quotable line (the volume of 1900 describes it in a damaged text layer).',
        searched='Gap records of the group files cs-cav-hq (generic-sharpshooters, generic-others) and the unit record of us-5c (us-5c-5ny): OR27-2 table R424 pp. 283-291 and R425; OR27-1 R009; the full text of OR27 parts 1 and 2 for sharpshooter(s); NY3 section NY3-S005 (the 146th New York sketch); search logs in register/search_logs/EG-RECON-ROSTER-1.json.',
        subst='A unit of the roster with status never_on_field and the word RECONSTRUCTED, not documented on its card; nothing is drawn (the men of sharpshooter battalions are drawn from regiments the layer already draws; the Duryee Zouaves are off the field). The status carries no historical claim of its own beyond the kit\'s record for the 5th New York; for the two generic records it only keeps them out of the drawing.',
        recon='tier plausible-procedural for the two placeholders and inferred for the 5th New York (never on the field: the table of the Fifth Corps prints no Fifth New York Infantry; the 146th New York received men from "the old Fifth New York"). Nothing above that is claimed.',
        tier='plausible-procedural', competing='-', marking='The unit card says RECONSTRUCTED, not documented, names this entry and says the unit is not drawn.',
        impact='None on the drawing: the three units are not drawn. They add three units to the roster (Q01.2 and the table agree) and three Q01.3/Q01.4 items that are BLOCKED-INPUT (no strength is printed).', owner_q=OWNER_Q,
        rec='Keep the placeholders until a text that prints the unit (or the retirement of the kit record by the evidence plan) replaces them.', status='open'),
        [S('OR27-2-R424', 'tools/bt/or27_find.py normalised search of the held OR27 volume 2; the table pages 283-291', 'negative', 'No line of the table is a sharpshooter battalion of the army at large or a unit "others".'),
         S('OR27-1-R009', 'the held OR27 volume 1; the table of the Fifth Corps (printed pp. 160-161)', 'negative', 'No Fifth New York Infantry is a line of the Fifth Corps (the 5th New York of the table is the cavalry regiment of Kilpatrick\'s division, printed p. 167).'),
         S('NY3-S005', 'the held New York at Gettysburg (1902) vol. 3, the sketch of the 146th New York, p. 968', 'found', 'Quoted: "receiving additions from the old Fifth New York (Duryea Zouaves)".'),
         S('BIGELOW-1910', 'the compilation that the kit cites for CS.SS_GENERIC (BIG-S002, p. 27)', 'unreachable', 'not among the texts of the group files (sources.json of history/undrawn); the kit line army-hq:0152 quotes it as inferred; not re-read here.')]))
    out.append((dict(
        id='EG-RECON-ROSTER-2', title='The 2d and 3d Richmond Howitzers are two batteries in the table and one record in the kit: the roster carries one unit until the evidence lines are split', rids=['R01', 'R03', 'R04', 'R07'], cat='evidence missing (split of a joint record)',
        desc='The table prints the 2d Richmond (Virginia) Howitzers (Capt. David Watson) and the 3d (Capt. B. H. Smith, jr.) as two lines; the kit holds one battery record whose roster, guns and casualties lines state the two together (cs-art-2c:0062, 0063, 0064, 0080, 0116). The group file carries one joint unit, %s, which the roster holds since DEC-RECON-ROSTER-2 (with the other batteries of the First Virginia Artillery); the two separate batteries of the group file are held back (EG-RECON-ROSTER-4 item 7) so that the pair is not drawn twice.' % ', '.join(joint),
        why='The evidence format holds one unit per line; splitting a joint line needs new lines per battery, written from the page, and none is written in this pass.',
        searched='history/undrawn/cs-2c-rodes-resart.jsonl records for the two entries and the joint unit; kit/evidence/cs-art-2c.jsonl lines named above.',
        subst='One roster unit, marked in its note; the drawn figure is the builder\'s marked reconstruction for one battery (EG-RECON-STR-1), so the layer under-draws the pair by one battery.',
        recon='Two batteries: 2d (Watson), 3d (Smith), each with its own guns and losses once the lines are split (the evidence lines already name each battery in their text).',
        tier='inferred', competing='-', marking='The unit card says the unit joins two batteries and names this entry.', impact='One battery fewer drawn than the table prints.', owner_q=OWNER_Q,
        rec='Split the five lines into per-battery lines in a later evidence pass and replace the joint unit by the two units the group file already confirms.', status='open'),
        [S('OR27-2-R424', 'table p. 288, the lists of the Artillery Reserve of the Second Corps', 'found', 'Two lines: "2d Richmond (Virginia) Howitzers, Capt. David Watson" and "3d Richmond (Virginia) Howitzers, Capt. B. H. Smith, jr." (text layer damaged in places).')]))
    out.append((dict(
        id='EG-RECON-ROSTER-3', title='Two bodies of sharpshooters of one division or brigade are drawn from regiments the layer already draws', rids=['R01', 'R03', 'R10'], cat='modelling limit (double count of men)',
        desc='%s is Blackford\'s corps of sharpshooters of Rodes\' division (R527) and the select battalion of Haskell in McGowan\'s brigade (R557; merged, DEC-RECON-ROSTER-2) is the other. If their men were detailed from the regiments of the division or brigade (no held text says how either body was made up), those regiments are drawn at their full figures and a unit drawn for the body would draw the same men twice.' % ', '.join(blk),
        why='No held text gives the strength of the corps of sharpshooters or says whether the regiments\' figures are net of it.', searched='OR27-2 R527 (Blackford) read in full for the corps and its size: no figure; R557 (Perrin) for the battalion: no figure.',
        subst='The unit is drawn with the builder\'s marked reconstruction of its strength (EG-RECON-STR-1) like every unit with no printed figure; the double count is flagged here, not corrected.',
        recon='A figure for the body taken out of the figures of its regiments, once a text gives it.', tier='plausible-procedural', competing='-', marking='The unit card carries the strength mark of EG-RECON-STR-1 and this entry.', impact='A few hundred figures drawn twice at most (the size of one battalion of the army).', owner_q=OWNER_Q,
        rec='Keep drawn and marked; revisit when a figure for the corps is read.', status='open'),
        [S('OR27-2-R527', 'tools/bt/or27_find.py; Blackford\'s report printed pp. 597-598', 'negative', 'The report gives the loss ("not more than 20 killed and wounded") and no strength of the corps.')]))
    out.append((dict(
        id='EG-RECON-ROSTER-4', title='Open items of the roster merge: units confirmed in the group files that are not merged, and conflicts between the roster and the table that are carried', rids=['R01', 'R04', 'R07'], cat='evidence missing / source conflict',
        desc='(1) CS.SCSSBN is Haskell\'s sharpshooter battalion of McGowan\'s brigade (Perrin, R557): linked by DEC-RECON-ROSTER-2, its kit evidence line moved from army-hq:0151 to cs-pender:0215 (same quote, offset and tier inferred). (2) The roster\'s 3rd Georgia Sharpshooters under Wofford has no support in the table, which prints the 3d Georgia Battalion under Wright (gap record of cs-1c-mclaws). (3) The 102d Pennsylvania: the text layer does not show which footnote its mark points to (gap record of us-6c-3d-art); no absence is recorded. (4) The company of Minnesota sharpshooters stands in Smyth\'s brigade in the table and with the 1st Minnesota in the Minnesota texts. (5) Lockwood\'s brigade (unassigned during the battle), the 1st Maryland Battalion (with Ewell\'s corps) and the 1st Massachusetts Cavalry (with the Sixth Corps) are printed with another formation than the roster gives them. (6) 31 `add` records of the group files that no kit record names (headquarters escorts and guards, the Sumter Battalion companies, Poague\'s four batteries, Jackson\'s battery, the two Richmond Howitzers): 17 are merged (6 by DEC-RECON-ROSTER-2 with a row of the verified table that is a marked reconstruction, EG-RECON-ROSTER-6; 11 by DEC-RECON-ROSTER-3) and the rest are held back (item 7).' + ITEM7 + '',
        why='Each item needs either a new evidence line, a text that prints the missing word, or an owner choice between two readings.', searched='The gap and unit records of the group files named; no new search beyond those recorded there.',
        subst='The roster keeps what it has for items 2 to 5; the units of item 7 are not added.', recon='The records of the group files carry the strongest statement the held texts support, with their tier.', tier='inferred', competing='Minnesota company: Smyth\'s brigade (table position) against Harrow\'s (kit and Minnesota texts); Lockwood: unassigned (table) against the First Division (roster).',
        marking='The unit cards that exist carry the gap or the conflict; the units not merged have none.', impact='Item 7: %d records of the group files are not in the roster.' % len(adef), owner_q='none (work continues); the owner decides the Minnesota company\'s parent and Lockwood\'s parent if the two readings are to be a scenario', rec='Write a cavalry kit card from a source for each company (item 7) and split the joint Richmond Howitzers record (EG-RECON-ROSTER-2), then merge the %d.' % len(adef), status='open'),
        [S('OR27-2-R557', 'Perrin\'s report printed p. 663, offset 2471059', 'found', 'Quoted: "Capt. William T. Haskell, in command of a select batialion of sharpshooters".'),
         S('OR27-2-R424', 'table p. 283 (Wofford) and p. 288 (Wright)', 'found', 'Wofford: five units; Wright: "3d Georgia Battalion: Maj. George W. Ross".')]))
    # DEC-RECON-ROSTER-2: the guns of a battalion that the roster made a formation of batteries, and the rows of the units with no kit record
    vb = json.load(open(os.path.join(BT, 'kit', 'verified_batteries.json'), encoding='utf-8'))
    share = sorted(k for k, r in vb['batteries'].items() if any(x.get('rule') == 'RQ-GUN-BATTALION' for x in r.get('reconstructions', [])))
    added = sorted(a['roster'] for a in doc.get('added', []))
    out.append((dict(
        id='EG-RECON-ROSTER-5', title='The guns that a battalion prints once are drawn by its batteries: the printed figures are kept and the guns left over are shared evenly among the batteries that have no figure', rids=['R01', 'R03', 'R04', 'R13'], cat='evidence missing (division of a printed total among units)',
        desc='For %d batteries of the roster (%s) the table holds no figure of the guns on the scene days, while the battalion or formation they belong to prints one total of the guns present (Pendleton\'s table for the Confederate battalions, Hunt\'s for the Union horse artillery) and some of its batteries print a figure of their own. Before the merge the battalion was one leaf unit that drew its total; as a formation it draws nothing of its own.' % (len(share), ', '.join(share)),
        why='The verified table holds no figure of the guns on the scene days for these batteries (their rows are gaps, or hold only figures of other dates or of guns lost, disabled or detached), and the lines it holds for the battalion or formation are one total; the kit gap searches of the rows say what was searched. This pass read no new text.',
        searched='kit/verified_batteries.json rows of the batteries and of their formations (every line carries its evidence ids and quote; the gap searches of the rows are in kit/evidence/*.jsonl); the group files of history/undrawn for the unit records. No new text was read and no new negative search is claimed by this entry.',
        subst='tools/bt/recon_q14_guns.py rule RQ-GUN-BATTALION: a battery with a printed figure of the scene days keeps it; the guns that the total of the formation leaves over (total less the printed figures) are shared evenly among the batteries with no figure, the remainder to the first (order of the unit ids), as the members of a printed entry share it (kit_shared_entries.split). Not applied where the printed figures already use the whole total or where the formation prints two different totals of the scene days: those batteries stay visible gaps. The rules RQ-GUN-ARRIVAL, -STATE and -LATER set aside, with a mark, the figures that cannot be compared with the layer for these batteries (a figure dated before the gate of the battery\'s line of command, a date on which only lost, disabled or detached guns are printed, a figure of the guns present dated after the battle days beside an engaged figure of the battle days).',
        recon='Each share is the total of the battalion less the printed figures of its other batteries, divided as evenly as whole guns allow. It is the strongest reading the held figures give; the true division is not printed. The sum of the batteries equals the printed total wherever the rule applies.',
        tier='plausible-procedural', competing='the Washington Artillery: the battalion prints ten pieces (eight Napoleons and two howitzers held in reserve), its four companies\' engaged figures sum to eight, and the two howitzers are drawn by no company; the First Virginia Artillery: 20 present after the campaign (undated) against 18 engaged on 1 to 3 July, its four batteries\' figures sum to 18 and 18 are drawn', marking='The card of each battery names this entry and says RECONSTRUCTED, not documented, with the formation, the total and the share; the battery-guns record carries the rule and the statement.',
        impact='The guns of the battalions are drawn again, by battery: the layer\'s totals are unchanged except the four guns that no battery\'s figure accounts for (two howitzers of the Washington Artillery and two guns of the First Virginia Artillery: not drawn).', owner_q=OWNER_Q,
        rec='Keep the shares marked until a report that prints the guns of a company replaces them.', status='open'),
        [S('kit/verified_batteries.json', 'the formation rows named in the rule and the evidence ids of their lines (for the horse artillery: us-art-reserve-horse:0186, OR27-1-R028 p. 241, "44 3-inch guns")', 'found', 'One total of the guns present for the formation, as the table holds it; the shares are computed from it by tools/bt/recon_q14_guns.py, not read.', date='2026-12-31')]))
    out.append((dict(
        id='EG-RECON-ROSTER-6', title='Units that the group files confirm and no kit record names are carried by the roster with a row of the verified table that is a marked reconstruction', rids=['R01', 'R03', 'R04', 'R07'], cat='evidence missing (row of the verified table)',
        desc='%d units of the Official Records tables (%s) are confirmed by a unit record of a group file (a quote of the held volume) and are named by no kit record, so the kit evidence pass holds no line for their commander, strength, arms or dress.' % (len(added), ', '.join(added)),
        why='The kit evidence pass reads the units of the kit and of the roster it was given; these units were found afterwards, in the tables, by the roster pass of DEC-RECON-ROSTER-1.',
        searched='The unit records of the group files named in kit-links.json `added` (each with its quote, page and offset, re-matched by history/undrawn/tools/check_undrawn.py); the kit evidence of the table holds no line for the units.',
        subst='The unit is in the roster (tools/bt/roster_merge.py, flags roster_addition and reconstructed_roster_row) and its row of kit/verified_oob.json carries the reconstruction RQ-ROSTER-ROW, tier inferred, statement beginning RECONSTRUCTED, not documented; its status is unverified.',
        recon='The existence, parent and designation of the unit are the unit record\'s (documented or inferred as its tier says). Its commander, strength, arms and dress are NOT filled in: no row of the table states a figure for it.',
        tier='inferred', competing='-', marking='The unit card says the unit has no row verified by the kit pass and names this entry; no figure is drawn for a unit with no strength.',
        impact='%d units join the roster as units with no strength figure: they are not drawn (the record gives no figure for them) and show on the holding strip with this entry.' % len(added), owner_q=OWNER_Q,
        rec='Read the commander, strength and arms of each unit in a later evidence pass and replace the marked row.', status='open'),
        [S('history/undrawn', 'the unit records named in kit-links.json `added`', 'found', 'Each unit is a unit record of action add with its quote, page and offset, re-matched by check_undrawn.py (the checker passes on every group file).', date='2026-12-31')]))
    # DEC-RECON-ROSTER-3: the places, figures and windows of the units the pass of DEC-RECON-ROSTER-2 left without a path or a window
    out.append((dict(
        id='EG-RECON-ROSTER-7', title='Places and roads of units that the roster merge added and no report places: read from the words of a report about the formation or the commander they stand with, plausible-procedural', rids=['R01', 'R03', 'R04', 'R06'], cat='evidence missing (place and road of a unit)',
        desc='Eight units of the roster had a road and no place on the ground, or neither (Q06.3): the 4th New Jersey (three companies), the provost guard of Wright\'s First Division of the Sixth Corps; Jackson\'s (Virginia) Battery of Jenkins\' brigade; the two headquarters guards (8th New York, one company, Eleventh Corps; 12th New York, Companies D and E, Fifth Corps); Gen. Hancock as the commander at the front on 1 July; the chief of artillery of the First Corps (Walton); and the two army headquarters with the command of the provost-marshal-general and the Signal Corps under the Union one. No held report prints a place for any of them.',
        why='The records of the units are the organization tables (a name, a commander, a place in the order of battle). The reports that name where the formation or the commander they belong to stood name it in words (Wright: with Russell\'s brigade on the extreme left; Nevin: the extreme left was to the left of Rocky Hill; Howard: his headquarters near the cemetery; Sykes: the corps massed near the bridge over Rock Creek; Hancock: arrived at 3 p. m., line on Cemetery Hill; Longstreet: Walton posted the batteries; Pendleton: Lee took position near the crest of an eminence west of the town; Norton: Meade\'s headquarters near Cemetery Hill) and no report names the unit itself.',
        searched='The reports of the formations on their line of command, read in the held Official Records text (OR27-1 R224, R234, R243, R187, R076, R017, R009; OR27-2 R428, R430, R424) for a place, a road and an hour of each unit and of its commander; every phrase quoted is found again in the held text by tools/bt/verify_recon_words.py (119 of 119).',
        subst='app/tools/build-reconstructions.mjs: a place named in words (rule 2 amended by DEC-ARRIVALS-RULE2-1: the centre and the uncertainty are a gazetteer place\'s own, never less than the tuning minimum), a stop with a window that the reports bound, and, for Hancock, the Eleventh Corps\' guard and Jackson\'s battery, a road (RR-05, RR-06 reconstructed; CF-ROAD-STUART-WLEE takes the battery in Jenkins\' brigade). The others use the printed or sibling road of their corps.',
        recon='Each place is the place the report names for the formation or commander, taken as the place of the unit that stands with it (a guard at its headquarters, a division\'s provost guard with the division commander); the identification of the words with the gazetteer place is stated on the place and is the builder\'s. The hour of each stop is an arbitrary pick inside the window that the reports bound.',
        tier='plausible-procedural', competing='Lee\'s eminence west of the town: Seminary Ridge (taken) against Herr Ridge (the other ridge on the Cashtown road); the V Corps\' massing place: the bridge itself is no gazetteer place, the point a mile east of it is taken with the mile as uncertainty.',
        marking='The card of each unit says RECONSTRUCTED, not documented, names the register entry and the report words.', impact='Eight units that were open gaps are drawn at a place from the first minute of their stop; none is drawn before its gate (arrival is a march).', owner_q=OWNER_Q,
        rec='Replace a place when a report or a map names the unit itself.', status='open'),
        [S('OR27-1-R224', 'Wright\'s report p. 665', 'found', 'Posted Torbert\'s brigade near the center and went with Russell\'s brigade to the extreme left (OCR "Eussell\'s").', date='2026-12-31'),
         S('OR27-1-R243', 'Howard\'s report pp. 701-702', 'found', 'Pushed on with his staff by the direct road; headquarters near the cemetery on the highest point north of the Baltimore pike.', date='2026-12-31')]))
    out.append((dict(
        id='EG-RECON-ROSTER-8', title='A headquarters or group with no printed strength is drawn as the persons the record names for it, a lower bound; the Provost-Marshal-General\'s command and the Signal Corps are drawn at their returns of 30 June', rids=['R01', 'R03', 'R04', 'R07'], cat='evidence missing (strength of a headquarters or staff group)',
        desc='No held return or table prints a strength for Lee\'s headquarters (cs-anv-hq) or for the artillery group of the First Corps (cs-1c-art, the chief of artillery\'s own); the Abstract from returns of the Army of the Potomac (OR27-1-R008 p. 151) prints, for 30 June, the Provost-guard (Patrick) (84 officers and 1,445 men present for duty, 1,787 present), the Signal Corps (Norton) (6 officers, 6 present) and the General headquarters (50 officers, 50 present).',
        why='No Confederate return or table has been found that carries a row for a headquarters or for a corps\' chief of artillery (two scripted searches of OR27-2 and OR27-3, recorded in the search log: no hit); the Union abstract prints the headquarters rows but its general headquarters row is the whole staff of the army and the layer holds the headquarters as a formation of the provost-marshal-general\'s command and the Signal Corps, so the row is not attached to a leaf.',
        searched='OR27-1-R008 p. 151 (read on the scan, pdf page 175: the officers column of the block of 30 June sums to its printed total 6,629); the verified table rows of cs-anv-hq (Lee) and cs-1c-art (Walton); OR27-2 R424 (the table prints no staff) and R428, R430; OR27-3 by two scripted searches (see the search log): nothing for a Confederate headquarters found.',
        subst='Union: army-hq:0231 to 0235 (kit evidence lines in the form of the corps rows of the same block, documented), adopted by the layer as for any unit; the provost command is drawn at 1,529 men and officers present for duty, the Signal Corps at 6. Confederate: tools/bt/oob_reconstruct.py method named_persons: the number of persons the row of the verified table names as commanders (Lee, 1; Walton, 1), plausible-procedural, a lower bound.',
        recon='A figure of persons that a record names is the strongest evidence-based figure there is for a group no table counts; the staff, orderlies and escort are certain to have existed and are not drawn, because no held text counts them for this unit. The row of the provost guard is the whole command (its regiments and companies are inside it); when the cavalry lane adds those companies as units the figure is to be divided.',
        tier='plausible-procedural', competing='-', marking='The card of cs-anv-hq and cs-1c-art says RECONSTRUCTED, not documented, plausible-procedural, and names this entry; the cards of the provost command and the Signal Corps carry the table\'s documented range.',
        impact='Four units that were open gaps are drawn: two figures of the persons named, the Provost-Marshal-General\'s command at 1,529 and the Signal Corps at 6; General Hancock (one man) was a reconstruction already (EG-RECON-STR-1).', owner_q=OWNER_Q,
        rec='Read a Confederate staff return or a diary of the headquarters if one is acquired; divide the provost command\'s figure among its units when they are merged.', status='open'),
        [S('OR27-1-R008', 'p. 151, the block of 30 June, rows Provost-guard (Patrick), Signal Corps (Norton), General headquarters', 'found', 'Read on the scan; the officers column of the block sums to the printed total.', date='2026-12-31'),
         S('OR27-2 / OR27-3', 'search: General staff, General headquarters, strength of the headquarters of the Army of Northern Virginia', 'negative', 'Two scripted searches (the pattern General|Army staff|headquarters followed within 120 characters by Present|present for duty|officers, in part 3; the phrase Return of the Army of Northern Virginia, in every part) found no row for either: a failed lookup, not a proof that none is printed.', date='2026-12-31')]))
    out.append((dict(
        id='EG-RECON-ROSTER-9', title='The fire windows of Cutts\' and Poague\'s battalions are re-read for their batteries: the pieces each report names play, a number printed for two batteries together is divided by the rule of the gun lane', rids=['R01', 'R03', 'R04', 'R13'], cat='evidence missing (division of a printed figure among units)',
        desc='Lane\'s report prints the pieces of two of the Sumter companies at the position (Wingfield\'s five; Ross\' five, the sixth, a howitzer, sent with Patterson\'s battery to Wilcox) and Poague\'s report prints ten of the battalion\'s sixteen guns in position (three of Wyatt\'s, two of Graham\'s, five Napoleons of Ward\'s and Brooke\'s together) and six howitzers in rear that fired no shot.',
        why='Neither report prints a clock for the 3 July fire of a battery (Walker prints it for the battalions); Poague prints no per-battery total or the division of the five Napoleons between Ward and Brooke; Lane prints no place for Patterson\'s battery on the 3d; Patterson\'s own report is "Not found".',
        searched='OR27-2-R548 (Lane, p. 635, read on the scan), R562 (Poague, pp. 673-674), R535 (Walker, p. 610), R424 p. 288 and 290 (the tables); the kit evidence lines cs-art-3c:0059 to 0061 (the three companies\' guns), read in the pass of the kit and attached to their units by tools/bt/roster_attach_pending.py.',
        subst='tools/bt/gun_fire_windows.py: one window pair (1 p. m. and 2 p. m., conflict CF-GUN-WASH-3JUL) per battery that has pieces at the position: Ross (select type_not 12pdr_howitzer: the five pieces that are not the howitzer), Wingfield (all present), Wyatt (3 of the battery\'s pieces), Graham (2), Brooke (3) and Ward (2) (count_first, plausible-procedural; the five Napoleons divided 3 and 2 by the unit order); Patterson\'s battery has no window (a gap record of its own); the battalions\' gaps are kept per battery. app/src/history/fire-windows.mjs piecesOf: select type_not.',
        recon='The ten pieces that played for each battalion are the ten that play now, by battery; no piece is added to the fire. The battalions\' totals are the batteries\' (the Sumter companies by Lane\'s printed counts: 5, 6 and 5, 16 of the battalion\'s 17; the Poague batteries by the shares of EG-RECON-ROSTER-5: 4 each).',
        tier='plausible-procedural', competing='Poague: the six howitzers are drawn as part of the four shares (they belong to no battery that the report names); Ross\' sixth piece, the howitzer, was attached to Patterson\'s battery on 2 July and is drawn by no battery (one gun of the battalion\'s printed 17 is not drawn).',
        marking='The window card of each battery says RECONSTRUCTED, not documented where the pieces are a stand-in and names the report words.', impact='Thirteen windows (alternatives of one conflict) replace four of the battalions; the pieces played by the two battalions are unchanged (10 and 10).', owner_q=OWNER_Q,
        rec='Read a report of Poague\'s batteries\' captains if one is acquired; attach Ross\' howitzer to Patterson\'s battery in a line of the table.', status='open'),
        [S('OR27-2-R548', 'Lane\'s report p. 635 (scan pdf page 641)', 'found', 'Patterson: two Napoleons and four 12-pounder howitzers with one howitzer of Ross\' battery sent to Wilcox; Wingfield: two 20-pounder Parrotts and three 3-inch navy Parrotts; Ross: three 10-pounder Parrotts, one 3-inch navy Parrott, one Napoleon.', date='2026-12-31'),
         S('OR27-2-R562', 'Poague\'s report pp. 673-674', 'found', 'Ten guns in position (three rifles and two Napoleons on the left; five Napoleons on the right); six howitzers in rear: "I got no service out of those useless guns".', date='2026-12-31')]))
    return out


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
               'competing': e['competing'], 'marking': e['marking'], 'impact': e['impact'], 'owner_q': e['owner_q'], 'rec': e['rec'], 'status': e['status'], 'source_file': 'tools/bt/register_recon_roster.py'}
        idx = [x for x in idx if x.get('id') != e['id']] + [row]
    with open(idx_path, 'w', encoding='utf-8') as f:
        json.dump(idx, f, indent=1, ensure_ascii=False)
    print('registered %d entries; index %d' % (len(items), len(idx)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
