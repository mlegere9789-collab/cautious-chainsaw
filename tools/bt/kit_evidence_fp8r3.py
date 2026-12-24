"""FP8 residual lane R3 rules of the kit evidence checker (hooked in kit_evidence_check.py beside kit_evidence_fp8c.py).

The three FP8 fix lanes (A: seven us groups; B: the 13 cs groups; C: six us groups) listed the hits of their families outside their own groups and the lines they had not read. Lane R3 read each of those lines
against the scan (300 dpi crops, note readings fp8r3-*) and probed the 26 groups for the families. The families that the reading showed, and that a quote can carry again, are held here:

    FP8R3_LAYER_WORD_SILENT          a quote that keeps a word or a mark of the text layer that differs from the page ('Penn sylvania' and 'Gettys burg' where the page prints 'Penn-' / 'sylvania' and 'Gettys-' / 'burg',
                                     'July Ist' for the old-style 1 of 'July 1st', 'Mcintosh' and 'Mclntosh' for 'McIntosh', 'Alexan der's' at the cut edge of a page, 'jr..') where no text of the line names the word
    FP8R3_HYPHEN_SPACE_SILENT        a quote with a space before a hyphen inside a word ('forty -second', 'latter -while', 'Sixty -ninth') where no text of the line names the layer's spacing (the print has the compound unbroken
                                     or has no mark at all; DEC-FP8A-HYPHENSPACE declared the spacing a convention, lane R3 named it on all 22 quotes: the convention is now a note on each line)
    FP8R3_GLYPH_SILENT               a quote with a bullet, a square or a caret that stands between words ('with • 348 men') where no text of the line speaks of the mark (a speck, a blot, a bullet, a square, a caret)
    FP8R3_BRACKET_SPACE_SILENT       a quote with a space before a closing bracket ('[C. B. ] Griffin', '[Timothy E. ] Ellsworth') where no text of the line speaks of the closing bracket (the page sets the bracket
                                     directly after the full stop, with at most a thin space)
    FP8R3_MARK_SPACING_SILENT        a quote with a space before a comma ('Artillery , Lieut.', 'of , them all') or a doubled full stop ('David M.. Jones', 'wounded.. Captain') where no text of the line speaks of
                                     the comma or the full stops (the page prints the comma tight, a speck, a dotted leader or one full stop)
    FP8R3_DASH_FORM_SILENT           a quote that writes a dash of the passage as a spaced hyphen ('July 16. - Moved') where no text of the line speaks of the dash or the hyphen (DEC-SCANAPPLY2-CFIX-2: the
                                     quote's form is a normalisation, and the note says so; lane A's family 'dash printed as spaced hyphen', us-5c:0164)
    FP8R3_UNIT_BY_CAPTAIN_DOCUMENTED a line at tier documented whose quote names a battery or a section by its captain only ('Captain Cooper's battery', 'Captain Marye's section', 'Captain Ross' battery') with no
                                     designation (a letter, an ordinal with Battery or Artillery, a state) in the quote: the battery is read from the organization table, so the line is inferred
                                     (DEC-FP8A-BATTERYTIER, DEC-FP8R3-BATTERYTIER); a battery that the plan itself names by its captain (the Confederate horse artillery: Hart, Moorman, Chew, Breathed, McGregor) is the
                                     unit of the line and no hit: the rule reads a quote of a unit whose name carries no surname of the quote only by the form 'Captain X's battery / section'

The rules stand at error: the 26 groups hold no hit after the lane's edits (fp8/fix/APPLIED-R3.md)."""
import re

CODES = ('FP8R3_LAYER_WORD_SILENT', 'FP8R3_HYPHEN_SPACE_SILENT', 'FP8R3_GLYPH_SILENT', 'FP8R3_BRACKET_SPACE_SILENT', 'FP8R3_MARK_SPACING_SILENT', 'FP8R3_DASH_FORM_SILENT', 'FP8R3_UNIT_BY_CAPTAIN_DOCUMENTED')
LINE_CODES = CODES
GROUP_CODES = ()
FP8R3_WARNING_CODES = ()

# (pattern of the word as the text layer prints it, the word, what the page prints)
LAYER_WORDS = [
    (re.compile(r"\bPenn sylvania\b"), 'Penn sylvania', "Penn-sylvania at a line end (Pennsylvania at Gettysburg vol. 2 p. 1067)"),
    (re.compile(r"\bGettys burg\b"), 'Gettys burg', "Gettys-burg at a line end (Pennsylvania at Gettysburg vol. 2 p. 1099)"),
    (re.compile(r"\bJuly Ist\b"), 'Ist', "July 1st, the 1 an old-style figure (New York at Gettysburg vol. 1 p. 308)"),
    (re.compile(r"\bMcintosh"), 'Mcintosh', "McIntosh with a capital I (OR27-2 pp. 290 and 356; Brooke-Rawle p. 279)"),
    (re.compile(r"\bMclntosh"), 'Mclntosh', "McIntosh (Alexander p. 368)"),
    (re.compile(r"\bAlexan der's"), 'Alexan der', "Alexan-der's at the cut edge of the page (OR27-2 p. 348)"),
    (re.compile(r"\bjr\.\."), 'jr..', "jr. and a second mark at the limit of the scan (OR27-1 p. 188)"),
    (re.compile(r"\boftdecimated\b"), 'oftdecimated', "oft-decimated, broken at a line end (Walker p. 280)"),
    (re.compile(r"\bllth\b"), 'llth', "11th, the number in digits (OR27-2 p. 330; Pennsylvania at Gettysburg vol. 2 pp. 1000 and 1020)"),
]

_GLYPH = re.compile(r"(?:(?<=\s)|^)[•■□]+(?=\s|$)|[A-Za-z0-9][•■]|[•■][A-Za-z0-9]")
_GLYPH_TALK = re.compile(r"(?i)bullet|speck|square|caret|blot|stroke|stray|dot\b")
_BRACKET_SPACE = re.compile(r"[A-Za-z0-9.] \]")
_COMMA_SPACE = re.compile(r"[A-Za-z0-9] ,")
_DOUBLE_STOP = re.compile(r"[A-Za-z0-9]\.\.(?!\.)")
_DASH_FORM = re.compile(r"[A-Za-z0-9.,;] - [A-Za-z0-9]")
_HYPHEN_SPACE = re.compile(r"([A-Za-z0-9']+) -([A-Za-z0-9']+)")
_HYPHEN_TALK = re.compile(r"(?i)space before the hyphen|stray hyphen|hyphen between|spaced hyphen|with a space where|em dashes? ")
_BY_CAPTAIN = re.compile(r"\b(?:battery|section|guns?)\s+of\s+(?:Capt(?:ain|\.)|Lieut(?:enant|\.))\s+(?:\[?[A-Z]\.?\]?\s*)*[A-Z][\w'\-]+"
                         r"|\b(?:Capt(?:ain|\.)|Lieut(?:enant|\.))\s+(?:\[?[A-Z]\.?\]?\s*)*[A-Z][\w'\-]+'s?\s+(?:battery|section)\b")
_DESIGNATION = re.compile(r"(?i)\bBattery\s+[A-Z]\b|\([A-Z],\s|\b(?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|1st|2d|3d|\d+(?:st|nd|d|rd|th))\b[^.]{0,30}\b(?:Battery|Artillery|Light)\b"
                          r"|\b(?:Virginia|Maryland|Georgia|Carolina|Louisiana|Alabama|Mississippi|Pennsylvania|New York|Maine|Massachusetts|Ohio|Rhode Island|Connecticut|Jersey|Wisconsin|Indiana|Michigan|Vermont|Illinois)\b")
_TABLE = ('organization_table', 'casualty_return', 'corrected_return', 'abstract_return', 'ordnance_return', 'return', 'strength_return')


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'scope', 'exchange'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for it in (v.get('items') or v.get('weapons') or v.get('pieces') or []):
        if isinstance(it, dict) and isinstance(it.get('note'), str):
            out.append(it['note'])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    out.extend(c for c in (o.get('checks') or []) if isinstance(c, str))
    return out


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    alltext = ' '.join(_texts(o))
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if q:
        for rx, word, prints in LAYER_WORDS:
            if rx.search(q) and word not in alltext:
                out.append(('FP8R3_LAYER_WORD_SILENT', "the quote keeps the text layer's %r where the page prints %s, and no text of the line names it: say what the layer prints and what the scan prints, with the 300 dpi crop as a note reading" % (word, prints)))
        silent = [m.group() for m in _HYPHEN_SPACE.finditer(q) if m.group().lower() not in alltext.lower()]
        if silent and not _HYPHEN_TALK.search(alltext):
            out.append(('FP8R3_HYPHEN_SPACE_SILENT', "the quote has a space before a hyphen inside a word (%r) and no text of the line names the layer's spacing: say what the layer prints and what the page prints, with the 300 dpi crop as a note reading (DEC-FP8A-HYPHENSPACE)" % silent[0]))
        if _GLYPH.search(q) and not _GLYPH_TALK.search(alltext) and o.get('quote_mode') != 'image_row':
            out.append(('FP8R3_GLYPH_SILENT', "the quote keeps a bullet or a square of the text layer (%r) and no text of the line speaks of the mark: say what the layer prints and what the page has there" % _GLYPH.search(q).group()))
        if _BRACKET_SPACE.search(q) and not re.search(r"(?i)closing bracket", alltext) and o.get('quote_mode') != 'image_row':
            out.append(('FP8R3_BRACKET_SPACE_SILENT', "the quote has a space before a closing bracket (%r) and no text of the line speaks of the closing bracket: say what the layer prints and what the page sets there, with the 300 dpi crop as a note reading" % q[max(0, _BRACKET_SPACE.search(q).start() - 8):_BRACKET_SPACE.search(q).end() + 1]))
        ds = [m.group() for m in _DOUBLE_STOP.finditer(q) if m.group() not in alltext]
        if (_COMMA_SPACE.search(q) or ds) and o.get('quote_mode') != 'image_row' and not re.search(r"(?i)\bcommas?\b|\bfull stops?\b", alltext):
            out.append(('FP8R3_MARK_SPACING_SILENT', "the quote has a space before a comma or a doubled full stop (%r) and no text of the line speaks of the comma or the full stops: say what the layer prints and what the page prints there, with the 300 dpi crop as a note reading" % (_COMMA_SPACE.search(q) or _DOUBLE_STOP.search(q)).group()))
        if _DASH_FORM.search(q) and o.get('quote_mode') != 'image_row' and not re.search(r"(?i)\bdash|hyphen", alltext):
            out.append(('FP8R3_DASH_FORM_SILENT', "the quote writes a dash of the passage as a spaced hyphen (%r) and no text of the line says so: the quote's form is a normalisation (the checker matches dashes and hyphens alike); say it in the note" % _DASH_FORM.search(q).group()))
        if o.get('tier') == 'documented' and o.get('basis') not in _TABLE and _BY_CAPTAIN.search(q) and not _DESIGNATION.search(q) and not any(isinstance(a, dict) and _DESIGNATION.search(a.get('text', '')) for a in (o.get('anchor') or [])):
            out.append(('FP8R3_UNIT_BY_CAPTAIN_DOCUMENTED', "the quote names the battery or the section by its captain only (%r) and neither the quote nor an anchor prints its designation: the battery is read from the organization table, so the line is inferred" % _BY_CAPTAIN.search(q).group()))
    return out
