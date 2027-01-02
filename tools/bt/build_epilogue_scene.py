#!/usr/bin/env python3 -I
"""Builds docs/battle-theatre/app/data/epilogue-scene.json (R22, PDF B.12, gate Q28) and GOVERNANCE/conflicts/epilogue-scenarios.json.

    python3 -I tools/bt/build_epilogue_scene.py            write both files (deterministic: the same inputs give the same bytes)
    python3 -I tools/bt/build_epilogue_scene.py --check    exit 1 when a file is not what this tool writes now; re-finds every quote and the three address printings in the held texts when tmp/ is present

Every value below is one of three things, and says which: (1) a quotation of the evidence ledger GOVERNANCE/horde/r22-2027-01-02/evidence.json (id EV-nn, printed page or null,
verbatim), (2) a figure or wording the plan prints and whose only source is a lead (strength 'lead only', carried, never 'documented'), (3) a PROCEDURAL parameter of the drawing,
marked 'RECONSTRUCTED, not documented', with the register entry that names the gap. Nothing is invented: a number the record does not give is null and a gap, not a guess.
No scenario is the chosen default (Law cl. 6): every option has default false; 'display_start' names the option the picture uses until the viewer chooses, and every view says so."""
import json, os, re, sys, difflib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
H = os.path.join(G, 'horde', 'r22-2027-01-02')
OUT = os.path.join(BT, 'app', 'data', 'epilogue-scene.json')
OUT_GOV = os.path.join(G, 'conflicts', 'epilogue-scenarios.json')
TMP = os.path.join(ROOT, 'tmp')
RECON = 'RECONSTRUCTED, not documented'
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
ev = json.load(open(os.path.join(H, 'evidence.json'), encoding='utf-8'))
EV = {e['id']: e for e in ev['evidence']}
PR = json.load(open(os.path.join(H, 'page-image-reads.json'), encoding='utf-8'))
PRD = {r['id']: r for r in PR['reads']}
# evidence items whose every quotation was read on the page image (DEC-R22-EPILOGUE-PAGEREAD-1); EV-30 (third quotation) and EV-32 (fourth) were read in part only
FULLY_READ = {'EV-09', 'EV-10', 'EV-11', 'EV-13', 'EV-14', 'EV-16', 'EV-21', 'EV-28', 'EV-29', 'EV-34'}


def reads_of(evid):
    return [r['id'] for r in PR['reads'] if evid in r['evidence']]


def held(key):
    f = os.path.join(TMP, ev['sources'][key]['file'])
    return norm(open(f, errors='ignore').read()) if os.path.exists(f) else None


def printing(key, start, end):
    t = held(key)
    if t is None: return None
    i = t.find(start); j = t.find(end, i)
    return t[i:j + len(end)] if i >= 0 and j > i else None


# the three held printings of the remarks, verbatim as the text layer holds them (line-end hyphens of the OCR are kept)
ADDR = [
    ('ADDR-EV64', 'EV64', 84, 'Fourscore and seven', 'from the earth'),
    ('ADDR-BART74', 'BART74', 59, 'Fourscore and seven', 'from the earth'),
    ('ADDR-HB9', 'HB9', '41-42', 'Four score and seven', 'from the earth'),
]
# when tmp/ is not present the text is read from the committed data file (the build is then only checked for consistency, never re-derived)
prev = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else None


def address_versions():
    out = []
    for vid, key, page, a, b in ADDR:
        text = printing(key, a, b)
        if text is None and prev: text = next(v['text'] for v in prev['address_versions'] if v['id'] == vid)
        if text is None: raise SystemExit('the held text of ' + key + ' is not available and no earlier build exists')
        out.append(dict(id=vid, source=key, page=page, text=text, words=len(re.findall(r"[A-Za-z']+", text)), selectable=True, default=False, tier='documented',
                        marker='printed wording of the source named; the delivered wording is not established (EPG-01, EG-0022)'))
    ev64, bart, hb9 = out
    letters = lambda s: re.sub(r'[^a-z]', '', s.lower())      # spacing, hyphenation and punctuation of the text layer are not compared
    ev64['identical_to'] = ['ADDR-BART74'] if letters(ev64['text']) == letters(bart['text']) else []
    bart['identical_to'] = ['ADDR-EV64'] if ev64['identical_to'] else []
    hb9['identical_to'] = []
    # word-level comparison of the NPS 1962 printing against Everett 1864 (lower-cased words; punctuation and hyphenation not compared)
    w = lambda s: re.sub(r'[^a-z ]', ' ', s.lower().replace('fourscore', 'four score')).split()      # hyphens count as spaces; a difference of spacing alone is dropped below
    a, b = w(ev64['text']), w(hb9['text']); sm = difflib.SequenceMatcher(None, a, b, autojunk=False); hunks = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        x, y = ' '.join(a[i1:i2]), ' '.join(b[j1:j2])
        if tag != 'equal' and x.replace(' ', '') != y.replace(' ', ''): hunks.append(dict(everett=x, nps1962=y))
    hb9['differs_from'] = dict(version='ADDR-EV64', hunks=hunks, places=len(hunks), words_everett_side=sum(len(h['everett'].split()) for h in hunks), words_nps_side=sum(len(h['nps1962'].split()) for h in hunks),
                               note='the word-level places where the NPS 1962 printing differs from Everett 1864 (lower-cased words; punctuation, hyphenation and capitals not compared)')
    sent = dict(id='ADDR-SENT1863', source='SENT1124', page=None, text=None, selectable=False, default=False, tier='documented',
                marker='registered, not selectable yet: the 1863 Adams Sentinel prints the remarks with [Applause] marks (EV-21); the three marks were read on the page image (PR-11, PR-12, PR-13: "[Applause ]" after "created equal.", "[Applause.]" after "detract.", "[Long continued applause ]" at the end); the whole of the remarks has not been transcribed from the page, which is still owed (r22-2027-eg-05)')
    return [ev64, bart, hb9, sent]


def E(*ids): return list(ids)


def opt(id, label, value, basis, tier, strength, note='', drawable=True):
    return dict(id=id, label=label, value=value, basis=basis, tier=tier, strength=strength, default=False, drawable=drawable, note=note)


NONLEAD, LEAD = 'non-lead source read', 'lead only'
P = 'plausible-procedural'


def scenarios():
    S = {}
    S['arrival'] = dict(id='EC-01', label="Arrival of the President's train on 18 November", rows=['E-001'], register='EG-0127', options=[
        opt('arr-afternoon', 'In the afternoon', 'afternoon (no hour printed)', ['EV-03', 'EV-04'], 'documented', NONLEAD, 'the official statement prints no hour (F-01)'),
        opt('arr-dusk', 'At dusk', 'dusk', ['EV-05'], 'documented', NONLEAD, 'NPS Handbook 9 (1962)'),
        opt('arr-1800', 'About 18:00', '18:00', ['PDF B.12.2 E-001'], P, LEAD, 'the plan row, whose sources are leads')], display_start='arr-afternoon')
    S['lodging'] = dict(id='EC-02', label='Lodging on the evening of 18 November', rows=['E-001', 'E-002'], register='EG-0127', options=[
        opt('lod-wills', "The Wills house on Center Square", 'Wills house', ['EV-05'], 'documented', NONLEAD, 'NPS Handbook 9 (1962); the plan says the Wikipedia page marks this as failing verification'),
        opt('lod-dwills', "Serenaded at D. Wills'", "D. Wills'", ['EV-24'], 'documented', NONLEAD, 'the Compiler text layer is OCR-ambiguous about whom the serenade was for'),
        opt('lod-seward', 'Seward serenaded at his lodgings in the Square', "Seward's lodgings in the Square", ['EV-23'], 'documented', NONLEAD, 'names Seward, not the President')], display_start='lod-wills')
    S['start'] = dict(id='EC-03', label='Start of the exercises at the cemetery', rows=['E-006', 'E-004'], register='EG-0022', options=[
        opt('start-planned', 'As the programme planned (no hour printed)', None, ['EV-06'], 'documented', NONLEAD, 'the programme prints the march (head of the column at 10:00) and "as soon as the military and civic bodies are in position", no hour for the exercises: not placeable on the clock', False),
        opt('start-noon', 'At noon, after an hour of delay', 720, ['EV-05'], 'documented', NONLEAD, 'NPS Handbook 9: "At high noon ... the ceremonies were begun"'),
        opt('start-1100', 'About 11:00', 660, ['PDF B.12.2 E-005'], P, LEAD, 'the plan row E-005 (about 11:00 to noon), whose sources are leads')], display_start='start-noon', unit='minutes after 00:00 on 19 November')
    S['dirge-order'] = dict(id='EC-04', label='Where the dirge falls in the programme', rows=['E-007', 'E-012'], register='EG-0022', options=[
        opt('dirge-programme', 'As printed: no dirge before the oration, a dirge after the President', 'programme', ['EV-07'], 'documented', NONLEAD, 'the printed programme is a plan, not an account'),
        opt('dirge-first', 'A dirge opens the ceremonies (then the prayer)', 'dirge-prayer', ['EV-05'], 'documented', NONLEAD, 'NPS Handbook 9'),
        opt('dirge-after-prayer', 'The prayer, then a dirge', 'prayer-dirge', ['EV-15'], 'documented', NONLEAD, 'the 1863 Compiler, OCR')], display_start='dirge-programme')
    S['platform'] = dict(id='EC-05', label='Position of the platform', rows=['E-011'], register='EG-0022', options=[
        opt('plat-centre', 'In the centre of the cemetery grounds', 'centre', ['EV-13'], 'documented', NONLEAD, 'the 1863 Adams Sentinel, page image read (PR-05)'),
        opt('plat-evergreen', 'On the Evergreen Cemetery side of the dividing fence', 'evergreen', ['PDF B.12.3 S-083'], P, LEAD, 'Wills (1992) and Frassanito (1995) as the plan cites them; neither is held')], display_start='plat-centre')
    S['weather'] = dict(id='EC-06', label='Weather on 19 November', rows=['E-007'], register='EG-0022', options=[
        opt('wx-clear', 'A clear sky at dawn, hills dim in November mists', 'clear', ['EV-14', 'EV-32'], 'documented', NONLEAD, 'the 1863 Adams Sentinel, page image read (PR-06, PR-09; a second printing in the Compiler of 23 November, PR-18)'),
        opt('wx-cloudy', 'Cloudy, clearing at the prayer', 'cloudy-clearing', ['PDF B.12.2 E-007'], P, LEAD, 'Wikipedia via the plan'),
        opt('wx-perfect', 'A "perfect" morning', 'perfect', ['PDF B.12.2 E-007'], P, LEAD, 'the student blog post of the plan')], display_start='wx-clear', effect='recorded and shown; the sky layer does not read it yet (open gap, see the panel)')
    S['reaction'] = dict(id='EC-07', label="Reaction to the President's remarks", rows=['E-011'], register='EG-0022', options=[
        opt('rx-applause', 'Applause marked in the report of the day', 'applause', ['EV-21'], 'documented', NONLEAD, 'the 1863 Adams Sentinel prints [Applause] marks (page image read, PR-11 to PR-13); a report, not a measurement of volume'),
        opt('rx-muted', 'A muted reaction', 'muted', ['PDF B.12.2 E-011'], P, LEAD, 'Eyewitness to History via the plan')], display_start='rx-applause')
    S['crowd'] = dict(id='EC-08', label='Size of the crowd at the stand', rows=['E-011'], register='EG-0919', unit='persons', options=[
        opt('crowd-15000', '15,000', 15000, ['EV-12'], 'documented', NONLEAD, 'NPS Handbook 9, caption of the Bachrach photograph: the audience "estimated at 15,000" (an estimate, not a count)'),
        opt('crowd-20000', 'At least 20,000', 20000, ['EV-11'], 'documented', NONLEAD, 'the 1863 Adams Sentinel: "at least twenty thousand citizens" round the stand (an editor\'s estimate; page image read, PR-05)'),
        opt('crowd-40000', 'Up to 40,000 (the town crowd)', 40000, ['EV-11'], 'documented', NONLEAD, 'the 1863 Adams Sentinel: the number "variously estimated at from twenty to forty thousand" is the town crowd, not the crowd at the stand (page image read, PR-06; the Compiler of 23 November prints the same words, PR-18)')], display_start='crowd-15000')
    S['hymn'] = dict(id='EC-09', label="Initials of the hymn's author", rows=['E-010'], register='EG-0022', options=[
        opt('hymn-bb', 'B. B. French', 'B. B. French', ['EV-07', 'EV-16'], 'documented', NONLEAD, 'the printed programme; the 1863 Adams Sentinel prints "composed by Hon. B. B. French" (page image read, PR-10)'),
        opt('hymn-cb', 'C. B. French', 'C. B. French', ['EV-16'], 'inferred', NONLEAD, 'WITHDRAWN BY THE PAGE READ, kept listed for the owner (only the owner removes an option, Law cl. 6): the text layer of the 1863 Adams Sentinel reads "C. B.", the page prints "B. B." (PR-10); no held source prints "C. B. French"')], display_start='hymn-bb')
    S['stockton'] = dict(id='EC-10', label="Stockton's office", rows=['E-007'], register='EG-0022', options=[
        opt('stk-senate', 'Chaplain of the Senate', 'Senate', ['EV-34'], 'documented', NONLEAD, 'the 1863 Adams Sentinel, page image read (PR-14)'),
        opt('stk-house', 'Chaplain of the House of Representatives', 'House', ['EV-35'], 'documented', NONLEAD, 'NPS Handbook 9')], display_start='stk-senate')
    S['address'] = dict(id='EC-11', label='Wording of the remarks shown', rows=['E-011'], register='EG-0022', note='the plan recommends the text the reporters printed on the day: PENDING OWNER', options=[
        opt('addr-ev64', 'Everett 1864, p. 84', 'ADDR-EV64', ['EV-18'], 'documented', NONLEAD, 'identical, word for word, to Bartlett 1874 p. 59'),
        opt('addr-bart74', 'Bartlett 1874, p. 59', 'ADDR-BART74', ['EV-19'], 'documented', NONLEAD, 'identical, word for word, to Everett 1864 p. 84'),
        opt('addr-hb9', 'NPS Handbook 9, 1962, pp. 41-42', 'ADDR-HB9', ['EV-20'], 'documented', NONLEAD, 'a later wording'),
        opt('addr-sent1863', 'The 1863 Adams Sentinel', 'ADDR-SENT1863', ['EV-21'], 'documented', NONLEAD, 'not selectable yet: the page image has to be transcribed', False)], display_start='addr-ev64')
    S['reburied'] = dict(id='EC-12', label='Graves open or filled on 19 November', rows=['S-081'], register='EG-0918', unit='graves', options=[
        opt('rb-1258', '1,258 reburied by 19 November', 1258, ['PDF B.12.3 S-081'], P, LEAD, 'the plan row; the number is in no held source (F-06); the final total, 3,512, is documented (EV-27) and is not the count of the day'),
        opt('rb-none', 'No graves drawn (count not established)', 0, ['F-06'], 'open gap', NONLEAD, 'the gap shown as a gap')], display_start='rb-none')
    for k, s in S.items():
        s['key'] = k
        ids = [o['id'] for o in s['options']]
        assert s['display_start'] in ids, k
        s.setdefault('note', '')
        s['default_note'] = 'No default is chosen. PENDING OWNER (Law cl. 6). display_start is what the picture uses until a choice is made; it is the option with a non-lead source that the plan row lists first.'
    return S


def groups():
    z = lambda mn, mx=None: dict(min=mn, max=mn if mx is None else mx)
    def g(id, label, kind, dress, count, basis, tier, rule, marker, rows, gap=None, strength=NONLEAD, image_checked=False, note=''):
        return dict(id=id, label=label, kind=kind, dress_class=dress, count=count, basis=basis, tier=tier, strength=strength, rule=rule, marker=marker, rows=rows, gap=gap,
                    instancing='one-to-one up to the figure; never capped', image_check_owed=image_checked, note=note)
    return [
        g('G-WOUNDED-YORK', 'Wounded soldiers of the Army of the Potomac from the York Hospital', 'wounded', 'dc-wounded', z(50), ['EV-17'], 'documented', 'in the procession and on the grounds (EV-17); drawn at the front on the left of the stand: the space of the military (EV-06)',
          'count "about fifty" documented (Bartlett, page image read, PR-33: "about fifty wounded soldiers of the Army of the Potomac, from the York Hospital"; a round estimate of the compiler, not a count); dress not stated: ' + RECON, ['S-087', 'E-005'], 'r22-2027-eg-01', note='"about fifty": drawn as 50'),
        g('G-CAV-20PA', 'Twentieth Pennsylvania Cavalry', 'soldier', 'dc-soldier', z(120), ['EV-09'], 'documented', 'the military close up on the left of the stand (EV-06); drawn on foot: mounted or on foot is not stated',
          '"one hundred and twenty in number", printed in the 1863 Sentinel of 24 November (page image read, PR-01; the same line in the Compiler of 23 November, PR-16); dress and mount: ' + RECON, ['S-087', 'E-004'], 'r22-2027-eg-01'),
        g('G-ODD-GBG', 'Odd Fellows of Gettysburg', 'civ-man', 'dc-civ-man', z(250), ['EV-10'], 'documented', 'the civic procession advances and occupies the area in front of the stand (EV-06)',
          '"two hundred and fifty men", printed in the 1863 Sentinel (page image read, PR-04) and the 1863 Compiler (PR-17); regalia and dress not stated: ' + RECON, ['S-087'], 'r22-2027-eg-01'),
        g('G-ODD-HANOVER', 'Hanover Lodge of Odd Fellows', 'civ-man', 'dc-civ-man', z(100), ['EV-09'], 'documented', 'the civic procession, in front of the stand (EV-06)',
          '"one hundred strong, with Odd Fellows from other places", printed in the 1863 Sentinel (page image read, PR-04) and the Compiler (PR-17); dress not stated: ' + RECON, ['S-087'], 'r22-2027-eg-01'),
        g('G-CORDON', 'Soldiers of the cordon round the crowd at the stand', 'soldier', 'dc-soldier', None, ['EV-11'], 'documented', 'a cordon "in the form of a circle outside of the crowd congregated near the stand and entirely surrounding it" (EV-11)',
          'the cordon is documented (page image read, PR-07); the number of its men is not stated: the cordon is drawn from the share of soldiers of the unnamed remainder (' + RECON + ')', ['S-087'], 'r22-2027-eg-01'),
        g('G-5NYHA', 'Fifth New York Heavy Artillery, band and regiment', 'soldier', 'dc-soldier', None, ['EV-09'], 'documented', 'the military, on the left of the stand (EV-06)',
          'presence documented (page image read, PR-03: "Fifth New York Heavy Artillery Regiment, under command of Colonel Murry", with its band); the page prints no number of men: not drawn as a separate body (open gap, r22-2027-eg-05); no July army unit is drawn', ['S-087', 'E-004'], 'r22-2027-eg-05'),
        g('G-BANDS', "Birgfeld's Band of Philadelphia and the Marine Band", 'musician', 'dc-soldier', None, ['EV-02', 'EV-07'], 'documented', 'the band of the printed order (EV-07)',
          'presence documented; the number of players is not stated: not drawn (open gap, EG-0127)', ['E-006', 'E-008'], 'EG-0127'),
        g('G-MARSHALS', 'Marshals of the civic procession', 'marshal', 'dc-marshal', None, ['EV-01', 'EV-30'], 'documented', 'the civic procession',
          'the prescribed dress is documented (EV-30); how many marshals wore it, and which, is not stated: not drawn as a body (open gap)', ['E-004', 'S-087'], 'r22-2027-eg-01'),
    ]


def residual():
    return dict(id='G-REMAINDER', label='The unnamed remainder of the crowd (civilians, women, widows, boys, soldiers)', tier=P, basis=['EV-11', 'EV-12'],
                rule='everyone of the chosen crowd figure who is not in a named group above; the crowd figure minus the named groups; composition by the procedural shares below',
                marker='composition, dress and placement of individuals: ' + RECON + ' (r22-2027-eg-01)', gap='r22-2027-eg-01',
                shares=[
                    dict(kind='civ-man', label='civilian men', share=0.52, dress_class='dc-civ-man'),
                    dict(kind='civ-woman', label='civilian women', share=0.22, dress_class='dc-civ-woman'),
                    dict(kind='widow', label='widows in black (the plan names widows; no count)', share=0.10, dress_class='dc-widow', basis=['PDF B.12.6 (lead)']),
                    dict(kind='boy', label='boys (the plan: "boys at the edge (a photo)")', share=0.06, dress_class='dc-boy', basis=['PDF B.12.3 S-087 (lead)']),
                    dict(kind='soldier', label='soldiers (the cordon and others)', share=0.10, dress_class='dc-soldier', basis=['EV-11']),
                ],
                shares_tier=P, shares_note='procedural parameters of the drawing, not counts of the record: the record gives none (F-11, F-12)')


def dress():
    KU = {'dc-civ-man': 'EPI.CIV.MAN', 'dc-civ-woman': 'EPI.CIV.WOMAN', 'dc-widow': 'EPI.CIV.WIDOW', 'dc-boy': 'EPI.CIV.BOY', 'dc-soldier': 'EPI.SOLDIER', 'dc-wounded': 'EPI.WOUNDED', 'dc-marshal': 'EPI.MARSHAL', 'dc-generic-civilian': 'EPI.CIV.GENERIC'}
    # kit_unit: the kit unit (kit/epilogue_kit.json, tools/bt/build_epilogue_kit.py) whose manifests dress a person of the class (R22 phase B, DEC-R22-EPILOGUE-KIT-1)
    d = lambda id, label, garments, tier, src, gap, note='': dict(id=id, label=label, garments=garments, tier=tier, sources=src, gap=gap, note=note, marker=(RECON if tier == P else note), palette=None, kit_unit=KU[id])
    r = [
        d('dc-civ-man', 'Civilian man', ['dark frock or sack coat', 'trousers', 'soft or tall hat'], P, [], 'r22-2027-eg-01', 'no held text describes what the crowd wore (F-12)'),
        d('dc-civ-woman', 'Civilian woman', ['bonnet', 'shawl', 'long full skirt'], P, [], 'r22-2027-eg-01', 'no held text (F-12)'),
        d('dc-widow', 'Widow', ['black dress', 'black bonnet with a veil'], P, [], 'r22-2027-eg-01', 'the plan names widows (lead); no held text describes their dress (F-12)'),
        d('dc-boy', 'Boy', ['short jacket', 'cap'], P, [], 'r22-2027-eg-01', 'no held text (F-12)'),
        d('dc-soldier', 'Soldier of November 1863', ['dark blue coat', 'forage cap'], P, ['EV-09'], 'EG-0953', 'the kit has no November dress record for the escort units (EG-0953)'),
        d('dc-wounded', 'Wounded soldier of the York Hospital delegation', ['dark blue coat', 'forage cap', 'a crutch or an arm in a sling'], P, ['EV-17'], 'EG-0953', 'the delegation and its count are documented (EV-17); its dress and aids are not (EG-0953)'),
        d('dc-marshal', 'Marshal of a State', ['plain black suit, frock coat preferable', 'black hat', 'white gloves', 'white satin scarf five inches wide over the right shoulder', 'national rosette'], 'documented', ['EV-30'], None, 'the PRESCRIBED dress of the marshals (circular of 10 November); whether each marshal wore it is not stated'),
        d('dc-generic-civilian', 'Generic period civilian (fallback for a person whose dress is not established)', ['dark coat', 'trousers', 'plain hat'], P, [], 'r22-2027-eg-03', "used for Lincoln: his clothing is NOT ESTABLISHED in any held source (F-02); the commonly cited costume is not used until two sources are read"),
    ]
    return r


def actors():
    a = lambda id, name, role, rows, evid, appearance_gap, note='', named=True: dict(id=id, name=name, role=role, rows=rows, evidence=evid, appearance=None, appearance_gap=appearance_gap, dress_class='dc-generic-civilian', voice='none drawn: a synthesized voice, labeled as such, is an owner act (r22-2027-eg-03); never a recording', tier=P, note=note)
    return [
        a('A-LINCOLN', 'Abraham Lincoln', 'gives the dedicatory remarks', ['E-011'], ['EV-07', 'EV-18', 'EV-33'], 'r22-2027-eg-03',
          'presence and act documented (programme; remarks printed); the figure is a stand-in: likeness, height, gait, clothing and voice are NOT ESTABLISHED in any held source (F-02, F-08) and the photographs are not held as pixels (r22-2027-eg-02)'),
        a('A-EVERETT', 'Edward Everett', 'delivers the oration; "by his side" (EV-32)', ['E-009'], ['EV-07', 'EV-05', 'EV-32'], 'r22-2027-eg-03', 'figure: ' + RECON),
        a('A-LAMON', 'Ward Hill Lamon', 'Chief Marshal; introduces Everett', ['E-009', 'E-004'], ['EV-01', 'EV-15'], 'r22-2027-eg-03', 'figure: ' + RECON),
        a('A-STOCKTON', 'Rev. T. H. Stockton', 'prayer', ['E-007'], ['EV-07', 'EV-34', 'EV-35'], 'r22-2027-eg-03', 'figure: ' + RECON),
        a('A-BAUGHER', 'Rev. H. L. Baugher', 'benediction', ['E-013'], ['EV-07'], 'r22-2027-eg-03', 'figure: ' + RECON),
    ]


def program():
    r = lambda row, order, label, ev_ids, who, dur, dur_basis, shown, tier, gap=None: dict(row=row, order=order, label=label, evidence=ev_ids, who=who, duration_min=dur, duration_basis=dur_basis, shown_as=shown, tier=tier, gap=gap)
    return [
        r('E-006', 1, "Music, by Birgfeld's Band", ['EV-07', 'EV-02'], None, 6, 'schematic pacing, ' + RECON, 'brief', 'documented'),
        r('E-007', 2, 'Prayer, by Rev. T. H. Stockton, D. D.', ['EV-07', 'EV-34', 'EV-35', 'EV-32'], 'A-STOCKTON', 8, 'schematic pacing, ' + RECON, 'brief', 'documented'),
        r('E-008', 3, 'Music, by the Marine Band', ['EV-07', 'EV-02'], None, 5, 'schematic pacing, ' + RECON, 'brief', 'documented'),
        r('E-009', 4, 'Oration, by Hon. Edward Everett', ['EV-07', 'EV-05', 'EV-31', 'EV-15'], 'A-EVERETT', 120, 'nearly two hours (EV-05, NPS Handbook 9): an upper bound', 'compressed-with-skip', 'documented'),
        r('E-010', 5, 'Music, hymn composed by B. B. French, Esq.', ['EV-07', 'EV-16'], None, 6, 'schematic pacing, ' + RECON, 'brief', 'documented'),
        r('E-011', 6, 'Dedicatory remarks, by the President of the United States', ['EV-07', 'EV-18', 'EV-21', 'EV-33'], 'A-LINCOLN', None, 'not in any held source (F-04); drawn at a procedural 130 words a minute over the printing chosen, ' + RECON, 'real-time', 'documented'),
        r('E-012', 7, 'Dirge, sung by the choir selected for the occasion', ['EV-07'], None, 4, 'schematic pacing, ' + RECON, 'brief', 'documented'),
        r('E-013', 8, 'Benediction, by Rev. H. L. Baugher, D. D.', ['EV-07'], 'A-BAUGHER', 3, 'schematic pacing, ' + RECON, 'brief', 'documented'),
    ]


def ground():
    s = lambda id, label, ev_ids, tier, drawn, how, gap=None: dict(id=id, label=label, evidence=ev_ids, tier=tier, drawn=drawn, how=how, gap=gap)
    return [
        s('S-080', 'Land: five lots, about 17 acres, bought in August', ['EV-26'], 'documented', 'area', 'the 17 acres (68,796 square metres) is the extent within which the density of the crowd is checked; the parcel boundary is not drawn (open: EG-0917)', 'EG-0917'),
        s('S-081', 'Reburials: graves open and filled', ['EV-27', 'EV-28'], 'open gap', 'scenario', 'graves are drawn only when a reburial scenario with a count is chosen (1,258 is a lead, F-06); otherwise the gap is shown', 'EG-0918'),
        s('S-082', 'Layout: State lots by William Saunders', ['EV-27'], 'inferred', 'not drawn', 'the shape ("semicircular") is in no held text; the printed plate needs a page-image read (r22-2027-eg-05)', 'r22-2027-eg-05'),
        s('S-083', 'Platform: built by 19 November', ['EV-13', 'EV-12', 'EV-32'], P, 'drawn', 'a raised platform of procedural size and height placed by the platform scenario; footprint, height, flags and bunting are open (EG-0022)', 'EG-0022'),
        s('S-084', 'Surrounding ground: cut trees, broken fences, rifle pits', ['EV-32'], 'open gap', 'not drawn', 'which trees and fences is not stated; only the leaf-off trees of the vegetation layer appear (S-085)', 'EG-0022'),
        s('S-085', 'Season: late autumn, leaf-off, dormant grass', [], 'inferred', 'by the vegetation layer', 'drawn by the vegetation layer of 19 November 1863 (the ground and the trees); this module adds nothing', None),
        s('S-086', 'Sun and sky', ['EV-14', 'EV-32'], 'inferred', 'by the environment layer', 'sun from the ephemeris; the weather scenarios are recorded and shown, and are not wired into the sky yet (open gap, EG-0022)', 'EG-0022'),
        s('S-087', 'Crowd', ['EV-11', 'EV-12', 'EV-17', 'EV-09', 'EV-10'], 'documented', 'drawn', 'one figure per person of the chosen figure; the estimates are documented, the individuals are ' + RECON, 'EG-0919'),
        s('S-088', 'Torch-lit evening of 18 November', [], 'open gap', 'not drawn', 'rests on one lead (EWH); not found in any held text (F-13)', 'EG-0920'),
    ]


def build():
    used = set()
    def walk(o):
        if isinstance(o, dict):
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
        elif isinstance(o, str):
            for m in re.findall(r'\bEV-\d\d\b', o): used.add(m)
    S, Gr, Rm, Dr, Ac, Pg, Gd, Av = scenarios(), groups(), residual(), dress(), actors(), program(), ground(), address_versions()
    for x in (S, Gr, Rm, Dr, Ac, Pg, Gd): walk(x)
    evid = [dict(id=e['id'], source=e['source'], claim=e['claim'], quotes=e['quotes'], printed_page=e['printed_page'], ocr_quality=e['ocr_quality'], image_checked=e['id'] in FULLY_READ, page_image_reads=reads_of(e['id']), page_read=[dict(id=i, leaf=PRD[i]['leaf'], of=PRD[i]['leaves'], verdict=PRD[i]['verdict'], printed_reading=PRD[i]['printed_reading'], note=PRD[i]['note']) for i in reads_of(e['id'])], rows=e['rows'], note=e.get('note', ''), ledger_tier=e['proposed_tier']) for e in ev['evidence']]
    have = {e['id'] for e in evid}
    assert used <= have, sorted(used - have)
    return dict(
        label='Epilogue scene, 19 November 1863 (PDF B.12, requirement R22, gate Q28): the platform, the crowd, the figure of the President, the programme, the wording of the remarks, the swirl, the front row. '
              'Every value is a quotation of the evidence ledger (id, printed page or null, verbatim), a figure whose only source is a lead (strength "lead only"), or a procedural parameter marked "' + RECON + '". No scenario is the chosen default.',
        version=1, ledger='the evidence ledger of the epilogue (GOVERNANCE, R22): EV-01 to EV-35, F-01 to F-13', register=dict(gaps='EG-0022', conflicts='EG-0120', new=['r22-2027-eg-01', 'r22-2027-eg-02', 'r22-2027-eg-03', 'r22-2027-eg-04', 'r22-2027-eg-05']),
        marker=RECON, decision='DEC-R22-EPILOGUE-IMPL-1',
        sources={k: dict(title=v['title'], cls=v['class'], strength='non-lead') for k, v in ev['sources'].items()},
        evidence=evid, failed_lookups=[dict(id=f['id'], looked_for=f['looked_for'], note=f.get('note', '')) for f in ev['failed_lookups']],
        scenarios=S,
        crowd=dict(range=dict(min=15000, max=40000, unit='persons', tier='documented', basis=['EV-11', 'EV-12'],
                              basis_text='estimates of the day and of a later handbook, not counts: 15,000 (the audience of the Bachrach photograph, NPS Handbook 9), "at least twenty thousand" round the stand and "from twenty to forty thousand" in the town (the 1863 Adams Sentinel, page image read, PR-05 and PR-06). No source counts the crowd (F-11).'),
                   named=Gr, remainder=Rm, density=dict(persons_per_m2_front=1.6, persons_per_m2_back=0.7, tier=P, note='the density falls from the front of the stand to the edge of the crowd; procedural, ' + RECON + '; the area grows with the figure and the figure is never capped'),
                   front_row_m=5.0, cordon_ring_m=4.0),
        dress_classes=Dr, actors=Ac, program=Pg, address_versions=Av,
        platform=dict(anchor=dict(gazetteer='GZ-004', name='Evergreen Cemetery gatehouse', tier='inferred', note='the only repository feature with a coordinate near the cemetery (sigma 40 m); the platform is placed relative to it'),
                      facing_toward=dict(gazetteer='GZ-006', name='Cemetery Ridge', note='"the whole battlefield lay spread out like a panorama" from the platform (EV-32): the audience stands between the stand and the field'),
                      size_m=dict(width=9.0, depth=5.0, height=1.3, tier=P, note='footprint, height, flags and bunting are not stated (EPG-09, F-10): ' + RECON),
                      options_offset_m=dict(centre=dict(along=0, across=0), evergreen=dict(along=0, across=40), tier=P, note='the two scenarios differ by a procedural displacement of 40 m (the sigma of the anchor), not a measurement: ' + RECON)),
        ground_state=Gd,
        lincoln=dict(figure='stand-in', tier=P, marker="a stand-in figure: Lincoln's likeness, height, gait, clothing and voice are NOT ESTABLISHED; the photographs are not held (r22-2027-eg-02)", clothing='not established', fallback_dress='dc-generic-civilian',
                     height=dict(value=None, note='not established (F-08); the stand-in has the height of the generic adult male figure of this scene'), voice='none', words_per_minute=130, wpm_tier=P),
        front_row=dict(eye_height_m=1.6, distance_from_stand_m=6.0, tier=P, note='B.12.4: a camera at eye height among the audience in front of the platform; a generic audience member, not a named person; eye height and seat are ' + RECON),
        sound=dict(speed_of_sound='331.3 * sqrt(1 + T/273.15) m/s (app/src/audio3d/physics.mjs)', air_temperature_c=dict(min=-5, max=15, tier=P, note='the air temperature of the day is not established in the held sources: the delay is given as a range over this span'),
                   intelligibility='not computed: the front-row intelligibility check of gate Q28 is owed (open); only the direct-path delay and the spreading loss are computed'),
        jump=dict(label='time jump (a presentation device, not history)', tier=P, device='a camera rise and a swirl', from_='night of 4 July 1863', to='19 November 1863',
                  states=[dict(id='S-080', text='17 acres bought by Wills in August 1863', evidence=['EV-26'], tier='documented'),
                          dict(id='S-081', text='bodies removed to the new cemetery from October (the start date is disputed: 17 or 27 October, and the count by 19 November is not established)', evidence=['EV-27', 'EV-28'], tier='inferred'),
                          dict(id='S-082', text='grounds laid out in State lots by William Saunders', evidence=['EV-27'], tier='documented'),
                          dict(id='S-083', text='the platform built by 19 November', evidence=['EV-13'], tier='documented'),
                          dict(id='S-085', text='the season turns: leaf-off trees and dormant grass', evidence=[], tier='inferred')],
                  note='the world state between the two dates is not animated: the captions name the documented changes; no event outside Gettysburg is shown'),
        crowd_window=dict(from_min=540, note='the crowd gathers from 09:00 (the programme has the military form at nine, EV-06); each person walks in from the edge of the grounds, none appears before then; the arrival pace and the order of arrival are ' + RECON, tier=P),
        entry_window_s=1500)


def write(path, obj):
    s = json.dumps(obj, indent=1, ensure_ascii=False) + '\n'
    # the shard ids of this lane's new register entries become the ids the register assigned (register_index.json), so that every card links to a real entry
    idx = json.load(open(os.path.join(G, 'register_index.json'), encoding='utf-8'))
    m = {e['proposed_id']: e['id'] for e in idx if (e.get('proposed_id') or '').startswith('r22-2027-eg-')}
    return re.sub(r'r22-2027-eg-0\d', lambda x: m.get(x.group(0), x.group(0)), s)


def gov(d):
    c = []
    for k, s in d['scenarios'].items():
        c.append(dict(id=s['id'], key=k, topic=s['label'], rows=s['rows'], register=s['register'], values=[dict(id=o['id'], label=o['label'], value=o['value'], sources=o['basis'], tier=o['tier'], strength=o['strength'], note=o['note']) for o in s['options']],
                      pdf_recommended_default=('the text reporters printed on the day' if k == 'address' else None), owner_decision=None, status='OPEN_PENDING_OWNER', display_start=s['display_start'], selectable=True))
    return dict(_doc='The conflicts of the epilogue (EG-0120, PDF B.12). They are kept beside, not inside, conflict_register.json, which is the 47 conflicts of PDF B.2.5 (tools/bt/check_governance.py requires exactly 47). Every value stays selectable; no default is chosen. Generated from app/data/epilogue-scene.json by tools/bt/build_epilogue_scene.py.',
                decision='DEC-R22-EPILOGUE-IMPL-1', conflicts=c)


def main():
    d = build(); a = write(OUT, d); b = write(OUT_GOV, gov(d))
    if '--check' in sys.argv:
        bad = []
        for p, s in ((OUT, a), (OUT_GOV, b)):
            if not os.path.exists(p) or open(p, encoding='utf-8').read() != s: bad.append(p)
        if os.path.isdir(TMP):
            for e in d['evidence']:
                t = held(e['source'])
                if t is None: continue
                for q in e['quotes']:
                    if norm(q) not in t: bad.append('quote not found: ' + e['id'] + ' ' + q[:60])
            for v in d['address_versions']:
                if v['text'] is None: continue
                t = held(v['source'])
                if t is not None and norm(v['text']) not in t: bad.append('printing not found: ' + v['id'])
        print('check:', 'ok' if not bad else bad); sys.exit(1 if bad else 0)
    open(OUT, 'w', encoding='utf-8').write(a); open(OUT_GOV, 'w', encoding='utf-8').write(b)
    print('wrote', os.path.relpath(OUT, ROOT), len(a), 'bytes;', os.path.relpath(OUT_GOV, ROOT), len(b), 'bytes')


if __name__ == '__main__':
    main()
