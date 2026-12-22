"""QC-21 mechanical rules of the kit evidence checker, part A: note families and values beyond the quote (hooked in kit_evidence_check.py beside the QC-13 to QC-20 rules, under --strict).

QC 21 read 300 lines independently (two readers): 53 lines confirmed defective or borderline (main sample 7.3%, 4.9-10.9 at 95%; changed lines 5.3%; image-read 0%). Of the 22 main defects one was a
wrong unit and none a wrong figure: the rest were notes, days, tiers and conventions. As in QC 20 the families of the confirmed lines were probed over the whole population of the 26 groups, measured, read,
fixed and then turned into the rules below (all ERROR, in RULE_CODES so that a line can carry a reasoned waiver). Measured on the groups as they stood at the QC-21 snapshot e6afc733 and on the groups after
the fixes (QC-SWEEP-4-LOG.md, 'QC-21 fixes, part A'):

    NOTE_LETTER_ADDRESSEE     a note of a line from the Adjutant-General's letters printed in Pennsylvania at Gettysburg (vol. 2) that gives the addressee as the Pennsylvania Board of Commissioners (or its Secretary,
                              or 'the Pennsylvania Gettysburg commission') when the letter's own heading is addressed to another man (Major Harper of Pittsburgh, Colonel Sellers of Philadelphia, Captain Matchett,
                              Mr. Rodgers), or that dates the letter ('Letter of August 1888') by a day other than the heading's
    NOTE_LETTER_UNPRINTED     a note of such a line that gives the letter 'the day before the march', or 'the last return before the battle', or quotes 'not of record' where the letter prints no such phrase
    NOTE_UNIT_ONLY_HEADING    a note that says that the unit is named only by the heading (or that no single passage holds both the man and the unit) while one passage (the quote or one anchor) holds both, or an
                              anchor that names the unit stands within 700 characters before the quote
    NOTE_NEAREST_LABEL_OWN    a note of an image_row line that says that the quote is the nearest printed label (or the heading of the brigade) when the quote is the row's own label (its text agrees with
                              value.label_read): the row's own label is what the text layer prints, damaged or not
    NOTE_RETURN_COLUMNS       a note of a row of the Army of Northern Virginia abstract (OR27-2 pp. 291-292) that gives the field return of 20 July the column 'effective total present': only the monthly
                              return of July prints it
    NOTE_SCOPE_ARMY_WIDE      the note 'Army-wide statement of Early about the whole army' on the shoe sentence of the Autobiographical Sketch: the sentence names neither the division nor the army
    PRINTED_SUM_NOT_SAID      a line whose print does not add (value.row against officers + men of a three-column return, or a waived ROW_ARITHMETIC / waive_numbers reason that says the print does not add)
                              whose note does not state the mismatch and carry the printed figure
    TOTAL_ROW_OTHER_BRIGADE   an image_row line whose label_read is the Total of a brigade, whose quote is the next brigade's heading (the text layer runs 'Total.' into it) and that has no anchor naming the brigade
    SHOES_ITEM_NOT_FOOTWEAR   a dress line of kit field shoes with an item whose printed words name no footwear ('ragged' is clothing)
    VALUE_NOTE_TRUNCATED      a free text of the value (note, detail, a weapon's or an item's note) of exactly the 300 characters that the contract allows, ending without a full stop: cut at the cap
    SHARE_BELOW_PRINTED_WORD  an item with share some or minority whose own note or whose quote says 'predominate', 'the majority', 'the greater part' ('predominate' is a majority word)
    STATEMENT_QUANTIFIER      a dress value.statement that says 'many' where the quote says 'a few'
    NOTE_FIRST_NAMED_AFTER    a note that says that a day ('the 2d') is first named after the quote when the passage names it before the quote
"""
import difflib, re

CODES = ('NOTE_LETTER_ADDRESSEE', 'NOTE_LETTER_UNPRINTED', 'NOTE_UNIT_ONLY_HEADING', 'NOTE_NEAREST_LABEL_OWN', 'NOTE_RETURN_COLUMNS', 'NOTE_SCOPE_ARMY_WIDE', 'PRINTED_SUM_NOT_SAID',
         'TOTAL_ROW_OTHER_BRIGADE', 'SHOES_ITEM_NOT_FOOTWEAR', 'VALUE_NOTE_TRUNCATED', 'SHARE_BELOW_PRINTED_WORD', 'STATEMENT_QUANTIFIER', 'NOTE_FIRST_NAMED_AFTER')
LINE_CODES = CODES
GROUP_CODES = ()

_SKIP = {'quote', 'id', 'unit_id', 'unit_ids', 'parent_unit_id', 'supersedes', 'derived_from', 'source_id', 'report_id', 'anchor', 'local_path', 'url', 'conflict', 'image_read', 'image', 'waive_rules', 'waive_numbers'}
MONTHS = ('january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december')


def texts(o):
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
        if k not in _SKIP:
            walk(v, k)
    return out


def _norm(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


# ---------------------------------------------------------------------------------------------------------------------------------- the Adjutant-General's letters
_ADDRESSEE = re.compile(r"to the Pennsylvania Board of Commissioners|Secretary of the Pennsylvania Board|to the Pennsylvania Gettysburg commission|answers the Pennsylvania commission", re.I)
_LETTER_DATE = re.compile(r"(?:^|[.;:]\s+|Adjutant[- ]General(?:'s)? (?:[Oo]ffice )?)[Ll]etter of (?:(\d{1,2}) )?(January|February|March|April|May|June|July|August|September|October|November|December)(?: (\d{1,2}))?,? (18\d\d)")
_HEADING = re.compile(r"WASHINGTON\s*[,.]?\s*([A-Z][a-z]+)\.?,?\s*([\dA-Za-z]{1,2})\s*,?\s*([\dA-Za-z]{4})")
_UNPRINTED = (re.compile(r'day before the march', re.I), re.compile(r'(?:is|was) the last (?:return )?before the battle', re.I))
_NOT_OF_RECORD_Q = re.compile(r"[\"'\u201c\u2018]not of record[\"'\u201d\u2019]", re.I)


def letter_heading(raw, start):
    """(month, day, year, text) of the last 'WASHINGTON, <date>.' heading within 6,000 characters before the quote, else None"""
    seg = raw[max(0, start - 6000):start]
    best = None
    for m in _HEADING.finditer(seg):
        if m.group(1).lower() in MONTHS:
            best = m
    if not best:
        return None
    return best.group(1).lower(), best.group(2), best.group(3), re.sub(r'\s+', ' ', seg[best.start():best.start() + 200])


def _letter_findings(o, tx, raw, start):
    out = []
    src = o.get('source_id') or ''
    if not src.startswith('PA-GB-1914') or not isinstance(raw, str) or not isinstance(start, int):
        return out
    h = letter_heading(raw, start)
    for p, t in tx:
        if _ADDRESSEE.search(t) and h:
            ht = h[3]
            ok_sec = 'Secretary' in ht or "Penn'a Board" in ht or 'Hoard of Commissioners' in ht or 'ei.-ret' in ht
            if not ok_sec:
                who = re.sub(r'^WASHINGTON[^A-Z]*\S+\s+\S+\s+\S+\s*', '', ht)[:60]
                out.append(('NOTE_LETTER_ADDRESSEE', '%s gives the Pennsylvania Board of Commissioners (or its Secretary) as the addressee, but the letter is headed %r: name the man the letter is addressed to' % (p, who or ht[:60])))
                break
    for p, t in tx:
        m = _LETTER_DATE.search(t)
        if m and h:
            mon = m.group(2).lower()
            if mon != h[0]:
                out.append(('NOTE_LETTER_ADDRESSEE', '%s dates the letter in %s, the heading of the letter reads %s %s %s' % (p, m.group(2), h[0].title(), h[1], h[2])))
                break
    win = _norm(raw[max(0, start - 2500):start + 1500])
    for p, t in tx:
        hit = None
        for rx in _UNPRINTED:
            if rx.search(t):
                hit = rx.search(t).group(0)
                break
        if hit is None and _NOT_OF_RECORD_Q.search(t) and 'notofrecord' not in win:
            hit = 'not of record'
        if hit:
            out.append(('NOTE_LETTER_UNPRINTED', '%s says %r of the letter, which prints no such phrase beside the figure: say what the paragraph of the letter prints' % (p, hit)))
            break
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- unit named only by a heading
_ONLY_HEADING = re.compile(r"no (?:single|one) passage (?:of the (?:source|report) )?(?:holds|names) both|no passage of the (?:report|source) names both|but no one passage names both|"
                           r"(?:is|are) named only by the (?:report |table |sketch )?heading", re.I)
_UNITS = {}


def _entry(uid):
    if uid not in _UNITS:
        try:
            import kit_evidence_lib as K
            _d, idx = K.unit_index()
            _UNITS.update({k: v[1] for k, v in idx.items()})
        except Exception:
            pass
        _UNITS.setdefault(uid, None)
    return _UNITS.get(uid)


def _names_unit_by_designation(RU, entry, text, surname):
    """the unit is named by its number and state (a regiment) in the text, apart from the man's own surname (a brigade is named by its commander's surname, which says nothing of where the man stands)"""
    n = RU.nt(re.sub(re.escape(surname), ' ', text, flags=re.I)) if surname else RU.nt(text)
    pats = [p for p in RU.unit_patterns(entry) if re.search(r'\d', p.replace('a-z0-9', ''))]
    return any(re.search(p, n) for p in pats)


def _unit_findings(o, tx):
    if o.get('tier') != 'inferred' or not any(_ONLY_HEADING.search(t) for _p, t in tx):
        return []
    try:
        import kit_evidence_rules as RU
    except Exception:
        return []
    entry = _entry(o.get('unit_id'))
    if entry is None:
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    s = RU.surname(v['name']) if isinstance(v.get('name'), str) else ''
    passages = [('the quote', o.get('quote') or '', None)] + [('the anchor %r' % (a.get('text', '')[:50],), a.get('text', ''), a.get('offset')) for a in (o.get('anchor') or []) if isinstance(a, dict)]
    for label, text, off in passages:
        if s and _names_unit_by_designation(RU, entry, text, s) and RU.has_word(RU.nt(text), s):
            return [('NOTE_UNIT_ONLY_HEADING', 'the note says that the unit is named only by the heading, but %s holds both the man and the unit: say what the passages print' % label)]
    q = o.get('offset')
    for label, text, off in passages[1:]:
        if isinstance(off, int) and isinstance(q, int) and 0 <= q - off <= 700 and _names_unit_by_designation(RU, entry, text, s):
            return [('NOTE_UNIT_ONLY_HEADING', 'the note says that the unit is named only by the heading, but %s names it %d characters before the quote (the same paragraph): say where the unit is named' % (label, q - off))]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- image rows
_NEAREST = re.compile(r"the quote is the nearest printed label", re.I)


def _own_label(o):
    q = o.get('quote') or ''
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    lr = v.get('label_read') if isinstance(v.get('label_read'), str) else ''
    if not q or not lr:
        return False
    if re.search(r'brigade|bmgade|bngade|lirigade|division|brig\.', q, re.I):
        return False
    if re.match(r'^\W*total', q, re.I) and re.match(r'^total', lr, re.I):
        return True
    if re.match(r'^total', lr, re.I):
        return False
    a, b = _norm(q), _norm(lr)
    if not a or not b or re.search(r"battery$", a) and re.search(r"battery$", b) and a != b:
        return False
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.62


def _label_findings(o, tx):
    out = []
    if o.get('quote_mode') != 'image_row':
        return out
    for p, t in tx:
        if p == 'note' and _NEAREST.search(t) and _own_label(o):
            out.append(('NOTE_NEAREST_LABEL_OWN', 'the note says that the quote is the nearest printed label, but the quote %r is the row\'s own label (label_read %r): say so' % ((o.get('quote') or '')[:40], o['value'].get('label_read'))))
            break
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    lr = v.get('label_read') if isinstance(v.get('label_read'), str) else ''
    m = re.match(r'^Total \(([^)]+)\)$', lr)
    q = o.get('quote') or ''
    if m and re.match(r'^\W*Total\b', q, re.I) and re.search(r'brigade|bmgade|bngade|lirigade|battalion', q, re.I):
        lab = m.group(1)
        sur = re.sub(r"[^a-z]", '', (re.findall(r"[A-Za-z]{3,}", lab.split("'")[0]) or [''])[-1].lower())
        anch = ' '.join(re.sub(r"[^a-z ]", '', (a.get('text') or '').lower()) for a in (o.get('anchor') or []) if isinstance(a, dict))
        close = bool(sur) and (sur in re.sub(r'[^a-z]', '', q.lower()) or any(difflib.SequenceMatcher(None, w, sur).ratio() >= 0.6 for w in re.findall(r'[a-z]{3,}', q.lower())))
        if sur and len(sur) >= 3 and not close and sur not in anch.replace(' ', ''):
            out.append(('TOTAL_ROW_OTHER_BRIGADE', 'the row is the Total of %s but the quote names another brigade (the text layer runs the label into the next heading) and no anchor names %s: anchor the heading above the row' % (lab, lab)))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- rows and returns
_RET_BOILER = re.compile(r'The field return of 20 July and the monthly return of July \(31 July\) give present for duty \(officers, men\), effective total present', re.I)
_ARMY_WIDE = re.compile(r'^\s*Army-wide statement of Early about the whole army', re.I)
_MISMATCH_REASON = re.compile(r"does not add|do not add|not the sum|does not match|does not equal|does not tally|differs|includes the|do not match", re.I)


def _row_findings(o, tx):
    out = []
    note = o.get('note') or ''
    for p, t in tx:
        if _RET_BOILER.search(t):
            out.append(('NOTE_RETURN_COLUMNS', '%s gives both the field return of 20 July and the monthly return the column "effective total present": the field return (pp. 291-292) prints present for duty (officers, men), aggregate present, aggregate present and absent and aggregate at the last field report; only the monthly return prints the effective total' % p))
            break
    if _ARMY_WIDE.search(note) and o.get('kit_field') == 'shoes':
        out.append(('NOTE_SCOPE_ARMY_WIDE', 'the note makes the shoe sentence of the Autobiographical Sketch an army-wide statement: it follows the inspection reports of Early\'s own division and names neither the division nor the army'))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    row, cols = v.get('row'), v.get('row_columns')
    if isinstance(row, list) and isinstance(cols, list) and len(row) == len(cols):
        d = dict(zip(cols, row))
        if cols == ['present_officers', 'present_men', 'aggregate_present'] and all(isinstance(d[k], int) for k in cols) and v.get('men') == 'aggregate':
            if d['present_officers'] + d['present_men'] != d['aggregate_present'] and 'differs from the sum' not in note:
                out.append(('PRINTED_SUM_NOT_SAID', 'the printed aggregate %d differs from present for duty %d + %d = %d: the note must say so and carry the printed aggregate' % (d['aggregate_present'], d['present_officers'], d['present_men'], d['present_officers'] + d['present_men'])))
    wr = o.get('waive_rules') if isinstance(o.get('waive_rules'), dict) else {}
    reason = wr.get('ROW_ARITHMETIC') or (o.get('waive_numbers') if o.get('field') == 'casualties' else None)
    if isinstance(reason, str) and _MISMATCH_REASON.search(reason):
        r = re.sub(r'[^a-z0-9]', '', reason.lower())[:28]
        if len(r) >= 20 and r not in re.sub(r'[^a-z0-9]', '', note.lower()):
            out.append(('PRINTED_SUM_NOT_SAID', 'the line says in a waiver that the print does not add (%r) but its note does not say so: state the mismatch in the note and carry the printed figure' % reason[:70]))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- values
_FOOT = re.compile(r"shoe|boot|barefoot|bare-foot|bare feet|feet|shod|sole|foot|brogan|moccasin|heel|sandal|slipper|legging|leggin|gaiter|spat", re.I)
_MAJORITY = re.compile(r"predominat", re.I)


def _value_findings(o, tx, raw, start):
    out = []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') == 'dress' and o.get('kit_field') == 'shoes':
        for it in v.get('items') or []:
            if isinstance(it, dict) and isinstance(it.get('printed'), str) and not _FOOT.search(it['printed']):
                out.append(('SHOES_ITEM_NOT_FOOTWEAR', 'the shoes item %r names no footwear: "ragged" and the like are clothing; keep the word in the statement and carry only the footwear item here' % it['printed']))
                break
    # a free text of the value cut at the 300-character cap
    cands = []
    for k in ('note', 'detail'):
        if isinstance(v.get(k), str):
            cands.append(('value.' + k, v[k]))
    for key in ('weapons', 'items', 'pieces'):
        for n, it in enumerate(v.get(key) or []):
            if isinstance(it, dict) and isinstance(it.get('note'), str):
                cands.append(('value.%s[%d].note' % (key, n), it['note']))
    for p, t in cands:
        if len(t) == 300 and not re.search(r'[.!?)"\'\u201d]\s*$', t):
            out.append(('VALUE_NOTE_TRUNCATED', '%s is exactly 300 characters and stops in mid-sentence: it was cut at the cap; say it in fewer words and put the reasoning in the note' % p))
            break
    q = o.get('quote') or ''
    for key in ('items', 'weapons'):
        for it in v.get(key) or []:
            if isinstance(it, dict) and it.get('share') in ('some', 'minority') and (_MAJORITY.search(it.get('note') or '') or _MAJORITY.search(q)) and not re.search(r'\bsome\b|\bminority\b|\bfew\b', q, re.I):
                out.append(('SHARE_BELOW_PRINTED_WORD', 'the item %r carries share %s, but its note or the quote says "predominate" (a majority word): share most' % ((it.get('printed') or '')[:40], it['share'])))
                break
    st = v.get('statement')
    if o.get('field') == 'dress' and isinstance(st, str) and re.search(r'\bmany\b', st, re.I) and re.search(r'\ba few\b', q, re.I) and not re.search(r'\bmany\b', q, re.I):
        out.append(('STATEMENT_QUANTIFIER', 'the statement says "many" where the quote says "a few": a statement carries what the quote prints'))
    if isinstance(raw, str) and isinstance(start, int):
        for p, t in tx:
            m = re.search(r"(\d{1,2}(?:d|st|nd|th)|July \d{1,2}) is first named after the quote", t)
            if m:
                day = m.group(1)
                if re.search(r'\b' + re.escape(day) + r'\b', raw[max(0, start - 4000):start]):
                    out.append(('NOTE_FIRST_NAMED_AFTER', '%s says that %s is first named after the quote, but the passage names it before the quote' % (p, day)))
                    break
    return out


def line_findings(o, raw=None, start=None, end=None):
    """All line rules of this file for one evidence line: [(code, message)]; raw/start/end: the source text and the quote's span in it"""
    if o.get('type') != 'evidence':
        return []
    tx = texts(o)
    out = []
    out += _letter_findings(o, tx, raw, start)
    out += _unit_findings(o, tx)
    out += _label_findings(o, tx)
    out += _row_findings(o, tx)
    out += _value_findings(o, tx, raw, start)
    return out
