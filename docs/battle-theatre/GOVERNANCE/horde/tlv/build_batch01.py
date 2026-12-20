"""Batch 1 of the timeline verification lane (task DEC-DELEG-K, 2026-12-20): 40 seeded_unverified rows whose records say an Official Records passage exists but was
'not isolated' / 'not re-checked' (the 33 rows the record itself names this way) plus 7 arrival/march rows of days 2 (Jul 2 ~11:45-14:00) and 1 (Jun 30).
Each row: seed and record read; where a targeted OR27 search was run in this run it is flagged `or27_searched_this_run`; the outcome is taken from the merge rule.
Two rows (T2-016, T2-125) gained new OR27 evidence: proposals with relocation-checked citations are written and evaluated (egtl-style, NOT merged).
Output: batch-01.jsonl (one screen record per row), batch-01.proposals.jsonl, batch-01.summary.json.
Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/build_batch01.py"""
import json, os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt')); sys.path.insert(0, HERE)
import tl_cite_text as T, merge_timeline_verification as M
from build_egtl22 import ALL, SEED, OVER, S, Sc, old

OR1 = os.path.join(ROOT, 'tmp', 'library', 'or27', 'cu31924077699761_djvu.txt')
OR2 = os.path.join(ROOT, 'tmp', 'library', 'or27', 'cu31924077728255_djvu.txt')
OR_CLASS = 'Tier 2: official report or report of 1863 written within weeks (OR27)'

def orc(key, part, piece, rid, author, page, basis='running heads of the OCR text (tools/bt/or27_pages.py)'):
    c = T.cite_text(OR1 if part == 1 else OR2, [piece] if isinstance(piece, str) else piece, key, 'OR27', 'Official Records Ser.I vol.27', page, basis, pick=0)
    c.update({'part': part, 'report_id': rid, 'author': author, 'source_class': 'official report, order or dispatch of 1863 (printed 1889)', 'evidence_class': OR_CLASS})
    return c

BATCH = ['T2-008', 'T2-016', 'T2-114', 'T2-123', 'T2-125', 'T2-130', 'T2-138', 'T2-140', 'T2-141', 'T2-143', 'T2-144', 'T2-149', 'T2-151', 'T2-154', 'T2-155', 'T2-162', 'T2-166',
         'T2-180', 'T2-184', 'T2-187', 'T2-190', 'T2-193', 'T2-194', 'T2-202', 'T2-207', 'T2-210', 'T2-214', 'T2-231', 'T2-232', 'T3-088', 'T3-104', 'T3-105', 'T3-157',
         'T2-089', 'T2-090', 'T2-097', 'T2-101', 'T2-051', 'T1-053', 'T2-109']
SEARCHED = {'T2-016', 'T2-125', 'T2-130', 'T2-149', 'T2-190', 'T2-232', 'T2-051', 'T2-123', 'T1-053', 'T3-104'}
NOTE = {
 'T2-008': "the 6th Wisconsin's own initiative with a dozen spades (Dawes's memoir, not held as text) and 'the rest of the division by nightfall' are in no report; the hour window is inferred",
 'T2-016': "NEW: the OR27 itself prints the VI Corps march as 30 (Neill; Sedgwick 'more than 30'), 32 (Upton), 33 (Howe), '33 to 35' (Wright) and 35 miles (Torbert), and the start as just before dark (Wright), about 9 p.m. (Wright's itinerary), about 10 p.m. (Torbert, Upton): a source conflict inside the Tier 2 reports, carried as scenarios in batch-01.proposals.jsonl; the seed's ~20:00 'on the road within the hour' is not stated",
 'T2-114': "the Warfield property occupation and damage rest on an NPS page not held as text; Kershaw never names the house",
 'T2-123': "searched: '2,600/2,800 men' and the second-line order (G. T. Anderson left, Benning right) are in no OR27 report (Waddell p.425 has Benning supporting Law at 400 yards only)",
 'T2-125': "NEW: Alexander (p.429) 'about 4 p. m.' four batteries Moody, Parker, Taylor, Rhett (Lieut. Gilbert), under Huger, about 500 yards, 'half an hour', guns silenced; p.430 'Horses killed and disabled in action, 116'; Cabell (p.375) 'on the edge of the wood', first to open, 600 or 700 yards. Still unsupported: '36 Confederate guns' and 'Houck's Ridge' as a target (W-D2, a lead) in the row's note",
 'T2-130': "searched: Hunt p.235 has McGilvery coming up about 3.30 p.m. with THREE batteries (Bigelow, Phillips, Hart) and Tyler p.872 sends him with TWO at 3.30 to Sickles; the row's five Reserve batteries to the Wheatfield Road, a Hancock division and Sykes's lead division are not stated: a count conflict inside the OR and unsupported elements",
 'T2-138': "the later passage of Stoughton on the skirmish at the Slyder farm was not re-found by the record; ABT-DL (a lead) is the row's source",
 'T2-140': "the 1st Texas taking the crest and three guns (Robertson p.405) is not re-quoted by the record; the pre-existing stone fence on Houck's Ridge is not an OR statement",
 'T2-141': "'about 20 minutes in, about 16:50' (Phifer) and 'Law is not told until late' are not in Longstreet's report; secondary only",
 'T2-143': "the 124th New York counterattack across a field bounded by a stone fence and the deaths of Ellis and Cromwell are not quoted by the record; the field and the fence are secondary (W-D2, NPS7)",
 'T2-144': "the first attacks of Law's five regiments 'thrown back by the first volley' are not quoted; only Scruggs's 3.30 p.m. arrival is",
 'T2-149': "searched: Garrard p.652 has Weed and Hazlett mortally wounded on the summit near the battery; no OR27 passage attributes it to sharpshooters in the rocks near Devil's Den, which is the row's claim",
 'T2-151': "the over-half-in-30-minutes loss, the colonel killed and the 99th PA, 40th NY and 6th NJ movements are not isolated by the record; 4th Maine specifics are a gap in the row itself",
 'T2-154': "the uniform claims (140th NY regulation blue, 146th NY Zouave) rest on Wikipedia: no OR statement exists; downgraded by the record",
 'T2-155': "the pre-existing stone wall of the 17th Maine, Winslow's battery and Burling's two regiments are not quoted by the record",
 'T2-162': "Barnes's withdrawal of Tilton and Sweitzer about 300 yards without consulting Birney is not isolated; a secondary reading (W-D2)",
 'T2-166': "'Vincent mortally wounded (dies July 7)', the 16th Michigan flank collapse and O'Rorke killed are in the reports as the record read them but were not isolated; the death date is not an OR27 fact",
 'T2-180': "McGilvery's line 'varying from 6 to 23 guns' is a compilation from secondary pages (CWN-9MA, W-MCG); no OR27 count of that range",
 'T2-184': "Coates's 215 of about 262 not isolated; the charge hour 18:30-19:00 is not printed in Hancock's sentence",
 'T2-187': "'about 30 Union guns' in the Peach Orchard area around 17:00-18:00 is a W-D2 compilation; the OR gives per-battery counts only",
 'T2-190': "searched: Wright's own report is not held as an OR27 text of the Jul 2 sunset repulse and the row's 'I and II Corps troops, some led by Meade' is in no passage found (Lee p.319 has Wright gaining the crest and being compelled to retire)",
 'T2-193': "the hour 19:00-19:30 is not printed; Crawford's sentences on McCandless's counterattack and the pull-back are not isolated",
 'T2-194': "no clock hour in Kershaw; the row's 19:00-19:30 is a plan window",
 'T2-202': "Steuart's R482 sentences on the pushing up the swale, the two Virginia regiments in the empty works and the 1st NC volley on the 1st Maryland are not isolated; many named units",
 'T2-207': "Hancock p.372, Lee p.319 and Ramseur p.587-588 sentences not isolated; the row has seven separate claims (Carroll, Krzyzanowski's regiments, Rodes, Ramseur, Avery, Gordon)",
 'T2-210': "'No council of war' is a negative statement: no report states it; Lee's reconnaissance content is a gap in the row itself",
 'T2-214': "Ramseur's passage has an order to halt and form line and a later 'halt and confer'; 'two lines behind stone walls and artillery' and the 21:00 hour are not in it",
 'T2-231': "Slocum p.764 and Williams p.774 describe the wrong-road march in outline (Two Taverns against Littlestown); the sentences were not isolated and the row names Spangler's Spring scouts and a daybreak attack",
 'T2-232': "searched: Johnson p.504 has Steuart's brigade carrying a line of breastworks and a heavy fire until late in the night; no passage has Johnson pulling back two brigades and leaving Steuart on the lower heights; Williams waiting in the open for daylight is Ruger's 'unwise to attack ... owing to the darkness' only",
 'T3-088': "'34 disabled' is a Wikipedia Cemetery Ridge figure; Hazard's 28 killed, 119 wounded, 3 missing are not extracted from the OCR tables; Osborn's 'hard time' not found",
 'T3-104': "searched: Webb p.428 names Wheeler's [Cowan's] battery firing spherical case; Hunt p.235 gives batteries sent in; no passage found for 'the last four reserve batteries ordered up'; Cowan's five guns with double canister not quoted",
 'T3-105': "core claim supported at the inferred tier by three reports; 'Rittenhouse's six guns' and the Little Round Top fire are not re-checked",
 'T3-157': "Stuart's assignments quoted; the row has Baker with the wagons, Stuart's own report gives the train to Imboden, and 17/30/40-mile train lengths are not in the OR",
 'T2-089': "the record found Jerome's 11.45 and 11.55 messages in OR27, headed 'Mountain Signal Station' / 'Round Top Mountain Signal Station': the identification as the Little Round Top station is the plan's (the row says Little Round Top)",
 'T2-090': "Lakeman: 'dense wood on the west side' of the Emmitsburg road; the 3/4-mile distance is not stated",
 'T2-097': "Longstreet: joined about noon and the movement was begun as soon as preparations could be made; the direction 'south' and the 11:00-noon/45 minutes values are leads",
 'T2-101': "Kershaw 'halted until about noon' and Longstreet's 'movement was begun' are quoted; 14,500 troops, 3 miles long and Herr's Ridge are not in the OR",
 'T2-051': "searched: Kershaw p.366 'ordered to move at 4 o'clock on the morning of the 2d, but did not leave camp until about sunrise' is the only passage; the row's 'original order changed to sunrise' (an order) is not stated",
 'T1-053': "searched: Schurz p.727 has Barlow arriving by the Emmitsburg road on Jul 1; no passage says Barlow's division lay north of Emmitsburg on Jun 30 (Howard p.707 only orders the corps north of the town)",
 'T2-109': "Berdan 'reported about 2 o'clock to Major-General Birney'; the place 'Cemetery Ridge' is not OR wording and 'Sickles told' is not stated",
}

def proposals():
    P = {}
    # T2-016 --------------------------------------------------------------------------------------------------------------------------------
    c = {}
    c['sedg30'] = orc('sedg30', 1, "arrived on the field of Gettysburg on the afternoon of July 2, after a march of more than 30 miles", 'OR27-1-R223', 'Maj. Gen. John Sedgwick', '663')
    c['wright3335'] = orc('wright3335', 1, "after a march variously estimated at from 33' to 35 miles", 'OR27-1-R224', 'Brig. Gen. Horatio G. Wright', '665')
    c['upton32'] = orc('upton32', 1, ["commenced its march from near Manchester, Md., toward Taneytown about 10 p. m.", "having marched since the preceding evening 32 miles"], 'OR27-1-R227', 'Col. Emory Upton', '673')
    c['howe33'] = orc('howe33', 1, ["The division left Manchester at 1 a. m. on July 3, and reached the field at Gettysburg at 5 p. m., 33 miles"], 'OR27-1-R229', 'Brig. Gen. Albion P. Howe', '675')
    c['neill30'] = orc('neill30', 1, "after a march of 30 miles", 'OR27-1-R231', 'Brig. Gen. Thomas H. Neill', '680')
    c['torb35'] = orc('torb35', 1, ["On the night of July 1, about 10 o'clock, the brigade started from near Manchester, Md., for Gettysburg. The distance by the route we marched was about 35 miles"], 'OR27-1-R225', 'Brig. Gen. Alfred T. A. Torbert', '~668 (667-668)')
    c['wright9pm'] = orc('wright9pm', 1, "From the resumption of the march at about 9 p. m. on the night of July 1", 'OR27-1-R224', 'Brig. Gen. Horatio G. Wright', '666')
    base = json.loads(json.dumps(ALL['T2-016']))
    own = {x['key']: x for x in base['citations']}
    cits = {**own, **c}
    subs = [S(1, 'Just before dark on the evening of Jul 1, the corps being in camp near Manchester, orders were received to move to Taneytown and the troops were immediately put in motion', 'documented', 'supported', ['w_dark']),
            S(2, 'During the night other orders changed the destination to Gettysburg', 'documented', 'supported', ['w_night']),
            S(3, 'the march begins about 20:00 and the corps is on the road within the hour', 'open gap', 'conflict', ['w_dark', 'wright9pm', 'torb35', 'upton32'], 'the OR27 prints just before dark (Wright), about 9 p.m. for the resumption (Wright), about 10 p.m. (Torbert, Upton), 1 a.m. (Howe, as printed): carried as scenarios, no default'),
            S(4, 'the distance is about 30 miles or about 35 miles', 'documented', 'conflict', ['sedg30', 'neill30', 'upton32', 'howe33', 'wright3335', 'torb35'], 'the OR27 itself prints 30, 32, 33, 33-35 and 35 miles: a conflict among Tier 2 reports, carried')]
    scen = [Sc('H1', 'just before dark, about 19:00-19:30; troops immediately put in motion toward Taneytown', 'Wright OR27-1 p.665', 'documented', ['w_dark']),
            Sc('H2', 'about 21:00: the march resumed (after the halt; Wright)', 'Wright OR27-1 p.666', 'documented', ['wright9pm']),
            Sc('H3', 'about 22:00: the brigades started from near Manchester', 'Torbert p.668, Upton p.673', 'documented', ['torb35', 'upton32']),
            Sc('H4', '1 a.m. (Howe prints July 3, as printed)', 'Howe p.675', 'documented', ['howe33']),
            Sc('D30', 'about 30 miles', 'Neill p.680; Sedgwick p.663 "more than 30"', 'documented', ['neill30', 'sedg30']),
            Sc('D32', '32 miles', 'Upton p.673', 'documented', ['upton32']),
            Sc('D33', '33 miles (Howe) / 33 to 35 (Wright)', 'Howe p.675; Wright p.665', 'documented', ['howe33', 'wright3335']),
            Sc('D35', 'about 35 miles', 'Torbert p.668', 'documented', ['torb35'])]
    used = {k for s in subs for k in s['citations']} | {k for s in scen for k in s['cites']}
    base.update({'verdict': 'partially_supported', 'sub_claims': subs, 'citations': [cits[k] for k in sorted(used)], 'scenarios': scen, 'default': None,
                 'remains_unsupported': ['the 20:00 hour and "on the road within the hour"', 'a single distance'],
                 'tlv': {'lane': 'timeline verification lane, batch 1 (2026-12-20)', 'what_is_missing': 'the OR27 reports disagree on the hour of the start and on the distance; the row cannot be verified while a conflict is carried (rule v4, clause 3); the owner may set a default view of either'}})
    P['T2-016'] = base
    # T2-125 --------------------------------------------------------------------------------------------------------------------------------
    c2 = {}
    c2['al4pm'] = orc('al4pm', 2, ["about 4 p. m. I placed four batteries", "[S. C.J Gilbert, and the whole commanded by Ma j. Frank Huger", "in action against a heavy artillery and infantry force of the enemy, about 500 yards distant, in a peach orchard on the Emmitsburg pike. After a spirited engagement of a half hour"], 'OR27-2-R464', 'Col. E. Porter Alexander', '429')
    c2['al116'] = orc('al116', 2, "Horses killed and disabled in action, 116", 'OR27-2-R464', 'Col. E. Porter Alexander', '430')
    c2['cabedge'] = orc('cabedge', 2, "placed the battalion in position on the edge of the wood, the right resting near the road leading from Gettysburg to Emmitsburg", 'OR27-2-R435', 'Col. H. C. Cabell', '375')
    base = json.loads(json.dumps(ALL['T2-125']))
    own = {x['key']: x for x in base['citations']}
    cits = {**own, **c2}
    subs = [S(1, "Cabell's battalion took position on the edge of the wood by the Gettysburg-Emmitsburg road; directly in front about 600 or 700 yards distant a large number of batteries in a peach orchard; the battalion first to open fire", 'documented', 'supported', ['cabedge', 'ca_700', 'ca_first']),
            S(2, "About 4 p. m. Alexander placed four batteries (Moody, Parker, Taylor, Rhett under Lieut. Gilbert, the whole under Major Huger) in action against a heavy artillery and infantry force about 500 yards distant in a peach orchard on the Emmitsburg pike; after a spirited half-hour engagement the enemy's guns were silenced", 'documented', 'supported', ['al4pm', 'al_500']),
            S(3, "Alexander's battalion lost at Gettysburg (July 2 and 3) 19 killed, 114 wounded, 6 missing, 139 men; horses killed and disabled 116", 'documented', 'supported', ['al_loss', 'al116']),
            S(4, "36 Confederate guns fire about 30 minutes at the Peach Orchard and Houck's Ridge about 16:00 (the row's note, W-D2)", 'open gap', 'unsupported', [], "no OR27 count of 36 guns; the OR27 names the peach orchard on the Emmitsburg pike, not Houck's Ridge; W-D2 is a lead")]
    used = {k for s in subs for k in s['citations']}
    base.update({'verdict': 'partially_supported', 'sub_claims': subs, 'citations': [cits[k] for k in sorted(used)], 'scenarios': [], 'default': None,
                 'remains_unsupported': ["the '36 guns' and 'Houck's Ridge' of the row's note (W-D2)"],
                 'tlv': {'lane': 'timeline verification lane, batch 1 (2026-12-20)', 'what_is_missing': "the note's 36 guns and the Houck's Ridge target have no OR27 support; every other element of the row is now an OR27 quotation re-found at its stored offsets"}})
    P['T2-125'] = base
    return P

def main():
    rows = []
    P = proposals()
    cache, stats = {}, {'hits': 0, 'misses': 0}
    ids = BATCH
    assert len(ids) == len(set(ids)) == 40, len(ids)
    verified = 0
    for i in ids:
        seed = SEED[i]; corr = ALL[i]
        ok, blk = M.evaluate(corr, seed, cache, stats, OVER.get(i))
        rec = {'id': i, 'time': seed['time_window_raw'], 'tier': seed['tier'], 'verdict_before': corr['verdict'], 'record_read': True,
               'or27_searched_this_run': i in SEARCHED, 'blocked_by': blk['gaps'][:6], 'finding': NOTE[i], 'outcome': 'verified' if ok else 'not verified (kept seeded_unverified)'}
        if i in P:
            ok2, blk2 = M.evaluate(P[i], seed, cache, stats, OVER.get(i))
            bad = [(c['key'], M.check_quote(c, cache, stats)[1]) for c in P[i]['citations'] if c.get('source_file') and M.check_quote(c, cache, stats)[0] is False]
            P[i]['evaluation'] = {'promote': ok2, 'state': blk2['state'], 'gaps': blk2['gaps'], 'quote_recheck_failures': bad, 'rule_version': M.RULE_VERSION}
            rec['proposal'] = {'file': 'batch-01.proposals.jsonl', 'promote': ok2, 'gaps': blk2['gaps'], 'quote_recheck_failures': bad}
            if ok2: verified += 1
        verified += 1 if ok else 0
        rows.append(rec)
    with open(os.path.join(HERE, 'batch-01.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    with open(os.path.join(HERE, 'batch-01.proposals.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
        for r in P.values(): f.write(json.dumps(r, ensure_ascii=False) + '\n')
    summ = {'batch': 1, 'rows': len(rows), 'verified': verified, 'yield': verified / len(rows), 'searched_or27_this_run': sorted(SEARCHED), 'stop_rule': 'yield below 20 percent: stop',
            'proposals': {k: v['evaluation']['promote'] for k, v in P.items()}}
    json.dump(summ, open(os.path.join(HERE, 'batch-01.summary.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps(summ))

if __name__ == '__main__':
    main()
