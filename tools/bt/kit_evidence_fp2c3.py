"""FP4 fix lane C3 mechanical rules of the kit evidence checker (groups us-3c-1d, us-3c-2d, us-6c, us-5c), hooked in kit_evidence_check.py beside kit_evidence_fp2z.py.

FP4 re-read the 471 lines that the FP3 fix lanes changed (60 confirmed defects), 42 family candidates and 400 control lines; the second readers' rulings on the lines of lane C3 (fp4/second/s??.verdicts.jsonl)
named the families below, which were probed over every line of the 26 groups (hits outside the four groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp4/fix/FAMILIES-OTHER-C3.json):

    FP4C3_NOTE_OCR_MISPRINTS_UNNAMED   the template sentence 'The OCR misprints part of the line' of a corrected quote of the organization table, which names no token: the note says which word the text layer
                                       prints and what the scan prints (us-5c:0065 'eig'ht', 0091 'WeUington', 19 lines of the table of Fifth Corps)
    FP4C3_ROW_LABEL_LOST_FALSE         a row of the return of casualties whose note says 'The OCR lost the row label "X"' (or 'the label') where the text layer prints the label X between the heading of the brigade
                                       and the next heading (us-3c-1d:0108 to 0110: '3d Michigan', '5th Michigan', '40th New York' stand in the layer apart from their figures): say that the OCR prints the label
                                       apart from its figures (DEC-QC21-ROWLABEL)
    FP4C3_HEADING_NAMES_SILENT         an image_row line whose quote is the heading of a brigade or division with a name that the text layer misprints (table HEADING_MISPRINTS: 'Gbaham' for Graham, 'Hobabt Wabd' for Hobart Ward,
                                       'Keqis de Trobriahd' for Regis de Trobriand ...) where the note does not name the layer's word and the scan's (DEC-FP1G-DAMAGE, DEC-FP4C3-HEADINGS)
    FP4C3_UNIT_ONLY_HEADING_FALSE      a note that says the unit is named only by the report heading while an anchor of the line prints the regiment's designation (DEC-QC21-TIERSENTENCE; 77 lines carried the
                                       sentence, FP4 found it again on us-5c:0162, us-11c:0108-0110, us-12c:0097, us-2c-1d:0090 ...)
    FP4C3_NOTE_EDIT_HISTORY            a note that narrates an earlier version of the line ('The earlier note's ... was wrong'; DEC-QC23-EDITHISTORY removed 24 such sentences and the rule NOTE_EDIT_HISTORY missed this wording)
    FP4C3_PAGE_END_MISSING             a quote that holds the running head of the next page (an upper-case head and the folio printed_page + 1) without printed_page_end (DEC-QC27C-CROSSING; us-5c:0228)
    FP4C3_NAME_QUOTE_NO_IMAGE_READ     a corrected quote (ocr_corrected) of the Official Records whose correction replaces a word of a name, a figure, an ordinal or a spelled number that image_read can carry (every
                                       printed token is a token that the line itself states) without an image_read of the scan at 300 dpi: the 98 corrected quotes of the four groups at 130 to 170 dpi
                                       (DEC-FP1A-NAMELETTER, DEC-FP2Q-NAMEQUOTE, DEC-FP4C3-IMAGEREAD)
    FP4C3_PAGE_NULL_HELD               a line whose source has a scan held under tmp/ (qc25/HELD-INVENTORY.json) with printed_page null: the running heads of the scan give the page (DEC-FP3Z-PAGES; warning
                                       while the page lanes PG1 to PG4 and other lanes have not landed)
    FP4C3_FALSE_SENTENCE               a note, value note or waiver that holds a sentence that the second readers of FP4 found false and that was rewritten (table FALSE_SENTENCES: the scan is 302 ppi so no
                                       600 dpi reading exists; 'the OCR lost the row label'; the hour of the order for the fall of the general; ...)

The measure at the snapshot (fp4/fix/APPLIED-C3.md) and the reading of every hit are in QC-SWEEP-4-LOG.md ('FP4 fixes, lane C3')."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

CODES = ('FP4C3_NOTE_OCR_MISPRINTS_UNNAMED', 'FP4C3_ROW_LABEL_LOST_FALSE', 'FP4C3_HEADING_NAMES_SILENT', 'FP4C3_UNIT_ONLY_HEADING_FALSE', 'FP4C3_NOTE_EDIT_HISTORY', 'FP4C3_PAGE_END_MISSING',
         'FP4C3_NAME_QUOTE_NO_IMAGE_READ', 'FP4C3_PAGE_NULL_HELD', 'FP4C3_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP4C3_WARNING_CODES = ('FP4C3_NOTE_OCR_MISPRINTS_UNNAMED', 'FP4C3_UNIT_ONLY_HEADING_FALSE', 'FP4C3_NAME_QUOTE_NO_IMAGE_READ', 'FP4C3_PAGE_NULL_HELD')

HELD_INVENTORY = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'qc25', 'HELD-INVENTORY.json')
_STATE = {}

MISPRINTS_RX = re.compile(r'The OCR misprints part of the line')
LOST_LABEL_RX = re.compile(r'lost the (?:row )?label(?: "([^"]+)")?')
EDIT_HISTORY_RX = re.compile(r"\b(?:earlier|previous|former) note\b|\b(?:earlier|previous|former) (?:version|statement|reading)\b[^.]{0,60}\bwas wrong", re.I)
ONLY_HEADING_RX = re.compile(r'named only by the report heading', re.I)
DESIG_RX = re.compile(r"\b(?:\d+(?:st|d|nd|rd|th)|First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|Thirteenth|Fourteenth|Fifteenth|Sixteenth|Seventeenth|Eighteenth|Nineteenth|Twentieth|Thirtieth|Fortieth|Fiftieth|Sixtieth|Seventieth|Eightieth|Ninetieth|Hundredth|Hundred and \w+)\b[^.]{0,60}\b(?:Regiment|Infantry|Cavalry|Volunteers|Battery|Artillery|Sharpshooters|Reserves)\b", re.I)
HEAD_AFTER_RX = re.compile(r"(?<![A-Za-z])((?:[A-Z][A-Z'.]*\s+){1,6})(\d{1,4})(?=\s+[A-Za-z])")

# the text layer's misprints of the names of a heading of the return of casualties (read on the scans of OR27-1 pp. 177-180 at 300 dpi): layer word -> what the scan prints
HEADING_MISPRINTS = {
    'Gbaham': 'Graham', 'AlTOBEW': 'Andrew', 'Chables': 'Charles', 'Hobabt': 'Hobart', 'Wabd': 'Ward', 'HiBAU': 'Hiram', 'Bebdan': 'Berdan', 'Keqis': 'Regis', 'Trobriahd': 'Trobriand',
    'Bibmbt': 'Birney', 'Datid': 'David', 'Cuir.': 'Carr.', 'SwEir^Ea': 'Sweitzer', 'Stbono': 'Strong', 'Vinobnt': 'Vincent', 'Babdes': 'Barnes', 'HAHHiBAii': 'Hannibal',
    'Bubbank': 'Burbank', 'Eenkeb': 'Kenner', 'Gasrakd': 'Garrard', 'WnjjAM': 'William'}

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP4 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"is read on the scan at 600 dpi"),
     "the held page image of OR27-1 p. 152 is 302 ppi (pdfimages -list: JPX plus a JBIG2 mask), so a render at 600 dpi adds no reading; the last digit of the Sixth Corps aggregate of 31 July reads 3 or 8"),
    (re.compile(r"in the charge 'At this time General Spinola fell'"),
     "Farnum prints 'At about 5 p. m. we were informed by General Spinola ... that he had received orders ... for the purpose of assaulting'; the fall of General Spinola comes in the charge that follows and the report prints no hour for it"),
    (re.compile(r"so as_of is 22 July\. Not a figure of 2 July"),
     "Burling prints that the Sixth New Jersey was detailed to guard the wagon train at leaving Upperville and the Seventh New Jersey was detailed at Linden Station near noon of 23 July: the four regiments are those left after both"),
    (re.compile(r"No source prints the day on which Pulford was wounded"),
     "Michigan in the War (1882) p. 242 prints that the 5th Michigan went into action on 2 July at 4 P. M. and that the list of wounded included Colonel Pulford"),
    (re.compile(r"pp\. 602 and 604: 'Colonel Jeffords, commanding the Fourth Michigan'"),
     "OR27-1-R189 p. 602 prints 'Colonel Jeffords, commanding the Fourth Michigan' and p. 604 prints 'Colonel Jeffords, of the Fourth Michigan Volunteers'"),
    (re.compile(r"The scan of Craft p\. 112 is not held[^.]{0,120}so the column and its date are not read on the scan"),
     "the figures were read from the scan (pdf page 130) when the parent row was entered; no scan of Craft is held now and no crop of the reading is stored"),
    (re.compile(r"and that the claim for second lieutenant was allowed and paid afterwards: value\.rank"),
     "the quoted sentence of Stevens p. 345 ends at 'was still a first sergeant'; 'When he came home, the claim for second lieutenant was allowed and paid in full' is the next sentence"),
]


def reset():
    _STATE.clear()


def _texts(o):
    """[text] of the note, the value note, detail and statement, and the waivers"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    return out


def held_sources():
    """{source_id} of the sources whose scan PDF is held under tmp/ (qc25/HELD-INVENTORY.json)"""
    if 'held' not in _STATE:
        held = set()
        try:
            with open(HELD_INVENTORY, encoding='utf-8') as f:
                inv = json.load(f)
            for sid, rec in (inv.get('sources') or {}).items():
                p = rec.get('pdf')
                if p and os.path.exists(os.path.join(K.ROOT, p)):
                    held.add(sid)
        except (OSError, ValueError):
            pass
        _STATE['held'] = held
    return _STATE['held']


def _collapse(s):
    return re.sub(r'\s+', ' ', s).strip().lower()


def _label_window(src, o):
    """the text layer between the heading of the quote and the next heading or total row (max 2200 characters), collapsed"""
    off = o.get('offset')
    if not isinstance(off, int):
        return None
    raw = src.raw[off:off + 2600]
    cut = len(raw)
    for m in re.finditer(r'(?:First|Second|Third|Fourth) Brigade\.|Total\s+\w+\s+(?:Brigade|Division)', raw[40:]):
        cut = min(cut, m.end() + 40)
        break
    return _collapse(raw[:min(cut, 2200)])


def _name_image_read_ok(o, src):
    """True when the line corrects a name, figure, ordinal or number word of the text layer that image_read can carry, and does so without image_read"""
    try:
        import kit_evidence_digitread as DR
    except ImportError:
        return False
    r = src.fuzzy(o['quote'], o['offset'], radius=300)
    if not r:
        return False
    import bisect
    k = bisect.bisect_left(src.nmap, r['start'])
    e = bisect.bisect_right(src.nmap, r['end'] - 1)
    ocr = src.ntext[k:e].strip()
    if not any(h['start'] == o['offset'] for h in src.locate(ocr)):
        return False                                                # the reading does not begin at the line's offset (a displaced word, a bullet): image_read cannot carry it
    pool = DR.name_pool(o)
    hit = False
    for a, b, t in DR.token_diff(ocr, o['quote']):
        if t != 'replace':
            return False
        if re.sub(r'[\W_]', '', a).casefold() == re.sub(r'[\W_]', '', b).casefold():
            continue                                                # a mark only
        if DR.change_ok(a, b) or DR.change_numberword_ok(a, b) or DR.change_name_ok(a, b, pool):
            hit = True
        else:
            return False                                            # a word the line does not state: the note names it (image_read cannot carry it)
    return hit


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if MISPRINTS_RX.search(all_text):
        out.append(('FP4C3_NOTE_OCR_MISPRINTS_UNNAMED', "the note says 'The OCR misprints part of the line' and names no token: say which word the text layer prints and what the scan prints"))
    if EDIT_HISTORY_RX.search(all_text):
        out.append(('FP4C3_NOTE_EDIT_HISTORY', "the note narrates an earlier version of the line: a note carries source reasoning only (DEC-QC23-EDITHISTORY)"))
    if ONLY_HEADING_RX.search(note) and any(isinstance(a, dict) and isinstance(a.get('text'), str) and DESIG_RX.search(a['text']) for a in (o.get('anchor') or [])):
        out.append(('FP4C3_UNIT_ONLY_HEADING_FALSE', "the note says the unit is named only by the report heading, but an anchor of the line prints the regiment's designation: say that the unit is named by an anchor and the man by the quote (DEC-QC21-TIERSENTENCE)"))
    if o.get('quote_mode') == 'image_row' and quote:
        for bad, good in HEADING_MISPRINTS.items():
            if bad in quote and bad not in all_text:
                out.append(('FP4C3_HEADING_NAMES_SILENT', "the quote is a heading whose name the text layer misprints (%r for %r): the note names the layer's word and the scan's" % (bad, good)))
                break
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP4C3_FALSE_SENTENCE', 'the text holds a sentence that FP4 found false (%s)' % why))
    if isinstance(o.get('printed_page'), int) and quote and o.get('printed_page_end') is None:
        for m in HEAD_AFTER_RX.finditer(quote):
            if int(m.group(2)) == o['printed_page'] + 1 and len(m.group(1).strip()) >= 8:
                out.append(('FP4C3_PAGE_END_MISSING', "the quote holds the running head of the next page (%r, folio %d): it runs over a page break and carries printed_page_end %d (DEC-QC27C-CROSSING)" % (m.group(1).strip(), o['printed_page'] + 1, o['printed_page'] + 1)))
                break
    if o.get('printed_page') is None and o.get('source_id') in held_sources():
        out.append(('FP4C3_PAGE_NULL_HELD', "printed_page is null although the scan of the source is held: read the printed page from the running heads of the scan (DEC-FP3Z-PAGES)"))
    if src is not None and o.get('source_id') == 'OR27-1':
        m = LOST_LABEL_RX.search(note)
        if m and o.get('quote_mode') == 'image_row' and re.search(r'Brigade|Division', quote):
            label = m.group(1) or v.get('label_read')
            if isinstance(label, str) and len(label) >= 4:
                win = _label_window(src, o)
                if win and _collapse(label) in win:
                    out.append(('FP4C3_ROW_LABEL_LOST_FALSE', "the note says the OCR lost the row label %r, but the text layer prints it after the heading, apart from its figures: say so (DEC-QC21-ROWLABEL)" % label))
        if o.get('quote_mode') == 'ocr_corrected' and 'image_read' not in o and isinstance(o.get('offset'), int) and quote:
            try:
                if _name_image_read_ok(o, src):
                    out.append(('FP4C3_NAME_QUOTE_NO_IMAGE_READ', "the quote corrects a name, figure, ordinal or number word of the text layer that the line states, without image_read: read the scan at 300 dpi, store the crop and the scan-record entry (DEC-FP1A-NAMELETTER)"))
            except Exception:
                pass
    return out
