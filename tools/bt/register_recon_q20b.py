#!/usr/bin/env python3
"""Register entries of DEC-RECON-Q20-2 (idempotent): the places, roads and strengths read for the headquarters escort and guard companies that DEC-RECON-Q20-1 left undrawn.

    python3 -I tools/bt/register_recon_q20b.py            writes register/EG-RECON-Q20-{16..19}.md, their search logs, their rows of register_index.json and dated notes on EG-RECON-Q20-13, -14, -15 and EG-CAV-07
    python3 -I tools/bt/register_recon_q20b.py --check    exit 1 when a file or a row is not what this tool writes now

The entries restate what app/tools/build-reconstructions.mjs holds (places, roads, stops, strengths) and what tools/bt/verify_recon_words.py re-finds in the held texts; no quote, name or number is written here that a held text does not print.
Every sentence that says a search found nothing is a statement about the scripted search named in the entry (tools/bt/or27_find.py, 2026-12-31), not a measurement of the record."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
REG, SL = os.path.join(G, 'register'), os.path.join(G, 'register', 'search_logs')
DATE = '2026-12-31'
MARK = '[DEC-RECON-Q20-2]'
MARK3 = '[DEC-RECON-Q20-3]'
OWNER_Q = 'none (work continues); the owner may veto a reconstruction or supply a text that replaces it'
sys.path.insert(0, os.path.dirname(__file__))
from register_recon_roster import md, S  # noqa: E402

SEVEN = ('cs-2c-escort-randolph', 'us-11c-hq-1incav-i-k', 'us-5c-hq-17pacav-d-h', 'us-aop-hq-6pacav-e-i', 'us-aop-hq-oneida-cav', 'us-aop-hq-regular-cav-det', 'us-cav-3d-hq-1oh-c')
STAGED = os.path.join(G, 'horde', 'q20b', 'staged-three-companies.json')


def entries():
    out = []
    out.append((dict(
        id='EG-RECON-Q20-16', title='Places, roads and hours for the seven headquarters escort and guard companies that were in the roster and not drawn (Randolph\'s company, 1st Indiana Cos I and K, 17th Pennsylvania Cos D and H, 6th Pennsylvania Cos E and I, the Oneida Cavalry, the Regular detachments, 1st Ohio Co C)',
        rids=['R01', 'R04', 'R16'], cat='evidence missing (place and road of a headquarters escort)',
        desc='The seven companies are units of the organization table (OR27-1-R009, OR27-2-R424) that the roster holds and the layer left undrawn (EG-RECON-Q20-14): no report prints the place of a headquarters escort, and for the three of the general headquarters and the Third Cavalry Division, and for Randolph\'s company, no road was printed for them or any unit above them.',
        why='No held report prints where an escort or guard company stood; the reports print where the headquarters stood. The road of each is the road of its headquarters (a reconstruction) or, for the 17th Pennsylvania Cos D and H, the sibling road of the Fifth Corps (the modelled rule of DEC-015).',
        searched='tools/bt/or27_find.py over OR27 parts 1 to 3 on 2026-12-31 for the commander\'s surname and the designation of each company; hits that are not the table or an index line: Ewell\'s report prints Capt. W. F. Randolph commanding the cavalry escort attached to his headquarters (OR27-2-R467 p. 450) and that on entering the town he received a message to attack Cemetery Hill (p. 445), and that Rodes\' division was accompanied by him (p. 444); Howard prints his headquarters near the cemetery (R243 pp. 701, 702) and that a detachment of the 1st Indiana Cavalry was with the corps (OR27-3-D0933 p. 423); Sykes prints the corps massed near the Rock Creek bridge (R187 p. 592); Norton prints General Meade\'s headquarters near Cemetery Hill on 3 July (R017 pp. 203, 206); Kilpatrick prints his orders of 11 p. m. on 2 July and 8 a. m. on 3 July and that the division encamped on the field at dusk (R359 pp. 992, 993). Patrick\'s report in the record (R025) is the estimate of captures and prints no place; no report was found that prints the place of the Oneida Cavalry, the 6th Pennsylvania companies, the Regular detachments or the 17th Pennsylvania companies themselves. The page and phrase of every word of the reports are re-found by tools/bt/verify_recon_words.py (161 of 161).',
        subst='Seven named places (app/data/reconstructions.json: RP-RANDOLPH-TOWN, RP-XI-HQCAV, RP-V-HQCAV, RP-AOP-HQ-ONEIDA, RP-AOP-HQ-6PA, RP-AOP-HQ-REGDET, RP-KILP-LEFT), seven stops (RC-RANDOLPH-1, RC-XI-HQCAV-1, RC-5CHQCAV-1, RC-AOP-ONEIDA-1, RC-AOP-6PA-1, RC-AOP-REGDET-1, RC-KILP-HQ-1), roads RR-07 (Randolph: the Carlisle Road of Rodes\' division, which Ewell accompanied), RR-08 (1st Ohio Co C: the Baltimore Pike of Two Taverns), RR-09 (1st Indiana: the Emmitsburg Road of Howard\'s staff) and the Oneida Cavalry added to RR-03 (the general headquarters\' Taneytown Road, which also carries the provost command\'s two companies). Each place is a gazetteer place read as the place of the headquarters (the method of the 4th New Jersey, RP-4NJ-EXTLEFT); plausible-procedural; the hours are inside the windows the units\' clocks and the reports bound.',
        recon='An escort stands where the headquarters it guards stands. The identification of the escort\'s place with the headquarters\' place, and of the headquarters\' place with the gazetteer place the words name, is the builder\'s; the centre and the uncertainty are the gazetteer place\'s own.',
        tier='plausible-procedural', competing='Fifth Corps\' headquarters: the corps was massed near the Rock Creek bridge on the morning of 2 July (Sykes); the place for the afternoon is not printed. Third Division: "the left of our line" is read as the Round Top area (the same reading as the 4th New Jersey); Kilpatrick\'s own places are Farnsworth\'s and Merritt\'s fields, which the gazetteer does not hold.',
        marking='Every card says RECONSTRUCTED, not documented and names this entry and DEC-RECON-Q20-2.', impact='Seven units drawn that were not (Q20.2, Q20.3, Q20.4: 21 items closed; Q01.5: 7 and the provost command formation; Q06.3: 7).',
        owner_q=OWNER_Q, rec='Replace a place when a held text prints where the company itself stood.', status='open'),
        [S('tools/bt/or27_find.py', 'OR27 parts 1 to 3, designations and surnames of the seven companies', 'found', 'Only the organization table, the indexes and the headquarters\' words listed above; no report prints the place of a company itself.', date=DATE),
         S('OR27-2-R467', 'Ewell, pp. 444, 445, 450', 'found', 'Randolph\'s cavalry escort attached to the headquarters; Ewell entered the town and received the order to attack Cemetery Hill; he accompanied Rodes\' division.', date=DATE),
         S('OR27-1-R359', 'Kilpatrick, pp. 992, 993', 'found', 'Two Taverns by daylight on 3 July; ordered to the left of the line at 8 a. m.; encamped on the field at dusk.', date=DATE)]))
    out.append((dict(
        id='EG-RECON-Q20-17', title='Strengths of three headquarters companies that have no figure of any ancestor: the Oneida Cavalry (one held return row), the 6th Pennsylvania Cos E and I and the Regular detachments (reconstructed from that row)',
        rids=['R01', 'R04'], cat='evidence missing (strength of a headquarters company)',
        desc='The organization table prints the Oneida Cavalry under the heading "Guards and orderlies" of the general headquarters; the Abstract from returns of the Army of the Potomac for 30 June (OR27-1-R008 p. 151) prints a row "Guards and orderlies (Ingalls)": 2 officers and 47 men present for duty, 57 present in all (read from the scan, pdf page 175, at 300 and 500 dpi). The general headquarters is not a figured formation of the layer, so the three companies of the headquarters and of the provost-marshal-general\'s command had no strength to draw.',
        why='No return prints the 6th Pennsylvania companies or the Regular detachments: the provost-guard row (84 officers, 1,445 men, 1,787 present) is the total of a command that holds units the roster does not draw.',
        searched='OR27-1-R008 p. 151 on the scan (the rows of the block of 30 June); tools/bt/or27_find.py for the three designations (no row of a return names them); the kit evidence lines of army-hq (army-hq:0231 to 0235 hold the provost-guard and Signal Corps rows only).',
        subst='A reconstructed strength each (app/data/reconstructions.json `strengths`, adopted by app/src/history/real.mjs in the branch of a reconstructed range): the Oneida Cavalry 49 to 57 (the row; the identification of the row with the unit rests on the heading and is inferred, which is why the figure is marked a reconstruction); the 6th Pennsylvania Cos E and I 98 to 114 (the row twice, the table prints two companies); the Regular detachments 4 to 228 (one man per regiment named as a floor, the row once for each of the four regiments as the ceiling). The layer draws the top of each range. Each stays below the 1,787 of the provost-guard row. The row is not yet a line of the kit evidence or of the verified table: adding it there needs tools/bt/kit_verified.py build, which this lane was not allowed to run; when it is added the figure of the Oneida Cavalry moves from this file to the table and this entry is updated.',
        recon='The one held return of a headquarters guard company of cavalry stands for the companies of the same kind; the number of companies and detachments is the table\'s own. For the detachments, that a detachment is not larger than the one held company is the builder\'s assumption, marked.',
        tier='plausible-procedural', competing='The four companies parented by figured corps (Randolph\'s, 1st Indiana, 17th Pennsylvania, 1st Ohio Co C) keep the procedural share of the corps figure (244 to 280 men each, the same method as the escort companies that were already drawn); the one held return of a company of the kind (57 present) is far below those shares. Applying the row to all ten escort companies would change the figure of the three already drawn peers and is not done here.',
        marking='The card says RECONSTRUCTED, not documented, names the row and the arithmetic, and states the tier.', impact='Three units gain a drawn figure (57, 114 and 228 figures).',
        owner_q=OWNER_Q, rec='Add the row of the abstract to the kit evidence and the verified table at the next kit_verified build; then consider applying it to the escort companies whose figure is a corps share.', status='open'),
        [S('OR27-1-R008', 'p. 151, block of 30 June, row "Guards and orderlies (Ingalls)", scan pdf page 175', 'found', '2 officers, 47 men present for duty, 57 present in all; the same row prints 55, 56 and 57 in the blocks of 10, 20 and 30 June.', date=DATE)]))
    staged = json.load(open(STAGED, encoding='utf-8')) if os.path.exists(STAGED) else {'units': []}
    out.append((dict(
        id='EG-RECON-Q20-18', title='A place and a road are read for the three companies held out of the roster (1st New Jersey Co L, 1st Pennsylvania Co H, the Pennsylvania cavalry regiment of Col. Price); merged into the roster by DEC-RECON-Q20-3',
        rids=['R01', 'R04'], cat='evidence missing (place on the ground), reconstruction',
        desc='EG-RECON-Q20-15 held the three companies because they had a road and no place. A place is now read from the words of reports for each (horde/q20b/staged-three-companies.json: the two Sixth Corps companies stand with the corps on the left of the line, the Pennsylvania cavalry regiment of the provost-marshal-general with the general headquarters near Cemetery Hill), and the road is the headquarters\' (the Baltimore Pike for the corps, the Taneytown Road of RR-03 for the command). The three were staged in DEC-RECON-Q20-2 and merged in DEC-RECON-Q20-3: the roster tools and the kit_verified build were run, the place, stop and road moved unchanged into app/tools/build-reconstructions.mjs (RP-VI-HQCAV-NJ, RP-VI-HQCAV-PA, RP-AOP-HQ-PRICE; RC-VI-HQCAV-NJ-1, RC-VI-HQCAV-PA-1, RC-AOP-PRICE-1; road: the corps\' printed Baltimore Pike (AP-12), the Taneytown Road of RR-03 for the command), and each unit has a marked reconstruction card (EG-RECON-Q20-20 to -22).',
        why='No held report prints where a headquarters escort or guard company stood; the reports print where the headquarters stood. The merge needed a rebuilt verified table (every unit of groups.json has an entry) and the derived files that follow it.',
        searched='tools/bt/or27_find.py over OR27 part 1 for the Sixth Corps headquarters on 2 and 3 July: Sedgwick\'s report (R223 p. 663) prints the arrival on the afternoon of 2 July and the left centre; Bartlett (R226 p. 671) prints that Sedgwick ordered him, at about 5 p. m., to co-operate with Crawford. No report prints the place of the corps headquarters itself. For the provost-marshal-general: R025 prints no place; Norton\'s words for the general headquarters are used. The phrases are re-found by tools/bt/verify_recon_words.py --staged.',
        subst='The staged file (horde/q20b/staged-three-companies.json, kept as the record) holds, for each of the three: the place (gazetteer anchor, words, identification), the stop, the road and the words; the same place, stop, road and words are in app/data/reconstructions.json now. Strength: the staged file proposed the row of EG-RECON-Q20-17 (49 to 57) for each Sixth Corps company; it is NOT applied, because the Sixth Corps has a figure that the layer shares among its leaves and the four escort companies under a figured corps keep that share (EG-RECON-Q20-17 `competing`): the two companies keep the corps\' share (a visible choice, both readings stay selectable by the owner), and the regiment of Col. Price shares the total of the provost command (a row of 1,787 present). tests/governance/test_recon_q20b.py re-finds every phrase and checks the unit records.',
        recon='Done in DEC-RECON-Q20-3 (roster tools, kit_verified build, a card each in kit_src_cavalry.py, the staged place, stop and road in build-reconstructions.mjs unchanged). Replace the place when a held report prints where the company itself stood.',
        tier='plausible-procedural', competing='-', marking='Every stop and the card of each unit say RECONSTRUCTED, not documented and name this entry and DEC-RECON-Q20-3.',
        impact='Three units of the Official Records table join the roster and are drawn (Q01.2, Q20.1 to Q20.5, Q06.3 judge them).', owner_q=OWNER_Q, rec='Replace a place when a held report prints it; apply the row of EG-RECON-Q20-17 to the Sixth Corps companies only if the owner prefers it to the corps\' share.', status='open'),
        [S('OR27-1-R223', 'Sedgwick, p. 663', 'found', 'Arrived on the field on the afternoon of 2 July; fighting brigades on the left centre.', date=DATE),
         S('OR27-1-R226', 'Bartlett, p. 671', 'found', 'About 5 p. m. ordered by Sedgwick to co-operate with Crawford.', date=DATE)] + [S('horde/q20b/staged-three-companies.json', u['unit'], 'merged', 'place, road and words read in DEC-RECON-Q20-2 and merged in DEC-RECON-Q20-3', date=DATE) for u in staged['units']]))
    out.append((dict(
        id='EG-RECON-Q20-19', title='Held text for the arms of horse-artillery crews: one report (6th New York Independent Battery, 9 June 1863) prints mounted cannoneers with revolvers; no battery of the 3 July order of battle has one; Q20.3 and Q20.4 of the 16 horse batteries stay open',
        rids=['R04', 'R16'], cat='evidence missing (arms of horse-artillery crews)',
        desc='Lieut. J. Wade Wilson (OR27-1-R371 p. 1027), of the 6th New York Independent Battery of the cavalry artillery, prints that his cannoneers dismounted to restore a limber and, "with revolvers in hand", defended the gun; a bugler of Battery L, 1st New York Artillery (R074 p. 364) dismounted from his horse. This is one battery on 9 June, not a battery at Gettysburg on 1 to 3 July, and it prints no carbine, sabre or count.',
        why='The text supports revolvers and horses for one crew on one day; the product draws crews afoot at the pieces, and gate Q20.3 asks for a weapon on every figure and Q20.4 for a horse for every rider in the world: mounting the crews and the horse-holders is product work of the world model, not a record.',
        searched='tools/bt/or27_find.py over OR27 parts 1 to 3 on 2026-12-31: cannoneers with mounted, horses or horseback; horse artillery with sabre, carbine, revolver or pistol (either order within 200 characters); armed with / armament with a battery word. Hits: R371 p. 1027, R074 p. 364, Gregg R344 p. 951 (sabres of the regiments, not of the battery), Stuart R565 p. 719 (the same), Foster OR27-2-S15-01 p. 980 (a recommendation for a department, not the Army of the Potomac).',
        subst='None applied: the 16 batteries (the 15 of EG-RECON-Q20-13 and the section of Battery H) stay failing in Q20.3 and Q20.4 and the gap is visible. NOT claimed: that horse-artillery crews carried carbines or sabres at Gettysburg.',
        recon='When the mounted crews are built, the revolver of Wilson\'s crew is the one held word for an arm of a horse-artillery cannoneer; the rest stays marked.',
        tier='plausible-procedural', competing='-', marking='Unit cards list the crews as drawn afoot.', impact='16 batteries; Q20.3 and Q20.4 FAIL (32 items).',
        owner_q='Authorise the product work (mounted crews and horse-holders for horse artillery), or accept the crews afoot.', rec='Build mounted horse-artillery crews as a separate lane; give them the revolver only for the 6th New York Battery and mark the rest.', status='open'),
        [S('OR27-1-R371', 'Wilson, p. 1027', 'found', 'Cannoneers dismounted to restore the limber; revolvers in hand.', date=DATE),
         S('OR27-1-R074', 'Breck, p. 364', 'found', 'A bugler dismounted from his horse to fill the place of a wounded cannoneer (Battery L, 1st New York Artillery, a light battery).', date=DATE)]))
    return out


NOTES = [
    ('EG-RECON-Q20-14', 'Autonomous substitute applied', 'the seven companies are drawn as of DEC-RECON-Q20-2: places, roads and hours in EG-RECON-Q20-16, strengths of three in EG-RECON-Q20-17; Q20.2, Q20.3 and Q20.4 of the seven are closed (21 items).'),
    ('EG-RECON-Q20-15', 'Strongest evidence-based reconstruction', 'a place and a road are read for the three companies and staged (EG-RECON-Q20-18, DEC-RECON-Q20-2); the merge waits for a lane that may run the kit_verified build.'),
    ('EG-RECON-Q20-13', 'Evidence searched', 'one held report prints revolvers and mounted cannoneers for one horse battery on 9 June (EG-RECON-Q20-19); it supports no battery of the 3 July order of battle.'),
    ('EG-RECON-Q20-15', 'Autonomous substitute applied', 'the three companies are merged into the roster and drawn as of DEC-RECON-Q20-3: place, stop and road in EG-RECON-Q20-18, a marked card each in EG-RECON-Q20-20 to -22.', MARK3),
    ('EG-CAV-07', 'Evidence searched', 'the seven escort companies of EG-RECON-Q20-14 are drawn as of DEC-RECON-Q20-2 (EG-RECON-Q20-16).'),
]
FIELD = {'Evidence searched': 'searched', 'Strongest evidence-based reconstruction': 'recon', 'Autonomous substitute applied': 'subst'}


def build():
    """-> ({path: text}, new register_index rows by id, {id: note-extended row})"""
    idx = json.load(open(os.path.join(G, 'register_index.json'), encoding='utf-8'))
    files = {}
    for e, log in entries():
        files[os.path.join(REG, e['id'] + '.md')] = md(e)
        files[os.path.join(SL, e['id'] + '.json')] = json.dumps(log, indent=1, ensure_ascii=False) + '\n'
        row = {'id': e['id'], 'title': e['title'], 'rids': e['rids'], 'cat': e['cat'], 'desc': e['desc'], 'why': e['why'], 'searched': e['searched'], 'subst': e['subst'], 'recon': e['recon'], 'tier': e['tier'],
               'competing': e['competing'], 'marking': e['marking'], 'impact': e['impact'], 'owner_q': e['owner_q'], 'rec': e['rec'], 'status': e['status'], 'source_file': 'tools/bt/register_recon_q20b.py'}
        # a row already in the index keeps its place (other tools append after these rows; moving them made --check stale on every later append)
        at = next((i for i, x in enumerate(idx) if x.get('id') == e['id']), None)
        idx = idx + [row] if at is None else idx[:at] + [row] + idx[at + 1:]
    for eid, field, text, *mk in NOTES:
        row = next(x for x in idx if x['id'] == eid)
        key = FIELD[field]
        if text[:60] not in row[key]:
            row[key] = row[key] + ' %s %s %s' % (mk[0] if mk else MARK, DATE, text)
        p = os.path.join(REG, eid + '.md')
        lines = (files.get(p) or open(p, encoding='utf-8').read()).split('\n')
        for i, ln in enumerate(lines):
            if ln.startswith('| %s | ' % field):
                lines[i] = '| %s | %s |' % (field, row[key])
        files[p] = '\n'.join(lines)
    files[os.path.join(G, 'register_index.json')] = json.dumps(idx, indent=1, ensure_ascii=False)
    return files


def main(argv):
    files = build()
    stale = [p for p, t in files.items() if not os.path.exists(p) or open(p, encoding='utf-8').read() != t]
    if '--check' in argv:
        print('%d file(s) stale' % len(stale))
        for p in stale:
            print('  ' + os.path.relpath(p, ROOT))
        return 1 if stale else 0
    for p in stale:
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(files[p])
    print('register_recon_q20b: %d file(s) written' % len(stale))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
