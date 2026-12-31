"""Precision search for the Confederate gap groups (cs-*.jsonl and the Confederate bodies of army-hq): the engine of tools/bt/kit_gap_search2.py (precision-1) with the names of the Confederate bodies.

The engine of kit_gap_search2.py names a regiment by number and state as the text prints it; its table of states holds the Union states and the border states. This module adds
  - the Confederate states and their printed abbreviations (North and South Carolina, Georgia, Alabama, Mississippi, Louisiana, Tennessee, Texas, Arkansas, Florida) to the designation scan and to the
    heading test of the scope rule;
  - the designations of the Confederate units of the gap groups (a regiment or battalion by number and state; a cavalry regiment whose search term is a colonel's name by the number and state of its name);
  - the battalion test (a battalion and a regiment of the same number and state are two bodies: '3rd South Carolina Battalion' and '3rd South Carolina');
  - the printed forms of the batteries (by nickname and by commander), of the legions and of the partisan companies, which no number-and-state names;
  - the corps tokens of the Army of Northern Virginia (the context a surname of a brigade or battery needs);
  - the gaps of the Confederate groups, with the Confederate units of the mixed gaps of army-hq.
It patches the module-level tables of kit_gap_search2 (install()) so that its scan, search and apply run unchanged for the Confederate groups.

    python3 -I tools/bt/kit_gap_search_cs.py scan             scan every held text of the corpus for the designations and names of the Confederate gap units
    python3 -I tools/bt/kit_gap_search_cs.py search [--group G]   candidate passages and set-aside counts per gap
"""
import collections, hashlib, json, os, pickle, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_rules as RU
import kit_gap_search as G1
import kit_gap_search2 as G2

CS_PREFIX = ('cs-',)
ITEM_FIELDS = ('arms', 'dress')
CS_RULES = ('X0_FORM', 'X1_ARM', 'X2_SCOPE', 'X2_ITEM', 'X5_CONTEXT')          # the rules that set mentions aside: each is measured on the Confederate population and carries the suffix _CS in the record
GROUPS_CS = ['cs-pickett', 'cs-mclaws', 'cs-hood', 'cs-early', 'cs-johnson', 'cs-rodes', 'cs-anderson', 'cs-heth', 'cs-pender', 'cs-art-1c', 'cs-art-2c', 'cs-art-3c', 'cs-cav']

# ------------------------------------------------------------------------------------------------------------------------------
# states
_NEW_STATES = [('north carolina', ['north\\s+carolina', 'n\\.\\s?c\\.?', 'n\\.?\\s?car\\.?']), ('south carolina', ['south\\s+carolina', 's\\.\\s?c\\.?', 's\\.?\\s?car\\.?']),
               ('georgia', ['georgia', 'ga\\.?']), ('alabama', ['alabama', 'ala\\.?']), ('mississippi', ['mississippi', 'miss\\.?']), ('louisiana', ['louisiana', 'la\\.?']),
               ('tennessee', ['tennessee', 'tenn\\.?']), ('texas', ['texas', 'tex\\.?']), ('arkansas', ['arkansas', 'ark\\.?']), ('florida', ['florida', 'fla\\.?'])]
ABBR = {'va': 'virginia', 'nc': 'north carolina', 'sc': 'south carolina', 'ga': 'georgia', 'al': 'alabama', 'ala': 'alabama', 'ms': 'mississippi', 'miss': 'mississippi', 'la': 'louisiana', 'tn': 'tennessee',
        'tenn': 'tennessee', 'tx': 'texas', 'tex': 'texas', 'ar': 'arkansas', 'ark': 'arkansas', 'fl': 'florida', 'fla': 'florida', 'md': 'maryland', 'ky': 'kentucky', 'mo': 'missouri'}
_installed = False
ROOT = G2.ROOT
GS2CS = os.path.join(ROOT, 'tmp', 'mech', 'gs2cs')
FROZEN_SCAN = os.path.join(ROOT, 'tmp', 'mech', 'gs2', 'scan-f6a89049df0e.pkl')     # the scan of the corpus 3e8b769d13c2 (2,386 texts) of the Union lane: its list of texts is the corpus of the single record


def frozen_doc_list():
    """The list of held texts of the corpus the record names (3e8b769d13c2), not the files on disk now; CS_LATE=1 returns the held texts that the corpus does not hold (texts adopted into the library later)."""
    with open(FROZEN_SCAN, 'rb') as f:
        docs = pickle.load(f)['meta']['docs']
    if os.environ.get('CS_LATE') == '1':
        known = set()
        for rel, kind, copies in docs:
            known.add(rel)
            known.update(copies)
        return [d for d in G2_orig_doc_list() if d[0] not in known and not any(c in known for c in d[2])]
    return docs


G2_orig_doc_list = G2.doc_list


def _states():
    st = collections.OrderedDict(G2.STATES)
    for k, v in _NEW_STATES:
        st[k] = v
    return st


# ------------------------------------------------------------------------------------------------------------------------------
# the designations of a Confederate unit
_NAMEDESIG = re.compile(r'^(\d+)(?:st|nd|rd|th|d)?\s+([A-Za-z.]+(?:\s+[A-Za-z]+)?)\b', re.I)


def entry_designations(e):
    """[(n, state)] of the unit: from the search terms and from the name ('1st VA', '12th Virginia Cavalry', '1st Md battery')."""
    out = []
    for t in list(e.get('search_terms') or []):
        out += G2._term_designations([t])
    for k in ('name', 'name_printed'):
        nm = e.get(k) or ''
        n = RU.nt(nm)
        m = re.match(r'^(\d+) (north carolina|south carolina|west virginia|[a-z]+)\b', n)
        if m:
            stt = m.group(2)
            if stt in G2.STATES:
                out.append((int(m.group(1)), stt))
                continue
        m = re.match(r'^(\d+)(?:st|nd|rd|th|d)?\s+([A-Za-z]{2,4})\b', nm)
        if m and m.group(2).lower() in ABBR and ABBR[m.group(2).lower()] in G2.STATES:
            out.append((int(m.group(1)), ABBR[m.group(2).lower()]))
    return list(dict.fromkeys(out))


# printed forms of bodies that no number and state names
APOS = "['\u2019]"
STATE_ANY = r"(?:Va\.?|Virginia|N\.?\s?C\.?|North\s+Carolina|S\.?\s?C\.?|South\s+Carolina|Ga\.?|Georgia|Ala\.?|Alabama|La\.?|Louisiana|Miss\.?|Mississippi|Md\.?|Maryland|Tenn\.?|Tex\.?|Texas)"
ARTW = r"(?:Light\s+|Flying\s+|Independent\s+|Volunteer\s+)*(?:Artillery|Battery|Batt\.?|Howitzers?|Guns|Artillerists|Artillery\s+Company)"


def _nick(n):
    """A battery named by a nickname: 'Troup Artillery', 'Troup Georgia Battery', 'Troup (Ga.) Battery'."""
    return r"%s\s+\(?(?:%s\)?\s+)?%s" % (n, STATE_ANY, ARTW)


def _sur(n):
    """A battery named by its commander: \"Carlton's battery\", 'Carlton Georgia Battery', 'Carlton guns', 'battery of Captain Carlton'."""
    return r"(?:%s%s?s?\s+(?:\(?%s\)?\s+)?(?:%s|section|company|command|men)|(?:Batter(?:y|ies)|Guns|Section)\s+(?:of|under|commanded\s+by)\s+(?:(?:Capt|Captain|Lieut|Lieutenant|Maj|Major|Lt|Col)\.?\s+)?(?:[A-Z]\.\s?){0,3}%s\b)" % (n, APOS, STATE_ANY, ARTW, n)


BATTERY_SURS = {}
_cur_uid = [None]


def _forms(nicks=(), surs=(), extra=()):
    """The printed forms by nickname and special form (read over every text), and the commander's surname (read through the engine's name path, which asks for the unit's own context)."""
    BATTERY_SURS.setdefault(_cur_uid[0], [])
    BATTERY_SURS[_cur_uid[0]] += [x for x in surs if x not in BATTERY_SURS[_cur_uid[0]]]
    return [_nick(n) for n in nicks] + list(extra)


BATTERY_FORMS = {}
_cur_uid[0] = 'CS.ART.1st_Richmond_Howitzers'; BATTERY_FORMS['CS.ART.1st_Richmond_Howitzers'] = _forms(extra=[r"(?:1st|First)\s+(?:Co(?:mpany|\.)?\s+(?:of\s+the\s+)?)?(?:Richmond\s+)?Howitzers?\b"], surs=['McCarthy'])
_cur_uid[0] = 'CS.ART.2nd_and_3rd_Richmond_Howitzers'; BATTERY_FORMS['CS.ART.2nd_and_3rd_Richmond_Howitzers'] = _forms(surs=['Watson', 'Smith'], extra=[r"(?:2d|2nd|Second)\s+(?:and|&)\s+(?:3d|3rd|Third)\s+(?:Co\.?\s+)?(?:Richmond\s+)?Howitzers?", r"(?:2d|2nd|Second|3d|3rd|Third)\s+Co(?:mpany|\.)?\s+(?:of\s+the\s+)?(?:Richmond\s+)?Howitzers?"])
_cur_uid[0] = 'CS.ART.2nd_Rockbridge'; BATTERY_FORMS['CS.ART.2nd_Rockbridge'] = _forms(surs=['Lusk'], extra=[r"(?:2d|2nd|Second)\s+Rockbridge"])
_cur_uid[0] = 'CS.ART.Alleghany'; BATTERY_FORMS['CS.ART.Alleghany'] = _forms(nicks=['Alleghany'], surs=['Carpenter'])
_cur_uid[0] = 'CS.ART.Amherst'; BATTERY_FORMS['CS.ART.Amherst'] = _forms(nicks=['Amherst'], surs=['Kirkpatrick'])
_cur_uid[0] = 'CS.ART.Blount_s'; BATTERY_FORMS['CS.ART.Blount_s'] = _forms(surs=['Blount'], nicks=['Blount'])
_cur_uid[0] = 'CS.ART.Breathed'; BATTERY_FORMS['CS.ART.Breathed'] = _forms(surs=['Breathed'])
_cur_uid[0] = 'CS.ART.Charlottesville'; BATTERY_FORMS['CS.ART.Charlottesville'] = _forms(nicks=['Charlottesville'], surs=['Carrington'])
_cur_uid[0] = 'CS.ART.Chesapeake'; BATTERY_FORMS['CS.ART.Chesapeake'] = _forms(nicks=['Chesapeake'], surs=['Brown'])
_cur_uid[0] = 'CS.ART.Chew'; BATTERY_FORMS['CS.ART.Chew'] = _forms(surs=['Chew'])
_cur_uid[0] = 'CS.ART.Courtney'; BATTERY_FORMS['CS.ART.Courtney'] = _forms(nicks=['Courtney'], surs=['Tanner'])
_cur_uid[0] = 'CS.ART.Crenshaw'; BATTERY_FORMS['CS.ART.Crenshaw'] = _forms(surs=['Crenshaw'])
_cur_uid[0] = 'CS.ART.Danville'; BATTERY_FORMS['CS.ART.Danville'] = _forms(nicks=['Danville'], surs=['Rice', 'Price'])
_cur_uid[0] = 'CS.ART.Donaldsonville'; BATTERY_FORMS['CS.ART.Donaldsonville'] = _forms(nicks=['Donaldsonville'], surs=['Maurin'])
_cur_uid[0] = 'CS.ART.Fauquier'; BATTERY_FORMS['CS.ART.Fauquier'] = _forms(nicks=['Fauquier'], surs=['Stribling'])
_cur_uid[0] = 'CS.ART.Fluvanna'; BATTERY_FORMS['CS.ART.Fluvanna'] = _forms(nicks=['Fluvanna'], surs=['Massie'])
_cur_uid[0] = 'CS.ART.Fredericksburg'; BATTERY_FORMS['CS.ART.Fredericksburg'] = _forms(nicks=['Fredericksburg'], surs=['Marye'])
_cur_uid[0] = 'CS.ART.Griffin'; BATTERY_FORMS['CS.ART.Griffin'] = _forms(surs=['Griffin'])
_cur_uid[0] = 'CS.ART.HURT'; BATTERY_FORMS['CS.ART.HURT'] = _forms(nicks=['Hardaway'], surs=['Hurt'])
_cur_uid[0] = 'CS.ART.Hampden'; BATTERY_FORMS['CS.ART.Hampden'] = _forms(nicks=['Hampden'], surs=['Caskie'])
_cur_uid[0] = 'CS.ART.Hart'; BATTERY_FORMS['CS.ART.Hart'] = _forms(surs=['Hart'])
_cur_uid[0] = 'CS.ART.Huger'; BATTERY_FORMS['CS.ART.Huger'] = _forms(nicks=['Huger'], surs=['Moore'])
_cur_uid[0] = 'CS.ART.Jefferson_Davis_AL'; BATTERY_FORMS['CS.ART.Jefferson_Davis_AL'] = _forms(nicks=['Jeff(?:erson|\\.)?\\s+Davis'], surs=['Reese'])
_cur_uid[0] = 'CS.ART.Johnson_s'; BATTERY_FORMS['CS.ART.Johnson_s'] = _forms(surs=['Johnson'])
_cur_uid[0] = 'CS.ART.King_William'; BATTERY_FORMS['CS.ART.King_William'] = _forms(nicks=['King\\s+William'], surs=['Carter'])
_cur_uid[0] = 'CS.ART.Lee'; BATTERY_FORMS['CS.ART.Lee'] = _forms(nicks=['Lee'], surs=['Raine'])
_cur_uid[0] = 'CS.ART.Letcher'; BATTERY_FORMS['CS.ART.Letcher'] = _forms(nicks=['Letcher'], surs=['Davidson', 'Brander'])
_cur_uid[0] = 'CS.ART.Lewis'; BATTERY_FORMS['CS.ART.Lewis'] = _forms(surs=['Lewis'])
_cur_uid[0] = 'CS.ART.Louisiana_Guard'; BATTERY_FORMS['CS.ART.Louisiana_Guard'] = _forms(nicks=['Louisiana\\s+Guard'], surs=['Green'])
_cur_uid[0] = 'CS.ART.McGregor'; BATTERY_FORMS['CS.ART.McGregor'] = _forms(surs=['McGregor'])
_cur_uid[0] = 'CS.ART.Milledge_GA'; BATTERY_FORMS['CS.ART.Milledge_GA'] = _forms(nicks=['Milledge'])
_cur_uid[0] = 'CS.ART.Miller'; BATTERY_FORMS['CS.ART.Miller'] = _forms(surs=['Miller'], extra=[r"(?:Second|2d|2nd)\s+Company[^.]{0,30}Washington\s+Artillery"])
_cur_uid[0] = 'CS.ART.Moorman'; BATTERY_FORMS['CS.ART.Moorman'] = _forms(surs=['Moorman'])
_cur_uid[0] = 'CS.ART.Morris'; BATTERY_FORMS['CS.ART.Morris'] = _forms(nicks=['Morris'], surs=['Page'])
_cur_uid[0] = 'CS.ART.Norcom'; BATTERY_FORMS['CS.ART.Norcom'] = _forms(surs=['Norcom'], extra=[r"(?:Fourth|4th)\s+Company[^.]{0,30}Washington\s+Artillery"])
_cur_uid[0] = 'CS.ART.Norfolk_Blues'; BATTERY_FORMS['CS.ART.Norfolk_Blues'] = _forms(surs=['Grandy'], extra=[r"Norfolk\s+(?:Light\s+Artillery\s+)?Blues"])
_cur_uid[0] = 'CS.ART.Orange'; BATTERY_FORMS['CS.ART.Orange'] = _forms(nicks=['Orange'], surs=['Fry'])
_cur_uid[0] = 'CS.ART.Palmetto_SC'; BATTERY_FORMS['CS.ART.Palmetto_SC'] = _forms(nicks=['Palmetto'], surs=['Garden'])
_cur_uid[0] = 'CS.ART.Pee_Dee'; BATTERY_FORMS['CS.ART.Pee_Dee'] = _forms(nicks=['Pee\\s+Dee'], surs=['Brunson', 'Zimmerman'])
_cur_uid[0] = 'CS.ART.Powhatan'; BATTERY_FORMS['CS.ART.Powhatan'] = _forms(nicks=['Powhatan'], surs=['Dance'])
_cur_uid[0] = 'CS.ART.Pulaski_GA'; BATTERY_FORMS['CS.ART.Pulaski_GA'] = _forms(nicks=['Pulaski'], surs=['Fraser'])
_cur_uid[0] = 'CS.ART.Purcell'; BATTERY_FORMS['CS.ART.Purcell'] = _forms(nicks=['Purcell'], surs=['McGraw'])
_cur_uid[0] = 'CS.ART.Richardson'; BATTERY_FORMS['CS.ART.Richardson'] = _forms(surs=['Richardson'], extra=[r"(?:Third|3d|3rd)\s+Company[^.]{0,30}Washington\s+Artillery"])
_cur_uid[0] = 'CS.ART.Richmond_Fayette'; BATTERY_FORMS['CS.ART.Richmond_Fayette'] = _forms(nicks=['(?:Richmond\\s+)?Fayette'], surs=['Macon'])
_cur_uid[0] = 'CS.ART.Rockbridge'; BATTERY_FORMS['CS.ART.Rockbridge'] = _forms(nicks=['(?<!2d\\s)(?<!2nd\\s)(?<!Second\\s)Rockbridge'], surs=['Poague'])
_cur_uid[0] = 'CS.ART.Rowan_NC'; BATTERY_FORMS['CS.ART.Rowan_NC'] = _forms(nicks=['Rowan'], surs=['Reilly'])
_cur_uid[0] = 'CS.ART.Salem'; BATTERY_FORMS['CS.ART.Salem'] = _forms(nicks=['Salem'], surs=['Hupp'])
_cur_uid[0] = 'CS.ART.Squires'; BATTERY_FORMS['CS.ART.Squires'] = _forms(surs=['Squires'], extra=[r"(?:First|1st)\s+Company[^.]{0,30}Washington\s+Artillery"])
_cur_uid[0] = 'CS.ART.Staunton'; BATTERY_FORMS['CS.ART.Staunton'] = _forms(nicks=['Staunton'], surs=['Garber'])
_cur_uid[0] = 'CS.ART.Troup_GA'; BATTERY_FORMS['CS.ART.Troup_GA'] = _forms(nicks=['Troup'], surs=['Carlton'])
_cur_uid[0] = 'CS.ART.Branch_NC'; BATTERY_FORMS['CS.ART.Branch_NC'] = _forms(nicks=['Branch'], surs=['Latham'])
_cur_uid[0] = 'CS.ART.Charleston_German_SC'; BATTERY_FORMS['CS.ART.Charleston_German_SC'] = _forms(nicks=['(?:Charleston\\s+)?German'], surs=['Bachman'])
_cur_uid[0] = 'cs-1c-res-art-alexander-ashland'; BATTERY_FORMS['cs-1c-res-art-alexander-ashland'] = _forms(nicks=['Ashland'], surs=['Woolfolk'])
_cur_uid[0] = 'cs-1c-res-art-alexander-bath'; BATTERY_FORMS['cs-1c-res-art-alexander-bath'] = _forms(nicks=['Bath'], surs=['Eubank', 'Taylor'])
_cur_uid[0] = 'cs-1c-res-art-alexander-bedford'; BATTERY_FORMS['cs-1c-res-art-alexander-bedford'] = _forms(nicks=['Bedford'], surs=['Jordan'])
_cur_uid[0] = 'cs-1c-res-art-alexander-brookssc'; BATTERY_FORMS['cs-1c-res-art-alexander-brookssc'] = _forms(nicks=['Brooks'], surs=['Fickling', 'Gilbert', 'Rhett'])
_cur_uid[0] = 'cs-1c-res-art-alexander-madisonla'; BATTERY_FORMS['cs-1c-res-art-alexander-madisonla'] = _forms(nicks=['Madison'], surs=['Moody'])
_cur_uid[0] = 'cs-1c-res-art-alexander-richmond'; BATTERY_FORMS['cs-1c-res-art-alexander-richmond'] = _forms(nicks=['Richmond'], surs=['Parker'])
_cur_uid[0] = 'CS.ART.1st_NC_A'; BATTERY_FORMS['CS.ART.1st_NC_A'] = _forms(surs=['Manly'], extra=[r"(?:1st|First)\s+(?:N\.?\s?C\.?|North\s+Carolina)\s+(?:Artillery|Battery)"])
_cur_uid[0] = 'CS.ART.1st_Md'; BATTERY_FORMS['CS.ART.1st_Md'] = _forms(surs=['Dement'], extra=[r"(?:1st|First)\s+(?:Md\.?|Maryland)\s+(?:Light\s+)?(?:Artillery|Battery)"])

# regiments and companies named by a printed name that carries no number
OTHER_FORMS = {
    'cs-cav-hampton-phillipslegion': [r"Phillips%s?s?\s+(?:Georgia\s+)?Legion" % APOS],
    'cs-cav-hampton-cobbslegion': [r"Cobb%s?s?\s+(?:Georgia\s+)?Legion" % APOS],
    'cs-cav-hampton-jeffdavislegion': [r"Jeff(?:erson|\.)?\s+Davis%s?s?\s+(?:Mississippi\s+)?Legion" % APOS],
    'cs-1c-mclaws-wofford-cobbslegion': [r"Cobb%s?s?\s+(?:Georgia\s+)?Legion" % APOS],
    'cs-1c-mclaws-wofford-phillipslegion': [r"Phillips%s?s?\s+(?:Georgia\s+)?Legion" % APOS],
    'CS.CAV.MCNEILL': [r"McNeill%s?s?\s+(?:Partisan\s+)?(?:Rangers|company|command)" % APOS],
    'CS.5ALBN': [r"Blackford%s?s?\s+(?:Alabama\s+)?(?:Sharp-?\s?shooters|battalion)" % APOS, r"(?:5th|Fifth)\s+Alabama\s+Battalion"],
    'CS.SCSSBN': [r"South\s+Carolina\s+Sharp-?\s?shooters|(?:Hampton|Palmetto)\s+Sharp-?\s?shooters"],
    'CS.CAV.7VA': [r"(?:7th|Seventh)\s+Virginia\s+Cavalry"],
}

# cavalry regiments and battalions that the reports name by their colonel ("Rosser's regiment", "White's battalion", "Ridgely Brown's battalion")
CAV_COLONEL = {'cs-cav-jenkins-36vabn': ['Smith', 'Sweeney'], 'cs-2c-early-35vacavalrybn': ['White'], 'cs-cav-flee-1mdbn': ['Brown', 'Ridgely\\s+Brown'], 'cs-cav-flee-1va': ['Morgan'], 'cs-cav-flee-2va': ['Munford'],
               'cs-cav-flee-3va': ['Owen'], 'cs-cav-flee-4va': ['Wickham'], 'cs-cav-flee-5va': ['Rosser'], 'cs-cav-chambliss-10va': ['Davis'], 'cs-cav-chambliss-13va': ['Winfield'], 'cs-cav-chambliss-9va': ['Beale'],
               'cs-cav-chambliss-2nc': ['Graham'], 'CS.CAV.7VA': ['Marshall'], 'CS.CAV.11VA': ['Lomax'], 'CS.CAV.6VA': ['Flournoy'], 'CS.CAV.4NC': ['Ferebee'], 'cs-cav-jenkins-14va': ['Eakle'],
               'cs-cav-jenkins-16va': ['Ferguson'], 'cs-cav-jenkins-17va': ['French'], 'cs-cav-jenkins-34vabn': ['Witcher'], 'cs-cav-hampton-1sc': ['Black'], 'cs-cav-hampton-2sc': ['Lipscomb'], 'cs-cav-hampton-1nc': ['Gordon'],
               'CS.CAV.18VA': ['Imboden'], 'CS.CAV.62VA': ['Smith']}
for _u, _names in CAV_COLONEL.items():
    OTHER_FORMS.setdefault(_u, [])
    OTHER_FORMS[_u].append(r"(?<![A-Za-z])(?:%s)%s?s?\s+(?:regiment|regt\.?|battalion|squadron|cavalry|mounted\s+infantry|partisan\s+rangers)\b" % ('|'.join(_names), APOS))

EXTRA_CS = {u: v for u, v in BATTERY_FORMS.items() if v}
EXTRA_CS.update(OTHER_FORMS)


def _roster_aliases():
    """{kit id: roster id} of the kit records that are units of the roster since DEC-RECON-ROSTER-1 (history/undrawn/kit-links.json): the tables below are keyed by the kit id, the evidence lines by the roster id."""
    p = os.path.join(K.BT, 'history', 'undrawn', 'kit-links.json')
    out = {}
    if os.path.exists(p):
        for lk in json.load(open(p, encoding='utf-8'))['links']:
            out.setdefault(lk['kit'], lk['roster'])
    return out


_ROSTER_ALIAS = _roster_aliases()
for _tab in (BATTERY_FORMS, OTHER_FORMS, EXTRA_CS, CAV_COLONEL, BATTERY_SURS):      # DEC-RECON-ROSTER-2: the surnames of the batteries of the battalions merged now (BATTERY_SURS) are carried under their roster ids too
    for _k, _r in _ROSTER_ALIAS.items():
        if _k in _tab and _r not in _tab:
            _tab[_r] = _tab[_k]

# the surnames of the commanders by which a body is named: not the search terms that are not names ('printed', "mortally's", "Md's")
BAD_NAMES = {'printed', 'mortally', 'md', 'sc', 'smith', 'white', 'black', 'brown', 'davis', 'jones', 'lee', 'morgan', 'owen', 'young', 'green', 'page', 'price', 'fry', 'moore', 'taylor', 'parker', 'miller', 'johnson',
             'thomas', 'wright', 'hill', 'anderson', 'law', 'early', 'hood', 'jenkins', 'hampton', 'stonewall', 'robertson', 'lewis', 'moody', 'henry', 'nelson', 'carter', 'jordan', 'rice', 'garden', 'reese', 'massie', 'graham', 'ferguson', 'french', 'beale', 'conner', 'gordon', 'phillips'}


def cs_unit_spec(uid, units):
    e = units[uid]
    lv = e.get('level')
    nm = e.get('name') or ''
    sp = {'id': uid, 'level': lv, 'name': nm, 'arm': e.get('arm'), 'desig': [], 'letters': (), 'names': [], 'ctx': [], 'kind': None}
    if lv in ('regiment', 'battalion'):
        d = entry_designations(e)
        sp['desig'] = d
        sp['kind'] = 'reg'
        sp['bn'] = bool(re.search(r'\bBn\b|battalion|sharpshooter', nm + ' ' + (e.get('name_printed') or ''), re.I)) or lv == 'battalion'
        if e.get('arm') == 'cavalry':
            sp['want'] = 'cav'
        elif 'harpshooter' in nm:
            sp['want'] = 'inf'
        else:
            sp['want'] = 'inf'
        if uid in OTHER_FORMS and not d:
            sp['kind'] = 'reg'
    elif lv == 'battery':
        d = entry_designations(e)
        sp['desig'] = d
        sp['kind'] = 'battery'
        sp['letters'] = tuple(re.findall(r'(?:^|\s)([A-M])(?=$|\s|&)', re.sub(r'^\d+\w*\s+\w+\s*', '', nm))) or ()
        sp['names'] = list(BATTERY_SURS.get(uid, []))
        sp['want'] = 'art'
    elif lv in ('brigade', 'division', 'artillery_brigade', 'artillery_battalion'):
        sp['kind'] = 'name'
        sp['names'] = G2.commander_surnames(e)
    return sp


# ------------------------------------------------------------------------------------------------------------------------------
# gaps of the Confederate groups
def is_cs_unit(uid, units):
    e = units.get(uid)
    if not e:
        return False
    return e.get('army') == 'CS' or uid.startswith('CS.') or uid.startswith('cs-') or uid.startswith('default.confederate')


def cs_gaps(groups=None):
    out = []
    units = G1.all_units()
    for g, o in G1.load_gaps():
        if not (g.startswith('cs-') or g == 'army-hq'):
            continue
        if groups and g not in groups:
            continue
        us = [u for u in G1.gap_units(o) if is_cs_unit(u, units)]
        if g == 'army-hq' and not us:
            continue
        fl = []
        for f, kf, rx in G1.gap_field_regexes(o):
            fl.append((f, kf, re.compile(rx, re.I)))
        fs = os.environ.get('CS_FIELDSET')
        is_item = any(f in ITEM_FIELDS for f, _kf, _rx in fl)
        if fs == 'item' and not is_item or fs == 'fig' and is_item:
            continue
        out.append({'id': o['id'], 'group': g, 'units': us, 'fields': fl, 'gap': o})
    return out


def cs_all_gap_units(groups=None):
    units = G1.all_units()
    out = collections.OrderedDict()
    for g in cs_gaps(groups):
        for i in g['units']:
            if i in units:
                out.setdefault(i, units[i])
    return out, units


def cs_corps_tokens(uid, units):
    cur, seen = units.get(uid), 0
    while cur and cur.get('level') != 'corps' and seen < 8:
        cur = units.get(cur.get('parent'))
        seen += 1
    if not cur:
        return []
    nm = (cur.get('name') or '').lower()
    m = re.match(r'^([ivx]+) corps$', nm)
    if m and m.group(1) in ('i', 'ii', 'iii'):
        w = {'i': ('first', '1st', 'i', 'Longstreet'), 'ii': ('second', '2d', '2nd', 'ii', 'Ewell'), 'iii': ('third', '3d', '3rd', 'iii', 'A\\. P\\. Hill')}[m.group(1)]
        return [r'(?:%s)\s+(?:army\s+)?corps' % '|'.join(w[:4]), w[3] if m.group(1) != 'iii' else r'A\.\s?P\.\s?Hill']
    if 'cavalry' in nm or cur.get('unit_id') == 'cs-cav-div':
        return [r'cavalry\s+(?:corps|division|brigade)|Stuart']
    return []


def cs_context_tokens(uid, units, specs):
    """Words that make a surname the unit's: its corps and its corps commander, the commanders of its brigade, division and battalion, its own designation and those of its regiments."""
    toks = list(cs_corps_tokens(uid, units))
    e = units[uid]
    cur, k = e, 0
    while cur and k < 3:
        par = units.get(cur.get('parent'))
        if not par or par.get('level') in ('corps', 'army'):
            break
        for sn in G2.commander_surnames(par) + [x for x in re.findall(r"([A-Z][a-z]+)'s\s+battalion", par.get('name') or '')]:
            if sn.lower() not in G2.SURNAME_STOP and sn.lower() not in {n.lower() for n in G2.commander_surnames(e)}:
                toks.append(re.escape(sn))
        cur, k = par, k + 1
    for d in entry_designations(e):
        pass
    for t in e.get('search_terms') or []:
        n = RU.nt(t)
        if re.match(r'^\d+ ', n):
            toks.append(re.escape(t).replace('\\ ', r'\s+'))
    for cid, ce in units.items():
        if ce.get('parent') == uid and ce.get('level') in ('regiment', 'battalion', 'battery'):
            for t in (ce.get('search_terms') or [])[:2]:
                if re.match(r'^\d+ ', RU.nt(t)) or re.match(r'^[A-Z][a-z]+(?:-[a-z]+)? ', t):
                    toks.append(re.escape(t).replace('\\ ', r'\s+'))
    toks = [x for x in dict.fromkeys(toks) if x]
    return toks


def cs_context_regex(uid, units, specs):
    toks = cs_context_tokens(uid, units, specs)
    return re.compile('|'.join('(?:%s)' % x for x in toks), re.I) if toks else None


# ------------------------------------------------------------------------------------------------------------------------------
_BN_JOIN = re.compile(r'(?:infantry|cavalry|volunteers?|statetroops|sharpshooters)?(?:batt?al\w*|batt?a\w{1,4}on|batt?n|bn)', re.I)


class _BnAfter:
    """The word 'battalion' as the scans print it after a designation ('Battalion', 'BattaUon', 'Bat- talion', 'Bn.'): the text after the designation is read with its hyphens and blanks removed."""
    @staticmethod
    def match(text, e):
        seg = re.sub(r'[\s\-.,;:()]+', '', text[e:e + 44])
        return _BN_JOIN.match(seg)


_BN_AFTER = _BnAfter
_orig_classify = None


def cs_classify(sp, text, n, state, s, e):
    """The battalion test, then the arm tests of the engine."""
    if sp.get('kind') == 'reg':
        seg = text[s:e]
        is_bn = bool(re.search(r'batt?al|batt?n|\bbn\b', seg, re.I)) or bool(_BN_AFTER.match(text, e))
        if sp.get('bn') and not is_bn:
            return 'X1_ARM', 'a regiment of the number (the unit is a battalion)'
        if not sp.get('bn') and is_bn:
            return 'X1_ARM', 'a battalion of the number'
    return _orig_classify(sp, text, n, state, s, e)


# a label of a table whose figures the scan printed apart from it ('Andrews' battalion / Nelson's battalion / Jones' battalion / 2 / 6 / 1 / 6 / 35 / Carter's battalion / Total / 21 / 5 / 104'): no sentence holds a figure, the lines around the label are
# the cells of a table; the label is a statement of the figure fields (the row is read on the scan)
_CELL = re.compile(r"^[\s\d,.*?\-\u2014'\u2019|lI!:;()]{1,12}$")
_orig_scope_hits = None


def table_like(region):
    cells = sum(1 for ln in region.split('\n') if ln.strip() and _CELL.match(ln) and re.search(r'\d', ln))
    return cells >= 5


_NUMRUN = re.compile(r"(?:(?<![\w'\u2019.,])(?!1[89]\d\d\b)\d{1,5}(?![\w'\u2019])[\s\u2022\u00b7.,\u2014-]{1,3}){5,}")


def cs_scope_hits(region, s_rel, e_rel, f, kf, rx, kind):
    """The engine's scope of a figure or rank field, widened in three ways measured by reading the sets it set aside: (a) a label of a table whose cells the scan printed apart from it; (b) a mention followed within 60
    characters by a run of five figures (a row whose column words the scan lost); (c) a mention that is itself a short sentence ('Benning's brigade.'), a heading of the sentence that follows."""
    hits = _orig_scope_hits(region, s_rel, e_rel, f, kf, rx, kind)
    if hits or kind != 'inline' or f not in ('strength', 'casualties', 'horses', 'guns', 'commander', 'officer'):
        return hits
    if f in ('strength', 'casualties', 'horses', 'guns'):
        if table_like(region):
            return [(s_rel, 'table')]
        m = _NUMRUN.search(region, e_rel, e_rel + 150)
        if m and m.start() - e_rel <= 60:
            return [(s_rel, 'row')]
    sents = G2.sentences(region)
    k = next((i for i, (a, b) in enumerate(sents) if a <= s_rel < b), None)
    if k is not None and k + 1 < len(sents) and sents[k][1] - sents[k][0] <= 60:
        a, b = sents[k + 1]
        return [(a + p, w) for p, w in G2.stmt_hits(region[a:b], f, kf, rx, 'inline')]
    return hits


_PATCHED_ATTRS = ('GS2', 'doc_list', 'STATES', 'STATEKEYS', '_ALLSTATE', '_NUM', '_MID', 'MASTER', 'UNIT_LINE', 'scope_hits', 'own_segments', 'all_gap_units', 'us_gaps', 'unit_spec', 'corps_tokens', 'context_regex',
                  'classify_designation', 'OLD_SENTENCE', 'rule_text_short', '_AFTER_NAME')
_PATCHED_BOXES = ('EXTRA_PATTERNS', '_EXTRA_RX', 'WHOLE_DOC_OWN', 'POSITIONAL', 'FORMS', 'RULES')
_snapshot = None


def uninstall():
    """Give the shared engine its own tables back (the tests of the Confederate side run in the same process as those of the Union side)."""
    global _installed, _snapshot
    if not _installed or _snapshot is None:
        return
    for a, v in _snapshot[0].items():
        setattr(G2, a, v)
    for b, v in _snapshot[1].items():
        box = getattr(G2, b)
        box.clear()
        box.update(v)
    _snapshot = None
    _installed = False


def install():
    """Patch the tables of kit_gap_search2 for the Confederate groups (idempotent; uninstall() undoes it). Not done at import: a module that imports this one for its functions leaves the Union engine as it was."""
    global _installed, _orig_classify, _snapshot
    if _installed:
        return
    _snapshot = ({a: getattr(G2, a) for a in _PATCHED_ATTRS if hasattr(G2, a)}, {b: dict(getattr(G2, b)) for b in _PATCHED_BOXES})
    _installed = True
    G2.GS2 = GS2CS
    G2.doc_list = frozen_doc_list
    st = _states()
    G2.STATES = st
    G2.STATEKEYS = list(st)
    G2._ALLSTATE = '|'.join('(?P<s%d>%s)' % (i, '|'.join(v)) for i, (_k, v) in enumerate(st.items()))
    G2._NUM = r'(?:(?P<d>\d{1,3})\s?(?:st|nd|rd|th|d|\.)?|(?P<w>%s))' % G2.WORDRE
    G2._MID = r"(?:[\s,.]{0,3}(?:regiment|regt|reg|reg't|battalion|batt?n|bn)\.?)?[\s,.]{0,3}"
    G2.MASTER = re.compile(r'(?<![\w.])(?<!\d,)' + G2._NUM + G2._MID + r'(?:of\s+)?(?:' + G2._ALLSTATE + r')(?![a-z])', re.I)
    G2.UNIT_LINE = re.compile(r'\n[ \t]*(?:\d{1,3}\s?(?:st|nd|rd|th|d)\b|%s\b)[^\n]{0,70}?(?:%s)' % (G2.WORDRE, G2._ALLSTATE.replace('?P<s', '?:__').replace('(?:__', '(?:')), re.I)
    G2.EXTRA_PATTERNS.clear()
    G2.EXTRA_PATTERNS.update(EXTRA_CS)
    G2._EXTRA_RX.clear()
    G2._EXTRA_RX.update({u: re.compile('|'.join('(?:%s)' % x for x in v), re.I) for u, v in EXTRA_CS.items()})
    G2.WHOLE_DOC_OWN.clear()
    global _orig_scope_hits
    _orig_scope_hits = G2.scope_hits
    G2.scope_hits = cs_scope_hits
    global _orig_own
    _orig_own = G2.own_segments
    G2.own_segments = cs_own_segments
    G2.all_gap_units = cs_all_gap_units
    G2.us_gaps = cs_gaps
    G2.unit_spec = cs_unit_spec
    G2.corps_tokens = cs_corps_tokens
    G2.context_regex = cs_context_regex
    _orig_classify = G2.classify_designation
    G2.classify_designation = cs_classify
    # the Confederate sets of the engine: its phrase list for army-hq
    G2.OLD_SENTENCE = re.compile(r'\s*(?:All held texts \(\d+ files\) were searched[^\n]*$|Held texts searched in full for the names of the unit within 220 characters of a word of the field: no passage\.|(?:Searched in all held texts|Held texts searched in full)[^\n]*$)', re.S)
    for r in list(CS_RULES):
        G2.RULES[r + '_CS'] = G2.RULES[r] + ' [the Confederate gaps: measured on a sample of the Confederate population]'
    _orig_rts = G2.rule_text_short
    G2.rule_text_short = lambda r: _orig_rts(r[:-3] if r.endswith('_CS') else r)
    # a commander's name before a body word as the reports and their scans print it: "Crenshaw's (Virginia) battery", 'Woolfolk"s battery', 'Woolfolk s battery'
    G2._AFTER_NAME = re.compile(r"(?:['\u2019\"`\u00b4]s?|['\u2019\"`\u00b4])?[\s,]+(?:\(?[A-Za-z.]{1,12}\)?[\s,]+){0,2}?(brigade|brig|division|div|command|battery|section|guns|artillery|battalion)\b", re.I)
    G2.POSITIONAL.clear()
    G2.FORMS.clear()


def rename_search(path):
    """Give the rules of a search output the suffix _CS (the record keeps one entry per rule id: the Union lane's entries stay as they are)."""
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    for gid, c in d['counts'].items():
        for r in list(c):
            if r in CS_RULES:
                c[r + '_CS'] = c.pop(r)
    for r in list(d['rules']):
        if r in CS_RULES:
            d['rules'][r + '_CS'] = d['rules'].pop(r)
    d['renamed'] = True
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(d, f)


# ------------------------------------------------------------------------------------------------------------------------------
# apply: the engine's applier (G2.cmd_apply) with the rules of the Confederate population (suffix _CS), gap lines appended by the plan, ids assigned at the moment of the write
def _assign_ids(group, lines, new_lines):
    """The ids of the plan's new lines are placeholders 'NEW:<k>': they take the next free ids of the file as it stands now (another lane appends lines meanwhile); references inside the new lines follow."""
    used = [int(m.group(1)) for m in (re.match(r'^%s:(\d+)$' % re.escape(group), o.get('id') or '') for o in lines) if m]
    nxt = max(used or [0]) + 1
    mp = {}
    for o in new_lines:
        if re.match(r'^NEW:', o.get('id') or ''):
            mp[o['id']] = '%s:%04d' % (group, nxt)
            nxt += 1
    out = []
    for o in new_lines:
        o = json.loads(json.dumps(o))
        o['id'] = mp.get(o['id'], o['id'])
        for k in ('supersedes', 'source_id'):
            if isinstance(o.get(k), str) and o[k] in mp:
                o[k] = mp[o[k]]
        if isinstance(o.get('derived_from'), list):
            o['derived_from'] = [mp.get(x, x) for x in o['derived_from']]
        out.append(o)
    return out, mp


def cs_apply(plan_path, scratch_dir):
    import subprocess, gzip, time
    with open(plan_path, encoding='utf-8') as f:
        plan = json.load(f)
    group = plan['group']
    gpath = os.path.join(K.EV, group + '.jsonl')
    cards = G2.load_cards(plan['cards'])
    disp = {}
    with open(plan['disp'], encoding='utf-8') as f:
        for raw in f:
            o = json.loads(raw)
            disp[o['ck']] = o
    searches = [json.load(open(p, encoding='utf-8')) for p in plan['search']]
    with open(os.path.join(G2.GS2, searches[0]['scan']), 'rb') as f:
        smeta = pickle.load(f)['meta']
    cid, nfiles, nbytes = G2.corpus_id(smeta['docs'])
    corpus = {'id': cid, 'files': nfiles, 'bytes': nbytes}
    counts = collections.defaultdict(collections.Counter)
    for sd in searches:
        for gid, v in sd['counts'].items():
            for r, n in v.items():
                if r in G2.RULES and r not in plan.get('promoted_rules', ()):
                    counts[gid][r] += n
    x0 = json.load(open(plan['x0'], encoding='utf-8')) if plan.get('x0') else {'items': []}
    x0c = collections.Counter(i[0] for i in x0['items'])
    measured = json.load(open(plan['rules'], encoding='utf-8'))
    rule_totals = {}
    for sd in searches:
        for r, v in sd['rules'].items():
            rule_totals[r] = rule_totals.get(r, 0) + v['total']
    rule_totals['X0_FORM_CS'] = x0.get('total_population', len(x0['items']))
    for attempt in range(3):
        base_sha = G2._sha(gpath)
        with open(gpath, encoding='utf-8') as f:
            raw_lines = [x.rstrip('\n') for x in f if x.strip()]
        lines = [json.loads(x) for x in raw_lines]
        new_lines, note_prefix, patched, sub_nums = G2._renumber(plan, group, lines)
        idmap = {a['id']: b['id'] for a, b in zip(plan.get('new_lines', []), new_lines)}
        gap_new = [o for o in new_lines if o.get('type') == 'gap']
        lines_all = lines + gap_new
        raw_all = raw_lines + [None] * len(gap_new)
        changed = set()
        gaps_by_id = {o['id']: o for o in lines_all if o.get('type') == 'gap'}
        units = G1.all_units()
        P_gaps, P_pas, used_rules = {}, {}, set()
        removed = set()
        for gid in [idmap.get(x, x) for x in plan['gaps']]:
            g = gaps_by_id[gid]
            changed.add(gid)
            orig_units = G1.gap_units(g)
            drop = set(plan.get('drop_units', {}).get(gid, []))
            keep = [u for u in orig_units if u not in drop]
            if not keep:                                         # every unit of the gap now has a line: the gap line goes
                removed.add(gid)
                continue
            if g.get('unit_ids') is not None:
                g['unit_ids'] = keep
            else:
                g['unit_id'] = keep[0]
            fams = G2.us_gaps([group])
            spec = next((x for x in fams if x['id'] == gid), None)
            if spec is None:
                spec = {'id': gid, 'group': group, 'units': keep, 'fields': [(f, kf, re.compile(rx, re.I)) for f, kf, rx in G1.gap_field_regexes(g)], 'gap': g}
            cks = []
            for c in cards:
                if gid in c['gaps'] and c['uid'] in keep:
                    d = disp.get(c['ck'])
                    if d is None or d['v'] in ('S', 'T'):
                        raise SystemExit('card %s of %s has no final verdict (%s)' % (c['ck'], gid, d and d['v']))
                    cks.append(c['ck'])
                    P_pas[c['ck']] = {'source': c['rel'], 'offset': c['s'], 'unit_id': c['uid'], 'verdict': G2.VERDICT_CODE[d['v']], 'reason': d.get('r') or ''}
            sa = {r: n for r, n in counts.get(gid, {}).items() if n}
            if x0c.get(gid):
                sa['X0_FORM_CS'] = x0c[gid]
            used_rules |= set(sa)
            P_gaps[gid] = {'sig': None, 'candidates': len(cks) + sum(sa.values()), 'read': len(cks), 'set_aside': sa, 'passages': sorted(cks), 'units_searched': orig_units, 'units_with_a_line': sorted(drop)}
            g['scope'] = {'index': cid, 'sources': 'all held texts (%d files, %s bytes)' % (nfiles, format(nbytes, ',')), 'sig': G1.gap_sig(g), 'unit_terms': sorted({t for u in keep for t in G1.unit_term_list(units.get(u) or {}, units)}),
                          'field_terms': G1.field_regex(g), 'passages': len(cks) + sum(sa.values()), 'parent_level': 0,
                          'precision': {'engine': G2.ENGINE, 'index': cid, 'sig': G2.gap_sig2(g, cid), 'candidates': len(cks) + sum(sa.values()), 'read': len(cks), 'set_aside': sa}}
            P_gaps[gid]['sig'] = g['scope']['precision']['sig']
            g['note'] = G2.gap_note(g.get('note'), g, P_gaps[gid], P_pas, {r: G2._rule_entry(r, measured[r], rule_totals.get(r, 0)) for r in set(sa) if r in measured}, corpus, note_prefix.get(gid))
            import kit_gap_recall_check as RC          # the recall of the search for the field of the gap: scope.recall and the sentence of the note
            RC.stamp(g)
            if plan.get('late_texts'):
                g['note'] = g['note'].replace('Held texts searched in full (%d files)' % nfiles, 'Held texts searched in full (%d files; the %d texts held later were read as well)' % (nfiles, plan['late_texts']), 1)
        for gid, units_out in plan.get('drop_only', {}).items():
            g = gaps_by_id[gid]
            if isinstance((g.get('scope') or {}).get('precision'), dict):
                raise SystemExit('drop_only is for gaps without a precision record: %s' % gid)
            keep = [u for u in G1.gap_units(g) if u not in set(units_out)]
            if not keep:
                raise SystemExit('drop_only would empty %s' % gid)
            if g.get('unit_ids') is not None:
                g['unit_ids'] = keep
            else:
                g['unit_id'] = keep[0]
            units_ = G1.all_units()
            g['scope']['unit_terms'] = sorted({t for u in keep for t in G1.unit_term_list(units_.get(u) or {}, units_)})
            g['scope']['sig'] = G1.gap_sig(g)
            if plan.get('note_append', {}).get(gid):
                g['note'] = (g.get('note') or '').rstrip() + ' ' + sub_nums(plan['note_append'][gid])
            changed.add(gid)
        for o in lines_all:
            if o.get('id') in patched:
                pt = dict(patched[o['id']])
                for fld, pairs in pt.pop('__replace__', {}).items():
                    for a, b in pairs:
                        if a not in (o.get(fld) or ''):
                            raise SystemExit('patch of %s: the text to replace is not in %s: %r' % (o['id'], fld, a[:80]))
                        o[fld] = o[fld].replace(a, b, 1)
                for fld, add in pt.pop('__append__', {}).items():
                    o[fld] = (o.get(fld) or '').rstrip() + ' ' + add
                o.update(pt)
                changed.add(o['id'])
        out_lines = []
        for o, raw in zip(lines_all, raw_all):
            if o.get('id') in removed:
                continue
            if raw is None or o.get('id') in changed:
                out_lines.append(json.dumps(o, ensure_ascii=False, separators=(',', ':')))
            else:
                out_lines.append(raw)
        out_lines += [json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in new_lines if o.get('type') != 'gap']
        data = ''.join(x + '\n' for x in out_lines).encode('utf-8')
        scratch = os.path.join(scratch_dir, group + '.jsonl')
        with open(scratch, 'wb') as f:
            f.write(data)
        rec_path = G2.RECORD
        with gzip.open(rec_path, 'rt', encoding='utf-8') as f:
            rec = json.load(f)
        rec_sha = G2._sha(rec_path)
        P = rec.setdefault('precision', {'engine': G2.ENGINE, 'rules': {}, 'passages': {}, 'gaps': {}})
        if P.get('corpus') and P['corpus'].get('id') != cid:
            raise SystemExit('the record holds corpus %s, the search ran over %s' % (P['corpus'].get('id'), cid))
        P['engine'], P['corpus'] = G2.ENGINE, corpus
        for r in used_rules:
            if r in measured:
                P['rules'][r] = G2._rule_entry(r, measured[r], rule_totals.get(r, 0))
        P['passages'].update(P_pas)
        P['gaps'].update(P_gaps)
        rec_scratch = os.path.join(scratch_dir, 'record.json.gz')
        with gzip.GzipFile(rec_scratch, 'wb', mtime=0) as fb:
            fb.write((json.dumps(rec, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n').encode('utf-8'))
        env = dict(os.environ, KIT_GAP_RECORD=rec_scratch)
        ok = True
        for extra in (['--coverage', '--require-complete'], ['--strict']):
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'kit_evidence_check.py'), group, '--file', scratch] + extra, env=env, capture_output=True, text=True)
            print(group, extra, 'exit', r.returncode)
            if r.returncode != 0 and extra == ['--strict']:
                rb = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'kit_evidence_check.py'), group, '--file', gpath, '--strict'], capture_output=True, text=True)
                base = G2.error_keys(rb.stdout)
                mine = G2.error_keys(r.stdout)
                new_errors = sorted(mine - base)
                if not new_errors and mine:
                    print(group, 'strict: %d error(s) stand that are not of this change (%s)' % (len(mine), ', '.join('%s %s' % k for k in sorted(mine))))
                    continue
                print('\n'.join('  new error %s %s' % k for k in new_errors) or r.stdout[-3000:], r.stderr[-1500:])
                ok = False
            elif r.returncode != 0:
                print(r.stdout[-3000:], r.stderr[-1500:])
                ok = False
        if not ok or plan.get('dry'):
            return 1 if not ok else 0
        done_g = G2._write_atomic(gpath, data, base_sha)
        with open(rec_scratch, 'rb') as f:
            rdata = f.read()
        done_r = G2._write_atomic(rec_path, rdata, rec_sha)
        if done_g and done_r:
            print('applied', group, 'gaps', len(plan['gaps']), 'new lines', len(new_lines), [o['id'] for o in new_lines])
            return 0
        print('a file changed meanwhile; applying again on the new content', done_g, done_r)
    return 2



# ------------------------------------------------------------------------------------------------------------------------------
# the bodies no designation names (the Confederate defaults of army-hq and the medical staff): found by the phrase that names them; the scope of a phrase is its paragraph (the item rule of the engine)
def phrase_one_cs(args):
    rel, kind, gapids = args
    text = G2.read_doc(rel, kind)
    gaps = {g['id']: g for g in cs_gaps(['army-hq']) if g['id'] in gapids}
    gaps_of = collections.defaultdict(list)
    for g in gaps.values():
        for u in g['units']:
            gaps_of[u].append(g)
    cards, counts = {}, collections.Counter()
    elig = collections.defaultdict(list)
    for m in G2._PHRASE_RX.finditer(text):
        uid = next(G2._PHRASE_IDS[i] for i in range(len(G2._PHRASE_IDS)) if m.group('p%d' % i))
        s, e = m.start(), m.end()
        if not gaps_of.get(uid):
            continue
        kd, lo, hi = G2.region_of(text, s, e, 'inline')
        region = text[lo:hi]
        key0 = G2.card_key(text, s, e)
        for g in gaps_of[uid]:
            hits = []
            for f, kf, rx in g['fields']:
                hits += G2.scope_hits(region, s - lo, e - lo, f, kf, rx, kd)
            if not hits:
                if any(rx.search(region) for _f, _kf, rx in g['fields']):
                    counts[(g['id'], G2.x2_rule(g))] += 1
                    elig[G2.x2_rule(g)].append((g['id'], uid, rel, s, e, 'phrase'))
                continue
            counts[(g['id'], 'candidate')] += 1
            c = cards.setdefault((uid, key0), {'uid': uid, 'rel': rel, 's': s, 'e': e, 'kind': 'phrase', 'lo': lo, 'hi': hi, 'form': m.group().lower()[:30], 'gaps': {}})
            c['gaps'][g['id']] = sorted(set((lo + p, w.lower()) for p, w in hits))[:12]
    return rel, list(cards.values()), dict(counts), dict(elig)


def cmd_phrases_cs(out_path, procs=4, seed=20261221):
    from multiprocessing import Pool
    import time
    gaps = [g['id'] for g in cs_gaps(['army-hq']) if g['id'].split(':')[1] >= '0047']
    docs = G2.doc_list()
    items = [(d[0], d[1], gaps) for d in docs]
    cards, counts = [], collections.Counter()
    res = {r: G2.Reservoir(G2.RESERVOIR_K, seed + i) for i, r in enumerate(('X2_SCOPE', 'X2_ITEM'))}
    t0 = time.time()
    with Pool(procs) as pool:
        for k, (rel, cs, cn, el) in enumerate(pool.imap_unordered(phrase_one_cs, items, chunksize=1)):
            cards += cs
            for key, v in cn.items():
                counts[key] += v
            for r, its in el.items():
                for it in its:
                    res[r].add(it)
            if k % 400 == 0:
                print('phrases %d/%d %.0fs cards %d' % (k, len(items), time.time() - t0, len(cards)), flush=True)
    seen, uniq = set(), []
    for c in cards:
        k = (c['uid'], c['rel'], c['s'])
        if k not in seen:
            seen.add(k)
            uniq.append(c)
    cnt = collections.defaultdict(dict)
    for (gid, r), v in counts.items():
        cnt[gid][r] = v
    out = {'engine': G2.ENGINE, 'scan': 'scan-v2.pkl', 'seed': seed, 'counts': dict(cnt), 'rules': {r: {'total': res[r].n, 'sample': res[r].items} for r in res}, 'cards': uniq, 'phrases': True}
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f)
    print('phrases done %.0fs: %d cards; set aside %s' % (time.time() - t0, len(uniq), {r: res[r].n for r in res}))


# ------------------------------------------------------------------------------------------------------------------------------
# the unit's own sections in Clark's Histories of the several regiments and battalions from North Carolina (volumes 1 to 4 held): a regiment's section is headed 'TWENTY-SIXTH REGIMENT.' and never names the state
CLARK_VOLUMES = ['tmp/kit-cs-rodes/lib/cu31924092908536_djvu.txt', 'tmp/kit-cs-rodes/lib/cu31924092908544_djvu.txt', 'tmp/kit-cs-rodes/lib/cu31924092908551_djvu.txt', 'tmp/kit-cs-rodes/lib/cu31924092908569_djvu.txt']
NC_CAV_TROOPS = {'cs-cav-hampton-1nc': 9, 'cs-cav-chambliss-2nc': 19, 'CS.CAV.4NC': 59, 'CS.CAV.5NC': 63}          # the cavalry regiments of North Carolina are printed in Clark under their number among the troops of the state (the 9th is the 1st Cavalry)
NC_CAV_TROOPS.update({_ROSTER_ALIAS[_k]: _v for _k, _v in list(NC_CAV_TROOPS.items()) if _k in _ROSTER_ALIAS})      # the roster ids of the same regiments (DEC-RECON-ROSTER-1)
_ORDS = ['', 'FIRST', 'SECOND', 'THIRD', 'FOURTH', 'FIFTH', 'SIXTH', 'SEVENTH', 'EIGHTH', 'NINTH', 'TENTH', 'ELEVENTH', 'TWELFTH', 'THIRTEENTH', 'FOURTEENTH', 'FIFTEENTH', 'SIXTEENTH', 'SEVENTEENTH', 'EIGHTEENTH', 'NINETEENTH']
_TENSO = {20: 'TWENTIETH', 30: 'THIRTIETH', 40: 'FORTIETH', 50: 'FIFTIETH', 60: 'SIXTIETH', 70: 'SEVENTIETH'}
_TENSC = {2: 'TWENTY', 3: 'THIRTY', 4: 'FORTY', 5: 'FIFTY', 6: 'SIXTY', 7: 'SEVENTY'}
_CLARK_CACHE = {}


def _ordw(n):
    return _ORDS[n] if n < 20 else (_TENSO[n] if n in _TENSO else _TENSC[n // 10] + '-' + _ORDS[n % 10])


def clark_segments():
    """{ordinal: [(rel, start, end, label)]} of the regiment sections of the four held volumes: a heading line 'XXXX REGIMENT.' (the letters read to the nearest ordinal) opens the section of that ordinal; running heads that repeat it
    do not end it; the next ordinal ends it. Volume 5 is read for the regiments 70 to 75 only (its battalions are not sectioned here)."""
    if _CLARK_CACHE:
        return _CLARK_CACHE['segs']
    import difflib
    words = {n: _ordw(n).replace('-', '') for n in range(1, 80)}
    head = re.compile(r'^[ \t]*([A-Z][A-Za-z\- ]{3,34}?)[ \t]+[A-Z]?[A-Z]?EGIMENT[.,]?[ \t]*$', re.M)
    segs = collections.defaultdict(list)
    for rel in CLARK_VOLUMES:
        if not os.path.isfile(os.path.join(ROOT, rel)):
            continue
        t = G2.read_doc(rel)
        out, cur = [], 0
        for m in head.finditer(t):
            h = re.sub(r'\s+', '', m.group(1).upper()).replace('-', '')
            best, bn = 0, None
            for n, w in words.items():
                r = difflib.SequenceMatcher(None, h, w).ratio()
                if r > best:
                    best, bn = r, n
            if best < 0.82 or bn == cur:
                continue
            if cur == 0 or 0 < bn - cur <= 6:
                out.append((m.start(), bn))
                cur = bn
        for i, (st, n) in enumerate(out):
            en = out[i + 1][0] if i + 1 < len(out) else len(t)
            if n >= 76:
                continue
            segs[n].append((rel, st, en, 'clark%d' % n))
    _CLARK_CACHE['segs'] = dict(segs)
    return _CLARK_CACHE['segs']


_orig_own = None


def cs_own_segments(uid, units, specs):
    if os.environ.get('CS_NOOWN') == '1':          # the run over the texts held later: their own sections are those of the main run
        return []
    out = list(_orig_own(uid, units, specs))
    sp = specs.get(uid) or {}
    n = NC_CAV_TROOPS.get(uid)
    if n is None and sp.get('kind') == 'reg' and not sp.get('bn') and sp.get('want') == 'inf':
        n = next((d[0] for d in sp.get('desig', []) if d[1] == 'north carolina'), None)
    if n is not None:
        out += clark_segments().get(n, [])
    return out



if __name__ == '__main__':
    install()
    if len(sys.argv) > 1 and sys.argv[1] == 'phrases':
        cmd_phrases_cs(sys.argv[2])
        sys.exit(0)
    if len(sys.argv) > 1 and sys.argv[1] == 'apply':
        sys.exit(cs_apply(sys.argv[2], sys.argv[3]))
    sys.exit(G2.main(sys.argv[1:]))
