#!/usr/bin/env python3
"""Cannonade pass 2 (DEC-CIN16-VISUAL-15): the printed clocks found, from the held OR27 text layers only, for the batteries pass 1 left without a window.
Every quotation below is re-found by tools/bt/or27_find.verify (case-sensitive, whitespace-normalized); a quotation that does not verify makes this script fail and nothing is written.
python3 -I build_pass2.py [--check]   (needs tmp/library/or27; run from anywhere)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt')); os.chdir(ROOT); sys.argv_saved = sys.argv; sys.argv = sys.argv[:1]
import or27_find as O
R = lambda rid, q, role: dict(report_id=rid, quote=q, role=role)
ROWS = [
 dict(units=['us-2c-art-4usa', 'us-2c-art-1rib', 'us-2c-art-1ria', 'us-2c-art-1usi', 'us-2c-art-1nyb'], finding='no_window', clock='enemy 13:00; upper bound 14:45 (Cushing, Brown silenced); no start of the batteries\' own fire',
  why='Webb prints the enemy\'s start and the time by which Cushing\'s and Brown\'s fire was silenced (an upper bound, by the enemy); Hazard prints that the batteries "did not at first reply" and no clock of the first round; Hancock prints no end clock. Start unprinted: no window (EG-GUN-07 stands).',
  quotes=[R('OR27-1-R104', "About 1 p. m. the enemy opened with more than twenty batteries upon our line", 'enemy start'), R('OR27-1-R104', "By 2.45 o'clock had silenced the Rhode Island battery and all the guns but one of Cushing's battery", 'upper bound by the enemy'), R('OR27-1-R132', "for an hour and a quarter we were subjected to a very warm artillery fire", 'enemy duration'), R('OR27-1-R132', "did not at first reply", 'no clock of the first round')]),
 dict(units=['us-11c-art-1nyi'], finding='no_window', clock='Wiedrich 13:00 is the enemy\'s fire; Osborn 15:00 start of the enemy\'s line, own end unclocked; Wheeler cannonade 13:00 to 15:00',
  why='Three Eleventh Corps clocks disagree (Wiedrich about 1 p. m., Osborn about 3 p. m., Wheeler "from 1 to 3 p. m."); none is a clock of the battery\'s own first round or end (Osborn: the order to cease was given at the moment the enemy\'s infantry came on, no clock). Carried as a conflict in the record, no window and no default.',
  quotes=[R('OR27-1-R265', "until about 1 p. m., when the battle became general", 'Wiedrich: enemy brought all guns'), R('OR27-1-R264', "About 3 p. m. they opened along our whole front with an unbroken line of artillery", 'Osborn: start of the enemy line'), R('OR27-1-R264', "I ordered all our guns to cease firing", 'Osborn: end, no clock'), R('OR27-1-R266', "During the heavy cannonade from 1 to 3 p. m., I lost some horses, but fortunately no men", 'Wheeler')]),
 dict(units=['us-11c-art-13ny'], finding='not_firing', clock='cannonade 13:00 to 15:00 (Wheeler); the battery lay in reserve',
  why='Wheeler (13th New York Battery): "During the morning of July 3, I lay in reserve behind Cemetery Hill. During the heavy cannonade from 1 to 3 p. m., I lost some horses": documented not firing in the cannonade; it was ordered to the Second Corps "about 4 p. m." (layer unit us-11c-art-13ny).',
  quotes=[R('OR27-1-R266', "During the morning of July 3, I lay in reserve behind Cemetery Hill", 'in reserve')]),
 dict(units=['us-1c-art-1pab'], finding='start_only', clock='start about 15:00; end none',
  why='Cooper: "about 3 p. m., during a heavy cannonade, the battery was ordered into position ... and immediately opened"; then "ceased firing for one-half hour" until the infantry appeared. No end clock; the start is later than Hunt\'s 2.30 order (conflict kept, no window).',
  quotes=[R('OR27-1-R075', "On the afternoon of the 3d instant, about 3 p. m. , during a heavy cannonade, the battery was ordered into position among the batteries in the Second Corps front", 'start')]),
 dict(units=['us-1c-art-1nyl'], finding='no_window', clock='"At about 2 p. m." (day not printed in the sentence); no end clock',
  why='Breck: "At about 2 p. m. a battery nearly 3,500 yards distant on my front opened ... to which at first my gunners replied, but shortly after were forbidden to return the fire": a start of the battery\'s reply with no day in the sentence and no end clock.',
  quotes=[R('OR27-1-R074', "to which at first my gunners replied, but shortly after were forbidden to return the fire", 'reply then forbidden')]),
 dict(units=['us-art-reserve-huntington-1nh'], finding='start_only', clock='start 14:30; end none (Meade\'s order, no clock)', why='Edgell: as pass 1 (EG-GUN-07); re-read, no end clock added.',
  quotes=[R('OR27-1-R326', "by the direction of General Meade the firing was discontinued by the batteries on the hill", 'end, no clock')]),
 dict(units=['us-art-reserve-huntington-1ohh'], finding='no_clock', clock='none for the cannonade', why='Norton prints "all the afternoon" and the 4 p. m. position; no cannonade clock.',
  quotes=[R('OR27-1-R327', "continued firing at intervals all the afternoon", 'no clock')]),
 dict(units=['us-art-reserve-fitzhugh-1nyg'], finding='no_window', clock='cannonading began about 10 a. m. (Ames\'s clock); own fire from about 12 m. at the advancing lines, after the cannonade; end unclocked',
  why='Ames sheltered during the cannonade ("I remained sheltered until about 12 m.") and opened "upon the advancing lines": his fire belongs to the infantry advance, not to the 13:00 to 15:00 cannonade; his clock puts the cannonade at about 10 a. m. (a conflict of clocks kept as printed); no end clock. Not a window (Battery G, 1st NY).',
  quotes=[R('OR27-1-R334', "I remained sheltered until about 12 m., when I received your orders to move to the front", 'sheltered, then front'), R('OR27-1-R334', "opened fire with spherical case upon the advancing lines as they crossed the fields", 'fire at the advance')]),
 dict(units=['cs-2c-rodes-carter'], finding='no_clock', clock='none', why='Carter R531 prints no clock for 3 July (its clock sentences are of 1 and 2 July); Brown R468: tied to the infantry.',
  quotes=[R('OR27-2-R531', "On Friday, July 3, ten rifled guns were posted on the high ridge on the right and left of the railroad cut", 'no clock')]),
 dict(units=['cs-1c-res-art-alexander-madisonla'], finding='no_clock', clock='Moody: no shot for upward of an hour (Dearing); his own report is not in the OR', why='Dearing prints no clock for it; Moody\'s report is not held (owed).',
  quotes=[R('OR27-2-R442', "remained under a very heavy fire for upward of an hour without being able to fire a single shot", 'no shot, no clock')]),
 dict(units=['cs-1c-pickett-dearing'], finding='start_is_the_signal', clock='start = the signal (13:00 / 14:00 by the alternatives); end: caissons sent back "an hour and a half before" (no clock)', why='No guns drawn for the battalion (K7): nothing to play; the clocks are the signal\'s.',
  quotes=[R('OR27-2-R442', "When the signal guns were fired, I at once brought my battalion in battery to the front", 'start = signal')]),
 dict(units=['cs-1c-hood-henry'], finding='no_clock', clock='none', why='Henry R463 prints for 3 July only "Engaged the enemy again in the same position with the whole battalion" and about 1,500 rounds over two days; its "At 2 p. m." is 5 July.',
  quotes=[R('OR27-2-R463', "Engaged the enemy again in the same position", 'no clock')]),
 dict(units=['cs-3c-res-art-pegram'], finding='clocks_found_no_guns', clock='start 12:00 (Brunson, "about 12 o\'clock on the third day"); 13:00 (Walker); end at the infantry advance (Walker), unclocked by Brunson',
  why='NEW against pass 1 ("Brunson prints no clock"): Brunson prints "about 12 o\'clock on the third day" for the order to open on the batteries in front; it runs a clock earlier than Walker\'s 1 p. m. (a conflict of clocks, selectable, no default). No guns drawn for the battalion: nothing to play.',
  quotes=[R('OR27-2-R564', "were ordered about 12 o'clock on the third day", 'start'), R('OR27-2-R535', "kept up an incessant fire from about 1", 'Walker start')]),
 dict(units=['cs-3c-heth-garnett'], finding='not_firing', clock='3 July: no shot', why='NEW: Garnett R554: Major Richardson\'s guns were put in position under fire toward the close of the 3rd "but did not fire a single shot, having received orders to that effect": documented not firing on 3 July (his 3 p. m. to sunset fire is of the 2nd).',
  quotes=[R('OR27-2-R554', "but did not five a single shot", 'OCR "five" for "fire"; no shot')]),
 dict(units=['cs-1c-res-art-alexander-ashland', 'cs-1c-res-art-alexander-bedford', 'cs-1c-res-art-alexander-brookssc', 'cs-1c-res-art-alexander-richmond'], finding='no_clock', clock='none', why='Alexander R464: "During the afternoon, the batteries all maintained their respective positions": no clock.',
  quotes=[R('OR27-2-R464', "During the afternoon, the batteries all maintained", 'no clock')]),
 dict(units=['cs-2c-res-art-1vaartbn'], finding='start_only', clock='start about 14:00; end: "several hours", the assaults abandoned (no clock)', why='Dance: no guns drawn (K7); a start and no end clock.',
  quotes=[R('OR27-2-R532', "The firing commenced at this position about 2 o'clock", 'start')]),
 dict(units=['cs-2c-res-art-nelson'], finding='start_and_count', clock='start about 12 m. (12:00); 20 to 25 rounds', why='Nelson: a start and a printed round count (20 to 25) but no end and no guns drawn: nothing to play; the count is a printed per-window figure (rule of DEC-CIN16-VISUAL-15 would use it).',
  quotes=[R('OR27-2-R533', "About 12 m. I was ordered to draw the attention of the enemy's batteries", 'start')]),
]
bad = []
for row in ROWS:
    for q in row['quotes']:
        h = O.verify(q['quote']); q['verified'] = bool(h); q['cite'] = h[0]['cite'] if h else None
        if h: q['offset'] = [h[0]['start'], h[0]['end']]; q['part'] = h[0]['part']
        else: bad.append((q['report_id'], q['quote']))
if bad:
    for b in bad: print('FAILED LOOKUP', b)
    sys.exit(1)
out = dict(schema='cannonade-pass2-1', decision='DEC-CIN16-VISUAL-15', rows=ROWS, counts={k: sum(1 for r in ROWS if r['finding'] == k) for k in sorted({r['finding'] for r in ROWS})})
text = json.dumps(out, indent=1, ensure_ascii=False) + '\n'; p = os.path.join(HERE, 'cannonade-pass2.json')
if '--check' in sys.argv_saved: sys.exit(0 if open(p, encoding='utf-8').read() == text else 1)
open(p, 'w', encoding='utf-8', newline='\n').write(text); print('cannonade-pass2.json', len(ROWS), 'rows', out['counts'], sum(len(r['quotes']) for r in ROWS), 'quotes verified')
