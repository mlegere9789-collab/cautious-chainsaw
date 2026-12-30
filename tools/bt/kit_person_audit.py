"""Audit of the person-field gaps of the kit evidence groups (commander, officer): a search with NO exclusion by scope.

Background: the rule X2_SCOPE (and its Confederate and 2nd Corps forms) sets a mention aside when the sentence or row that governs it holds no statement of the field. It is a measured rule for the figure
fields; for a commander, a name or a rank it is invalid: the commander of a regiment stands in a table row in the clause after the regiment, or in the next paragraph (the cs-cav lane: 2 of 12 mentions set
aside stated the commander; the hood-to-mclaws lane: both commander gaps it searched were wrong). This module finds, for each person-field gap, EVERY mention of the unit in every held text that has a
word of the field in its passage (250 characters before the mention, 450 after), without any set-aside rule, and writes the passages for reading. Rules that set mentions aside afterwards (a class of
mentions measured by reading a seeded sample of at least 400 of that class restricted to person-field gaps) are applied by `classify` / `sample` and recorded with their own rule ids.

    python3 -I tools/bt/kit_person_audit.py scan  [--gap ID ...] [--procs N]   one pass over the held texts: tmp/person-audit/scan-<gap>.json.gz
    python3 -I tools/bt/kit_person_audit.py show  --gap ID [--from N --to M] [--width W]   one line per card: the mention, 75 characters either side, the persons named within 130 characters
    python3 -I tools/bt/kit_person_audit.py sample --gap ID --rule quiet|noname [--n 400 --seed S]   the seeded sample of the mentions a person-field rule would set aside (read them against the text)

The gaps audited (SPECS): cs-art-3c:0108 (Crenshaw), cs-mclaws:0151, us-2c-1d:0264 and :0459, us-2c-2d3d:0517, us-6c:0263, us-1c:0682 (the officer gaps).
"""
import argparse, gzip, hashlib, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_gap_search2 as G2

ROOT = G2.ROOT
OUT = os.path.join(ROOT, 'tmp', 'person-audit')
BACK, FWD = 250, 450

PERSON = (r"(?:command\w*|\bcol\b|colonel|\bmaj\b|major|\bcapt\b|captain|\blieut\w*|\blt\b|\bgen\b|general|\bbrig\w*|succe\w+|assum\w+|devolv\w+|in charge|officer\w*|surgeon|adjutant|chaplain|"
          r"\bcol\.|\bgen\.|\bcapt\.|\bmaj\.)")
PERSON_RX = re.compile(PERSON, re.I)


def num_rx(n):
    """Every printed form of an ordinal: 13th, 13 th, 13, Thirteenth, with the OCR slips l/I for 1 and O for 0."""
    d = str(n).replace('1', '[1lI]').replace('0', '[0O]')
    words = ['[\\s-]+'.join(w.split()) for w in G2.ordwords(n)]
    return r'(?:(?<![\w.])%s(?:\s?(?:st|nd|rd|th|d|\.))?|(?<![\w])(?:%s))' % (d, '|'.join(words))


STATE = {
    'ms': r'(?:Mississippi|Miss\.?)', 'ga': r'(?:Georgia|Ga\.?)', 'ny': r'(?:New\s+York|N\.\s?Y\.?)', 'pa': r'(?:Pennsylvania|Penn\.?|Penna\.?|Pa\.?|P\.\s?V\.?)', 'ma': r'(?:Massachusetts|Mass\.?)',
    'in': r'(?:Indiana|Ind\.?)', 'wi': r'(?:Wisconsin|Wis\.?)', 'vt': r'(?:Vermont|Vt\.?)', 'de': r'(?:Delaware|Del\.?)', 'ct': r'(?:Connecticut|Conn\.?)', 'wv': r'(?:West\s+Virginia|W\.?\s?Va\.?)',
}


def desig(n, st):
    return r'%s[\s,.]{0,3}(?:regiment|regt|reg|reg\'t)?\.?[\s,.]{0,3}(?:of\s+)?%s(?![a-z])' % (num_rx(n), STATE[st])


def alt(*xs):
    return '(?:' + '|'.join(xs) + ')'


def D(n, st):
    """A designation: (number, state key)."""
    return (n, st)


LIT = 'lit'
SPECS = {
    'cs-art-3c:0108': {'group': 'cs-art-3c', 'units': ['CS.ART.Crenshaw', 'cs-3c-res-art-pegram-crenshaw'], 'lit': [r'Cren\s?-?\s?shaw'], 'des': [], 'field': 'commander'},
    'cs-mclaws:0151': {'group': 'cs-mclaws', 'units': ['cs-1c-mclaws-barksdale-13ms', 'cs-1c-mclaws-barksdale-17ms', 'cs-1c-mclaws-barksdale-18ms', 'cs-1c-mclaws-barksdale-21ms',
                                                       'cs-1c-mclaws-wofford-16ga', 'cs-1c-mclaws-wofford-18ga', 'cs-1c-mclaws-semmes-51ga'], 'field': 'commander', 'lit': [],
                       'des': [D(13, 'ms'), D(17, 'ms'), D(18, 'ms'), D(21, 'ms'), D(16, 'ga'), D(18, 'ga'), D(51, 'ga')]},
    'us-2c-1d:0264': {'group': 'us-2c-1d', 'units': ['us-2c-1d', 'us-2c-1d-zook', 'us-2c-1d-brooke-2de', 'us-2c-1d-cross-148pa'], 'field': 'commander',
                      'lit': [r'Zook', r'Caldwell', r'One\s+hundred\s+and\s+forty-eighth\s+Pennsylvania', r'(?:2d|2nd|Second)\s+Delaware'], 'des': [D(148, 'pa')]},
    'us-2c-1d:0459': {'group': 'us-2c-1d', 'units': ['us-2c-1d', 'us-2c-1d-zook', 'us-2c-1d-brooke-2de'], 'field': 'commander', 'lit': [r'Zook', r'Caldwell', r'(?:2d|2nd|Second)\s+Delaware'], 'des': []},
    'us-2c-2d3d:0517': {'group': 'us-2c-2d3d', 'units': ['us-2c-3d-smyth-108ny', 'us-2c-3d-smyth-14ct', 'us-2c-3d-willard-39ny', 'us-2c-3d-carroll-7wv'], 'field': 'commander',
                        'lit': [r'One\s+hundred\s+and\s+eighth\s+New\s+York', r'Thirty-ninth\s+New\s+York', r'Fourteenth\s+Connecticut', r'Seventh\s+West\s+Virginia'],
                        'des': [D(108, 'ny'), D(14, 'ct'), D(39, 'ny'), D(7, 'wv')]},
    'us-6c:0263': {'group': 'us-6c', 'units': ['us-6c-2d-1brig'], 'field': 'commander', 'des': [], 'lit': [
        r'(?:First|1st|1\s?st|Ist)\s+Brigade[,.;:\s]+(?:of\s+(?:the\s+)?)?(?:Second|2d|2nd|2\s?d)\s+Division[,.;:\s]+(?:of\s+(?:the\s+)?)?(?:Sixth|6th|VI)\b',
        r'(?:Second|2d|2nd)\s+Division[,.;:\s]+(?:of\s+(?:the\s+)?)?(?:Sixth|6th|VI)\s+(?:Army\s+)?Corps[,.;:\s]+(?:the\s+)?(?:First|1st)\s+Brigade',
        r'Howe.s\s+(?:second\s+)?division.{0,200}?(?:First|1st)\s+Brigade',
        r'(?:First|1st)\s+Brigade.{0,200}?Howe.s\s+(?:second\s+)?division']},
    'us-1c:0682': {'group': 'us-1c', 'units': ['us-1c-1d-cutler-7in', 'us-1c-1d-cutler-84ny', 'us-1c-1d-cutler-95ny', 'us-1c-2d-paul-13ma', 'us-1c-2d-paul-94ny', 'us-1c-2d-paul-104ny', 'us-1c-2d-baxter-11pa',
                                           'us-1c-2d-baxter-90pa', 'us-1c-3d-biddle-121pa', 'us-1c-1d-meredith-7wi', 'us-1c-3d-stannard-16vt'], 'field': 'officer', 'lit': [],
                   'des': [D(7, 'in'), D(84, 'ny'), D(95, 'ny'), D(13, 'ma'), D(94, 'ny'), D(104, 'ny'), D(11, 'pa'), D(90, 'pa'), D(121, 'pa'), D(7, 'wi'), D(16, 'vt')]},
}

_CACHE = {}


def compiled(gid):
    """([literal regexes], {state key: (state regex, [(n, number regex ending the left window)])})."""
    if gid in _CACHE:
        return _CACHE[gid]
    sp = SPECS[gid]
    lits = [re.compile(x, re.I) for x in sp['lit']]
    by = {}
    for n, st in sp['des']:
        srx, lst = by.setdefault(st, (re.compile(STATE[st] + r'(?![a-z])', re.I), []))
        lst.append((n, re.compile(num_rx(n) + r'[\s,.]{0,3}(?:regiment|regt|reg|reg\'t)?\.?[\s,.]{0,3}(?:of\s+)?$', re.I)))
    _CACHE[gid] = (lits, by)
    return _CACHE[gid]


def mentions(gid, text):
    lits, by = compiled(gid)
    out = []
    for rx in lits:
        for m in rx.finditer(text):
            out.append((m.start(), m.end()))
    for st, (srx, lst) in by.items():
        for m in srx.finditer(text):
            lo = max(0, m.start() - 70)
            left = text[lo:m.start()]
            for n, nrx in lst:
                mm = nrx.search(left)
                if mm:
                    out.append((lo + mm.start(), m.end()))
                    break
    return sorted(set(out))


def scan_doc(args):
    rel, kind, ids = args
    text = G2.read_doc(rel, kind)
    out = {}
    for gid in ids:
        rows = []
        for s, e in mentions(gid, text):
            lo, hi = max(0, s - BACK), min(len(text), e + FWD)
            ps = text[lo:hi]
            if not PERSON_RX.search(ps):
                continue
            rows.append((s, e, ps, lo, G2.card_key(text, s, e)))
        out[gid] = rows
    return rel, out


def cmd_scan(gids, procs=3):
    import multiprocessing as mp
    docs = G2.doc_list()
    cid = G2.corpus_id(docs)
    print('corpus', cid, flush=True)
    jobs = [(rel, kind, gids) for rel, kind, copies in docs]
    res = {g: {} for g in gids}
    t0 = time.time()
    with mp.Pool(procs) as pool:
        for i, (rel, out) in enumerate(pool.imap_unordered(scan_doc, jobs, chunksize=4)):
            for g, rows in out.items():
                if rows:
                    res[g][rel] = rows
            if i % 100 == 0:
                print(i, len(jobs), round(time.time() - t0), flush=True)
    os.makedirs(OUT, exist_ok=True)
    for g in gids:
        n = sum(len(v) for v in res[g].values())
        keys = {r[4] for v in res[g].values() for r in v}
        print(g, 'mentions with a word of the field:', n, 'groups of copies (card keys):', len(keys), 'texts:', len(res[g]))
        with gzip.open(os.path.join(OUT, 'scan-%s.json.gz' % g.replace(':', '_')), 'wt', encoding='utf-8') as f:
            json.dump({'corpus': list(cid), 'gap': g, 'docs': res[g]}, f)


def load(gid):
    with gzip.open(os.path.join(OUT, 'scan-%s.json.gz' % gid.replace(':', '_')), 'rt', encoding='utf-8') as f:
        return json.load(f)


def cards(gid):
    """[(ck, rel, s, e, passage, lo, [rels of the copies])] of the groups of copies of a gap, in text and offset order."""
    d = load(gid)
    seen, out = {}, []
    for rel in sorted(d['docs']):
        for s, e, ps, lo, ck in d['docs'][rel]:
            if ck in seen:
                seen[ck][6].append(rel)
                continue
            rec = [ck, rel, s, e, ps, lo, [rel]]
            seen[ck] = rec
            out.append(rec)
    return out


def squash(x):
    return re.sub(r'\s+', ' ', x)


def view(c, width=150):
    ck, rel, s, e, ps, lo, rels = c
    a, b = s - lo, e - lo
    return '%s|%s|%d: %s<<%s>>%s' % (ck[:6], os.path.basename(rel)[:22], s, squash(ps[max(0, a - width):a]), squash(ps[a:b]), squash(ps[b:b + width]))


RANK_W = r"(?:Lieut(?:enant)?\.?[\s-]*(?:Col(?:onel)?\.?)?|Ldeut\.?|Lt\.?[\s-]*(?:Col\.?)?|Col(?:onel)?\.?|Maj(?:or)?\.?|Capt(?:ain)?\.?|Brig(?:adier)?\.?[\s-]*(?:Gen(?:eral)?\.?)?|Gen(?:eral)?\.?|Adjt\.?|Adjutant|Surg(?:eon)?\.?|Chaplain|Sergt?\.?)"
NAME_W = r"(?:[A-Z][A-Za-z'’\-]*\.?\s+){0,3}[A-Z][a-z][A-Za-z'’\-]{1,}"
RN_RX = re.compile(r"\b(%s)\s+(%s)" % (RANK_W, NAME_W))
RN_AFTER = re.compile(r"\b(%s),?\s+(?:(?:of|in|commanding|commanded)\s+)?(?:the\s+)?(?:%s)" % (r"[A-Z][a-z][A-Za-z'’\-]{2,}", RANK_W[:-0] if False else r"(?:Lieut(?:enant)?\.?[\s-]*(?:Col(?:onel)?\.?)?|Col(?:onel)?\.?|Maj(?:or)?\.?|Capt(?:ain)?\.?|Gen(?:eral)?\.?|colonel|major|captain|lieutenant)"))
STOP = {'Infantry', 'Regiment', 'Volunteers', 'Battery', 'Brigade', 'Division', 'Corps', 'Cavalry', 'Artillery', 'Army', 'Company', 'The', 'In', 'And', 'Of', 'Second', 'First', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth', 'Commanding', 'Pennsylvania', 'Delaware', 'Massachusetts', 'Mississippi', 'Georgia', 'New', 'Virginia', 'West', 'Connecticut', 'Wisconsin', 'Indiana', 'Vermont', 'Union', 'Confederate', 'Gettysburg'}


def persons(text, a, b):
    """[(rank, surname-with-initials)] named in text[a:b]: rank before a name, and 'Surname, colonel' after."""
    seg = text[a:b]
    out = []
    for m in RN_RX.finditer(seg):
        toks = squash(m.group(2)).strip(' .').split()
        while toks and toks[-1].strip('.') in STOP:               # 'Col. Paul Frank. The 57th': the sentence's first word is not part of the name
            toks.pop()
        if not toks or not re.search(r'[a-z]', toks[-1]):
            continue
        nm = ' '.join(toks).strip(' .')
        out.append((squash(m.group(1)).strip(' .').lower(), nm, a + m.start()))
    for m in RN_AFTER.finditer(seg):
        nm = m.group(1)
        if nm in STOP:
            continue
        out.append(('after', nm, a + m.start()))
    return out


SUCC_RX = re.compile(r"assum\w+|took\s+command|taken\s+command|take\s+command|succe\w+|devolv\w+|in\s+command|temporar\w+|ranking\s+officer|relieved|turned\s+over|resum\w+|assigned\s+to|senior\s+officer|command\s+of|commanded|commanding|in\s+charge|fell|killed|wounded|disabled|absent|sick|leave", re.I)


def near_persons(c, w):
    ck, rel, s, e, ps, lo, rels = c
    a = max(0, s - lo - w)
    b = e - lo + w
    return persons(ps, a, b)


def near_text(c, w):
    ck, rel, s, e, ps, lo, rels = c
    a = max(0, s - lo - w)
    b = e - lo + w
    return ps[a:b]


SUCC2_RX = re.compile(r"assum\w+|took\s+command|taken\s+command|take\s+command|succe\w+|devolv\w+|ranking\s+officer|temporar\w+|relieved|turned\s+over|resum\w+|assigned\s+to\s+(?:the\s+)?command|senior\s+officer|in\s+command\s+of|command\s+of\s+the\s+(?:division|brigade|regiment|corps)|left\s+in\s+(?:charge|command)|put\s+in\s+command|ordered\s+to\s+command", re.I)


def classify(c, w_near=60, w_far=130, w_succ=300, exclude=None):
    """The class of a card for a person field: 'D' (a rank-and-name pair within w_near characters of the mention), 'S' (a succession word within w_succ and a pair within w_far), 'F' (a pair only between w_near and w_far),
    'N' (no pair within w_far). `exclude`: surnames that are the mention itself (a surname-only unit) and do not count as a person near the mention."""
    def pp(w):
        return [(r, n, p) for r, n, p in near_persons(c, w) if not (exclude and any(x in n.lower() for x in exclude))]
    if pp(w_near):
        return 'D'
    if pp(w_far):
        return 'S' if SUCC2_RX.search(near_text(c, w_succ)) else 'F'
    return 'N'


def pview(c, w=75):
    """One line for reading: the mention with w characters either side, and the persons named within 130 characters."""
    ck, rel, s, e, ps, lo, rels = c
    a, b = s - lo, e - lo
    pers = '; '.join('%s %s' % (r, n) for r, n, p in near_persons(c, 130))
    return '%s|%s| %s<<%s>>%s || %s' % (ck[:5], os.path.basename(rel)[:12], squash(ps[max(0, a - w):a]), squash(ps[a:b]), squash(ps[b:b + w]), pers[:110])


def cmd_show(gid, lo, hi, width):
    for i, c in enumerate(cards(gid)[lo:hi], lo):
        print(i, pview(c, width))


def cmd_sample(gid, rule, n, seed):
    """The seeded sample of the mentions a rule would set aside (for reading): rule is 'quiet' (no succession word within 300 characters), 'noname' (no rank-and-name pair within 130 characters)."""
    import random
    cs = cards(gid)
    if rule == 'noname':
        pool = [i for i, c in enumerate(cs) if classify(c) == 'N']
    elif rule == 'quiet':
        pool = [i for i, c in enumerate(cs) if not SUCC2_RX.search(near_text(c, 300))]
    else:
        raise SystemExit('rules: noname, quiet')
    rnd = random.Random(seed)
    for i in rnd.sample(pool, min(n, len(pool))):
        print(i, pview(cs[i], 60))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cmd', choices=('scan', 'show', 'sample'))
    ap.add_argument('--gap', action='append')
    ap.add_argument('--procs', type=int, default=3)
    ap.add_argument('--from', dest='lo', type=int, default=0)
    ap.add_argument('--to', dest='hi', type=int, default=50)
    ap.add_argument('--width', type=int, default=75)
    ap.add_argument('--rule', default='quiet')
    ap.add_argument('--n', type=int, default=400)
    ap.add_argument('--seed', type=int, default=20261220)
    a = ap.parse_args()
    if a.cmd == 'scan':
        cmd_scan(a.gap or list(SPECS), a.procs)
    elif a.cmd == 'show':
        cmd_show(a.gap[0], a.lo, a.hi, a.width)
    else:
        cmd_sample(a.gap[0], a.rule, a.n, a.seed)
