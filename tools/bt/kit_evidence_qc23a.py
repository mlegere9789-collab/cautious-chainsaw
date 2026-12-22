"""QC-23 mechanical rules of the kit evidence checker, part A: notes, pages, scope, conflict keys and note families (hooked in kit_evidence_check.py beside the QC-13 to QC-22 rules, under --strict).

QC 23 read 300 lines independently (two readers): main sample 5.0% (15 of 300), changed lines 5.3% (8 of 150), image-read 0% (0 of 60); target 2%. The note-class families of the confirmed lines were probed over the
whole population of the 26 groups, read, fixed and turned into the rules below (all ERROR, in RULE_CODES so that a line can carry a reasoned waiver). Measured on the groups as they stood at the QC-23 snapshot
(QC-SWEEP-4-LOG.md, 'QC-23 fixes, part A') and after the fixes:

    NOTE_BRIGADE_ARRIVAL       a note that gives the arrival of 'the division' (or of 'the unit') from the reports of the head of the division (Humphreys R158 p. 531 'bivouacking at 1 a. m. on July 2', Carr R160 p. 543
                               '1.30 a. m.', Brewster R169 p. 558 'about midnight') for a unit of the Third Brigade (Burling), which was left at Emmitsburg on 1 July and joined the division at 9 a. m. on 2 July
                               (R158 p. 531, R160 p. 543, R174 pp. 570-571); the same pattern for the other brigades that were not in the column the cited report describes (Stuart's column and Jones' and Robertson's
                               brigades, R565 pp. 692, 697, 701; the Second and the Third Division of the Second Corps, R098/R099 and R115): a table of (group, unit pattern, the arrival it must not cite, the words that
                               show the unit's own arrival)
    NOTE_TEMPLATE_DAY          a note that says that a day (the day on which the unit's reports begin its action) 'is stated here': name the day and the report that prints it, with its page
    REVISED_STATEMENT_NO_KEY   a casualties line whose note or value note names a 'revised statement' (the footnote 'But see revised statement, p. N' of the reports of the First to Sixth Corps) and that carries no conflict
                               key and no distinct_basis: the report figure and the revised return are two alternatives of one conflict set whatever the footnote says (DEC-QC22-REVISED); a line whose figure equals the
                               revised statement, or counts another quantity, carries a waiver that says so
    NOTE_PAGE_OF_PASSAGE       a note that quotes a passage of the Official Records and cites it at a page that is not the page (or pages) on which the held text prints that passage (the quotation is located in
                               the volume; the cited report is the report that holds it)
    NOTE_SOURCE_NOT_HELD       a note that cites an Official Records volume that is neither held (series I volumes 25, 27, 29; series III volume 2) nor printed in the held source near the quotation of the line:
                               'the report itself is in the Official Records, series I, vol. 19, part 2' on a Confederate Military History passage that prints no such locator
    NOTE_EDIT_HISTORY          a note that narrates an earlier version of the line ('the earlier bounds 4 June and 19 July came from no sentence of this report', 'the earlier statement ... is withdrawn')
"""
import re

CODES = ('NOTE_BRIGADE_ARRIVAL', 'NOTE_TEMPLATE_DAY', 'REVISED_STATEMENT_NO_KEY', 'NOTE_PAGE_OF_PASSAGE', 'NOTE_SOURCE_NOT_HELD', 'NOTE_EDIT_HISTORY')
LINE_CODES = CODES
GROUP_CODES = ()

_SKIP = {'quote', 'id', 'unit_id', 'unit_ids', 'parent_unit_id', 'supersedes', 'derived_from', 'source_id', 'report_id', 'anchor', 'local_path', 'url', 'conflict', 'image_read', 'image', 'waive_rules', 'waive_numbers', 'as_of_basis', 'distinct_basis'}


def texts(o, keep=()):
    """[(path, str)] of the free text of an evidence line (not its quote, anchors or ids)"""
    out = []

    def walk(x, p):
        if isinstance(x, str):
            out.append((p, x))
        elif isinstance(x, dict):
            for k, y in x.items():
                walk(y, p + '.' + k)
        elif isinstance(x, list):
            for n, y in enumerate(x):
                walk(y, '%s[%d]' % (p, n))
    for k, v in o.items():
        if k not in _SKIP or k in keep:
            walk(v, k)
    return out


def _group(o):
    return str(o.get('id') or '').split(':')[0]


# ---------------------------------------------------------------------------------------------------------------------------------- the brigade whose arrival a note cites
# (group, unit pattern, the citation that is of another body, the words that show that the note gives the unit's own arrival)
ARRIVAL_TABLE = (
    # Burling's Third Brigade of the Second Division of the Third Corps was left at Emmitsburg on 1 July and joined the division at 9 a. m. on 2 July (OR27-1-R158 p. 531; R160 p. 543; R174 pp. 570-571)
    ('us-3c-2d', r'^us-3c-2d-burling', r"night of 1 to 2 July|bivouacking at 1 a\. ?m\.|bivouac at 1\.30|about midnight", r'9 a\. ?m\.',
     "a unit of the Third Brigade (Burling), which was left at Emmitsburg on 1 July and joined the division at 9 a. m. on 2 July (OR27-1-R158 p. 531, R160 p. 543, R174 pp. 570-571), is given the night arrival of the head of the division (the First and Second Brigades)"),
    # Jones' brigade (6th, 7th and 11th Virginia Cavalry) and Robertson's were left in Virginia (OR27-2-R565 p. 692) and arrived after 1 July (R426 p. 322; R565 p. 701)
    ('cs-cav', r"^(?:cs-cav-jones|CS\.CAV\.(?:6VA|7VA|11VA))", r"My advance reached Gettysburg", r"left in observation|p\. 692",
     "Jones' brigade was not in Stuart's column (Robertson's and Jones' brigades were 'left in observation of the enemy on the usual front', OR27-2-R565 p. 692): the arrival of the column ('My advance reached Gettysburg July 2', p. 697) is not the brigade's"),
    # the Second Division of the Second Corps (Gibbon, Harrow) and the Third (Hays): a note gives the arrival of its own division
    ('us-2c-2d3d', r'^us-2c-2d-', r"Hays, R115", r'R099',
     "a unit of the Second Division (Harrow's report, R099 p. 419) is given the arrival of the Third Division (Hays, R115)"),
)
_HEAD_BAD = re.compile(r"\b(?:the|this) (?:Second )?(?:division|unit) reached the field in the night of 1 to 2 July\b", re.I)


def arrival_findings(o):
    if o.get('type') != 'evidence':
        return []
    g = _group(o)
    u = str(o.get('unit_id') or o.get('parent_unit_id') or '')
    out = []
    ts = texts(o)
    if g == 'us-3c-2d':
        for p, t in ts:
            if _HEAD_BAD.search(t):
                out.append(('NOTE_BRIGADE_ARRIVAL', "%s says that 'the division' reached the field in the night of 1 to 2 July: that is the head of the division, the First and Second Brigades (Humphreys, OR27-1-R158 p. 531: 'I overtook the head of the division (the First and Second Brigades ...)'); the Third Brigade (Burling) was left at Emmitsburg and joined at 9 a. m. on 2 July: say which" % p))
                return out
    for grp, pat, bad, good, why in ARRIVAL_TABLE:
        if g != grp or not re.search(pat, u):
            continue
        for p, t in ts:
            if re.search(bad, t) and not re.search(good, t):
                out.append(('NOTE_BRIGADE_ARRIVAL', '%s: %s' % (p, why)))
                return out
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- 'is stated here'
_STATED = re.compile(r"(?:\bthe day\b|\bday on which\b)[^.;]{0,100}\b(?:is|are) stated here\b", re.I)


def template_day_findings(o):
    if o.get('type') != 'evidence':
        return []
    for p, t in texts(o):
        if _STATED.search(t):
            return [('NOTE_TEMPLATE_DAY', "%s says that a day 'is stated here': a note names the day (2 July) and the report that prints it (the unit's own report, with its page) and does not point at a statement; name them, or drop the sentence" % p)]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- 'revised statement' without a conflict key
_REVISED = re.compile(r"revised statement", re.I)


def revised_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'casualties':
        return []
    if o.get('conflict') or o.get('distinct_basis'):
        return []
    for p, t in texts(o):
        if _REVISED.search(t):
            return [('REVISED_STATEMENT_NO_KEY', "%s names the revised statement of the return, and the line carries no conflict key and no distinct_basis: a report figure and the revised return are two alternatives of one conflict set "
                     "(none chosen, DEC-QC22-REVISED); give both lines one key, or say in a waiver that the figure equals the revised statement or counts another quantity" % p)]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- an Official Records volume the source does not print
HELD_OR = {('I', 25), ('I', 27), ('I', 29), ('III', 2)}
_ORLOC = re.compile(r"Official Records[^.;()]{0,40}?(?:[Ss]eries|[Ss]er\.) ([IVX]+)[,;]? (?:vol(?:ume|\.)?) ?(\d+)(?:, part (\d+))?", re.I)
_ORLOC2 = re.compile(r"Official Records[^.;]{0,100}?\bvol(?:ume|\.)? ?(\d+)", re.I)


def source_not_held_findings(o, raw=None, start=None, end=None):
    if o.get('type') != 'evidence':
        return []
    win = ''
    if isinstance(raw, str) and isinstance(start, int):
        win = raw[max(0, start - 3000):(end or start) + 3000]
    for p, t in texts(o):
        for m in _ORLOC.finditer(t):
            ser, vol = m.group(1).upper(), int(m.group(2))
            if (ser, vol) in HELD_OR:
                continue
            if win and re.search(r'\bvol(?:ume|\.)?\s*%d\b' % vol, win, re.I):
                continue
            return [('NOTE_SOURCE_NOT_HELD', "%s cites the Official Records, series %s, volume %d, which is not a held volume and is not printed in the source near the quote: a locator that the source does not print is not carried (say that the passage does not say where the report is printed)" % (p, ser, vol))]
        for m in _ORLOC2.finditer(t):
            vol = int(m.group(1))
            if vol in (25, 27, 29, 2):
                continue
            if win and re.search(r'\bvol(?:ume|\.)?\s*%d\b' % vol, win, re.I):
                continue
            if _ORLOC.search(t):
                continue
            return [('NOTE_SOURCE_NOT_HELD', "%s cites the Official Records, volume %d, which is not a held volume and is not printed in the source near the quote" % (p, vol))]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- the history of an edit in a note
_HISTORY = (re.compile(r"\bthe earlier (?:bounds?|statements?|readings?|versions?|figures?|values?|days?|dates?)\b[^.]{0,160}?(?:\bwithdrawn\b|came from no|was wrong|were wrong|is corrected|were corrected)", re.I),
            re.compile(r"\bcame from no sentence of this report\b", re.I),
            re.compile(r"\bis withdrawn \((?:the quote|the line|the figure)", re.I))


def edit_history_findings(o):
    if o.get('type') != 'evidence':
        return []
    for p, t in texts(o):
        for rx in _HISTORY:
            if rx.search(t):
                return [('NOTE_EDIT_HISTORY', "%s narrates an earlier version of the line: a note carries source reasoning only (what the source prints and why the line stands as it does), not the history of its edits" % p)]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- the page of a quoted passage
_QUOTE = re.compile(r"""(?:(?<=[\s(\[;:,])|^)'([^'\n]{18,260}?)'(?=[\s,;:.)\]]|$)|(?:(?<=[\s(\[;:,])|^)"([^"\n]{18,260}?)"(?=[\s,;:.)\]]|$)""")
_LOC = re.compile(r"(?:OR27-(\d)-R(\d{3})|OR27-(\d)(?!-R)|\bR(\d{3})\b)[^;()]{0,30}?\bpp?\. ?(\d{1,4})(?:\s?(?:[-\u2013]|to)\s?(\d{1,4}))?")
_LOC_BEFORE = re.compile(r"(?:OR27-(\d)-R(\d{3})|OR27-(\d)(?!-R)|\bR(\d{3})\b)[^;()'\"]{0,18}?\bpp?\. ?(\d{1,4})(?:\s?(?:[-\u2013]|to)\s?(\d{1,4}))?[^;()'\"]{0,14}$")
_OR_PARTS = ('OR27-1', 'OR27-2', 'OR27-3')
_PCACHE = {}


def _pieces(q):
    q = re.sub(r'\[[^\]]*\]', ' ', q)
    parts = [x.strip(" .,;:") for x in re.split(r'\.\.\.|\u2026', q)]
    parts = [x for x in parts if len(x.split()) >= 4 and len(x) >= 20]
    return parts


def _where(piece, parts, rid):
    """[(part, report_id, pages of the passage, pages of the whole report)] of the places where the OR27 text prints the piece"""
    key = (piece, tuple(parts), rid)
    if key in _PCACHE:
        return _PCACHE[key]
    import kit_evidence_lib as K
    out = []
    for pt in parts:
        try:
            src = K.get_source(pt)
        except Exception:
            continue
        for hit in src.locate(piece, limit=400):
            rec, rs, re_ = src.record_at(hit['start'])
            if rid and (not rec or not rec.endswith('R%03d' % rid)):
                continue
            p1 = src.page_at(hit['start'])[0]
            p2 = src.page_at(max(hit['start'], hit['end'] - 1))[0]
            pages = {x for x in (p1, p2) if isinstance(x, int)}
            if p1 is not None and p2 is not None and p2 >= p1 and p2 - p1 < 4:
                pages = set(range(p1, p2 + 1))
            span = set()
            if rec is not None:
                s1 = src.page_at(rs)[0]
                s2 = src.page_at(max(rs, re_ - 1))[0]
                if isinstance(s1, int) and isinstance(s2, int) and 0 <= s2 - s1 < 40:
                    span = set(range(s1, s2 + 1))
            out.append((pt, rec, pages, span))
    _PCACHE[key] = out
    return out


def page_findings(o, ctx=None):
    """a quoted passage of the Official Records cited at a page of the report that holds it, but not the page on which it stands"""
    if o.get('type') != 'evidence':
        return []
    for p, t in texts(o):
        for m in _QUOTE.finditer(t):
            q = m.group(1) or m.group(2)
            pieces = [x for x in _pieces(q) if len(x.split()) >= 6]
            if not pieces:
                continue
            after = t[m.end():m.end() + 48]
            before = t[max(0, m.start() - 34):m.start()]
            cite = None
            cm = _LOC_BEFORE.search(before)                                                    # "p. 545: 'quote'" or "R091 p. 397, prints 'quote'": the citation that leads into the quotation
            if cm:
                cite = cm
            else:
                cm = _LOC.match(re.sub(r'^[\s,;]*(?:\(|\[)?[\s,;]*', '', after)) or _LOC.match(re.sub(r'^[\s,;]*(?:\(|\[)?[\s,;]*(?:[A-Z][a-z]+(?:\'s)?,? )?', '', after))      # "'quote' (OR27-1-R091 p. 397)"
                if cm:
                    cite = cm
            if not cite:
                continue
            part = cite.group(1) or cite.group(3)
            rid = cite.group(2) or cite.group(4)
            rid = int(rid) if rid else None
            parts = ('OR27-%s' % part,) if part else _OR_PARTS
            pg_lo = int(cite.group(5))
            pg_hi = int(cite.group(6)) if cite.group(6) else pg_lo
            if pg_hi < pg_lo or pg_hi - pg_lo > 6:
                continue
            cited = set(range(pg_lo, pg_hi + 1))
            piece = max(pieces, key=len)
            where = _where(piece, parts, rid)
            held = [w for w in where if w[3] & cited]                      # the places in a report that spans the cited page
            if not held:
                continue
            if any(w[2] & cited or not w[2] for w in held):
                continue
            seen = sorted({x for w in held for x in w[2]})
            return [('NOTE_PAGE_OF_PASSAGE', "%s quotes %r and cites it at p. %s, but the held text prints that passage at p. %s of that report (%s): cite the page on which the passage stands"
                     % (p, piece[:70], '-'.join(sorted({str(pg_lo), str(pg_hi)}, key=int)), ', '.join(str(x) for x in seen), held[0][1] or held[0][0]))]
    return []


def _claim_before(t, start):
    """the words of the claim that a citation at `start` supports: up to nine words before the parenthesis (or the sentence) that holds the citation"""
    pre = t[max(0, start - 200):start]
    k = pre.rfind('(')
    if 0 <= k and len(pre) - k < 90:
        pre = pre[:k]
    pre = re.split(r'(?<=[a-z0-9\)])\. (?=[A-Z])|; |: ', pre)[-1]
    pre = re.sub(r"\b(?:the anchor of the statement on|on|at|in|see|from|of)\s*$", '', pre.strip(' ,'))
    return ' '.join(pre.split()[-9:])


def claim_page_findings(o):
    """the same rule for a claim that the note gives in its own words (no quotation marks) and supports with a citation of a report and page: the held text prints the words at another page of that report"""
    if o.get('type') != 'evidence':
        return []
    for p, t in texts(o):
        for cm in _LOC.finditer(t):
            part = cm.group(1) or cm.group(3)
            rid = cm.group(2) or cm.group(4)
            rid = int(rid) if rid else None
            pg_lo = int(cm.group(5))
            pg_hi = int(cm.group(6)) if cm.group(6) else pg_lo
            if pg_hi < pg_lo or pg_hi - pg_lo > 6:
                continue
            claim = _claim_before(t, cm.start())
            if len(claim.split()) < 6 or claim.count("'") % 2 == 1 or claim.count('"') % 2 == 1:
                continue
            if sum(1 for w in claim.split() if w[:1].isupper()) >= 3:                       # a title or a list of names, not a claim
                continue
            cited = set(range(pg_lo, pg_hi + 1))
            parts = ('OR27-%s' % part,) if part else _OR_PARTS
            held = [w for w in _where(claim.strip(" .,;:"), parts, rid) if w[3] & cited]
            if not held or any(w[2] & cited or not w[2] for w in held):
                continue
            return [('NOTE_PAGE_OF_PASSAGE', "%s says %r and cites it at p. %s, but the held text prints those words at p. %s of that report (%s): cite the page on which the passage stands"
                     % (p, claim[:70], '-'.join(sorted({str(pg_lo), str(pg_hi)}, key=int)), ', '.join(str(x) for x in sorted({x for w in held for x in w[2]})), held[0][1] or held[0][0]))]
    return []


def line_findings(o, raw=None, start=None, end=None):
    """All line rules of this file for one evidence line: [(code, message)]"""
    if o.get('type') != 'evidence':
        return []
    return (arrival_findings(o) + template_day_findings(o) + revised_findings(o) + source_not_held_findings(o, raw, start, end)
            + edit_history_findings(o) + (page_findings(o) or claim_page_findings(o)))
