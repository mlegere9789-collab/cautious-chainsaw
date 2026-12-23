"""FP6 fix lane E1 mechanical rules of the kit evidence checker (groups us-1c, us-2c-2d3d, us-art-corps, us-cav, us-art-reserve-horse, us-11c), hooked in kit_evidence_check.py beside kit_evidence_fp2d3.py.

FP6 re-read the 427 lines that the FP5 fix lanes had edited (27 defects, 6.3 %) and 800 fresh control lines (33 defects, 4.12 %). The faults of lane E1 are almost all note and quote fidelity: a layer misprint kept in a quote
with a silent note (or with no 300 dpi crop), a sentence that no longer matches the line, a citation cut in the middle of a word, a sentence copied to the row of another unit, a day read from an anchor that stands after
the quote. The families below were probed over every line of the 26 groups (the ids that the probe found outside the six groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp6/fix/FAMILIES-OTHER-E1.json):

    FP2E1_LAYER_WORD_SILENT   a quote that keeps a word the text layer misprints (the table LAYER_WORDS: 'CoL', 'Lysandbr', 'Heney', 'Cajit.', 'jnen', 'imder', 'EUegood', 'Hazabd', 'Muelehberg', 'Amsbero', ...; the scan prints
                              Col., Lysander, Henry, Capt., men, under, Ellegood, Hazard, Muhlenberg, Amsberg) while no note, value note or waiver of the line names the word (DEC-FP4C1-NAMETOKENS, DEC-FP4C3-HEADINGS,
                              DEC-FP5D3-GENERICNOTE: the note names the layer's word and the scan's, with the 300 dpi crop as a note reading)
    FP2E1_FALSE_SENTENCE      a note, value note, waiver or value item that holds a sentence that the second readers of FP6 found false or unsupported and that was rewritten (the table FALSE_SENTENCES), or a template
                              sentence on a line it does not fit ('this line dates the change from the report' where value.change.date is empty; 'as_of keeps the span of the battle' on a one-day as_of; the 69th
                              Pennsylvania's 328 and 329 on the row of another regiment)
    FP2E1_NOTE_READING_KEY    a note that cites a note reading ('note reading fp6e1-or27p1-p155-cutler') that digit-scan-record.json does not hold for this line (note_readings.<key>.lines)
    FP2E1_HUNT_DAY_AFTER      a line of Hunt's report (OR27-1-R028) at tier documented whose only day is read from an anchor that stands after the quote (the sentence 'The batteries of the Second Corps were
                              posted on the morning of the 2d', p. 236, dates another event): the line is inferred (DEC-FP6E1-HUNTDAY)
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CODES = ('FP2E1_LAYER_WORD_SILENT', 'FP2E1_FALSE_SENTENCE', 'FP2E1_NOTE_READING_KEY', 'FP2E1_HUNT_DAY_AFTER')
LINE_CODES = CODES
GROUP_CODES = ()
FP2E1_WARNING_CODES = ()

SCAN_RECORD = os.path.join(HERE, '..', '..', 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'digit-scan-record.json')
_STATE = {}

# (the word as the text layer prints it, what the scan prints)
LAYER_WORDS = [
    ('Lysandbr', 'Lysander'), ('Heney', 'Henry'), ('CoL', 'Col.'), ('Cajit.', 'Capt.'), ('jnen', 'men'), ('imder', 'under'), ('EUegood', 'Ellegood'), ('Watnwrioiit', 'Wainwright'), ('Cctler', 'Cutler'),
    ('CrandeU', 'Crandell'), ('BickneU', 'Bicknell'), ('Hazabd', 'Hazard'), ('Muelehberg', 'Muhlenberg'), ('ARTILLEBY BRIOADE', 'ARTILLERY BRIGADE'), ('Chablbs', 'Charles'), ('Costbb', 'Coster'), ('Amsbero', 'Amsberg'),
    ('KRzyzAWowsKi', 'Krzyzanowski'), ('Ctol.', 'Col.'), ('Frbemak', 'Freeman'), ('F.T.T.TAH', 'Elijah'), ('Jawfr', 'James'), ('(Sen.', 'Gen.'), ('Ai/Exahder', 'Alexander'), ('AViedrich', 'Wiedrich'),
    ('theref oi-e', 'therefore'), ("dutj'", 'duty'), ('iine', 'fine'), ("Col'.", 'Col:'), ('Fitzhuge', 'Fitzhugh'), ("nap's", "Knap's"), ('lieut.', 'Lieut.'), ('Brierade', 'Brigade'), ('Batteiy', 'Battery'), ('Batterv', 'Battery'),
]
_RX = [(w, s, re.compile(r'(?<![A-Za-z0-9])' + re.escape(w) + r'(?![A-Za-z0-9])')) for w, s in LAYER_WORDS]

# (pattern, what the source prints): sentences found false or unsupported by the second readers of FP6 and rewritten
FALSE_SENTENCES = [
    (re.compile(r'the only figures the record gives for this battery in the campaign'),
     "the file itself carries the casualty-return row of the battery for Gettysburg (OR27-1-R013 p. 186); the Brandy Station figures are those of that engagement"),
    (re.compile(r'the monument of the Sixth New York Battery stands on the Taneytown road: occupied this position July 3, 1863'),
     "the inscription is cited to New York at Gettysburg, vol. 3, pp. 1298-1299"),
    (re.compile(r"Three Years' Servic\)"),
     "the citation of Kepler is cut in the middle of a word: History of the Three Months' and Three Years' Service of the Fourth Regiment Ohio Volunteer Infantry (1886)"),
    (re.compile(r'fully equipped, but without blankets and knapsacks'),
     "'fully equipped' stands in the sentence of the order, 'without blankets and knapsacks' in the sentence of the mistake (NY at Gettysburg vol. 1 p. 308)"),
    (re.compile(r'stands 26,700 characters later'),
     "the first undamaged name of the unit stands 27,047 characters after the end of the quotation (27,101 from its start)"),
    (re.compile(r'Hunt, on the evening of 2 July: the battery lost'),
     "Hunt prints no 'evening': the sentence follows 'When the Third Corps fell back, about 6 p. m.' (OR27-1 p. 236)"),
    (re.compile(r'ordered to the left on the afternoon of 2 July'),
     "Hunt prints no 'afternoon': the sentence begins 'In the meantime' and the batteries were 'ordered forward to join Humphreys' division' (OR27-1 p. 235)"),
    (re.compile(r'\(fourcos\.\)'),
     "no source prints '(fourcos.)': the text layer prints '(fourco:;.)' and the scan '(four co:.)' (OR27-1 p. 166)"),
    (re.compile(r'the OCR run-together of \(four cos\.\)'),
     "the text layer prints '(fourco:;.)', not the run-together '(fourcos.)'"),
]
_DATES = re.compile(r'this line dates the change from the report')
_KEEPS = re.compile(r'as_of keeps the span of the battle')
_PA69 = re.compile(r"the OCR text prints the 69th Pennsylvania's present as 328")
_NOTE_READING = re.compile(r'note readings? (fp\d[a-z0-9]*-[a-z0-9-]+)', re.I)


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for it in v.get('items') or []:
        if isinstance(it, dict):
            for k in ('printed', 'note'):
                if isinstance(it.get(k), str):
                    out.append(it[k])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def _record():
    if 'rec' not in _STATE:
        try:
            with open(SCAN_RECORD, encoding='utf-8') as f:
                _STATE['rec'] = json.load(f)
        except (OSError, ValueError):
            _STATE['rec'] = {'lines': {}, 'note_readings': {}}
    return _STATE['rec']


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if q and o.get('quote_mode') != 'ocr_corrected':
        for w, s, rx in _RX:
            if rx.search(q) and w not in all_text:
                out.append(('FP2E1_LAYER_WORD_SILENT', "the quote keeps the text layer's %r (the scan prints %r) and no note, value note or waiver of the line names the word: say what the layer prints and what the scan prints, "
                            "and cite the 300 dpi crop as a note reading (DEC-FP4C1-NAMETOKENS, DEC-FP4C3-HEADINGS), or correct the quote with image_read where the line states the token" % (w, s)))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2E1_FALSE_SENTENCE', 'the text holds a sentence that FP6 found false or unsupported (%s)' % why))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    ch = v.get('change') if isinstance(v.get('change'), dict) else None
    if _DATES.search(all_text) and ch is not None and not ch.get('date'):
        out.append(('FP2E1_FALSE_SENTENCE', "the note says that the line dates the change from the report, but value.change.date is empty: say that the report tells the change and prints no day for it"))
    a = o.get('as_of')
    if _KEEPS.search(all_text) and isinstance(a, str) and '/' not in a:
        out.append(('FP2E1_FALSE_SENTENCE', "the note says that as_of keeps the span of the battle, but as_of is the single day %s: say why the day is that day (as_of_basis)" % a))
    if _PA69.search(all_text) and not re.match(r'\s*Sixty\s*-?\s*ninth', q, re.I):
        out.append(('FP2E1_FALSE_SENTENCE', "the sentence about the 69th Pennsylvania's present (328 in the layer, 329 on the scan) stands on the row of another regiment: say what the layer and the scan print for this row"))
    rec = _record().get('note_readings') or {}
    for t in texts:
        for m in _NOTE_READING.finditer(t):
            key = m.group(1)
            ent = rec.get(key)
            if not (isinstance(ent, dict) and o.get('id') in (ent.get('lines') or [])):
                out.append(('FP2E1_NOTE_READING_KEY', "the note cites the note reading %s, but digit-scan-record.json holds no note reading of that key that lists this line (note_readings.%s.lines)" % (key, key)))
    if o.get('report_id') == 'OR27-1-R028' and o.get('tier') == 'documented' and o.get('printed_page') == 235 and isinstance(o.get('offset'), int):
        late = [x for x in (o.get('anchor') or []) if isinstance(x, dict) and isinstance(x.get('offset'), int) and x['offset'] > o['offset'] + 1000]
        early = [x for x in (o.get('anchor') or []) if isinstance(x, dict) and isinstance(x.get('offset'), int) and x['offset'] <= o['offset']]
        if late and not early and not o.get('as_of_basis'):
            out.append(('FP2E1_HUNT_DAY_AFTER', "the only day of the line is read from an anchor that stands %d characters after the quote and dates another event: tier inferred, with the reason in the note (DEC-FP6E1-HUNTDAY)" % (late[0]['offset'] - o['offset'])))
    return out
