"""QC-19 mechanical rules of the kit evidence checker, part A: wording, attribution and facts beyond the quote (hooked in kit_evidence_check.py beside the QC-13 to QC-19 rules, under --strict).

QC 19 read 300 lines independently (two readers) and confirmed 87 defective or borderline lines (main sample 5.7%, 3.6-8.9 at 95%; changed lines 7.5%). The classes of them that a token check can see are rules here
(all ERROR, in RULE_CODES so that a line can carry a reasoned waiver). Each was measured on the lines of the 26 groups as they stood before the QC-19 part A fixes (the snapshot 21c4f8ee) and on the groups after them
(QC-SWEEP-4-LOG.md, 'QC-19 fixes, part A'):

    PAGE_LINEID_FUSED         a free text that gives a page fused with the number of a line of the evidence file ('p. 157-0063', 'p. 449-0171'): the pointer is neither a page range nor a citation
    NOTE_STATEMENT_POINTER    a free text in which the citation of another line breaks the sentence: the doubled article ('the the statement on ...'), 'the statement on <title cut at 60 characters>', or a citation with no verb after it
                              ('the statement on OR27-1 p. 231 the battery in the evening'): name the passage (a plain 'the statement on OR27-2 p. 333' is a citation and no hit)
    NOTE_EDITOR_AS_AUTHOR     a note that gives a chapter or a sketch of Clark's North Carolina Troops to 'Clark' (the editor) instead of the author printed in the heading of the chapter
    ADDENDA_PREFACE_UNCONDITIONAL
                              a note that says of the Addenda to the Confederate returns (OR27-2 p. 338) that the sum of the regimental losses does not tally with the brigade totals, as a fact of every row: the preface says
                              'where' the sum does not tally, the difference is that of Guild's statement and the commanders' numbers, and the grand total generally adopts the commanders' figures
    NOTE_TABLE_NO_DATE        a note that says that the organization table of the Army of Northern Virginia carries no date: its heading prints 'at the battle of Gettysburg, July 1-3'
    BADGE_ORDER_MONTH         a note that dates the corps badge order to April 1863: Hooker's circular is of 21 March 1863 (Davis, Three Years in the Army); the volumes that quote the order print no month
    SHARE_ALL_HEDGED          an item or a weapon with share 'all' whose printed words carry the source's own hedge ('generally', 'mostly', 'nearly all', 'for the most part', 'usually', 'chiefly', 'principally', 'largely')
    VALUE_FACT_OUTSIDE_QUOTE  a free text of the value that gives as its support 'the sentence that follows the quotation', 'the sentences before', 'the next sentence': a fact of the value that neither the quote nor an anchor carries
    NOTE_NOT_PRINTED_PRINTED  a note that says that the quote does not print a name, when every token of the name is in the quote ('The quote does not print C. W. Squires' under the quote 'First Company, Capt. C. W. Squires.')
    TOTAL_NOT_CARRIED         a note that says that the total the source prints is not entered because it does not agree with the parts: carry the printed total as a rival statement of the same quantity (a conflict set)
"""
import re

CODES = ('PAGE_LINEID_FUSED', 'NOTE_STATEMENT_POINTER', 'NOTE_EDITOR_AS_AUTHOR', 'ADDENDA_PREFACE_UNCONDITIONAL', 'NOTE_TABLE_NO_DATE', 'BADGE_ORDER_MONTH', 'SHARE_ALL_HEDGED',
         'VALUE_FACT_OUTSIDE_QUOTE', 'NOTE_NOT_PRINTED_PRINTED', 'TOTAL_NOT_CARRIED')
LINE_CODES = CODES
GROUP_CODES = ()

_SKIP = {'quote', 'id', 'unit_id', 'unit_ids', 'parent_unit_id', 'supersedes', 'derived_from', 'source_id', 'report_id', 'anchor', 'local_path', 'url', 'conflict', 'image_read', 'image', 'waive_rules', 'waive_numbers'}


def texts(o, only_value=False):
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
        if k in _SKIP:
            continue
        if only_value and k != 'value':
            continue
        walk(v, k)
    return out


_FUSED = re.compile(r'\bpp?\. ?\d+(?:-\d+)?-0\d{3}\b')
_ID = r'[A-Z]{1,6}[A-Za-z0-9]*-[A-Za-z0-9-]*'
_POINTER = re.compile(r'\bthe the\b|\bthe statement on (?!' + _ID + r'\b)|\bthe statement on \S+ p\. \d+(?:-\d+)? the \w+')
_EDITOR = re.compile(r"\bClark's (?!North Carolina Troops)[^.;,]{0,60}\b(?:chapter|sketch)\b|\bClark (?:says|spells|prints|gives|adds|writes|puts)\b")
_PREFACE = re.compile(r"\bpreface(?: of the Addenda)? says (?:that )?(?:the sum of the regimental losses|the regimental rows|the totals)\b")
_NO_DATE = re.compile(r'organization table[^.]{0,200}\bcarries no date\b|\bIt carries no date and its footnotes\b|\bit carries no date and its footnotes\b')
_APRIL = re.compile(r'\border of April 1863\b')
_HEDGE = re.compile(r'\b(?:generally|mostly|nearly all|for the most part|usually|chiefly|principally|largely)\b', re.I)
_OUTSIDE = re.compile(r'\((?:the )?(?:sentences? (?:that )?(?:follows?|after|before|following)|next sentences?|following sentences?)[^)]{0,40}\)', re.I)
_NOTPRINT = re.compile(r"(?:quote|quoted passage|passage) does not (?:print|name|give) ([^;]{3,120}?); (?:it|the name|they)\b")
_TOTAL = re.compile(r"(?:total|figure)[^.;]{0,80}\bis not entered\b|not entered because it does not agree", re.I)


def _toks(s):
    return re.findall(r'[a-z0-9]+', re.sub(r"'", '', (s or '').lower()))


def line_findings(o):
    """All line rules of this file for one evidence line: [(code, message)]"""
    if o.get('type') != 'evidence':
        return []
    out = []
    tx = texts(o)
    for p, t in tx:
        m = _FUSED.search(t)
        if m:
            out.append(('PAGE_LINEID_FUSED', '%s gives %r: a page fused with the number of a line of the evidence file; cite the page and the report' % (p, m.group(0))))
            break
    for p, t in tx:
        m = _POINTER.search(t)
        if m:
            out.append(('NOTE_STATEMENT_POINTER', '%s breaks the sentence with the citation of another line, %r: name the passage (source, page, what it says)' % (p, t[max(0, m.start() - 20):m.end() + 40])))
            break
    for p, t in tx:
        m = _EDITOR.search(t)
        if m:
            out.append(('NOTE_EDITOR_AS_AUTHOR', '%s gives %r to the editor of the volume: name the chapter and the author printed in its heading' % (p, m.group(0))))
            break
    for p, t in tx:
        if _PREFACE.search(t):
            out.append(('ADDENDA_PREFACE_UNCONDITIONAL', '%s says that the sum of the regimental losses does not tally as a fact of the row: the preface says where it does not tally (Guild\'s statement and the commanders\' numbers) and that the grand total generally adopts the commanders\' figures' % p))
            break
    for p, t in tx:
        if _NO_DATE.search(t):
            out.append(('NOTE_TABLE_NO_DATE', '%s says that the organization table carries no date: its heading prints "at the battle of Gettysburg, July 1-3"' % p))
            break
    for p, t in tx:
        if _APRIL.search(t):
            out.append(('BADGE_ORDER_MONTH', '%s dates the badge order to April 1863: the circular is of 21 March 1863 and the volumes that quote the order print no month' % p))
            break
    v = o.get('value')
    if isinstance(v, dict):
        for k in ('items', 'weapons'):
            for it in v.get(k) or []:
                if isinstance(it, dict) and it.get('share') == 'all' and isinstance(it.get('printed'), str) and _HEDGE.search(it['printed']):
                    out.append(('SHARE_ALL_HEDGED', 'share is all but the printed words carry the source\'s hedge (%r): the sentence says most or generally, not all' % _HEDGE.search(it['printed']).group(0)))
        for p, t in texts(o, only_value=True):
            m = _OUTSIDE.search(t)
            if m:
                out.append(('VALUE_FACT_OUTSIDE_QUOTE', '%s rests on %r: a fact of the value that neither the quote nor an anchor carries; extend the quote or anchor the sentence, or drop it' % (p, m.group(0))))
                break
    q = _toks(o.get('quote'))
    qs = set(q)
    for p, t in tx:
        for m in _NOTPRINT.finditer(t):
            nt = _toks(m.group(1))
            if nt and all(w in qs for w in nt):
                out.append(('NOTE_NOT_PRINTED_PRINTED', '%s says the quote does not print %r, but every token of it is in the quote' % (p, m.group(1))))
    for p, t in tx:
        if _TOTAL.search(t):
            out.append(('TOTAL_NOT_CARRIED', '%s says that the printed total is not entered: carry it as a rival statement of the same quantity (a conflict set) and say that it differs from the parts' % p))
            break
    return out
