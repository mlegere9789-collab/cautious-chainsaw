"""Adds (idempotently) the register entries EG-INFFIRE-01..10 of the infantry fire-record lane (DEC-INFFIRE-1..6) to register_index.json and register/EG-INFFIRE-nn.md.

    python3 -I tools/bt/register_infantry_fire.py [--check]

Every figure below is read from app/data/infantry-fire-record.json (tools/bt/build_infantry_record.py); the per-unit search log of every gap is in the entry (a table) and in the record (`gaps`).  --check exits 1 when a file differs."""
import json, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from register_gun_fire import E, md
G = os.path.join(HERE, '..', '..', 'docs', 'battle-theatre', 'GOVERNANCE')
REC = json.load(open(os.path.join(HERE, '..', '..', 'docs', 'battle-theatre', 'app', 'data', 'infantry-fire-record.json'), encoding='utf-8'))
GAPS = REC['gaps']; W = REC['windows']; S = REC['search']
KIND = collections.defaultdict(list)
for g in GAPS: KIND[g['kind']].append(g)
WIN_UNITS = sorted({u for w in W for u in w['units']})
N_ROSTER = len(GAPS) + len(WIN_UNITS)
OWED = ('Searched with tools/bt/infantry_fire_extract.py and tools/bt/build_infantry_record.py: the %d reports of regiments, brigades, divisions and corps of the Official Records vol. 27 parts 1 and 2 (series main) were read by the rules of the extractor '
        '(a fire verb, a clock, a day, a subject), every candidate was read in its report by the reviewer (tools/bt/infantry_fire_review.py) and every quote is found again by or27_find.verify at its raw offsets. Part 3 (correspondence), the regimental and state histories of the library and Bachelder were NOT read for infantry fire (EG-INFFIRE-08).') % S['reports_read']


def table(rows, head):
    return ' | '.join(head) + ' :: ' + ' ; '.join(' | '.join(str(c) for c in r) for r in rows) + '.'


def unit_rows(gs):
    out = []
    for g in gs:
        st = g['search']
        c = '; '.join('%s %d sentences, %d with a fire verb, %d with a verb and a clock' % (s['report'].replace('OR27-', ''), s.get('sentences', 0), s.get('sentences_with_fire_verb', 0), s.get('sentences_with_fire_verb_and_clock', 0)) for s in st) or 'no report read'
        ev = ', '.join('%s %s D%d (%s)' % (e['class'], e['clock_text'], e['day'], e['report_id'].replace('OR27-', '')) for e in g['events']) or '-'
        out.append((g['unit'], g['name'], ','.join(r.replace('OR27-', '') for r in g['reports_read']) or '-', c, ev))
    return out


ENTRIES = [
 E('EG-INFFIRE-01', 'Infantry fire windows: %d regiments of %d on the roster have a documented window, the others fire nowhere in the film view' % (len(WIN_UNITS), N_ROSTER),
   'evidence missing (when and for how long a regiment fired)',
   ('The film view played no infantry fire (Round 7, G7). app/data/infantry-fire-record.json now holds %d events (each a verbatim quote of a report of the Official Records vol. 27, found again at its raw offsets) and %d windows for %d regiments (%s). '
    'A window needs a printed start (opened fire, commenced firing, fired by volley; or "engaged", read as the start of fire and marked inferred) and a printed end (ceased firing, "continued until", the printed duration; or "ammunition exhausted", inferred; or "fell back / was relieved", an UPPER BOUND, plausible-procedural; or "until dark", the labelled convention dusk 19:32, plausible-procedural). '
    'The tier of a window is the weakest of its start and its end. No other regiment fires: a regiment with no window has none documented and shows the gap with the reports read (EG-INFFIRE-02, -03, -06).') % (S['events'], len(W), len(WIN_UNITS), ', '.join(w for w in WIN_UNITS)),
   'The reports of the regiments rarely print both the clock of the opening and the clock of the end of their fire: they print the clock of a march, an order, the enemy\'s attack, a relief; the fire itself is "engaged" without a clock or "until dark" without a start. Of %d candidate sentences the rules found, the reviewer accepted %d (the rest: the subject is the enemy, the day is not fixed, the clock is of another event).' % (S['events'] + S['candidates_not_accepted'], S['events']),
   OWED, 'Windows only where the reports print a start and an end; the unit stands (does not fire) elsewhere.', 'Strongest reconstruction from the reports: %d windows, tiers by part (documented, inferred, plausible-procedural bounds).' % len(W), 'inferred',
   'None between reports for the windows built; one event conflict (EG-INFFIRE-05).', 'Tier on every activity event (OR27-INF, window id); the gap of a regiment without a window is shown with its search log.',
   'Most regiments stand silent in the film view while their report says they fought; the smoke and the sound of their fire are missing.', 'None: the reading of the remaining sources is work, not a decision.',
   'Read Part 3, the regimental histories of the library and Bachelder for infantry clocks (EG-INFFIRE-08); each gain is a window with a verified quote.', ['R13', 'R03']),
 E('EG-INFFIRE-02', 'Regiments whose own report was read and prints no start and end of its fire: %d' % len(KIND['no_clocked_fire_event']),
   'evidence missing (clock of the fire in the regiment\'s own report)',
   'Every regiment below has its own report among the reports read; no sentence of it holds a fire verb, a clock, a day (1 to 3 July) and the regiment as subject. Search log per regiment (sentences of the report, with a fire verb, with a fire verb and a clock): ' + table(unit_rows(KIND['no_clocked_fire_event']), ['unit', 'name', 'reports read', 'search', 'events']),
   'The report says the regiment was engaged (no clock), or prints clocks of marches and reliefs.', OWED, 'No window; no fire; the gap is shown.', 'None possible from these reports.', 'documented',
   'None.', 'The unit card and the record name the gap and the reports read.', 'The regiment does not fire in the film view.', 'None.', 'Read the other held sources (EG-INFFIRE-08).', ['R13', 'R03']),
 E('EG-INFFIRE-03', 'Regiments with no report of their own among the reports read: %d' % (len(KIND['no_report_held']) + len(KIND['no_own_report'])),
   'evidence missing (no report of the regiment, or of its brigade)',
   'Regiments with no report of their own in Official Records vol. 27 parts 1 and 2 (series main) that the reading could map to the roster (no_own_report: the report of the brigade was read and prints no clocked fire event of the brigade; no_report_held: neither). Many regiments made no report; some reports have a heading the OCR damaged beyond the match (listed in the record `search.rejected_by_reason`). Search log: ' + table(unit_rows(KIND['no_own_report'] + KIND['no_report_held']), ['unit', 'name', 'reports read', 'search', 'events']),
   'No report exists, or the heading cannot be matched to the roster.', OWED, 'No window; no fire; the gap is shown.', 'None.', 'documented', 'None.', 'The record names the gap.', 'The regiment does not fire in the film view.', 'None.', 'Read the brigade and division reports of the Official Records parts 1 and 2 by hand for brigade statements (the P3 rule of the extractor is ready, no brigade window was read yet), and the other held sources.', ['R13', 'R03']),
 E('EG-INFFIRE-04', 'Cartridge stock of the infantry: the box allowance, no resupply',
   'precision (stock per man and resupply)',
   ('A man fires no more rounds in a window than the box holds: the Union 40 (kit/kit_specs.json cartridge box, right hip, 40 rounds, tin-lined; Ordnance Manual 1861 ORD-OM-ROUNDS-SMALL in drill/ordnance_tables.json: 100 rounds a man, 40 in the box, 60 in the parks of reserve; the "40" is an OCR reading of "10", confidence medium) '
    'and the Confederate lower figure of 30 to 40 (kit/kit_specs.json, a copy of the US pattern). Where a report prints the rounds a man fired, that is the cap: the 111th Pennsylvania "We expended 160 rounds to the man" (R306 p. 855). The reports also print 60 rounds a man supplied (Newton for the First Corps R030, Wister R062, Dana R063) and resupply from the trains (the 20th Connecticut "proceeded forthwith to the ammunition train, replenished", R276; the 111th Pennsylvania relieved "for the purpose of renewing our ammunition", R306). '
    'The plan does not model resupply: a man stops when his stock is spent and stands to the end of the window.'),
   'The reports print stock and expenditure for a few units only; no per-unit stock exists for the others.', OWED + ' Searched: "rounds per man" and its variants in parts 1 and 2 (the lines are in the record `ammunition`).', 'Box allowance as the cap, documented expenditure where printed.', 'Stock from the manual and the kit specification (inferred), expenditure from the report (documented).', 'inferred',
   'Union 40 against the 60 per man that three reports print (the product stays at the box: a man that carried 60 would fire longer).', 'The plan\'s stockBasis names the figure; the card shows it.', 'In windows longer than about 20 minutes the men stop firing (stock spent) while the report has the fire go on.', 'None.', 'Model the documented resupplies (20th Connecticut, 111th Pennsylvania) and the 60 rounds of the First Corps where the unit is known.', ['R13', 'R03']),
 E('EG-INFFIRE-05', 'Reports of one regiment or brigade print different clocks for the same event: carried, none picked',
   'source conflict (clock of an infantry event)',
   ('Conflicts between windows: %d (each alternative is a window of its own with a verified quote; the scenario panel lists them as CF-INF-...; an unset choice takes the rule range_end of C-028, the latest printed start and, of those, the earliest end: no regiment fires before any report has it begin or after any report has it stop; no report is the default; the default view is PENDING OWNER). '
    'Conflicts between events with no window to choose between: %d (%s). The mechanism is tested with constructed alternatives (tests/infantry-fire-layer.test.mjs).') % (len(REC['conflicts']), len(REC['event_conflicts']), '; '.join(c['id'] + ': ' + ' against '.join('%s %s' % (a['report_id'].replace('OR27-', ''), a['clock_text']) for a in c['alternatives']) for c in REC['event_conflicts'])),
   'Reports were written weeks apart from memory; watches were not synchronised.', OWED, 'Every alternative selectable.', 'Both positions selectable; none preferred.', 'documented', 'Per conflict: see the record.', 'Scenario panel (conflict list) and the activity event (window id).', 'Which clock a regiment fires at.', 'The default view of each conflict is the owner\'s (Law cl. 6).', 'Owner decision; no further report is expected to settle them.', ['R13', 'R03']),
 E('EG-INFFIRE-06', 'Regiments with a clocked start or a clocked end of fire but not both: %d' % (len(KIND['start_only']) + len(KIND['end_only']) + len(KIND['unpaired'])),
   'evidence missing (the other end of the fire)',
   'The report of each regiment below prints a clocked event of its fire (the quote is in the record `events`) but not the other end; no window is built (no time is invented). The event stays documented in the record. ' + table(unit_rows(KIND['start_only'] + KIND['end_only'] + KIND['unpaired']), ['unit', 'name', 'reports read', 'search', 'events']),
   'The report prints a start without an end, or an end (relief, withdrawal, "until dark") without a start.', OWED, 'No window; the event is recorded.', 'None without inventing a time.', 'documented', 'None.', 'The record and the gap name the event.', 'The regiment does not fire in the film view.', 'None.', 'Find the other end in the brigade or division report or the regimental history.', ['R13', 'R03']),
 E('EG-INFFIRE-07', 'Pace and volley behaviour of the infantry fire: procedural, inside the manuals\' limit',
   'precision (rate of fire of a real unit at a real minute)',
   'Inside a window each man loads and fires once in 20 to 30 s (2 to 3 rounds a minute, "at will"): plausible-procedural, inside the training standard of three a minute of the manuals held (Casey 1862 drill_infantry.json INF-RATE-01, the nine times of loading; Hardee 1855 drill_hardee.json). No man fires faster than three a minute in any minute (tested). A window with a printed volley ("fired by volley") plays as a volley; no window in the record prints one. The tempo of a regiment at a minute is not documented (G-ANIM-01).',
   'No report prints a rate.', OWED, 'The manual\'s limit as the ceiling, a mid-range pace as the pace.', 'Plausible-procedural pace.', 'plausible-procedural', 'The manuals print 3 a minute for training; real fire was slower and uneven.', 'Plan tier plausible-procedural on the plan; the basis text names the manuals.', 'The firing line fires evenly; real fire came in bouts.', 'None.', 'Read memoirs for the pace; model bouts.', ['R13', 'R03']),
 E('EG-INFFIRE-08', 'Sources not yet read for infantry fire: Part 3, the regimental and state histories, Bachelder, the scans',
   'evidence missing (sources not read)',
   'Read: the reports of the Official Records vol. 27 parts 1 and 2 (series main). NOT read for infantry fire clocks: Part 3 (correspondence and orders), the state and regimental histories of the library (New York at Gettysburg, Maine at Gettysburg, Pennsylvania at Gettysburg, the regimental histories: tier 3 memoir, inferred at best, no segmentation by regiment exists yet), Bachelder, the Confederate and Union historical society papers. The OCR text only was read: the scans of the report pages are not held, so a digit the OCR may misread cannot be checked against the page (the clocks of R288 "5.30 o\'clock" and the "5. 55 o\'clock" of R306 are read from the text; R288 is not used).',
   'The work is large and was not done in this session.', OWED, 'None.', 'None.', 'documented', 'None.', 'This entry.', 'More windows would exist.', 'None.', 'Segment the regimental histories by regiment, extract with the same rules (tier inferred), add the scans for the digits.', ['R13', 'R03']),
 E('EG-INFFIRE-09', 'Conventions of the clocks: "daylight", "dark", the meridian of an o\'clock',
   'precision (words and hours with no printed clock)',
   '"At daybreak" / "daylight" with no clock is the civil dawn of the date from the ephemeris of the app (as for the guns, EG-GUN-06; inferred, never documented). "Until dark" and "at dark" are the labelled convention dusk 19:32 (history/placement.mjs PERIODS; plausible-procedural). An hour printed with "o\'clock" and no a. m. or p. m. is read from the paragraph and marked inferred (the basis is in the event); where it cannot be read the clock is not placed.',
   'The words have no hour.', OWED, 'Civil dawn, dusk convention, meridian from the paragraph.', 'Convention.', 'inferred', 'Civil dawn 04:03 or sunrise 04:36 on 3 July; dusk 19:32 or sunset.', 'The basis of each clock is in the event (clock_basis) and the window (start_basis, end_basis).', 'Windows of 3 July start up to 33 minutes early or late.', 'None.', 'None.', ['R13', 'R03']),
 E('EG-INFFIRE-10', 'Windows the layer does not play: regiments not drawn, and the layer\'s own marches inside a window',
   'evidence missing (position of the regiment)',
   'Windows of regiments that the layer does not draw (status not_drawn: the 70th New York and the 1st Massachusetts of the Third Corps) are recorded and not played; a window cut by a march of the layer (the 5th Michigan marches 17:15 to 17:30 inside its window of 16:30 to 18:30) fires again where the unit stands when the march ends. The reports of those regiments are documented; the positions of the layer come from other claims.',
   'The placement of the regiment and the report of its fire come from different sources and are not reconciled.', OWED, 'The window plays where the unit stands.', 'None.', 'inferred', 'None.', 'Activity events with the resumed flag.', 'A firing line may fire from a place the report does not name.', 'None.', 'Reconcile the position claims of these regiments with the reports of their fire.', ['R13', 'R03']),
]


def main(argv):
    check = '--check' in argv
    idx_p = os.path.join(G, 'register_index.json'); idx = json.load(open(idx_p, encoding='utf-8')); by = {e['id']: i for i, e in enumerate(idx)}; changed = []
    for e in ENTRIES:
        row = {k: v for k, v in e.items() if not (k in ('proposed_id', 'proposed_file') and v is None)}
        if e['id'] in by:
            if idx[by[e['id']]] != row: idx[by[e['id']]] = row; changed.append(e['id'])
        else: idx.append(row); changed.append(e['id'])
        p = os.path.join(G, 'register', e['id'] + '.md')
        if not os.path.exists(p) or open(p, encoding='utf-8').read() != md(e):
            changed.append(p)
            if not check: open(p, 'w', encoding='utf-8', newline='\n').write(md(e))
    if changed and not check: json.dump(idx, open(idx_p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('changed' if changed else 'current', changed)
    return 1 if (check and changed) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
