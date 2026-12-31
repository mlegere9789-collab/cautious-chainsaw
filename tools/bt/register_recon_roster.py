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


def S(src, loc, result, note):
    return {'source_id': src, 'locator': loc, 'date_searched': DATE, 'result': result, 'note': note}


def entries():
    doc = json.load(open(os.path.join(BT, 'history', 'undrawn', 'kit-links.json'), encoding='utf-8'))
    links = doc['links']
    dfr = doc.get('deferred', [])
    ngun = sum(1 for x in dfr if 'gun lane' in x['deferred'])
    ninf = sum(1 for x in dfr if 'infantry-fire' in x['deferred'])
    ITEM7 = ("%s" % '''  (7) %d units are confirmed by unit records and not merged: %d batteries under nine battalions whose fire windows, gun counts and cannonade scenes (the gun lane\'s files: gun-fire-record.json, battery-guns.json) are keyed by the battalion as a leaf unit (merged, they turn red cannonade-play, gun-detachment, guns-by-date and guns-inferred and move gate Q14), and %d batteries whose formation a road conflict of the arrivals lane names as a leaf unit (CF-ROAD-2C-RESERVE and CF-ROAD-2C-JONES in placement.json, CF-ROAD-STUART-FLEE and CF-ROAD-CAV-ART in reconstructions.json: the loader refuses a conflict on a unit with children). and %d unit, Blackford\'s sharpshooter battalion, because app/data/infantry-fire-record.json (the infantry-fire lane\'s generated data) must list every infantry unit on the field and is not rebuilt. All three sets are the other lanes\' data; `kit-links.json` `deferred` lists them. ''').strip() % (len(dfr), ngun, len(dfr) - ngun - ninf, ninf)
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
        desc='The table prints the 2d Richmond (Virginia) Howitzers (Capt. David Watson) and the 3d (Capt. B. H. Smith, jr.) as two lines; the kit holds one battery record whose roster, guns and casualties lines state the two together (cs-art-2c:0062, 0063, 0064, 0080, 0116). The group file carries one joint unit, %s; its merge is deferred with the other batteries of EG-RECON-ROSTER-4 item 7 (the road conflict on the First Virginia Artillery), so the roster does not hold it yet.' % ', '.join(joint),
        why='The evidence format holds one unit per line; splitting a joint line needs new lines per battery, written from the page, and none is written in this pass.',
        searched='history/undrawn/cs-2c-rodes-resart.jsonl records for the two entries and the joint unit; kit/evidence/cs-art-2c.jsonl lines named above.',
        subst='One roster unit, marked in its note; the drawn figure is the builder\'s marked reconstruction for one battery (EG-RECON-STR-1), so the layer under-draws the pair by one battery.',
        recon='Two batteries: 2d (Watson), 3d (Smith), each with its own guns and losses once the lines are split (the evidence lines already name each battery in their text).',
        tier='inferred', competing='-', marking='The unit card says the unit joins two batteries and names this entry.', impact='One battery fewer drawn than the table prints.', owner_q=OWNER_Q,
        rec='Split the five lines into per-battery lines in a later evidence pass and replace the joint unit by the two units the group file already confirms.', status='open'),
        [S('OR27-2-R424', 'table p. 288, the lists of the Artillery Reserve of the Second Corps', 'found', 'Two lines: "2d Richmond (Virginia) Howitzers, Capt. David Watson" and "3d Richmond (Virginia) Howitzers, Capt. B. H. Smith, jr." (text layer damaged in places).')]))
    out.append((dict(
        id='EG-RECON-ROSTER-3', title='Two bodies of sharpshooters of one division or brigade are drawn from regiments the layer already draws', rids=['R01', 'R03', 'R10'], cat='modelling limit (double count of men)',
        desc='%s is Blackford\'s corps of sharpshooters of Rodes\' division (R527) and the select battalion of Haskell in McGowan\'s brigade (R557; not merged in this pass, see EG-RECON-ROSTER-4) is the other. If their men were detailed from the regiments of the division or brigade (no held text says how either body was made up), those regiments are drawn at their full figures and a unit drawn for the body would draw the same men twice.' % ', '.join(blk),
        why='No held text gives the strength of the corps of sharpshooters or says whether the regiments\' figures are net of it.', searched='OR27-2 R527 (Blackford) read in full for the corps and its size: no figure; R557 (Perrin) for the battalion: no figure.',
        subst='The unit is drawn with the builder\'s marked reconstruction of its strength (EG-RECON-STR-1) like every unit with no printed figure; the double count is flagged here, not corrected.',
        recon='A figure for the body taken out of the figures of its regiments, once a text gives it.', tier='plausible-procedural', competing='-', marking='The unit card carries the strength mark of EG-RECON-STR-1 and this entry.', impact='A few hundred figures drawn twice at most (the size of one battalion of the army).', owner_q=OWNER_Q,
        rec='Keep drawn and marked; revisit when a figure for the corps is read.', status='open'),
        [S('OR27-2-R527', 'tools/bt/or27_find.py; Blackford\'s report printed pp. 597-598', 'negative', 'The report gives the loss ("not more than 20 killed and wounded") and no strength of the corps.')]))
    out.append((dict(
        id='EG-RECON-ROSTER-4', title='Open items of the roster merge: units confirmed in the group files that are not merged, and conflicts between the roster and the table that are carried', rids=['R01', 'R04', 'R07'], cat='evidence missing / source conflict',
        desc='(1) CS.SCSSBN is Haskell\'s sharpshooter battalion of McGowan\'s brigade (Perrin, R557, documented) but is not linked: its kit evidence line (army-hq:0151) stands in a group that does not hold McGowan\'s brigade, so the link would orphan it; a new line in the group cs-pender is owed first. (2) The roster\'s 3rd Georgia Sharpshooters under Wofford has no support in the table, which prints the 3d Georgia Battalion under Wright (gap record of cs-1c-mclaws). (3) The 102d Pennsylvania: the text layer does not show which footnote its mark points to (gap record of us-6c-3d-art); no absence is recorded. (4) The company of Minnesota sharpshooters stands in Smyth\'s brigade in the table and with the 1st Minnesota in the Minnesota texts. (5) Lockwood\'s brigade (unassigned during the battle), the 1st Maryland Battalion (with Ewell\'s corps) and the 1st Massachusetts Cavalry (with the Sixth Corps) are printed with another formation than the roster gives them. (6) 31 `add` records of the group files (headquarters escorts and guards, the Sumter Battalion companies, Poague\'s four batteries, Jackson\'s battery, the 93d New York group, the two Richmond Howitzers) confirm units that are not merged: the verified table holds no row of its own for them, so a roster unit would stand in the layer without one.' + ITEM7 + '',
        why='Each item needs either a new evidence line, a text that prints the missing word, or an owner choice between two readings.', searched='The gap and unit records of the group files named; no new search beyond those recorded there.',
        subst='The roster keeps what it has for items 2 to 5; items 1, 6 and 7 are not added.', recon='The records of the group files carry the strongest statement the held texts support, with their tier.', tier='inferred', competing='Minnesota company: Smyth\'s brigade (table position) against Harrow\'s (kit and Minnesota texts); Lockwood: unassigned (table) against the First Division (roster).',
        marking='The unit cards that exist carry the gap or the conflict; the units not merged have none.', impact='Items 1, 6 and 7: some units of the tables are not drawn (the eleven batteries of item 7 keep their battalion drawn as one unit).', owner_q='none (work continues); the owner decides the Minnesota company\'s parent and Lockwood\'s parent if the two readings are to be a scenario', rec='Write the cs-pender evidence line (item 1) and the table rows (item 6) in the next evidence pass; make the two road conflicts name the batteries (item 7) and merge the eleven.', status='open'),
        [S('OR27-2-R557', 'Perrin\'s report printed p. 663, offset 2471059', 'found', 'Quoted: "Capt. William T. Haskell, in command of a select batialion of sharpshooters".'),
         S('OR27-2-R424', 'table p. 283 (Wofford) and p. 288 (Wright)', 'found', 'Wofford: five units; Wright: "3d Georgia Battalion: Maj. George W. Ross".')]))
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
