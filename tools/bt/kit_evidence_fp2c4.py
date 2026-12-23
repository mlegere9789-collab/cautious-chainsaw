"""FP4 fix lane C4 mechanical rules of the kit evidence checker (groups army-hq, us-12c, us-art-corps, us-cav, us-11c, us-art-reserve-horse),
hooked in kit_evidence_check.py beside kit_evidence_fp2aa.py.

FP4 re-read the 471 lines that the FP3 fix lanes changed, 42 family candidates and 400 control lines (78 confirmed defects, 133 borderline, 2 unreadable). The families below repeat as a template in the six groups of lane C4
and were probed over every line of the 26 groups (hits outside the six groups: docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp4/fix/FAMILIES-OTHER-C4.json):

    FP2C4_PAGE_NULL_SCAN_HELD         a line of a source whose scan is held under tmp/ (the table HELD_PAGE_SOURCES below: the (group, source) pairs of the six groups) with printed_page null: the running heads of the scan give the page
                                      (DEC-FP3Z-PAGES; the 69 lines of the six groups carry their page since FP4 lane C4)
    FP2C4_QUOTE_GLITCH_NOTE_SILENT    a quote in exact mode that keeps a word of the text layer's damage (a comma, semicolon or caret inside a lower-case word, a capital inside a word, 'Avith' for 'with', or a word of the table
                                      GLITCH_TOKENS) where neither the note, the value, the waivers nor the distinct basis names that word (DEC-FP1G-DAMAGE, DEC-FP1C-NOTES)
    FP2C4_UNIT_ONLY_BY_HEADING        a note that says the unit is 'named only by the report heading' on a line that carries an anchor and whose note does not say 'anchor': the anchor is a second passage that names the unit,
                                      so the sentence is false or incomplete (DEC-QC21-TIERSENTENCE)
    FP2C4_NOTE_FULLNAME_TWICE         a note that says twice that the full name is that of the organization table (the template sentence stood twice in the commander lines of the Eleventh Corps)
    FP2C4_NAME_MISREAD_NOTE_SILENT    a line with a NAME_TOKEN_MISREAD waiver that names the text layer's word ('where the text layer prints X') where the note does not name X: the note says what the layer prints
                                      (DEC-FP1A-NAMELETTER)
    FP2C4_FALSE_SENTENCE              a note, value note, waiver or distinct basis that holds a sentence that the second readers of FP4 found false and that was rewritten (the table FALSE_SENTENCES below names each and
                                      what the source prints)
    FP2C4_LEGIBLE_HEADING_DAMAGED     an image_row line whose note says that the quote is 'the nearest legible heading of the block' where the quote keeps a damaged word of the heading (the table
                                      DAMAGED_HEADING_WORDS: 'WnMAM' for William, 'Dbvih' for Devin, 'McIhtosh', 'Beaenie ... MBBBrrr' for Reserve ... Merritt)
"""
import json
import re

CODES = ('FP2C4_PAGE_NULL_SCAN_HELD', 'FP2C4_QUOTE_GLITCH_NOTE_SILENT', 'FP2C4_UNIT_ONLY_BY_HEADING', 'FP2C4_NOTE_FULLNAME_TWICE', 'FP2C4_NAME_MISREAD_NOTE_SILENT', 'FP2C4_FALSE_SENTENCE', 'FP2C4_LEGIBLE_HEADING_DAMAGED')
LINE_CODES = CODES
GROUP_CODES = ()
FP2C4_WARNING_CODES = ("FP2C4_QUOTE_GLITCH_NOTE_SILENT", "FP2C4_UNIT_ONLY_BY_HEADING", "FP2C4_NAME_MISREAD_NOTE_SILENT")

# (group, source id) of the lines whose scan is held (tmp/digits2/pdf, tmp/library) and whose printed page the running heads of the scan give; the six groups of lane C4
HELD_PAGE_SOURCES = {('army-hq', s) for s in ('ALEXANDER-1907', 'FREMANTLE-1864', 'LETTERMAN-1866', 'MN-1ST-1916', 'NJ-TOOMBS-1888', 'army-hq:0006', 'army-hq:0074', 'army-hq:0075', 'army-hq:0080', 'army-hq:0082',
                                              'army-hq:0150', 'army-hq:0171', 'army-hq:0172', 'army-hq:0176', 'army-hq:0177', 'army-hq:0179', 'army-hq:0181', 'army-hq:0182')} | \
                    {('us-12c', s) for s in ('NJ-FINAL-1891', 'NJ-TOOMBS-1888', 'us-12c:0168', 'us-12c:0172', 'us-12c:0273', 'us-12c:0274')} | {('us-cav', 'NJ-TOOMBS-1888')}

# words of the text layer's damage that the second readers of FP4 found kept in an exact quote with a silent note (and a few more of the same kind)
GLITCH_TOKENS = ('im,pedimenta', 'kiUed', 'ofllicer', 'Avithin', 'difierent', 'Eleveuth', 'Julyl', 'conmiissioned', 'pounaer', 'ArtiUery')
CAP_IN_WORD = re.compile(r"\b(?!(?:Mc|Mac|De|Di|Du|La|Le|Van|Von|Fitz)[A-Z])[A-Za-z][a-z]+[A-Z][a-z]+\b")
PUNCT_IN_WORD = re.compile(r"\b[a-z]{2,}[,;^][a-z]{3,}\b")
A_FOR_W = re.compile(r"\bA(?:vith\w*|vere|vas|vhich|vho|vhen|vhile)\b")
UNIT_ONLY = re.compile(r"named only by the report heading", re.I)
FULLNAME = re.compile(r"the full name\b[^.;]{0,50}\bis that of the organi[sz]ation table", re.I)
NAME_MISREAD = re.compile(r"where the text layer prints '([^']+)'")
LEGIBLE = re.compile(r"the quote is the nearest legible heading of the block", re.I)
DAMAGED_HEADING_WORDS = ('WnMAM', 'Dbvih', 'McIhtosh', 'Beaenie', 'MBBBrrr')

# (pattern, what the source prints): sentences found false by the second readers of FP4 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"were parked at Westminster during the battle"),
     "Ingalls prints that the wagon trains 'had been assembled at Westminster' in the paragraph that opens 'On July 1' (OR27-1 p. 221); no sentence says that they were parked there during the battle (p. 222: only a portion of the ammunition wagons and ambulances was brought up, the main trains kept to the rear and left, supplies were issued at Westminster)"),
    (re.compile(r"\bby an unstated time and stayed there"),
     "the report does not say how long the trains stayed at Westminster; it prints only that they 'had been assembled' there"),
    (re.compile(r"opens 'In addition to the revision of the ambulance system'"),
     "Letterman's paragraph on the flags begins 'I purchased flags' (p. 179); 'In addition to the revision of the ambulance system' stands in the middle of the paragraph before it (pp. 178-179)"),
    (re.compile(r"\(Schenck's returns\)"),
     "the postscript of Butterfield's dispatch (OR27-3 p. 303) names no return as the source of its list; Schenck's tri-monthly return of 20 June is the report enclosed with the letter (footnote, p. 301)"),
    (re.compile(r"the first reader's two points are both true"),
     "a note carries source reasoning only"),
]


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'exchange', 'place'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for it in (v.get('items') or []):
        if isinstance(it, dict) and isinstance(it.get('note'), str):
            out.append(it['note'])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    return out


def glitch_tokens(quote):
    toks = {t for t in GLITCH_TOKENS if t in quote}
    toks |= {m.group(0) for m in CAP_IN_WORD.finditer(quote)}
    toks |= {m.group(0) for m in PUNCT_IN_WORD.finditer(quote)}
    toks |= {m.group(0) for m in A_FOR_W.finditer(quote)}
    return toks


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    oid = str(o.get('id') or '')
    group = oid.split(':')[0]
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    texts = _texts(o)
    all_text = ' '.join(texts)
    if o.get('printed_page') is None and (group, o.get('source_id')) in HELD_PAGE_SOURCES:
        out.append(('FP2C4_PAGE_NULL_SCAN_HELD', 'printed_page is null although the scan of %s is held: the running head of the scanned page gives the page (DEC-FP3Z-PAGES)' % o.get('source_id')))
    if o.get('quote_mode') in (None, 'exact'):
        toks = glitch_tokens(quote)
        if toks and not any(t in all_text for t in toks):
            out.append(('FP2C4_QUOTE_GLITCH_NOTE_SILENT', "the quote keeps the text layer's damaged word %s and no note, value or waiver of the line names it: say what the layer prints and what the page prints (DEC-FP1G-DAMAGE)" % ', '.join(repr(t) for t in sorted(toks))))
    if UNIT_ONLY.search(note) and o.get('anchor') and 'anchor' not in note.lower():
        out.append(('FP2C4_UNIT_ONLY_BY_HEADING', "the note says the unit is named only by the report heading but the line carries an anchor: say which passage (anchor) names the unit and which names the man"))
    if len(FULLNAME.findall(note)) >= 2:
        out.append(('FP2C4_NOTE_FULLNAME_TWICE', 'the note says twice that the full name is that of the organization table: say it once'))
    w = o.get('waive_rules') if isinstance(o.get('waive_rules'), dict) else {}
    wm = w.get('NAME_TOKEN_MISREAD')
    if isinstance(wm, str):
        m = NAME_MISREAD.search(wm)
        if m and m.group(1) not in all_text.replace(wm, ''):
            out.append(('FP2C4_NAME_MISREAD_NOTE_SILENT', "the waiver says the text layer prints %r where the scan prints another word, and the note does not name it: say what the layer prints and what the page prints in the note" % m.group(1)))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2C4_FALSE_SENTENCE', 'the text holds a sentence that FP4 found false (%s)' % why))
    if LEGIBLE.search(note) and any(t in quote for t in DAMAGED_HEADING_WORDS):
        out.append(('FP2C4_LEGIBLE_HEADING_DAMAGED', "the note calls the quote 'the nearest legible heading of the block' but the quote keeps the layer's damaged words (%s): say what the layer prints and what the scan reads" % ', '.join(t for t in DAMAGED_HEADING_WORDS if t in quote)))
    return out
