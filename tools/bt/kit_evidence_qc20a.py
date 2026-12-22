"""QC-20 mechanical rules of the kit evidence checker, part A: notes, template sentences, attribution, place strings and values beyond the quote (hooked in kit_evidence_check.py beside the QC-13 to QC-19 rules, under --strict).

QC 20 read 300 lines independently (two readers): 91 lines confirmed defective or borderline (main sample 7.7%, 5.2-11.2 at 95%; changed lines 10.5%). The rates of QC 17 to QC 20 (10.0, 8.0, 5.7, 7.7) do not converge
when the sampled lines are fixed, so each family below was probed over the whole population of the 26 groups, measured, read, fixed and then turned into a rule (all ERROR, in RULE_CODES so that a line can carry a
reasoned waiver). Measured on the groups as they stood at the QC-20 snapshot 21bd7538 and on the groups after the fixes (QC-SWEEP-4-LOG.md, 'QC-20 fixes, part A'):

    NOTE_NO_ANCHOR_TIE        a note that says 'no anchor can tie him to it': the template contradicted the anchors of 9 lines (an anchor printed the surname, or the heading and the signature printed the man and his command)
    NOTE_ASOF_UNSET_STALE     a note that says that as_of stays or is empty while as_of is set, or that 'the date is not set (as_of is the span the text supports)' beside a one-day as_of
    NOTE_COLUMN_GLOSS         a note that glosses the column 'aggregate present' as the men present who are not for duty ('sick, in arrest'): the table prints the heading only
    MOMENT_NOT_PRINTED        a moment (morning, afternoon, evening, night ...) whose time of day the passage does not print within 4,000 characters before and 800 after the quote (or an anchor), or a note that puts such a word in
                              quotation marks as the source's own ('Hunt gives only "the evening"'): the relative moments 'earlier in the day' and 'later in the day' carry no claim
    NAME_GIVEN_OUTSIDE_DOC    a documented line (not a table row) whose value.name carries a given name that neither the quote nor an anchor prints (DEC-QC20-NAME: such a line is inferred, with derived_from where it supersedes)
    NOTE_PARTS_SUM            a note whose '(N officers, M men)' split does not add to the count it follows ('14 wounded (2 officers, 13 men)'); the cross-day total of a note ('the two days together are 4 killed and 11 wounded')
                              is checked by hand against the two lines it adds (us-art-reserve-horse:0131 stood at 15 where the lines add to 11)
    VALUE_NOTE_OTHER_PASSAGE  a documented line whose value.note or detail gives a fact from another report or passage ('in the report of the 2nd Wisconsin')
    MUSICIAN_SCOPE_UNSTATED   a roster line of the musicians of the army headquarters (place 'the Army of the Potomac', the one place of the roster identity) whose note does not say what body the passage concerns
                              ('Scope of the passage: one regiment, the Thirteenth Vermont')
    STRAY_ANCHOR_NAME         an anchor that prints the surname of the man with initials or a given name that conflict with the man's own (the anchor is another man of the surname)
"""
import difflib, re

CODES = ('NOTE_NO_ANCHOR_TIE', 'NOTE_ASOF_UNSET_STALE', 'NOTE_COLUMN_GLOSS', 'MOMENT_NOT_PRINTED', 'NAME_GIVEN_OUTSIDE_DOC', 'NOTE_PARTS_SUM', 'VALUE_NOTE_OTHER_PASSAGE', 'MUSICIAN_SCOPE_UNSTATED', 'STRAY_ANCHOR_NAME')
LINE_CODES = CODES
GROUP_CODES = ()

_SKIP = {'quote', 'id', 'unit_id', 'unit_ids', 'parent_unit_id', 'supersedes', 'derived_from', 'source_id', 'report_id', 'anchor', 'local_path', 'url', 'conflict', 'image_read', 'image', 'waive_rules', 'waive_numbers'}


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


_NO_TIE = re.compile(r'\bno anchor can tie\b')
_EMPTY = re.compile(r"\bas_of (?:stays|is|remains|is left) (?:empty|null|unset)\b|\bso as_of is not set\b", re.I)
_NOT_SET = re.compile(r'the date is not set \(as_of is the span the text supports\)', re.I)
_GLOSS = re.compile(r'aggregate present counts the men present who are not for duty', re.I)
_QUOTED_TIME = re.compile(r"""["'\u201c\u2018](?:the )?(morning|forenoon|afternoon|evening|night)["'\u201d\u2019]""", re.I)
_PARTS = re.compile(r'(\d[\d,]*)\s+(?:men\s+)?(?:killed|wounded|missing|captured)\s*\((\d[\d,]*) officers?,? (?:and )?(\d[\d,]*) (?:men|enlisted(?: men)?)\)')
_OTHER = re.compile(r'\bin the reports? of (?:the |[A-Z])')
_MOMENT_WORDS = {
    'morning': r'morning|a\.\s*m\.|daybreak|daylight|dawn|sunrise|forenoon|breakfast',
    'forenoon': r'morning|a\.\s*m\.|daybreak|daylight|dawn|sunrise|forenoon',
    'noon': r'noon|o.clock|\bm\.\s',
    'afternoon': r'afternoon|p\.\s*m\.|noon|o.clock',
    'evening': r'evening|dusk|sunset|twilight|dark|night|p\.\s*m\.',
    'night': r'night|dark|midnight|a\.\s*m\.|p\.\s*m\.|o.clock',
    'dusk': r'dusk|evening|twilight|sunset',
    'dawn': r'dawn|daybreak|daylight|morning|sunrise|a\.\s*m\.',
    'daybreak': r'dawn|daybreak|daylight|morning|sunrise|a\.\s*m\.',
}
_STOP = {'jr', 'sr', 'ii', 'iii'}
WINDOW_BEFORE, WINDOW_AFTER = 4000, 800


def _fz(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _given_missing(o):
    v = o.get('value')
    if not isinstance(v, dict) or not isinstance(v.get('name'), str) or o.get('field') not in ('commander', 'officer'):
        return []
    toks = [t.rstrip('.') for t in re.findall(r"[A-Za-z][A-Za-z'\.\-]*", v['name']) if t.lower().rstrip('.') not in _STOP]
    if len(toks) < 2:
        return []
    here = re.findall(r"[A-Za-z]+", (o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict)))
    # QC 22: a single-letter initial counts as printed only where the quote or an anchor prints that capital letter alone ('Gen. P. J. Semmes', '[William H.] French'); a given name is matched by its letters
    return [t for t in toks[:-1] if not (any(w == t.upper() for w in here) if len(t) < 2 else any(_fz(w, t) >= 0.75 for w in here))]


def _initials(tokens):
    return [t[0].upper() for t in tokens if t]


_RANKW = {'col', 'colonel', 'lieut', 'lieutenant', 'capt', 'captain', 'maj', 'major', 'gen', 'general', 'brig', 'comdg', 'surg', 'adjt', 'sergt', 'the', 'and', 'of', 'by', 'under', 'headquarters', 'corps', 'second', 'first'}


def _stray_anchor(o):
    """The surname of the man occurs in an anchor only with initials or a given name that conflict with the man's own: both sides clean (an initial 'W.' or a plain given name), the first mismatch decides;
    an occurrence with an OCR-damaged word before the surname is not read."""
    v = o.get('value')
    if not isinstance(v, dict) or not isinstance(v.get('name'), str) or o.get('field') not in ('commander', 'officer'):
        return None
    toks = [t.rstrip('.') for t in re.findall(r"[A-Za-z][A-Za-z'\.\-]*", v['name']) if t.lower().rstrip('.') not in _STOP]
    if len(toks) < 2 or len(toks[-1]) < 4:
        return None
    sur, mine_full = toks[-1], toks[:-1]
    mine = _initials(mine_full)
    rx = re.compile(r"((?:[A-Za-z][A-Za-z]*\.?\s+){1,4})" + re.escape(sur) + r"\b")
    seen, ok = [], False
    for a in o.get('anchor') or []:
        t = a.get('text', '') if isinstance(a, dict) else ''
        for m in rx.finditer(t):
            words = [w.rstrip('.') for w in m.group(1).split()]
            words = [w for w in words if w.lower() not in _RANKW]
            words = words[-len(mine):] if mine else words
            if not words:
                ok = True
                continue
            if any(not (re.match(r'^[A-Z]$', w) or re.match(r'^[A-Z][a-z]{2,}$', w)) for w in words):
                ok = True            # OCR-damaged or not a name: not read
                continue
            def _match(w, m):
                return w[0].upper() == m[0].upper() or (len(w) >= 3 and len(m) >= 3 and _fz(w, m) >= 0.75)
            if any(all(_match(w, m) for w, m in zip(words, mine_full[k:])) for k in range(0, max(1, len(mine_full) - len(words) + 1))):
                ok = True
            else:
                seen.append(' '.join(words))
    return seen[0] if seen and not ok else None


def line_findings(o, raw=None, start=None, end=None):
    """All line rules of this file for one evidence line: [(code, message)]; raw/start/end: the source text and the quote's span in it (for MOMENT_NOT_PRINTED)"""
    if o.get('type') != 'evidence':
        return []
    out = []
    tx = texts(o)
    a = o.get('as_of') if isinstance(o.get('as_of'), str) else ''
    for p, t in tx:
        if _NO_TIE.search(t):
            out.append(('NOTE_NO_ANCHOR_TIE', '%s says that no anchor can tie the man to the unit: say what the anchors print (the heading, the signature, the surname) and why the quote alone leaves the line inferred' % p))
            break
    for p, t in tx:
        if a and _EMPTY.search(t):
            out.append(('NOTE_ASOF_UNSET_STALE', '%s says that as_of stays empty while as_of is %s: say how the day was set' % (p, a)))
            break
        if a and '/' not in a and _NOT_SET.search(t):
            out.append(('NOTE_ASOF_UNSET_STALE', '%s says that the date is not set and as_of is the span the text supports, while as_of is the one day %s' % (p, a)))
            break
    for p, t in tx:
        if _GLOSS.search(t):
            out.append(('NOTE_COLUMN_GLOSS', '%s glosses the column "aggregate present" (the men present who are not for duty): the table prints the heading only; drop the gloss or cite the source that defines the column' % p))
            break
    # moments only as printed
    window = None
    if isinstance(raw, str) and isinstance(start, int) and isinstance(end, int):
        window = raw[max(0, start - WINDOW_BEFORE):end + WINDOW_AFTER] + ' ' + ' '.join(x.get('text', '') for x in (o.get('anchor') or []) if isinstance(x, dict))
    if window is not None:
        mom = o.get('moment')
        if isinstance(mom, str):
            for k, rx in _MOMENT_WORDS.items():
                if re.search(r'\b' + k + r'\b', mom, re.I):
                    if not re.search(rx, window, re.I):
                        out.append(('MOMENT_NOT_PRINTED', 'moment %r: the passage prints no %s within %d characters before and %d after the quote (use "earlier in the day" or "later in the day", or anchor the printed hour)' % (mom, k, WINDOW_BEFORE, WINDOW_AFTER)))
                    break
        for p, t in tx:
            for m in _QUOTED_TIME.finditer(t):
                k = m.group(1).lower()
                if not re.search(r'\b' + k + r'\b', window, re.I):
                    out.append(('MOMENT_NOT_PRINTED', '%s puts "%s" in quotation marks as the source\'s own, and the passage does not print it' % (p, m.group(1))))
                    break
    if o.get('tier') == 'documented' and o.get('basis') != 'organization_table':
        miss = _given_missing(o)
        if miss:
            out.append(('NAME_GIVEN_OUTSIDE_DOC', 'the given name %s of %r is printed by neither the quote nor an anchor: a documented line carries what the quote or an anchor prints (DEC-QC20-NAME: make the line inferred, with derived_from where it supersedes, or carry the name as printed)' % (', '.join(miss), o['value']['name'])))
    for p, t in tx:
        for m in _PARTS.finditer(t):
            n, off, men = [int(x.replace(',', '')) for x in m.groups()]
            if n != off + men:
                out.append(('NOTE_PARTS_SUM', '%s gives %d, with %d officers and %d men in brackets: the parts add to %d' % (p, n, off, men, off + men)))
                break
    if o.get('tier') == 'documented' and isinstance(o.get('value'), dict):
        for p, t in texts({'value': o['value']}):
            if p.endswith('note') or p.endswith('detail'):
                m = _OTHER.search(t)
                if m:
                    out.append(('VALUE_NOTE_OTHER_PASSAGE', '%s gives a fact of another report (%r): a documented line carries what its quote or anchors print' % (p, m.group(0))))
                    break
    v = o.get('value')
    if o.get('unit_id') == 'US.SUP.MUSICIAN' and o.get('field') == 'roster' and isinstance(v, dict) and v.get('place') == 'the Army of the Potomac':
        if 'Scope of the passage:' not in (o.get('note') or ''):
            out.append(('MUSICIAN_SCOPE_UNSTATED', 'the place of the musicians roster is the one shared place (the roster identity); the note must say what body the passage concerns: "Scope of the passage: one regiment, the ..."'))
    stray = _stray_anchor(o)
    if stray:
        out.append(('STRAY_ANCHOR_NAME', 'an anchor prints the surname with %r, which conflicts with %r: it is another man of the surname' % (stray, o['value']['name'])))
    return out
