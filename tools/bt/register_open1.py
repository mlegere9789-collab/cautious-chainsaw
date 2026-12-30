#!/usr/bin/env python3
"""Register entries and dated search logs of DEC-RECON-OPEN-1 (idempotent).

    python3 -I tools/bt/register_open1.py     writes register/EG-Q055-{LIMBER,CAISSON,WAGON-FORGE,GUN-PIECE}.md and EG-RECON-R16-5-1.md, their search logs and their rows of register_index.json

Q05.5 (the judge branch staged as patches in horde/cinema-2026-12-20/round16/staging/q055-judge): the branch bounds a team-drawn class by the documented team range only when an OPEN, COMPLETE register entry
with a dated search log names the class in `Q05_5_ENTRIES`. This script writes the four entries and their logs. It does NOT edit `tools/bt/gates/q05_speed.py` (the mapping and the patches are the
integrator's step) and changes no threshold. The log rows are the rows of register/proposed/cinema15/search_logs/cinema15-q05-5.json (searches made on 2026-12-22, dates kept) plus one row dated
2026-12-30 that says what could not be re-read in this checkout.

R16-5 (the two Second Corps reserve battalions): the entry holds what the reports print and the reconstruction to be built; nothing is built into app data here.
"""
import json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG, SL = os.path.join(G, 'register'), os.path.join(G, 'register', 'search_logs')
PROP = os.path.join(REG, 'proposed', 'cinema15', 'search_logs', 'cinema15-q05-5.json')
DATE = '2026-12-30'
TEMPLATE = open(os.path.join(REG, 'EG-ANIM-07.md'), encoding='utf-8').read()
KEYS = ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status')


def md(e):
    rows = ['# %s: %s' % (e['id'], e['title']), '', '| Field | Content |', '|---|---|',
            '| ID | %s |' % e['id'], '| Requirement IDs | %s |' % ', '.join(e['rids']), '| Category | %s |' % e['cat'], '| Description | %s |' % e['desc'],
            '| Why literal 100%% is not possible or blocked | %s |' % e['why'], '| Evidence searched | %s |' % e['searched'], '| Autonomous substitute applied | %s |' % e['subst'],
            '| Strongest evidence-based reconstruction | %s |' % e['recon'], '| Confidence tier | %s |' % e['tier'], '| Competing values | %s |' % e['competing'],
            '| Product marking | %s |' % e['marking'], '| Visual and audio impact | %s |' % e['impact'], '| Review status | internal review only (DEC-006: no public review label) |',
            '| Owner decision requested | %s |' % e['owner_q'], '| Agent recommendation | %s |' % e['rec'], '| Status | %s |' % e['status'], '| Owner decision and date | (filled only from the Decision Log) |', '']
    return '\n'.join(rows)


def q055_log():
    rows = []
    for r in json.load(open(PROP, encoding='utf-8')):
        res = r['result']
        res = 'negative' if res.startswith('negative') else 'unreachable' if res == 'blocked' else res
        sid = os.path.basename(r['source_file']).replace('_djvu.txt', '')
        rows.append({'source_id': sid, 'locator': '%s; sha256 prefix %s; %s' % (r['source_file'], r.get('sha256_prefix'), r['locator']), 'date_searched': r['date_searched'], 'result': res,
                     'note': '%s hit(s). %s (row copied from register/proposed/cinema15/search_logs/cinema15-q05-5.json, searched on its date)' % (r.get('hits'), r['note'])})
    rows.append({'source_id': 'RECHECK-2026-12-30', 'locator': 'tmp/library/misc/cu31924030759330_djvu.txt and bub_gb_8FEkwTZd9FMC_djvu.txt (the Instruction for Field Artillery 1863 and Gibbon 1860)', 'date_searched': DATE, 'result': 'unreachable',
                 'note': 'not re-read: the two texts are absent from the checkout this pass ran in (tmp/library/misc is not held there), so the passages of the rows above were NOT re-checked on 2026-12-30; they stand as read on 2026-12-22. No network was used.'})
    return rows


CLASSES = [('LIMBER', 'limber', 'a limber'), ('CAISSON', 'caisson', 'a caisson'), ('WAGON-FORGE', 'wagon-forge', 'a battery wagon or forge'), ('GUN-PIECE', 'gun-piece', 'a gun piece drawn by its team')]
MEAS = {'limber': '4.350', 'caisson': '4.214', 'wagon-forge': '2.508', 'gun-piece': '4.425'}


def q055_entries():
    out = []
    for suf, klass, what in CLASSES:
        out.append(dict(
            id='EG-Q055-' + suf, title='Range of movement of %s in action or on the march: no held source prints one for the vehicle (Q05.5, class %s)' % (what, klass), rids=['R16', 'R17'], cat='evidence missing (rate of a horse-drawn vehicle)',
            desc='Q05.5 asks that the speed of every class of entity lie inside a documented range. For the class %s the measured maximum of the layer is %s m/s (committed gate_results/Q05.json; one battery, us-11c-art-1nyi, on 1 July, the speed its documented arrival time needs); the conservative bound is the foot range (2.5149 m/s). No held source prints a speed of %s. This entry holds the gap so that the judge branch of DEC-CIN16-Q055 (option A) can bound the class by the documented team range instead of the foot range.' % (klass, MEAS[klass], what),
            why='No held source prints the speed of a gun carriage, limber, caisson or battery wagon with a team, or of a battery manoeuvring (the School of the Battery names gaits and gives no rate). The printed horse speeds (walk, trot, gallop over 400 yards) are the nearest figures; applying them to a vehicle is an inference. Gibbon 1860 p. 393 prints a road-convoy ceiling whose digit is read from damaged OCR and whose scan could not be fetched.',
            searched='search log register/search_logs/%s.json: the 26 held OCR texts searched on 2026-12-22 (rows copied from register/proposed/cinema15/search_logs/cinema15-q05-5.json) and a row dated 2026-12-30 saying that the two decisive texts could not be re-read in this checkout. Proposal text: register/proposed/cinema15/cinema15-q05-5-artillery-vehicle-rates.md.' % ('EG-Q055-' + suf),
            subst='None applied by this entry. The branch staged in round16/staging/q055-judge (not applied) would bound the class by the printed team range 6.096 m/s (x 1.0001), tier inferred, COVERED at best; no speed, threshold or gate file is changed here.',
            recon='Option A of DEC-CIN16-Q055 (delegated, reversible): the horse speeds printed in the Instruction for Field Artillery 1863 p. 47 (walk 1.355, trot 3.048, gallop 6.096 m/s) bound a team-drawn vehicle; tier inferred (a horse\'s speed applied to the vehicle it draws). Gibbon 1860 p. 393 (convoy ceiling about 5 miles an hour at a slow trot, 2.235 m/s, digit unconfirmed) stays a recorded witness, not a bound.',
            tier='inferred', competing='horse gallop 6.096 m/s (FA 1863 p. 47) against the convoy ceiling 2.235 m/s (Gibbon 1860 p. 393, digit unconfirmed) against the foot bound 2.5149 m/s used by the gate today.',
            marking='The card of a drawn battery train says: speed bounded by the printed horse speeds applied to the vehicle (inferred, not printed for the vehicle); the entry id stands on the card.',
            impact='None on the layer: the speeds drawn are unchanged; only the verdict of Q05.5 for the class can change once the integrator maps this entry in Q05_5_ENTRIES.',
            owner_q='Veto or confirm option A (horse speeds bound team-drawn vehicles); choose B (convoy ceiling after the digit is read on a scan) or C (keep the gap) instead.',
            rec='Keep option A marked inferred; obtain a scan of Gibbon 1860 p. 393 and of the 1861 Instruction for Field Artillery to read a carriage rate.', status='open'))
    return out


def r165_log():
    N = 'tools/bt/or27_find.py normalised search of the held OR27 volume 2 (tmp/library/or27/cu31924077728255_djvu.txt)'
    return [
        {'source_id': 'OR27-2-R428', 'locator': N + ', Pendleton, printed p. 349, offsets 1294159-1294413', 'date_searched': DATE, 'result': 'found',
         'note': 'Quoted from the held OCR: "Andrews\' battalion and the two reserve battalions, Second Corps, came up with Johnson\'s division on the Cashtown road, and proceeded to join the other troops of their corps on the left". The evening of 1 July (the passage ends on that night). Prints the road and the attachment, no hour and no place.'},
        {'source_id': 'OR27-2-R468', 'locator': N + ', Brown, pp. 456-458 (page interpolated), offsets 1695448-1695483 and following', 'date_searched': DATE, 'result': 'found',
         'note': 'Quoted from the held OCR (errors kept): "After Gettysburg was taken, Johnson\'s division, with Andrews\' and tlie two reserve battalions, came up". Of 2 July: "On the 2d, about 4 o\'clock, a heavy fire was opened ... from Dance\'s, [David] Watson\'s, and [B. H.] Smith\'s, jr., batteries (First Virginia Artillery), on the right of our line, extending beyond the brick seminary". Of 3 July: "the First Virginia Artillery and a portion of Carter\'s and [William] Nelson\'s battalions engaged the enemy\'s batteries, in order to divert their fire from our infantry advancing from the right". A time (about 16:00) and a place named in words for the First Virginia Artillery on 2 July; no coordinates.'},
        {'source_id': 'OR27-2-R533', 'locator': N + ', Nelson, printed p. 605, offsets 2248860-2248878 and following', 'date_searched': DATE, 'result': 'found',
         'note': 'Quoted from the held OCR: reached Gettysburg "Wednesday evening, July 1", reported to Rodes, then to Carter; "early on Thursday morning to keep my guns in readiness for action immediately in rear of heights overlooking the town, and about one-fourth of a mile to the left of the Cashtown turnpike"; "About 11 a.m. I was ordered to bring my battalion to a point immediately in rear of the Gettysburg College, park my batteries, and await events"; "until night, when I returned to the position which I occupied in the morning"; on 3 July "ordered to report with my command to Major-General Johnson, commanding the extreme left of our lines" to reconnoitre the positions on the left. The only battalion of the two with a stated hour (11 a.m.) and places named in words.'},
        {'source_id': 'OR27-2-R531', 'locator': N + ', Carter, printed p. 602, offsets 2238515-2238533', 'date_searched': DATE, 'result': 'found',
         'note': 'The same phrase "Cashtown turnpike" is used for the road along which Carter\'s batteries stood on 1 July "near the Cashtown turnpike": the name is a road line, not a place (checked as a reading of the phrase, not as a position of Nelson).'},
        {'source_id': 'BACHELDER-1876-SHEETS', 'locator': 'app/data/daypositions.json claims of cs-2c-res-art-1vaartbn and cs-2c-res-art-nelson (DEC-CIN16-ROADS-1, DEC-CIN16-ENGINE-4 findings)', 'date_searched': DATE, 'result': 'negative',
         'note': 'Read from the record of the decisions, not searched again: the First Virginia battalion has no label on the sheets; Nelson\'s only single label (sheet J2 TM2-004) is refused by DayPositions.fits. No sheet label can serve as the place the builder of reconstructions needs (rule 2 of app/data/reconstructions.json).'},
        {'source_id': 'VERIFY-RECON-WORDS', 'locator': 'tools/bt/verify_recon_words.py (or27_find.py --verify on the held OR27 volume 2)', 'date_searched': DATE, 'result': 'found', 'note': 'The phrases of the four stops (RC-NELSON-1..3, RC-1VAART-1) were re-found on 2026-12-30 with their record and printed page: R533 p. 605 (immediately in rear of heights overlooking the town; about one-fourth of a mile to the left of the Cashtown turnpike; a point immediately in rear of the Gettysburg College; About 11a. m. I was ordered to bring my battalion; until night, when I returned to the position which I occupied in the morning) and R468 pp. 456-458 (on the right of our line, extending beyond the brick seminary; On the 2d, about 4 o\'clock, a heavy fire was opened).'},
        {'source_id': 'DANCE-NELSON-OWN-REPORTS', 'locator': 'OR27 part 2 (held volume), pattern Dance within the Second Corps artillery reports; Nelson R533 read in full above', 'date_searched': DATE, 'result': 'negative',
         'note': 'No report by the commander of the First Virginia Artillery (Capt. Willis J. Dance) was found in the held volume by this pass (only Brown\'s, Pendleton\'s and the casualty return name the battalion). Parts 1 and 3 and the regimental and battery histories were not searched in this pass.'}]


def r165_entry():
    return dict(
        id='EG-RECON-R16-5-1', title='The two Second Corps reserve battalions (First Virginia Artillery, Nelson\'s) have no place the layer can reach: a reconstruction from the places their reports name in words', rids=['R16', 'R17', 'R05'], cat='evidence missing (reconstructed)',
        desc='cs-2c-res-art-1vaartbn and cs-2c-res-art-nelson are not drawn in any scenario: the record gives them no place that the layer can reach (no Bachelder label for the First Virginia battalion; Nelson\'s only single label is refused by DayPositions.fits; "Cashtown turnpike" is a road line). Q06.3 stays FAIL for the two. The reports print more than the layer uses: attachment and road (Pendleton R428 p. 349, Brown R468 pp. 456-458), and for Nelson a timed chain of places in words (R533 p. 605); for the First Virginia Artillery a time and a line on 2 July (Brown: about 4 o\'clock, on the right of the line beyond the brick seminary) and the action of 3 July.',
        why='The places are named in words (heights overlooking the town a quarter of a mile left of the Cashtown turnpike; in rear of the Gettysburg College; the extreme left with Johnson), not as a sheet label or a coordinate, and the builder of reconstructions (rule 2 of reconstructions.json: a place is a label\'s own coordinates) accepts no other. No report of the commander of the First Virginia Artillery is held.',
        searched='search log register/search_logs/EG-RECON-R16-5-1.json, dated 2026-12-30: OR27-2 R428, R468, R531 and R533 read on the held OCR with tools/bt/or27_find.py; the sheet labels read from the decision record. Not searched: OR27 parts 1 and 3, battery and regimental histories, Bachelder\'s text.',
        subst='BUILT 2026-12-30 (DEC-RECON-ARRIVALS-2, DEC-ARRIVALS-RULE2-1): stops RC-NELSON-1..3 and RC-1VAART-1 of app/data/reconstructions.json at places named in the reports\' words (rule 2 amended: a gazetteer anchor or a structure of the repository, the uncertainty the greatest of the stated distance, the anchor\'s own and a 200 m tuning minimum), each stop with its report phrases re-found in the held text (tools/bt/verify_recon_words.py). 3 July: no place is printed for either battalion: a marked gap, nothing drawn. The road stays the labelled starting view of CF-ROAD-2C-RESERVE.',
        recon='To be built, per unit, as stops of reconstructions.json (tier plausible-procedural, this entry as register id). NELSON: (1) 1 July evening: arrives with Johnson\'s division on the Cashtown road and reports to Rodes (R533, R428; no place); (2) early 2 July: a place in rear of the heights overlooking the town, about one-fourth of a mile (402 m, the report\'s own distance) to the left of the Cashtown turnpike: sigma not less than that distance; (3) about 11:00 on 2 July: in rear of the Gettysburg College (building coordinates of structures/structures.json; sigma set from the college grounds); (4) night of 2 July: back at (2); (5) 3 July: with Johnson on the extreme left (no place: the report prints none; shown as a marked gap, not a coordinate). FIRST VIRGINIA ARTILLERY: 1 July evening with Johnson\'s division on the Cashtown road, then to the left of the corps (Pendleton); 2 July from about 16:00 in action on the right of the Second Corps line beyond the brick seminary (a place in words only); 3 July in action against the enemy batteries (Brown). Every place of the two is a place named in words: the build needs an amendment of rule 2 of reconstructions.json (a report-named feature with a stated distance may stand as a reconstructed place, sigma from the stated distance) and a test that the phrase of each basis is found again in the held text. The amendment and the build touch the roads of approach (the sibling record of the two units) and the Q04 and Q06 gates, and were NOT made in this pass.',
        tier='plausible-procedural', competing='Nelson: the Cashtown turnpike as the Chambersburg Pike (identified for Nicholls\' brigade, AP-19) or as the road named in Carter\'s report; "left" taken facing the town or facing the road (two readings of one phrase, the layer must carry both or say which).',
        marking='Unit card of each of the two: "RECONSTRUCTED, not documented" with this entry id, the report phrase each stop stands on and the sigma; until the stops are built the card states that the layer has no place for the unit.',
        impact='Two undrawn artillery battalions (about 10 to 12 batteries between them) would appear at marked places on 2 July (Nelson from morning, the First Virginia Artillery from about 16:00); Q06.3 FAIL for the two would clear only if the placed stops cross the loaded ground and pass validateRecon.',
        owner_q='Allow the amendment of rule 2 of reconstructions.json (a place named in a report in words, with a stated distance, as a reconstructed place) and its build; or keep the two units undrawn with the marked gap.',
        rec='Built for both: Nelson (hour and places printed) and the First Virginia Artillery (Brown\'s words: about 4 o\'clock, on the right of the line beyond the brick seminary); a report of the First Virginia\'s commander would replace the reading, none is held.', status='open')


def main():
    idx_path = os.path.join(G, 'register_index.json')
    idx = json.load(open(idx_path, encoding='utf-8'))
    items = [(e, q055_log()) for e in q055_entries()] + [(r165_entry(), r165_log())]
    for e, log in items:
        with open(os.path.join(REG, e['id'] + '.md'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(md(e))
        with open(os.path.join(SL, e['id'] + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(log, f, indent=1, ensure_ascii=False)
            f.write('\n')
        row = {'id': e['id'], 'title': e['title'], 'rids': e['rids'], 'cat': e['cat'], 'desc': e['desc'], 'why': e['why'], 'searched': e['searched'], 'subst': e['subst'], 'recon': e['recon'], 'tier': e['tier'],
               'competing': e['competing'], 'marking': e['marking'], 'impact': e['impact'], 'owner_q': e['owner_q'], 'rec': e['rec'], 'status': e['status'], 'source_file': 'tools/bt/register_open1.py'}
        idx = [x for x in idx if x.get('id') != e['id']] + [row]
    with open(idx_path, 'w', encoding='utf-8') as f:
        json.dump(idx, f, indent=1, ensure_ascii=False)
    print('registered %d entries; index %d' % (len(items), len(idx)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
