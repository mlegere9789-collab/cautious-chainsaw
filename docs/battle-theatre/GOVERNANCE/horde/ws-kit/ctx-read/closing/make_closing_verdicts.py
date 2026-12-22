#!/usr/bin/env python3
"""Verdicts of the closing reading (the uncovered cards of uncovered.json, read in the text around each hit (+-170 characters, up to five hits) and, for every group that could state
the field, widened to the sentence and paragraph). One row per group (cards with the same lowest gap and card key). Classes as in the three lanes: S statement of the field for a
unit of the gap, N not a statement, U another unit or body, F another field, P another period, L lead only. The classes N, U and P were assigned by hand from the reading to the nearest class;
the statements (S) are the ones that matter and are entered or named."""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
u = json.load(open(os.path.join(HERE, 'uncovered.json')))
groups = collections.OrderedDict()
for c in u['cards']:
    groups.setdefault((min(c['gaps']), c['key_e']), []).append(c)
S = {
    12: ('us-cav:0300', "8th New York: company officers ordered to draw sabres at Beverly Ford and a squadron 'rushed upon the rebels with drawn sabres' (Hard, Eighth Illinois Cavalry)"),
    100: ('us-cav:0299', "2d United States: 'we rode pell-mell, with sabres in hand, at the astonished enemy' (Rodenbough, chapter of Beverly Ford)"),
    101: ('us-cav:0299', "2d United States at Beverly Ford: those who resisted were sabred or shot (same passage)"),
    102: ('us-cav:0299', "2d United States at Beverly Ford: 'we commenced the use of pistols and sabres' (same passage)"),
    205: ('us-cav:0301', "1st Pennsylvania at Brandy Station: 'the men using the cavalrymen's true weapon, the sabre' (Bates; second printing of the statement entered from Pennsylvania at Gettysburg)"),
    209: ('us-cav:0301', "1st Pennsylvania at Brandy Station: 'the Confederates using the pistol, and our men the saber' (Pennsylvania at Gettysburg vol. 2, section of the First Pennsylvania Cavalry)"),
    248: ('us-cav:0301', "1st Pennsylvania at Brandy Station: the charge 'quailing before ... our swift descending sabers' (Hinman, Camp and Field; second printing)"),
    294: ('us-cav:0301', "1st Pennsylvania at Brandy Station: the 'Pennsylvania mechanics ... placed too great confidence in their tried blades' (Hinman, Camp and Field; second printing)"),
    304: ('us-cav:0302', "18th Pennsylvania at Hanover, 30 June 1863: 'hand-to-hand contests were had with the sabre' (Pennsylvania at Gettysburg vol. 2)"),
    206: ('already entered (us-cav:0272, the same day)', "1st New Jersey at Brandy Station: 'the men gripping hard their sabres' (Toombs); the saber of the regiment on that day is entered from Beaumont's report"),
    263: ('already entered (us-cav:0272, the same day)', "same passage as 206 (second text copy)"),
}
P = {5, 8, 10, 106, 125, 128, 129, 130, 135, 136, 137, 145, 166, 242}
P |= set(range(78, 100)) | set(range(107, 120))
N_RODE = {74, 75, 76, 77, 103, 105}
OTHER = re.compile(r'weyg|cowt|ny10_|toom|newj|NJ-|hist9th|hussrich|bucktails|laurelb|confederatemilit|southernhistoric|SHSP|marylandline|lifecampaigns|annalsofsixthpen|historyofsixthne|reportofstateofm|unveilingdedicat|emory|irbygoog|historyrosterofm|fouryearsinsadd|wearingofgray|oates|generalhancock|ohiointhewar|historyoffourtee|ct14b|historyofbattery|story\.txt|NJ|historybucktails|battlesleadersof03cent|midd|cu31924092914450|medical|pennsylvania02penn|pennsylvaniaatge0[24]|finalreportonbat|rightflankat|campfield|reynrich|bate|annals-1879|1d-merritt-1us')
rows = []
for n, ((g, k), cs) in enumerate(groups.items()):
    c = cs[0]
    base = os.path.basename(c['rel'])
    if n in S:
        v, ent, r = 'S', S[n][0], S[n][1]
    elif n in P:
        v, ent, r = 'P', None, 'another period (1836 to 1858, 1861 to 1862, October 1863 or 1864 and later) or another campaign'
    elif 'fromevergladetoc00rode' in base:
        v, ent, r = 'N', None, 'index, opinion, an individual officer\'s own arm or a passage of another place'
    elif OTHER.search(base) or any(x['uid'].endswith('merritt-1us') for x in cs) and 'weyg' in base:
        v, ent, r = 'U', None, 'a passage of another regiment, a Confederate unit or another man'
    else:
        v, ent, r = 'N', None, 'no statement of the field for the unit (an idiom, a monument, a drill manual, a list, a wound, a figure of speech)'
    rows.append({'i': n, 'g': g, 'k': k, 'v': v, 'entered': ent, 'r': r, 'cards': [{'uid': x['uid'], 'rel': x['rel'], 's': x['s'], 'e': x['e']} for x in cs]})
with open(os.path.join(HERE, 'verdicts-closing.jsonl'), 'w') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(rows), collections.Counter(r['v'] for r in rows), collections.Counter(r['v'] for r in rows for _ in r['cards']))
