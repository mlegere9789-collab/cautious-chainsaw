"""QC-25 mechanical rules of the kit evidence checker, part B (hooked in kit_evidence_check.py beside the QC-25 part A rules, under --strict).

QC 25 read 300 lines independently (two readers) and confirmed 24 of the main sample (8.0%), 6 of the 150 changed lines (4.0%) and 2 of the 60 image-read lines (3.3%); the target is 2%. Part B took the day, tier,
value and conflict-key lines and the three families that the second reader's probes (qc25/second/s4.families.json) and the population probe found. Each family was probed over the 26 groups as they stood at the
QC-25 snapshot (the fixture tests/governance/fixtures/qc25c_defect_lines.json holds the lines as HEAD held them before the part B fixes), every hit was read against the source, the true ones were fixed, and the classes
a check can see are the rules below (all ERROR, in RULE_CODES so that a line can carry a reasoned waiver; QC-SWEEP-4-LOG.md, 'QC-25 fixes, part B'):

    REPORT_RETURN_NO_KEY          a casualties line whose basis is not a return and whose note or value.note says that the return (the revised statement, the addenda) gives another total than the total the line
                                  itself states (the sum of the kinds, the combined figure or value.total), and that carries neither a conflict key, a distinct_basis, a supersession nor a waiver: the report figure and the
                                  return figure of one unit are two statements of one loss (a key: both are carried, neither is chosen) or the line says in distinct_basis why they are not rivals (the figures agree on every kind
                                  they share and the return adds a kind that the report does not count). QC-17's NOTE_RETURN_FIGURE reads only a line with value.total (DEC-QC22-REVISED, DEC-QC23-REVISEDKEY, DEC-QC25C-RETURNKEY)
    TIER_SIBLING_QUOTE            an inferred organization-table line whose unit, source, offset and quote are those of a documented line of the same file: the same row of the same table is documented for one field of the
                                  unit and inferred for another (cs-anderson:0024 roster documented, 0025 commander inferred on the same quote); the tier of a table row is the table's (DEC-QC24C-TABLEHEADING,
                                  DEC-QC25C-SIBLINGTIER)
    NAME_TOKEN_MISREAD_HELD       a quote, anchor or basis text of a line of a volume of which a scan PDF is held that holds, at its place in the source, a word of a name that qc25/FIGURETOKENS-HELD.json marks as the
                                  text layer's misprint (the scan prints another word); FIGURE_TOKEN_MISREAD and CONTEXT_FIGURE_MISREAD read the same table for the figures of these sources (DEC-QC25C-HELDVOLUMES)
    ASSUMED_COMMAND_UNPRINTED     a commander line whose value.change.event is assumed_command while neither the quote nor an anchor prints the assuming of the command (devolved, assumed, took command, succeeded, relinquished
                                  it to, was placed in command): 'under command of Colonel Walker' prints the man in command on a day, not the day he took it (DEC-QC25C-ASSUMED)
"""
import json
import os
import re

CODES = ('REPORT_RETURN_NO_KEY', 'TIER_SIBLING_QUOTE', 'ASSUMED_COMMAND_UNPRINTED', 'NAME_TOKEN_MISREAD_HELD')

KINDS = ('killed', 'wounded', 'missing')


def _anchor_text(o):
    return ' '.join(a.get('text', '') for a in o.get('anchor') or [] if isinstance(a, dict))


# ------------------------------------------------------------------------------------------------------------------------------
# REPORT_RETURN_NO_KEY
_VERB = r"(?:gives|prints|has|shows|puts|counts|states|reports|reads|lists|numbers)"
_RETURN = re.compile(r"(?i)\b(?:the\s+)?(?:return|revised\s+statement|addenda)\b(?:\s+of\s+casualties)?(?:\s*\([^)]{0,60}\))?(?:'s)?\s+(?:row\s+)?" + _VERB + r"\b(?P<rest>[^.;]{0,260})")
_FIRST = re.compile(r"^\s*(?:the\s+(?:brigade|regiment|division|battery|batteries|two batteries)\s+|about\s+)?(\d[\d,]*)(?!\s*(?:killed|wounded|missing|captured|enlisted|officers?|men\b|horses|\+|and\s+\d))")
_KINDNUM = re.compile(r"(?:(\d[\d,]*)\s+officers?\s+and\s+)?(\d[\d,]*)(?:\s*\+\s*(\d[\d,]*))?\s+(?:enlisted\s+)?(?:men\s+)?(?:killed|wounded|missing|captured)(?:\s*\((\d[\d,]*)\))?")
_INALL = re.compile(r"(\d[\d,]*)\s+in\s+(?:all|total)")
_TOTAL = re.compile(r"\btotal\s+(?:of\s+)?(\d[\d,]*)")


def _num(s):
    return int(s.replace(',', ''))


def own_total(v):
    """the total the line states: value.total, else the sum of the kinds (totals, or officers + enlisted), else the combined figures; None when it states none"""
    if not isinstance(v, dict):
        return None
    t = v.get('total')
    if isinstance(t, int) and not isinstance(t, bool):
        return t
    s, seen = 0, False
    for k in KINDS:
        d = v.get(k)
        if isinstance(d, dict) and d:
            if isinstance(d.get('total'), int):
                s += d['total']
                seen = True
            else:
                for f in ('officers', 'enlisted'):
                    if isinstance(d.get(f), int):
                        s += d[f]
                        seen = True
    for c in v.get('combined') or []:
        if isinstance(c, dict) and isinstance(c.get('total'), int):
            s += c['total']
            seen = True
    return s if seen else None


def return_figure(sentence_tail):
    """the total that the clause after 'the return gives' states: a figure ('gives 13 (2 killed ...)'), 'N in all', 'total N', or the sum of the numbers in front of killed, wounded and missing; None when it states none"""
    m = _FIRST.match(sentence_tail)
    if m:
        return _num(m.group(1))
    m = _INALL.search(sentence_tail) or _TOTAL.search(sentence_tail)
    if m:
        return _num(m.group(1))
    ks = _KINDNUM.findall(sentence_tail)
    if ks:
        tot = 0
        for a, b, c, d in ks:
            mine = sum(_num(x) for x in (a, b, c) if x)
            if d and _num(d) != mine:
                return _num(d)                              # a figure in parentheses that is not the kind's own sum is the total of the whole statement
            tot += mine
        return tot
    return None


def return_key_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'casualties' or o.get('basis') in ('casualty_return', 'derived', 'abstract_return', 'corrected_return'):
        return []
    if o.get('conflict') or o.get('distinct_basis') or o.get('supersedes') or not isinstance(o.get('value'), dict):
        return []
    v = o['value']
    own = own_total(v)
    if not own:
        return []
    texts = [o.get('note') if isinstance(o.get('note'), str) else '', v.get('note') if isinstance(v.get('note'), str) else '']
    for t in texts:
        for sent in re.split(r'(?<=[.;])\s+(?=[A-Z])', t):
            if re.search(r'(?i)\bsame\s+(?:figures?|totals?|numbers?|row|as|\d)', sent):
                continue
            for m in _RETURN.finditer(sent):
                n = return_figure(m.group('rest'))
                if n and n != own and 0.5 * own <= n <= 1.7 * own:
                    return [('REPORT_RETURN_NO_KEY', 'the note says the return gives %d for the loss this line states as %d, and the line carries no conflict key and no distinct_basis: the report figure and the return figure of one unit are '
                             'alternatives of one conflict set (key: unit|casualties|loss-at-gettysburg, alt A the return row, alt B the report), or distinct_basis says why they are not rivals (they agree on every kind they share) '
                             '(DEC-QC25C-RETURNKEY)' % (n, own))]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# TIER_SIBLING_QUOTE
def _alnum(x):
    return re.sub(r'[^a-z0-9]', '', (x or '').lower())


def _value_printed(o):
    """True when every word of value.name (a commander or officer) or of value.designation (a roster line) stands in the quote: the line's value is what the quote prints, so no other passage is needed for the tier"""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    label = v.get('name') if isinstance(v.get('name'), str) else v.get('designation')
    if not isinstance(label, str):
        return False
    q = _alnum(o.get('quote'))
    words = [_alnum(w) for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9'.\-]*", label)]
    words = [w for w in words if len(w) >= 3 or w.isdigit()]
    return bool(words) and all(w in q for w in words)


def sibling_tier_findings(o, lines):
    if o.get('type') != 'evidence' or o.get('tier') != 'inferred' or o.get('basis') != 'organization_table' or o.get('field') != 'commander' or not lines or o.get('unit_id') is None or not _value_printed(o):
        return []
    key = (o.get('unit_id'), o.get('source_id'), o.get('report_id'), o.get('offset'), o.get('quote'))
    for lid, s in lines.items():
        if lid == o.get('id') or not isinstance(s, dict) or s.get('type') != 'evidence' or s.get('tier') != 'documented' or s.get('basis') != 'organization_table':
            continue
        if (s.get('unit_id'), s.get('source_id'), s.get('report_id'), s.get('offset'), s.get('quote')) == key and s.get('as_of') == o.get('as_of'):
            return [('TIER_SIBLING_QUOTE', 'the line is inferred, but %s (same unit, same quote at the same offset, a row of the same table) is documented on the same days: the tier of a table row is the table\'s; make it documented like its sibling, '
                     'or say in waive_rules what separates the two fields (DEC-QC25C-SIBLINGTIER)' % lid)]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# ASSUMED_COMMAND_UNPRINTED
ASSUMING = re.compile(r"(?i)devolv|assum|resum|accident|give\s+up\s+the\s+command|surrender|interval\s+between|sick\s+leave|suffered\s+so\s+greatly|leaving\s+no\s+(?:field\s+)?o[a-z]*|after\s+the\s+(?:second|first|third)\s+charge|\btook\s+(?:the\s+)?(?:command|charge)|taken\s+(?:the\s+)?(?:command|charge)|take\s+(?:the\s+)?(?:command|charge)|succeed|relinquish|\bturn(?:ed|ing)?\b[^.;]{0,60}\bover\b|"
                      r"received\s+the\s+command|fell\s+(?:to|upon|on)|placed\s+(?:\w+\s+)?in\s+command|put\s+in\s+command|left\s+(?:the\s+)?(?:ranking|under\s+the\s+command|in\s+command)|assigned\s+to\s+(?:this\s+)?command|ordered\s+to\s+(?:the\s+)?command|assigned\s+to\s+(?:the\s+)?command|(?:was|were)\s+relieved|"
                      r"command\s+(?:was\s+)?(?:given|passed|transferred)|in\s+(?:his|the)\s+place|the\s+command\s+of\s+the\s+(?:regiment|brigade|division|corps|battery)\s+(?:then\s+)?(?:fell|passed)|having\s+been\s+(?:wounded|killed)|being\s+(?:wounded|killed|disabled)|"
                      r"(?:wounded|killed|disabled)[^.;]{0,80}\bcommand\b|\bcommand\b[^.;]{0,80}(?:wounded|killed|disabled|absent|sick)|\bthen\s+(?:in\s+)?command|\bnow\s+(?:in\s+)?command|\blater\s+command|\bafterward")


def assumed_command_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'commander' or not isinstance(o.get('value'), dict):
        return []
    ch = o['value'].get('change')
    if not isinstance(ch, dict) or ch.get('event') != 'assumed_command':
        return []
    if ch.get('date') is None:
        return []                                           # an undated succession is the table's order of names or a signature (the line carries no claim of the day he took it)
    if ASSUMING.search((o.get('quote') or '') + ' ' + _anchor_text(o)):
        return []
    return [('ASSUMED_COMMAND_UNPRINTED', 'value.change.event is assumed_command, but neither the quote nor an anchor prints the assuming of the command (devolved, assumed, took command, succeeded, relinquished it to): '
             '"in command" prints the man in command on a day, not the day he took it; set the event to other, or anchor the sentence that prints the assuming (DEC-QC25C-ASSUMED)')]


# ------------------------------------------------------------------------------------------------------------------------------
# the held volumes: FIGURE_TOKEN_MISREAD, CONTEXT_FIGURE_MISREAD and NAME_TOKEN_MISREAD_HELD for the sources of which a scan PDF is held (DEC-QC25C-HELDVOLUMES)
# qc25/FIGURETOKENS-HELD.json lists, per source, the places of the text layer that the scan prints otherwise: 'misread' (figures) and 'names_misread' (letters of a name): [source id, offset of the word in the source text,
# the layer's word, the scan's word, leaf, printed page]. A line of such a source that holds the layer's word at that place in a quote, an anchor or a basis text, and does not correct it with image_read, hits.
HELD_TABLE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'qc25', 'FIGURETOKENS-HELD.json')
_HELD = {}


def held_table(path=None):
    p = path or HELD_TABLE
    if p not in _HELD:
        try:
            with open(p, encoding='utf-8') as f:
                d = json.load(f)
        except (OSError, ValueError):
            d = None
        idx = {}
        if d:
            for kind in ('misread', 'names_misread'):
                for r in d.get(kind) or []:
                    idx.setdefault(r[0], {}).setdefault(r[1], (kind, r))
        _HELD[p] = (d, idx)
    return _HELD[p]


def _passages(o):
    out = []
    ir = o.get('image_read')
    if isinstance(o.get('quote'), str) and isinstance(o.get('offset'), int):
        out.append(('quote', o['quote'], o['offset'], isinstance(ir, dict) and isinstance(ir.get('printed_reading'), str)))
    for a in o.get('anchor') or []:
        if isinstance(a, dict) and isinstance(a.get('text'), str) and isinstance(a.get('offset'), int):
            out.append(('anchor', a['text'], a['offset'], False))
    for b in o.get('as_of_basis') or []:
        if isinstance(b, dict):
            if isinstance(b.get('text'), str) and isinstance(b.get('offset'), int):
                out.append(('as_of_basis', b['text'], b['offset'], False))
            c = b.get('context')
            if isinstance(c, dict) and isinstance(c.get('text'), str) and isinstance(c.get('offset'), int):
                out.append(('context', c['text'], c['offset'], False))
    return out


def held_findings(o, raw=None, path=None):
    """FIGURE_TOKEN_MISREAD / CONTEXT_FIGURE_MISREAD / NAME_TOKEN_MISREAD_HELD for a line of a held volume: raw is the text of the line's source (None: not read)"""
    if o.get('type') != 'evidence' or not raw:
        return []
    d, idx = held_table(path)
    mine = idx.get(o.get('source_id'))
    if not mine or (o.get('quote_mode') or 'exact') == 'image_row':
        return []
    import bisect
    offs = sorted(mine)
    for what, text, off, corrected in _passages(o):
        span = off + int(len(text) * 1.25) + 8
        lo, hi = bisect.bisect_left(offs, off), bisect.bisect_left(offs, span)
        flat = text.replace('\n', ' ')
        for k in range(lo, hi):
            kind, r = mine[offs[k]]
            word, scan = r[2], r[3]
            if raw.find(word, off, span) > offs[k] or raw[offs[k]:offs[k] + len(word)] != word:
                continue
            if word not in flat:
                continue                                        # the passage prints the page's reading (a corrected quote) or is cut short of this place
            if corrected and what == 'quote' and scan in flat:
                continue
            if kind == 'misread':
                code = 'CONTEXT_FIGURE_MISREAD' if what == 'context' else 'FIGURE_TOKEN_MISREAD'
                how = 'correct the quote with image_read (ocr_corrected)' if what == 'quote' else 'cut the passage short of the figure or carry the claim by another passage'
            else:
                code, how = 'NAME_TOKEN_MISREAD_HELD', 'correct the quote with image_read (ocr_corrected, kind name), cut the anchor short of the word, name the misprint in the note, or waive with the scan reading'
            return [(code, 'the %s holds "%s" as the text layer of %s prints it (leaf %s, printed page %s), but the scan prints "%s" there (qc25/FIGURETOKENS-HELD.json, offset %d): %s (DEC-QC25C-HELDVOLUMES)'
                     % (what, word, o.get('source_id'), r[4], r[5], scan, offs[k], how))]
    return []


def line_findings(o, lines=None, raw=None):
    """All line rules of this file for one evidence line: [(code, message)]; lines: {id: line} of the file (for TIER_SIBLING_QUOTE); raw: the text of the line's source (for the held volumes)"""
    if o.get('type') != 'evidence':
        return []
    return return_key_findings(o) + sibling_tier_findings(o, lines) + assumed_command_findings(o) + held_findings(o, raw)
