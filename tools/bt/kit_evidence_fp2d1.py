"""FP5 fix lane D1 mechanical rules of the kit evidence checker (groups us-1c, us-2c-2d3d, us-art-corps, us-cav, us-art-reserve-horse), hooked in kit_evidence_check.py beside kit_evidence_fp2c3.py.

FP5 re-read 726 edited lines, 151 page-only edits and 500 control lines (12 defects, 2.40 %); the second readers' rulings on the 25 lines of lane D1 (fp5/second/s??.verdicts.jsonl) named the families below, which
were probed over every line of the 26 groups (hits outside the five groups: docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp5/fix/FAMILIES-OTHER-D1.json):

    FP5D1_CHECK_SUM_FALSE            an addition written in a `checks` entry, a note or a value note that does not add up: 'a+b+c = N' with another sum, 'N = a+b+c' with another sum, or 'a+b+c+d killed officers'
                                     (a column of the return of casualties) with a sum that differs from the cell of the line's value (us-cav:0137 wrote 1+0+0+1 killed officers for the 0+0+1+0 = 1 of Gamble's brigade)
    FP5D1_SCAN_NOT_HELD_VOLUME       a text that says 'no scan of the volume is held' (or that the book is held as a text layer only) in a clause that names the author of a volume whose scan PDF IS held
                                     (qc25/HELD-INVENTORY.json: Ford's History of the Fifteenth Massachusetts, us-2c-2d3d:0230); SCAN_HELD_CLAIMED_UNHELD sees only the line's own source_id
    FP5D1_FALSE_SENTENCE             a note, value note or waiver that holds a sentence that the second readers of FP5 found false and that was rewritten (table FALSE_SENTENCES: Hunt prints no hour for the
                                     placing of the Reserve batteries; the signature of Coulter's regiment report is not the signature of his brigade report; the 4-5 p. m. passage of Martin's report is on p. 659; ...)
    FP5D1_ROLE_BATTALION_UNPRINTED   an organization-table line whose value.role calls the unit a battalion where the quote prints neither 'battalion' nor 'battailion' (the table prints '(four companies)' for the 39th and 59th New
                                     York): the first name's gloss is 'commanding the regiment', the table's convention (DEC-QC18-ROLE)
    FP5D1_OCR_CORRECTION_UNNAMED     an ocr_corrected quote of the Official Records without image_read whose correction replaces a word or a name of the text layer (a mark alone does not count) where no text of the line
                                     (note, value note, waivers) says that the OCR / the text layer prints anything: the note names the layer's word and the scan's (DEC-FP1A-NAMELETTER, DEC-FP4C3-IMAGEREAD)

The measure at the snapshot (fp5/fix/APPLIED-D1.md) and the reading of every hit are in QC-SWEEP-4-LOG.md ('FP5 fixes, lane D1')."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

CODES = ('FP5D1_CHECK_SUM_FALSE', 'FP5D1_SCAN_NOT_HELD_VOLUME', 'FP5D1_FALSE_SENTENCE', 'FP5D1_ROLE_BATTALION_UNPRINTED', 'FP5D1_OCR_CORRECTION_UNNAMED')
LINE_CODES = CODES
GROUP_CODES = ()
FP5D1_WARNING_CODES = ('FP5D1_ROLE_BATTALION_UNPRINTED', 'FP5D1_OCR_CORRECTION_UNNAMED')          # hits outside the five groups of lane D1 (fp5/fix/FAMILIES-OTHER-D1.json): warnings until their groups are fixed; the coordinator promotes them

WSKIT = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit')
HELD_INVENTORY = os.path.join(WSKIT, 'qc25', 'HELD-INVENTORY.json')
EVIDENCE_DIR = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
_STATE = {}

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP5 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"batteries of the Artillery Reserve sent to the Eleventh Corps on the morning of 2 July"),
     "Hunt (OR27-1-R028 pp. 232-233) prints no hour for the placing of the five Reserve batteries with which he re-enforced Major Osborn; only the general commanding's arrival 'about 2 a. m. of the 2d' is dated"),
    (re.compile(r"signature of the report \('R\. COULTER, Colonel Eleventh Regiment'"),
     "'R. COULTER, Colonel Eleventh Regiment' closes Coulter's report of the Eleventh Pennsylvania; the signature of the brigade report is 'R. COULTER, Colonel, Commanding Brigade.' on p. 295"),
    (re.compile(r"The quote says 'the regiment' and the anchor names the Seventy-Second"),
     "the quoted sentence of Banes p. 12 speaks of 'both officers and men'; the paragraph it closes describes the uniform of 'Baxter's men'"),
    (re.compile(r"side-head 'Number engaged at Aldie'"),
     "the margin of Crowninshield p. 152 prints the side-head 'Number engaged.'; 'At Aldie' is the first words of the sentence"),
    (re.compile(r"Company D, named above for another casualty of the 143d, is not Lieutenant Nicholson's"),
     "Bates vol. 4 p. 508 prints Nicholson at the head of the roll of Company G that begins at the foot of p. 507; Musser's report prints Company D for Captain Gaylord"),
    (re.compile(r"entered the field between 4 and 5 p\. m\. on 2 July[^()]{0,200}\(OR27-1-R221 pp\. 660-661\)"),
     "the passage 'The artillery entered the field between 4 and 5 p. m. on the 2d instant' of Martin's report (OR27-1-R221) is on p. 659"),
    (re.compile(r"1\+0\+0\+1 killed officers"),
     "the killed-officers column of Gamble's brigade holds 0+0+1+0 = 1 (the one officer is on the 3d Indiana row)"),
    (re.compile(r"page numbers by the page heads of its text layer; no scan of the volume is held"),
     "the scan of Ford's History of the Fifteenth Massachusetts is held (tmp/digits2/pdf/cu31924030906329.pdf)"),
    (re.compile(r"a short distance from the Mummasburg Road and near the stone-wall"),
     "Small p. 127 prints 'where he fell mortally wounded, a short distance from the ... road, and near the stone-wall' (spelling, capital and comma differ)"),
    (re.compile(r"Captains Wheeler, Scott and Herendeen were ordered with their companies"),
     "Willson p. 377-378 prints 'On the morning of July 3d, 1863, Captains Wheeler, Scott and [Herendeen], were ordered with their Companies' (the layer misprints the third name)"),
]

COLUMNS = {'killed officers': ('killed', 'officers'), 'killed enlisted': ('killed', 'enlisted'), 'wounded officers': ('wounded', 'officers'), 'wounded enlisted': ('wounded', 'enlisted'),
           'missing officers': ('missing', 'officers'), 'missing enlisted': ('missing', 'enlisted')}
_NUM = r'\d+(?:,\d{3})*'
EXPR = re.compile(r'(?<![\d.,/+-])(?<!\+ )((?:%s\s*\+\s*)+%s)(?![\d,]*\s*\+)(?:\s*=\s*(%s))?' % (_NUM, _NUM, _NUM))
LEFT = re.compile(r'(?<![\d.,/+-])(%s)\s*=\s*((?:%s\s*\+\s*)+%s)(?!\s*\+)' % (_NUM, _NUM, _NUM))
UNHELD = re.compile(r'no scan of [^.;]{0,60}\bis held|scan of [^.;]{0,60}\bis not held|scan (?:is|was) not held|(?:held|is held) as a text layer only|text layers? only', re.I)
PLACE_WORDS = {'Gettysburg', 'Boston', 'Chenango', 'Georg'}
BATTALION = re.compile(r'batta[il]+ion', re.I)
LAYER_WORDS = re.compile(r'\bOCR\b|text layer|\blayer\b', re.I)


def reset():
    _STATE.clear()


def _texts(o):
    """[text] of the checks, the note, the value note, detail and statement, the distinct basis and the waivers"""
    out = []
    if isinstance(o.get('checks'), list):
        out.extend(c for c in o['checks'] if isinstance(c, str))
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


def _toi(s):
    return int(s.replace(',', ''))


def sum_errors(text, value):
    """[(expression, sum, what)] of the additions of a text that do not add up"""
    out = []
    for m in LEFT.finditer(text):
        s = sum(_toi(x) for x in re.split(r'\s*\+\s*', m.group(2)))
        if s != _toi(m.group(1)):
            out.append((m.group(0), s, 'the printed total is %s' % m.group(1)))
    for m in EXPR.finditer(text):
        s = sum(_toi(x) for x in re.split(r'\s*\+\s*', m.group(1)))
        if m.group(2) is not None:
            if _toi(m.group(2)) != s:
                out.append((m.group(0), s, 'the stated result is %s' % m.group(2)))
            continue
        tail = text[m.end():m.end() + 30].lower().lstrip()
        for col, (a, b) in COLUMNS.items():
            if tail.startswith(col) and isinstance(value, dict) and isinstance(value.get(a), dict):
                cell = value[a].get(b)
                cell = 0 if cell is None else cell
                if isinstance(cell, int) and cell != s:
                    out.append((m.group(0) + ' ' + col, s, 'the value holds %d' % cell))
    return out


def _surname(title):
    """the author's surname of a source title: 'Ford, The Story ...' or '... (Dawes, 1890)'"""
    m = re.match(r"^([A-Z][A-Za-z'\-]+), ", title or '')
    if m:
        return m.group(1)
    m = re.search(r"\(([A-Z][A-Za-z'\-]+)(?: and [A-Z][A-Za-z'\-]+)?, (?:ed\. )?\d{4}\)", title or '')
    return m.group(1) if m else None


def held_surnames():
    """{surname: held source id}: the authors of the volumes whose scan PDF is held (qc25/HELD-INVENTORY.json); the titles come from the source records of the group files"""
    if 'held' not in _STATE:
        held_ids = {}
        try:
            with open(HELD_INVENTORY, encoding='utf-8') as f:
                for p in json.load(f).get('pdfs', []):
                    if p.get('pdf') and os.path.exists(os.path.join(K.ROOT, p['pdf'])):
                        for s in p.get('sources') or []:
                            held_ids[s] = p['pdf']
        except (OSError, ValueError):
            pass
        names = {}
        try:
            for fn in sorted(os.listdir(EVIDENCE_DIR)):
                if not fn.endswith('.jsonl'):
                    continue
                with open(os.path.join(EVIDENCE_DIR, fn), encoding='utf-8') as f:
                    for line in f:
                        if line.startswith('{"type":"source"') or line.startswith('{"type": "source"'):
                            try:
                                r = json.loads(line)
                            except ValueError:
                                continue
                            if r.get('id') in held_ids:
                                sn = _surname(r.get('title'))
                                if sn and len(sn) >= 4 and sn not in PLACE_WORDS:
                                    names.setdefault(sn, r['id'])
        except OSError:
            pass
        _STATE['held'] = names
    return _STATE['held']


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for t in texts:
        errs = sum_errors(t, v)
        if errs:
            e = errs[0]
            out.append(('FP5D1_CHECK_SUM_FALSE', "the addition %r makes %d but %s: write the sum that the page gives" % (e[0], e[1], e[2])))
            break
    names = held_surnames()
    if names:
        hit = None
        for t in texts:
            for m in UNHELD.finditer(t):
                win = t[max(0, m.start() - 250):m.end()]
                for sn, sid in names.items():
                    if re.search(r"\b%s(?:'s|\s*\()" % re.escape(sn), win):
                        hit = (sn, sid)
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            out.append(('FP5D1_SCAN_NOT_HELD_VOLUME', "the text says that no scan is held of a volume it names (%s) whose scan is held (source %s, qc25/HELD-INVENTORY.json): read the page and say what it prints" % hit))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP5D1_FALSE_SENTENCE', 'the text holds a sentence that FP5 found false (%s)' % why))
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if o.get('basis') == 'organization_table' and isinstance(v.get('role'), str) and re.search(r'battalion', v['role'], re.I) and not BATTALION.search(quote):
        out.append(('FP5D1_ROLE_BATTALION_UNPRINTED', "value.role calls the unit a battalion (%r) but the quote prints no 'battalion': the table prints the companies; the first name's gloss is 'commanding the regiment' (DEC-QC18-ROLE)" % v['role']))
    if src is not None and o.get('source_id') == 'OR27-1' and o.get('quote_mode') == 'ocr_corrected' and 'image_read' not in o and isinstance(o.get('offset'), int) and quote:
        try:
            import bisect
            import kit_evidence_digitread as DR
            r = src.fuzzy(quote, o['offset'], radius=300)
            if r:
                k = bisect.bisect_left(src.nmap, r['start'])
                e = bisect.bisect_right(src.nmap, r['end'] - 1)
                ocr = src.ntext[k:e].strip()
                for a, b, t in DR.token_diff(ocr, quote):
                    if t == 'replace' and re.sub(r'[\W_]', '', a).casefold() != re.sub(r'[\W_]', '', b).casefold():
                        wa = [w for w in re.split(r'[\s.,;:()"\']+', a) if w]
                        wb = [w for w in re.split(r'[\s.,;:()"\']+', b) if w]
                        if any(w in all_text for w in wa + wb if w not in wa or w not in wb):
                            continue                                  # the text names a token of the correction
                        out.append(('FP5D1_OCR_CORRECTION_UNNAMED', "the quote corrects the text layer's %r to %r and no text of the line says that the layer prints anything: name the layer's word and the scan's (DEC-FP1A-NAMELETTER)" % (a, b)))
                        break
        except Exception:
            pass
    return out


if __name__ == '__main__':
    print(__doc__)
