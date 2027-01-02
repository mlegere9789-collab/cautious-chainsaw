"""FP6 probe lane mechanical rules of the kit evidence checker (all 26 groups), hooked in kit_evidence_check.py beside kit_evidence_fp5p.py.

FP6 read a control sample of 800 lines (33 confirmed defects, 4.12 %; all of them note and quote fidelity). The probe scripts tools/bt/fp6_probe_<family>.py ran the six families (G1 to G6) over every line of
the 26 groups; every hit was read against the held text and the scan, the true faults were fixed (docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp6/fix/APPLIED-PROBE-VERIFY.jsonl) and a rule stands at error when no
hit is left in the 26 groups. Hits on the ids that the fix lanes E1 to E3 own (fp6/fix/IDS-E*.json) were not touched: they are listed in fp6/fix/PROBE-HANDOVER.json and the rules that fire on such an id are
kept at warning until the owner lane has fixed it (FP6P_WARNING_CODES; DEC-FP6P-RULES).

    FP6P_TOTAL_LABEL_PRINTED        G2: a note that says the text layer lacks THIS row's label ('The OCR of this page lacks this row label') of a total row where the layer prints the label Total in the block of the
                                    brigade, with its figures detached or dropped (FP2D3_TOTAL_LABEL_PRINTED needs the figures to follow the label; the layer prints 'Total .' alone, cs-heth:0061, cs-anderson:0077)
    FP6P_MOST_LABELS_PRINTED        G2: 'the OCR lacks most row labels' on a page where the layer prints most of them (OR27-2 pp. 346, 714, 716: 17 of 20 labels on p. 714, cs-cav:0152)
    FP6P_CORRECTION_UNNAMED         G3: an ocr_corrected quote without image_read that replaces a token of the layer (the token diff of kit_evidence_digitread) where neither the layer's word nor the scan's stands in any text of the
                                    line (the rule FP4C3_NAME_QUOTE_NO_IMAGE_READ covers OR27-1 only and asks for image_read; this one asks that the note name every replaced token, on every volume)
    FP6P_PRINTED_TOTAL_NOT_SUM      G5: a total row whose printed figures differ by 3 or more in a column from the sum of the regiment rows of the same table (every regiment of the brigade has its line, the layer prints no Staff row in
                                    the block) where no text of the line says that the print does not add or carries the computed figure of that column (DEC-QC21-PRINTSUM)
    FP6P_ORDINAL_DAMAGED_SILENT     G1/G4: an image_row quote that opens with a damaged ordinal ('(iOth', ']5th', "I'lyth") where label_read gives the ordinal of the row and no text of the line names the layer's token
    FP6P_MISPRINT_TOKEN_SILENT      G1: a quote that keeps a word or name of the table MISPRINTS (each read against the scan: 'Gbaham' for Graham, 'HiU' for Hill, 'Lonffstreet' ...) where no text of the line names that token
    FP6P_FALSE_SENTENCE             a note that holds a sentence that the probe found false and that was rewritten (table FALSE_SENTENCES)

G4 (offset or quote in the wrong row) and G6 (a time of day that the report does not print) were probed (tools/bt/fp6_probe_g4.py, fp6_probe_g6.py): the true faults of G4 are on ids of lane E3 (cs-johnson:0063); G6 could
not be made exact (every time claim of a note about another report would need that report): the one sentence fixed here is in FALSE_SENTENCES, the rest is recorded in PROBE-HANDOVER.json."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fp5_probe_common as PC
import fp6_probe_g2 as G2
import kit_evidence_lib as K

CODES = ('FP6P_TOTAL_LABEL_PRINTED', 'FP6P_MOST_LABELS_PRINTED', 'FP6P_CORRECTION_UNNAMED', 'FP6P_PRINTED_TOTAL_NOT_SUM', 'FP6P_ORDINAL_DAMAGED_SILENT', 'FP6P_MISPRINT_TOKEN_SILENT', 'FP6P_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
# a rule that fires on an id of the fix lanes E1 to E3 stays at warning until that lane has fixed the id (fp6/fix/PROBE-HANDOVER.json). Lane E3 landed (b1cb6a15) and fixed its ids: on the merged tree five rules have no hit and stand at error;
# lane E1 landed too (e1913abd); FP6P_MISPRINT_TOKEN_SILENT still fires on three ids of lane E2 (us-2c-1d:0096, 0445, 0448) and stays at warning
FP6P_WARNING_CODES = ()          # promoted to error by FP7 lane R (DEC-FP7R-PROMOTE): the 26 groups hold no hit

# pages whose text layer prints most of the row labels (read on the layer pages: OR27-2 p. 714 prints 12 of the 14 rows of Inclosure No. 3, p. 346 prints 5 of the 6 regiments and the batteries, p. 716 as the reader of cs-cav:0292 found)
MOST_LABELS_PAGES = {('OR27-2', 346), ('OR27-2', 714), ('OR27-2', 716)}
MOST_RX = re.compile(r"\b(?:lacks?|loses?|lost|misses)\b[^.;]{0,30}\bmost\b[^.;]{0,20}\brow labels?\b", re.I)

# text-layer misprints that quotes keep (each read against the scan at 300 dpi in the FP6 probe lane, or named by a sibling line that had read it): layer word -> what the scan prints
MISPRINTS = {
    'commandiug': 'Commanding', 'compaii': 'Company', 'totalt': 'Total\u2020', 'woimded': 'wounded', 'jamts': 'James', 'thoiaas': 'Thomas', 'battahon': 'Battalion', 'battauon': 'Battalion',
    'jolmston': 'Johnston', 'williaui': 'William', 'cliristie': 'Christie', 'haebis': 'Harris', 'andeew': 'Andrew', 'costbb': 'Coster', 'chablbs': 'Charles', 'amsbero': 'Amsberg', 'krzyzawowski': 'Krzyzanowski',
    'ldeut': 'Lieut', 'frbemak': 'Freeman', 'ctol': 'Col', 'hiu': 'Hill', 'lonffstreet': 'Longstreet', 'nbill': 'Neill', 'thohas': 'Thomas', 'alsxahdsr': 'Alexander', 'shales': 'Shaler', 'hbnby': 'Henry',
    'torbebt': 'Torbert', 'gbaham': 'Graham', 'altobew': 'Andrew', 'chables': 'Charles', 'mcdocaall': 'McDougall', 'abchibau': 'Archibald', 'colgrote': 'Colgrove', 'georob': 'George', 'tliird': 'Third',
    'tldrd': 'Third', 'driytuh': 'Brigade', 'mrst': 'First', 'mckrrn': 'McKeen', 'cforps': 'Corps', 'ramsem': 'Ramseur', 'laiv': 'Law', 'gamiett': 'Garnett', 'lirigade': 'Brigade', 'sntith': 'South',
    'cardhna': 'Carolina', 'schfenkl': 'Schenkl', 'hotohkiss': 'Hotchkiss',
    # read by earlier lanes on the scan and still kept silent in a sibling line of the family (the ids of lane E1 and E3 that carry them: PROBE-HANDOVER.json)
    'lysandbr': 'Lysander', 'heney': 'Henry', 'cajit': 'Capt', 'gten': 'Gen', 'cctler': 'Cutler', 'imder': 'under', 'jnen': 'men', 'euegood': 'Ellegood', 'watnwrioiit': 'Wainwright', 'behwiging': 'belonging',
}

FALSE_SENTENCES = [
    (re.compile(r"The succession is the evening of the final assault\."),
     "Haskell's narrative prints no hour for Meade's arrival after the repulse of the final assault of 3 July: the day is the one the passage and Hancock's note give, the hour is not printed (FP6 probe G6)"),
]

CLAIM_RX = G2.CLAIM_RX


def _text(o):
    return PC.alltext(o)


def _total_label_findings(o, src):
    if o.get('quote_mode') != 'image_row' or src is None or not isinstance(o.get('offset'), int) or not getattr(src, 'raw', None):
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    lab = v.get('label_read')
    if not isinstance(lab, str) or not re.match(r'(?i)^total', lab.strip()):
        return []
    ss = [s for _w, s in G2.sentences(o) if not G2.GENERAL_RX.search(s) and re.search(r"\b(?:row label|this row|the label)\b", s, re.I)]
    if not ss:
        return []
    tt, _n = G2.total_in_block(src, o)
    if not tt:
        return []
    return [('FP6P_TOTAL_LABEL_PRINTED', "the note says that the text layer lacks the label of this total row, but the layer prints the label Total in the block of the brigade (%r): say that the layer prints the label, apart from its figures, which it scrambles or drops (DEC-QC21-ROWLABEL)" % tt[0][1][-50:])]


def _most_labels_findings(o):
    if (o.get('source_id'), o.get('printed_page')) not in MOST_LABELS_PAGES:
        return []
    for _w, t in PC.texts(o):
        m = MOST_RX.search(t)
        if m:
            return [('FP6P_MOST_LABELS_PRINTED', "the text says that the OCR of this page lacks most row labels (%r), but the layer of p. %s prints most of them, damaged in places: say which labels the layer prints and which it loses" % (m.group(), o.get('printed_page')))]
    return []


def _correction_findings(o, src):
    if o.get('quote_mode') != 'ocr_corrected' or 'image_read' in o or not isinstance(o.get('offset'), int) or src is None or not hasattr(src, 'fuzzy'):
        return []
    import fp6_probe_g3 as G3
    text = _text(o)
    first = None
    for radius in (300, 40):                         # the layer may print the passage twice within 300 characters (cs-anderson:0035): the line is a hit when the note names the replaced tokens of neither reading
        try:
            ch = G3.changes(o, src, radius)
        except Exception:
            continue
        if not ch:
            continue
        unnamed = [(a, b) for a, b, t in ch if t == 'replace' and re.sub(r'[\W_]', '', a).casefold() != re.sub(r'[\W_]', '', b).casefold() and not G3._named(a, b, text)]
        if not unnamed:
            return []
        first = first or unnamed[0]
    if first:
        a, b = first
        return [('FP6P_CORRECTION_UNNAMED', "the corrected quote replaces the layer's %r by %r and no text of the line names either (DEC-FP4C3-IMAGEREAD, DEC-QC25A-FORMALISE): give image_read with the 300 dpi crop, or name the layer's word and the scan's" % (a[:30], b[:30]))]
    return []


_UNITS = {}


def _units():
    if not _UNITS:
        _d, idx = K.unit_index()
        _UNITS['idx'] = idx
        kids = {}
        for uid, (g, u) in idx.items():
            if u.get('parent'):
                kids.setdefault(u['parent'], []).append(uid)
        _UNITS['kids'] = kids
    return _UNITS['idx'], _UNITS['kids']


def _cells(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    row, cols = v.get('row'), v.get('row_columns')
    if isinstance(row, list) and isinstance(cols, list) and len(row) == len(cols):
        return dict(zip(cols, row))
    return None


def _total_sum_findings(o, src, lines):
    if o.get('quote_mode') != 'image_row' or not lines or src is None or not getattr(src, 'raw', None):
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    lab = v.get('label_read')
    if not isinstance(lab, str) or not re.match(r'(?i)^total', lab.strip()):
        return []
    tc = _cells(o)
    if not tc:
        return []
    idx, kids = _units()
    child_ids = set(kids.get(o.get('unit_id'), []))
    if len(child_ids) < 3:
        return []
    rows = {}
    for l in lines.values():
        if not isinstance(l, dict) or l is o or l.get('type') != 'evidence' or l.get('quote_mode') != 'image_row':
            continue
        if (l.get('source_id'), l.get('report_id'), l.get('printed_page')) != (o.get('source_id'), o.get('report_id'), o.get('printed_page')) or l.get('unit_id') not in child_ids:
            continue
        lv = l.get('value') if isinstance(l.get('value'), dict) else {}
        if re.match(r'(?i)^total', lv.get('label_read') or ''):
            continue
        c = _cells(l)
        if c and list(c) == list(tc):
            if l['unit_id'] in rows:
                return []                                   # two rows of one unit: two tables on the page (before and after the action): no sum is read
            rows[l['unit_id']] = l
    labels = [(r.get('value') or {}).get('label_read') for r in rows.values()]
    if len(set(labels)) != len(labels):
        return []                                           # two units share one printed row (3d United States, Batteries F and K): the rows are not independent
    if len(rows) < 3 or set(rows) != child_ids:
        return []                                           # the premise is that EVERY child of the total's unit has its row (a brigade of regiments); a child without a row of this table (the artillery brigade of the Fifth Corps, us-5c-art, printed as its own columns, or a detachment added by the roster merge) means the rows are not the whole table: no sum is read
    offs = [r['offset'] for r in rows.values() if isinstance(r.get('offset'), int)] + [o['offset']]
    if re.search(r'\bSta[fl]{1,2}\b', src.raw[min(offs) - 500:max(offs) + 300]):
        return []
    text = _text(o) + ' ' + str(o.get('waive_numbers') or '') + ' ' + ' '.join(str(c) for c in (o.get('checks') or []))
    for k in tc:
        s = sum((_cells(r).get(k) or 0) for r in rows.values())
        p = tc[k] or 0
        if s == 0:
            continue                                         # the rows carry no figure for this column (the missing of the Addenda): no sum is read
        if abs(s - p) >= 3 and isinstance(p, int):
            figs = {str(s), format(s, ',')}                  # the computed figure named after 'add', 'sum' or 'give', or the sentence that the print does not add (the printed figure alone is no statement that the rows differ)
            says = re.search(r"not the sum|does not add|do not add|not equal the sum", text, re.I)
            if not says and not any(re.search(r'(?:\badd(?:s|ed)?\b|\bsums?\b|\bgive[sn]?\b)[^.;]{0,60}(?<![\d,])%s(?!\d|,\d)' % re.escape(f), text, re.I) for f in figs):
                return [('FP6P_PRINTED_TOTAL_NOT_SUM', "the printed %s of this total row (%d) is not the sum of the regiment rows of the same table (%d), and no text of the line says so: say where the print does not add and carry the printed figure (DEC-QC21-PRINTSUM)" % (k, p, s))]
    return []


_CLEAN_ORD = re.compile(r"^\d+(?:st|nd|rd|th|d)$")


def _ordinal_findings(o):
    if o.get('quote_mode') != 'image_row':
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    lab, q = v.get('label_read'), (o.get('quote') or '').strip()
    if not isinstance(lab, str) or not q:
        return []
    ml = re.match(r"^(\d+(?:st|nd|rd|th|d))\b", lab)
    first = q.split()[0]
    if not ml or _CLEAN_ORD.match(first) or len(first) > 6 or not re.search(r"(?:st|nd|rd|th|d|tli|tb|lh|ih|tn|h)$", first, re.I) or re.match(r'^[A-Z][a-z]{3,}$', first):
        return []
    core = re.sub(r'[^A-Za-z0-9]', '', first).lower()
    text = _text(o).lower()
    if first.lower() in text or (len(core) >= 3 and core in re.sub(r'[^a-z0-9]', '', text)) or (core and core in set(re.findall(r'[a-z0-9]+', text))):
        return []                                        # named: the token as the quote prints it, or without its marks
    return [('FP6P_ORDINAL_DAMAGED_SILENT', "the quote opens with the layer's damaged ordinal %r where label_read says %s and no text of the line names it: say what the layer prints (DEC-QC21-ROWLABEL, DEC-QC24A-SCANNOTE)" % (first, ml.group(1)))]


def _misprint_findings(o):
    q = o.get('quote')
    if not isinstance(q, str):
        return []
    low = _text(o).lower()
    out = []
    for t, good in MISPRINTS.items():
        m = re.search(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(t), q, re.I) or re.search(r"(?<![A-Za-z])%s(?=[\^'\u2019])" % re.escape(t), q, re.I)
        if m and t not in low:
            out.append(('FP6P_MISPRINT_TOKEN_SILENT', "the quote keeps the layer's %r (the scan prints %s) and no text of the line names it (DEC-QC24A-SCANNOTE: a quotation of a damaged line says that the layer is damaged)" % (m.group(), good)))
            break
    return out


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    out += _total_label_findings(o, src)
    out += _most_labels_findings(o)
    out += _correction_findings(o, src)
    out += _total_sum_findings(o, src, lines)
    out += _ordinal_findings(o)
    out += _misprint_findings(o)
    all_text = _text(o)
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP6P_FALSE_SENTENCE', 'the text holds a sentence that the FP6 probe found false (%s)' % why))
    return out
