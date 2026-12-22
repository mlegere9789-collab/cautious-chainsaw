"""Search record for the 26 timeline rows whose gap has no EG-TL-<row> register entry (Q23.8, review R2 of 08f1c051).

    python3 -I tools/bt/timeline_gap_search.py [--out DIR] [--rows T1-018,T2-022] [--list]

Reads (read-only) every text file of tmp/library (Official Records of vol. 27 parts 1 to 3, state volumes, Battles and Leaders, town and
medical books, National Park Service texts, 1,540 newspaper pages of the Chronicling America set, regimental rosters) and the structured claim
ledgers and kit evidence (GOVERNANCE/claim_ledger.json, history/positions/*.jsonl, kit/evidence/*.jsonl).  For each row a fixed list of searches is
run: an ANCHOR regex and, optionally, one or more NEAR regexes that must all occur within WINDOW characters of the anchor (whitespace is collapsed to
one space before matching; all matching is case-insensitive).  What is written is the search itself (terms, window, scope), the hit count per
source, and for each source the first hits with the words found (excerpt of the collapsed text, offsets in the collapsed text).  Nothing here
decides whether a hit supports a claim: reading the hits is done by a person (the reading is in register_timeline_gaps_read.py), and a failed
search is recorded as failed.  A hit inside the claim ledger on a passage that names `timeline_corrections/` is the ledger's own record of a timeline row (its claim text,
status no-span), not a source, and is not counted.  `(?-i:...)` in a pattern switches case-insensitivity off for a name ("Lee", not "lee").  The files are first narrowed by ripgrep
(a superset of the exact scan); the exact scan runs in Python on the whitespace-collapsed text.  Output: DIR/search_record.json (default tmp/egtl/; the record of 2026-12-20 is
GOVERNANCE/horde/egtl/search_record.json, with excerpts kept for the 15 sources with most hits of each search).
"""
import argparse, glob, hashlib, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
LIB = os.path.join(ROOT, 'tmp', 'library')
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
EXCERPT_BEFORE, EXCERPT_AFTER, MAX_EXCERPTS_PER_SOURCE, MAX_SOURCES_SHOWN = 170, 260, 3, 15


def S(sid, what, anchor, near=(), w=300):
    return {'id': sid, 'what': what, 'anchor': anchor, 'near': list(near), 'window': w}


# ------------------------------------------------------------------ the searches, by row (what the gap is: see register_timeline_gaps_data.py)
SPECS = {
 'T1-018': [
  S('a', 'camp-fires or bivouac fires at Gettysburg on Jun 26', r'camp[- ]?fires?|bivouac fires?', [r'Gettysburg', r'June 26|26th of June|Friday (night|evening)|Jun\.? 26'], 500),
  S('b', 'sentries or sentinels over prisoners at Gettysburg', r'sentr(y|ies)|sentinels?', [r'prisoners', r'Gettysburg|Early|town'], 400),
  S('c', 'lights in the windows or houses of Gettysburg at night', r'lights?', [r'windows?|houses?|illuminat', r'Gettysburg', r'Friday|June 26|26th'], 250),
  S('d', 'the diaries the row names: Broadhead, McCreary', r'Broadhead|McCreary', [r'Gettysburg|diary|journal'], 600),
  S('e', 'the diary the row names: Myers', r'(?-i:Myers)', [r'Gettysburg', r'diary|journal|Mrs\.?|Miss|Jacob'], 300),
 ],
 'T1-138': [
  S('a', 'a neighbour of McMillan felling or tearing down fences', r'(?-i:McMillan)', [r'fell(ed|ing)|cut down|tore down|tearing down|pulled down|threw down', r'fence|rails'], 300),
  S('b', 'McMillan fences with the first day of the battle', r'(?-i:McMillan)', [r'fences?', r'July 1|1st of July|first day'], 500),
  S('c', 'fences felled for the Union troops on 1 July at any farm', r'(felled|cut down|pulled down|threw down|tore down) (his|their|the|our) (own )?(fences?|rails)', [r'July 1|1st of July|first day|Union|Federal'], 400),
 ],
 'T1-206': [
  S('a', 'the name Klingle or Klingel (any OCR variant)', r'K[lI1][il1]ng[l1e]{1,2}\b', [], 0),
  S('b', 'Klingle/Klingel with wounded, hospital or surgeon', r'K[lI1][il1]ng[l1e]{1,2}\b', [r'wounded|hospital|surgeon|amputat'], 400),
  S('c', 'Confederate wounded sheltered at a farm east of the Emmitsburg road on the night of 1 July', r'(Confederates?|rebel)[a-z ]{0,20}wounded', [r'Emmitsburg (road|pike)', r'night|evening', r'farm|house|barn'], 500),
 ],
 'T1-207': [
  S('a', 'the Rose farm, house or barn with cavalry', r'(?-i:Rose)[\'’]?s? (farm|house|barn|lane)', [r'cavalry|Buford|Gamble|Devin|Merritt|troopers'], 500),
  S('b', 'Ogden (the tenant) with the Rose farm or a wheat field', r'(?-i:Ogden)\b', [r'wheat|tenant|Rose', r'Gettysburg|farm'], 400),
  S('c', 'cavalry at a wheat field by night near the Rose farm', r'wheat[- ]?field', [r'cavalry|Buford|Gamble|Devin', r'night|bivouac|camp', r'Rose|Ogden|Plum Run|Round Top|Emmitsburg'], 400),
  S('d', "where Buford's brigades bivouacked on the night of 1 July", r'(Buford|Gamble|Devin)', [r'bivouac|encamp|camped', r'night of the 1st|that night|night of July 1|1st of July', r'Gettysburg|left|Fairfield|Emmitsburg'], 300),
 ],
 'T1-208': [
  S('a', 'Daniel Lady or the Lady farm, house or barn', r'Daniel Lady|(?-i:Lady)[\'’]?s? (farm|house|barn)', [], 0),
  S('b', 'Lady with farm and hospital or wounded', r'(?-i:Lady)\b', [r'farm|house|barn', r'hospital|wounded'], 250),
  S('c', 'a Confederate hospital on the Hanover road, Rock Creek or at Benner or Lady', r'(Confederate|rebel)[a-z ]{0,25}hospitals?', [r'Hanover (road|pike)|Rock Creek|Benner|(?-i:Lady)\b', r'July'], 400),
 ],
 'T2-018': [
  S('a', "Lee's headquarters at the Thompson house", r'(?-i:Thompson)', [r'(?-i:Lee)', r'headquarters|head-quarters|Hdqrs|quarters'], 300),
  S('b', "the hour or date Lee's headquarters were set up at the Thompson house", r'(?-i:Thompson)', [r'(?-i:Lee)', r'headquarters|head-quarters|quarters', r'evening|night|morning|dusk|sunset|o\'clock|arrived|established'], 250),
  S('c', 'Lee established his headquarters (the first-day evening or night)', r'Lee[a-z ,]{0,40}(established|made|fixed|took|pitched) (his )?(head-?quarters|quarters)', [r'Seminary|Chambersburg|Thompson|evening|night'], 400),
 ],
 'T2-022': [
  S('a', 'St. Francis Xavier church as a hospital', r'(St\.? )?Francis Xavier', [r'hospital|wounded|amputat'], 400),
  S('b', 'Old Dorm of the Seminary as a hospital', r'Old Dorm|Old Dormitory', [r'hospital|wounded|patient'], 400),
  S('c', 'hospitals at the Presbyterian church, court-house, college or Seminary on the first day', r'hospitals?', [r'Presbyterian church|court-?house|Pennsylvania College|Catholic church|Seminary', r'July 1|1st of July|first day|evening of the 1st|night of the 1st'], 300),
  S('d', 'the last patient leaving the Seminary hospital, September', r'Seminary', [r'last (of the )?(patients?|wounded)', r'Sept(ember|\.)? 1[0-9]|September'], 500),
 ],
 'T2-024': [
  S('a', 'the name Klingle or Klingel (any OCR variant)', r'K[lI1][il1]ng[l1e]{1,2}\b', [], 0),
  S('b', 'Klingle/Klingel with wounded, hospital or surgeon', r'K[lI1][il1]ng[l1e]{1,2}\b', [r'wounded|hospital|surgeon|amputat'], 400),
  S('c', 'fourteen to sixteen Confederate wounded in a farm house on the Emmitsburg road', r'(fourteen|14|sixteen|16)[a-z ]{0,30}(Confederate|rebel)[a-z ]{0,15}wounded', [], 0),
 ],
 'T2-027': [
  S('a', '13th Massachusetts with rails or a rifle pit', r'13th Mass|Thirteenth Mass', [r'rails?|rifle[- ]?pits?|breastworks?|intrench'], 400),
  S('b', 'the Bryan farm or house with rails, rifle pits or the 13th', r'(?-i:Bryan)[\'’]?s? (farm|house|barn|orchard)|Abraham Bryan', [r'rails?|rifle[- ]?pits?|breastworks?|13th|intrench'], 500),
  S('c', '13th Massachusetts by night on Cemetery Ridge or at the Bryan farm', r'13th Mass|Thirteenth Mass', [r'night|midnight', r'Cemetery|Bryan|Gettysburg|July 1'], 400),
 ],
 'T2-031': [
  S('a', 'civilians in cellars at Gettysburg on the first day or night', r'cellars?', [r'Gettysburg', r'July 1|first day|Wednesday|(Confederates?|rebels?) (took|entered|occupied|held)'], 400),
  S('b', 'Confederates searching houses in Gettysburg', r'search(ed|ing)?', [r'houses?', r'Gettysburg|town', r'rebels?|Confederates?'], 300),
  S('c', 'sharpshooters in houses of Gettysburg on 2 July', r'sharp-?shooters?|snipers?', [r'houses?|windows?|garrets?|attics?|buildings?', r'Gettysburg', r'2d|July 2|Thursday|morning'], 300),
 ],
 'T2-033': [
  S('a', 'the Rose farm, house or barn with cavalry', r'(?-i:Rose)[\'’]?s? (farm|house|barn|lane)', [r'cavalry|Buford|Gamble|Devin|Merritt|troopers'], 500),
  S('b', 'Ogden (the tenant) with the Rose farm or a wheat field', r'(?-i:Ogden)\b', [r'wheat|tenant|Rose', r'Gettysburg|farm'], 400),
  S('c', 'cavalry at a wheat field by night near the Rose farm', r'wheat[- ]?field', [r'cavalry|Buford|Gamble|Devin', r'night|bivouac|camp', r'Rose|Ogden|Plum Run|Round Top|Emmitsburg'], 400),
 ],
 'T2-048': [
  S('a', "Law's brigade marching at 3 o'clock on 2 July", r'(?-i:Law)\b', [r'3 o\'?clock|three o\'?clock|3 a\. ?m|3\.00|3:00', r'march|start|brigade|moved'], 300),
  S('b', 'Longstreet leaving camp at 3 a.m.', r'Longstreet', [r'3 o\'?clock|three o\'?clock|3 a\. ?m|3\.00|3:00', r'left camp|leaves camp|rode|started'], 300),
  S('c', "Law's brigade joining the division about noon on the 2d", r'(?-i:Law)[\'’]?s? brigade', [r'joined|rejoined|reached|came up|arrived', r'noon|12 m|12 o\'clock'], 250),
  S('d', 'Cullen on Longstreet leaving camp', r'(?-i:Cullen)', [r'Longstreet'], 300),
 ],
 'T2-053': [
  S('a', 'Jacobs thermometer readings for July 2 (7 a.m., 2 p.m., 9 p.m.)', r'thermometer|Fahrenheit', [r'July|Jul\.?|2d|second', r'Gettysburg|Jacobs|observ'], 600),
  S('b', 'Jacobs weather observations at Gettysburg', r'(?-i:Jacobs)', [r'thermometer|temperature|meteorolog|barometer', r'July'], 500),
  S('c', 'fog on the morning of 2 July', r'\bfog(gy)?\b', [r'2d|July 2|second day|Thursday', r'morning|dawn|daybreak', r'Gettysburg|Round Top|line|camp|brigade|division|front'], 250),
  S('d', 'overcast or cloudy on the morning of 2 July', r'overcast|cloudy', [r'2d of July|July 2|second day', r'morning|dawn'], 250),
 ],
 'T2-058': [
  S('a', 'the Lee-Longstreet conference of the morning of 2 July with an hour', r'Longstreet', [r'(?-i:Lee)', r'conversation|conference|interview|consulted|talk', r'daybreak|daylight|sunrise|dawn|before day|o\'clock', r'July 2|2d|second day|morning'], 400),
  S('b', "Longstreet's own account of the morning of 2 July with Lee", r'(?-i:I) (went|rode|found|called|joined)[a-z ,]{0,40}(Lee|General Lee)', [r'daybreak|daylight|sunrise|dawn|before day|early|o\'clock', r'2d|July 2|second day|morning'], 300),
  S('c', 'Taylor, Fremantle, Hood or Freeman on the hour of the conference', r'Fremantle|Walter H\.? Taylor|Four Years with General Lee|Freeman', [r'Longstreet', r'o\'clock|daybreak|daylight|sunrise'], 500),
 ],
 'T2-060': [
  S('a', "Captain Johnston, Lee's engineer, reconnoitring the Union left on 2 July", r'(?-i:Johnston)', [r'Captain|Capt\.?|engineer', r'(?-i:Lee)|Longstreet', r'reconnoi|reconnaiss|Emmitsburg|Round Top|Union left|enemy[\'’]s left'], 400),
  S('b', 'a regiment and a battery on the Emmitsburg road reported to Lee', r'(one|a) regiment[a-z ,]{0,30}battery', [r'Emmitsburg', r'Lee|Johnston|report'], 400),
  S('c', 'Pendleton on the Union left on the morning of 2 July', r'(?-i:Pendleton)', [r'Round Top|enemy[\'’]s left|Union left', r'July 2|2d|morning'], 400),
 ],
 'T2-064': [
  S('a', "Hood's division arriving on the morning of 2 July", r'(?-i:Hood)', [r'arrive|came up|reached|bivouac', r'sunrise|daylight|o\'clock|a\. ?m', r'Seminary|Gettysburg|Marsh Creek', r'July 2|2d|second day'], 300),
  S('b', 'Hood close up about midnight, about 4 miles from the town (Longstreet)', r'(?-i:Hood)', [r'4 miles|four miles', r'midnight|12 o\'clock'], 400),
  S('c', "Freeman or Alexander on Hood's arrival hour", r'Freeman|(?-i:Alexander)', [r'(?-i:Hood)', r'arriv|reach'], 400),
 ],
 'T2-068': [
  S('a', 'Jacobs thermometer readings for July 2 (7 a.m., 2 p.m., 9 p.m.)', r'thermometer|Fahrenheit', [r'July|Jul\.?|2d|second', r'Gettysburg|Jacobs|observ'], 600),
  S('b', 'wind direction on 2 July (south, southwest)', r'\bwind\b', [r'south|S\.W|southwest|S\. ?S\. ?W', r'July 2|2d|second day'], 250),
  S('c', 'dust raised by columns on 2 July', r'\bdust\b', [r'columns?|marching|march', r'July 2|2d|second day', r'Gettysburg|Longstreet|McLaws|Hood'], 250),
  S('d', 'Jacobs, weather record of July 1863 at Gettysburg', r'(?-i:Jacobs)', [r'thermometer|temperature|meteorolog|barometer'], 500),
 ],
 'T2-069': [
  S('a', 'Weikert (George or Jacob) house as a hospital, V Corps surgeons', r'Weikert', [r'hospital|surgeon|wounded|amputat'], 500),
  S('b', 'Sanitary Commission supplies reaching the army on 2 July', r'Sanitary Commission', [r'Gettysburg', r'2d|July 2|Thursday|Taneytown'], 500),
  S('c', 'a hospital of about 950 wounded (Weikert)', r'\b950\b', [r'wounded|hospital|patients', r'Weikert|Fifth Corps|V Corps|Taneytown'], 500),
  S('d', 'amputated limbs outside a window (Weikert or V Corps hospital)', r'limbs?', [r'window', r'hospital|Weikert|Fifth Corps|V Corps|surgeon'], 400),
 ],
 'T2-072': [
  S('a', "McLaws's division arriving behind Seminary Ridge on 2 July", r'(?-i:McLaws)', [r'arriv|reach|came up|halted|bivouac', r'sunrise|daylight|o\'clock|a\. ?m|noon', r'Seminary|Gettysburg|Marsh Creek|Black Horse'], 300),
  S('b', 'Kershaw left camp about sunrise and halted until about noon', r'(?-i:Kershaw)', [r'sunrise|daylight', r'march|moved|left|camp'], 300),
 ],
 'T2-073': [
  S('a', 'Jacobs thermometer readings for July 2 (7 a.m., 2 p.m., 9 p.m.)', r'thermometer|Fahrenheit', [r'July|Jul\.?|2d|second', r'Gettysburg|Jacobs|observ'], 600),
  S('b', 'sultry, oppressive or humid on 2 July', r'sultry|oppressive|muggy|humid', [r'July 2|2d|second day', r'Gettysburg|battle|Round Top|field'], 200),
  S('c', 'Jacobs, weather record of July 1863 at Gettysburg', r'(?-i:Jacobs)', [r'thermometer|temperature|meteorolog|barometer'], 500),
 ],
 'T2-113': [
  S('a', 'Jacobs thermometer readings for July 2 (7 a.m., 2 p.m., 9 p.m.)', r'thermometer|Fahrenheit', [r'July|Jul\.?|2d|second', r'Gettysburg|Jacobs|observ'], 600),
  S('b', 'drizzle, mizzle or a shower on the afternoon of 2 July', r'driz+le|mizz?l|sprinkl|light rain|shower', [r'2d|July 2|second day|afternoon', r'Gettysburg|battle|field|Round Top|line'], 400),
  S('c', 'heat on 2 July (sultry, oppressive, excessive heat)', r'sultry|oppressive|sweltering|intensely hot|very hot|excessive heat', [r'July 2|2d|second day', r'Gettysburg|battle|Round Top|field|afternoon'], 200),
  S('d', 'cloud cover on the afternoon of 2 July', r'cirrus|clouds? (cleared|broke|lifted)|cleared off', [r'2d|July 2|second day|afternoon|evening'], 300),
 ],
 'T2-121': [
  S('a', "Humphreys's division ordered toward Little Round Top and recalled", r'(?-i:Humphreys)', [r'Round Top', r'order|recall|withdraw|return'], 400),
  S('b', "Birney's order to withdraw to the Round Top ridge (Humphreys)", r'(?-i:Birney)', [r'Round Top', r'order|withdraw|fall back', r'(?-i:Humphreys)'], 500),
  S('c', 'Humphreys report: orders received after 3 o\'clock on 2 July', r'(?-i:Humphreys)', [r'3 o\'clock|three o\'clock|4 o\'clock|3\.30|3\.45', r'order|moved|march'], 400),
 ],
 'T2-133': [
  S('a', 'Warren at Little Round Top: signal station and Round Top', r'(?-i:Warren)', [r'signal (station|officer|flag)', r'Little Round Top|Round Top'], 400),
  S('b', 'Roebling at Little Round Top', r'(?-i:Roebling)', [r'Round Top|Warren'], 600),
  S('c', 'Confederate bayonets glistening, seen from Little Round Top', r'bayonets', [r'(?-i:Warren)|signal|Round Top', r'glisten|glitter|sun|flash'], 400),
  S('d', "Warren's own words: found only the signal station", r'(?-i:Warren)', [r'found|saw|discovered', r'signal (station|party|flag)'], 300),
 ],
 'T2-148': [
  S('a', 'Spencer rifles or carbines of the Michigan cavalry', r'(?-i:Spencer)', [r'rifle|carbine|repeating', r'Michigan|Custer|Hunterstown|Hanover|Kilpatrick'], 300),
  S('b', 'Spencer at Hunterstown', r'Hunterstown', [r'(?-i:Spencer)|repeating|seven-shooter|seven shooter'], 800),
  S('c', '6th Michigan (Co. A) and arms at Hunterstown', r'(6th|Sixth) Michigan', [r'Hunterstown', r'arms|carbine|rifle|(?-i:Spencer)|Sharps|Burnside'], 700),
 ],
 'T2-176': [
  S('a', 'Sherfy barn as a hospital; fire; Zouaves', r'(?-i:Sherfy)', [r'barn', r'burn|fire|hospital|wounded|Zouave'], 600),
  S('b', 'barn burned with wounded at the Peach Orchard (any spelling)', r'(?-i:Sher)[a-z]{2,3}y', [r'barn|house', r'burn|fire'], 500),
  S('c', 'Zouaves perishing in a barn', r'Zouaves?', [r'barn', r'burn|perish|fire|wounded'], 500),
  S('d', 'Sherfy barn fire time', r'(?-i:Sherfy)', [r'July 2|July 3|evening|afternoon|forenoon|morning', r'burn|fire|flames'], 500),
 ],
 'T2-178': [
  S('a', 'I Corps hospital at the White Church; 2,379 wounded', r'White Church|2,379|2379', [r'hospital|wounded|I Corps|First Corps'], 500),
  S('b', 'II or XII Corps hospital near the Bushman house on Rock Creek', r'(?-i:Bushman)', [r'hospital|Second Corps|II Corps|Twelfth Corps|XII Corps|wounded'], 500),
  S('c', 'VI Corps hospital near the Trostle house, Goulden road', r'(?-i:Trostle)', [r'hospital', r'Sixth Corps|VI Corps|Goulden|Rock Creek|Baltimore'], 500),
  S('d', 'corps hospitals on Rock Creek and White Run (list of sites)', r'Rock Creek', [r'hospitals?', r'Corps'], 500),
  S('e', 'Letterman: hospitals moved to the rear (Westminster, 25 miles)', r'Letterman|Medical Director', [r'hospitals?', r'Westminster|25 miles|twenty-five miles'], 400),
 ],
}

ROW_ORDER = list(SPECS)


def source_files():
    """(group, source label, path) for every searchable text file."""
    out = []
    for p in sorted(glob.glob(os.path.join(LIB, '**', '*.txt'), recursive=True)):
        rel = os.path.relpath(p, LIB).replace(os.sep, '/')
        if rel.endswith('.raw.txt') and os.path.exists(p[:-8] + '.txt'):
            continue                                             # the raw twin of a cleaned text: one of the two is counted
        parts = rel.split('/')
        if parts[0] == 'web' and len(parts) > 2 and parts[1] == 'ca':
            label = 'web/ca/' + parts[3] + '/' + parts[4] if len(parts) > 4 else rel          # newspaper title (LCCN) and date
            out.append(('newspaper pages (Chronicling America, tmp/library/web/ca)', label, p))
        elif parts[0] == 'web' and len(parts) > 2:
            out.append(('National Park Service and other web texts (tmp/library/web)', parts[2], p))
        elif parts[0] in ('or27', 'law2', 'law3'):
            out.append(('Official Records vol. 27 (tmp/library/or27, law2, law3)', rel, p))
        elif parts[0] == 'rosters':
            out.append(('state rosters and regimental histories (tmp/library/rosters)', rel, p))
        elif parts[0] == 'medical':
            out.append(('medical and sanitary texts (tmp/library/medical)', rel, p))
        elif parts[0] == 'town':
            out.append(('town, county and civilian texts (tmp/library/town)', rel, p))
        else:
            out.append(('books, state volumes, Battles and Leaders (tmp/library/' + parts[0] + ')', rel, p))
    for p in [os.path.join(BT, 'GOVERNANCE', 'claim_ledger.json')] + sorted(glob.glob(os.path.join(BT, 'history', 'positions', '*.jsonl'))) + sorted(glob.glob(os.path.join(BT, 'kit', 'evidence', '*.jsonl'))):
        if os.path.exists(p):
            rel = os.path.relpath(p, BT).replace(os.sep, '/')
            grp = 'claim ledger (GOVERNANCE/claim_ledger.json)' if rel.endswith('claim_ledger.json') else ('position ledgers (history/positions)' if rel.startswith('history/') else 'kit evidence (kit/evidence, working tree)')
            out.append((grp, rel, p))
    return out


def compile_specs(rows):
    cs = {}
    for r in rows:
        cs[r] = [(s, re.compile(s['anchor'], re.I), [re.compile(n, re.I) for n in s['near']]) for s in SPECS[r]]
    return cs


def prefilter(anchor, paths):
    """The files that contain the anchor, by ripgrep over the raw text (a superset of what the exact scan finds: a space of the anchor matches any run of white space)."""
    import subprocess
    pat = anchor.replace(' ', r'\s+')
    r = subprocess.run(['rg', '-l', '-U', '-i', '--no-config', '--no-messages', '-e', pat, '--'] + paths, capture_output=True, text=True)
    if r.returncode not in (0, 1):
        raise RuntimeError('rg failed for %r: %s' % (pat, r.stderr[:300]))
    return set(r.stdout.split('\n')) - {''}


def scan(rows, files):
    cs = compile_specs(rows)
    res = {r: {s['id']: {'by_source': {}, 'excerpts': {}} for s in SPECS[r]} for r in rows}
    meta = {p: (g, l) for g, l, p in files}
    paths = [p for _, _, p in files]
    todo = {}                                            # path -> [(row, spec, anchor, nears)]
    t0 = time.time()
    for r in rows:
        for s, a, ns in cs[r]:
            for p in prefilter(s['anchor'], paths):
                todo.setdefault(p, []).append((r, s, a, ns))
    print('  prefilter done: %d files to read, %.0fs' % (len(todo), time.time() - t0), file=sys.stderr, flush=True)
    for k, p in enumerate(sorted(todo)):
        grp, label = meta[p]
        try:
            raw = open(p, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        t = re.sub(r'\s+', ' ', raw)
        for r, s, a, ns in todo[p]:
            for m in a.finditer(t):
                if ns:
                    w = s['window']
                    ctx = t[max(0, m.start() - w): m.end() + w]
                    if not all(n.search(ctx) for n in ns):
                        continue
                if grp.startswith('claim ledger') and 'timeline_corrections/' in t[max(0, m.start() - 700): m.end() + 700]:
                    continue                         # the ledger's own record of a timeline row (its claim text, status no-span), not a source
                d = res[r][s['id']]
                key = grp + '|' + label
                d['by_source'][key] = d['by_source'].get(key, 0) + 1
                ex = d['excerpts'].setdefault(key, [])
                if len(ex) < MAX_EXCERPTS_PER_SOURCE and not any(abs(e['offset'] - m.start()) < 600 for e in ex):
                    ex.append({'offset': m.start(), 'path': os.path.relpath(p, ROOT).replace(os.sep, '/'), 'excerpt': t[max(0, m.start() - EXCERPT_BEFORE): m.end() + EXCERPT_AFTER]})
        if k % 100 == 0:
            print('  %d/%d files, %.0fs' % (k, len(todo), time.time() - t0), file=sys.stderr, flush=True)
    for r in rows:                                       # excerpts are kept for the MAX_SOURCES_SHOWN sources with most hits per search; the counts of all sources stay
        for s in SPECS[r]:
            d = res[r][s['id']]
            keep = set(sorted(d['by_source'], key=lambda k: (-d['by_source'][k], k))[:MAX_SOURCES_SHOWN])
            d['excerpts'] = {k: v for k, v in d['excerpts'].items() if k in keep}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=os.path.join(ROOT, 'tmp', 'egtl'))
    ap.add_argument('--rows', default=','.join(ROW_ORDER))
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args(argv)
    rows = [r for r in a.rows.split(',') if r]
    files = source_files()
    if a.list:
        for r in rows:
            for s in SPECS[r]:
                print(r, s['id'], s['what'], '|', s['anchor'], '|', s['near'], '|', s['window'])
        print(len(files), 'files')
        return 0
    os.makedirs(a.out, exist_ok=True)
    res = scan(rows, files)
    groups = {}
    for g, _, p in files:
        groups.setdefault(g, {'files': 0, 'bytes': 0}); groups[g]['files'] += 1; groups[g]['bytes'] += os.path.getsize(p)
    rec = {'_doc': 'Written by tools/bt/timeline_gap_search.py. Whitespace is collapsed to one space before matching; offsets are in the collapsed text; matching is case-insensitive. A hit is an anchor match whose NEAR terms all occur within `window` characters on either side. Hits are not judged here.',
           'run_finished': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'corpus': groups, 'n_files': len(files),
           'specs': {r: SPECS[r] for r in rows}, 'results': res}
    json.dump(rec, open(os.path.join(a.out, 'search_record.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for r in rows:
        for s in SPECS[r]:
            d = res[r][s['id']]
            print(r, s['id'], sum(d['by_source'].values()), 'hits in', len(d['by_source']), 'sources', '|', s['what'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
