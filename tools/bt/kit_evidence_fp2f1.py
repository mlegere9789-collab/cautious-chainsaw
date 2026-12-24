"""FP7 fix lane F1 mechanical rules of the kit evidence checker (groups us-1c, us-2c-2d3d, us-3c-1d, us-art-corps, us-art-reserve-horse, us-cav), hooked in kit_evidence_check.py beside kit_evidence_fp2e1.py.

FP7 re-read the 427 lines that the FP5 fix lanes had edited and 800 fresh control lines (60 confirmed defects, 60 borderline). The faults of lane F1 are note and quote fidelity again: a note that puts words in quotation
marks that no source prints, a note that cites a source the line does not rest on, a note that calls the text layer's damage the print's, a conflict letter that names the line's own alternative, a quote that keeps a
layer misprint which the row's other line has read on the scan, a footnote mark that the layer prints as X. The families were probed over every line of the 26 groups (the ids found outside the six groups are in
docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp7/fix/FAMILIES-OTHER-F1.json):

    FP2F1_FALSE_SENTENCE      a note, value note or waiver that holds a sentence that the second readers of FP7 found false or unsupported and that was rewritten (the table FALSE_SENTENCES: the 'morning of the 2d'
                              quotation that neither Birney nor a regiment prints; the state volumes named as a source of a sum that rests on Hunt only; the heading 'printed damaged' where only the layer is; the
                              '10,200 characters later' waiver; Roath's 'reproduces' report), or a derived line whose note names the state volumes while no derived_from line is a state-volume line
    FP2F1_ALT_LETTER          a note of a line of a conflict set that names, in a 'Carried against ... (alternative X)' clause, the line's own letter, a letter that the set does not hold, or a letter whose line does not
                              carry the figure of the clause (Gibbon's 1,600 against the revised return's 1,647)
    FP2F1_SIBLING_ROW_SILENT  a quote (exact mode) that keeps a word of the text layer which another line of the same row (same source and offset) has read on the scan (its image_read change or its note: 'the text layer
                              prints "X"') while no text of the line names that word (DEC-QC24A-SCANNOTE, DEC-QC25B-NAMETOKENS)
    FP2F1_MARK_AS_X_SILENT    a quote or an anchor that keeps the layer's X for a footnote mark (a double dagger) after a heading ('Second Brigade.X Col. Pennock Huey.'), or the layer's t for the dagger after a battery letter
                              ('Battery H,t Capt.'), while no text of the line says what the layer prints for the mark
    FP2F1_TIER_HEADING_ONLY   a documented line of Lieutenant James's report (OR27-1-R186, Battery K, Fourth U. S. Artillery) whose quote and anchors do not print the battery's designation: the battery is named by the heading of
                              the report only, so the line is inferred (DEC-QC19-TIER, DEC-FP1B-TIERUNIT)
"""
import re

CODES = ('FP2F1_FALSE_SENTENCE', 'FP2F1_ALT_LETTER', 'FP2F1_SIBLING_ROW_SILENT', 'FP2F1_MARK_AS_X_SILENT', 'FP2F1_TIER_HEADING_ONLY')
LINE_CODES = CODES
GROUP_CODES = ()
# a rule that fires on an id of a group that lane F1 does not own stays at warning until that group's lane has read the hit (fp7/fix/FAMILIES-OTHER-F1.json: us-5c:0008)
FP2F1_WARNING_CODES = ()          # promoted to error by FP7 lane R (DEC-FP7R-PROMOTE): the 26 groups hold no hit

# (pattern, what the source prints): sentences found false or unsupported by the second readers of FP7 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"start the fighting 'on the morning of the 2d'"),
     "no unit report and no report of Birney prints 'on the morning of the 2d' for the start of the fighting: Birney (OR27-1-R133 pp. 482-483) prints 'On the morning of July 2, about 9 o'clock' for the return of the Third Brigade and the reconnaissance of 12 m."),
    (re.compile(r"Hunt \(and the state volumes\)"),
     "a sum that derives from lines of Hunt's report only does not rest on the state volumes"),
    (re.compile(r"line is inferred because the heading is printed damaged"),
     "the heading of the brigade is printed clean on p. 186; only the text layer prints it damaged"),
    (re.compile(r"first undamaged name of the unit after it stands 10,200 characters later"),
     "the next 'Gregg' of the layer after the quotation (10,399 characters from its start) is Capt. Joseph H. Gregg, 137th Infantry, another man"),
    (re.compile(r"reproduces the Lieut\. Col\.'s report of 10 July"),
     "OR27-1-R051 (Roath, 15 August 1863) prints 'The following is the report of Lieut. Col. J. MacThomson' and the footnote 'See preceding report'; the entries after it are Roath's, and the date of 10 July is the heading of R050"),
]
_STATE_VOL = re.compile(r'state volumes?', re.I)
_ALT = re.compile(r'\(?\balternatives?\s+([A-Z])\b[^()]{0,40}?\)?')
_CARRIED = re.compile(r'Carried against\b[^.]*\.')
_WORDS_RX = [re.compile(r'(?:text layer|layer|OCR(?: text)?)(?: of (?:the )?list)?\s+(?:has|prints|reads)\s+["\u201c]([^"\u201d]{3,40})["\u201d]')]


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
    for p in v.get('pieces') or []:
        if isinstance(p, dict) and isinstance(p.get('note'), str):
            out.append(p['note'])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def _nums(t):
    return set(re.sub(r',', '', m) for m in re.findall(r'\d[\d,]{2,}', t))


def _alt_findings(o, lines):
    c = o.get('conflict')
    note = o.get('note')
    if not isinstance(c, dict) or not isinstance(note, str):
        return []
    own = c.get('alt')
    out = []
    for m in _CARRIED.finditer(note):
        sent = m.group()
        seg_start = 0
        for a in re.finditer(r'\(alternative ([A-Z])\b[^)]*\)?', sent):
            let = a.group(1)
            seg = sent[seg_start:a.end()]
            seg_start = a.end()
            if let == own:
                out.append(('FP2F1_ALT_LETTER', "the clause %r names the line's own alternative %s as the other statement: name the letter of the statement that the line is carried against" % (seg[-90:], let)))
                continue
            if not isinstance(lines, dict):
                continue
            holder = None
            for x in lines.values():
                xc = x.get('conflict') if isinstance(x, dict) else None
                if isinstance(xc, dict) and xc.get('key') == c.get('key') and xc.get('alt') == let:
                    holder = x
                    break
            if holder is None:
                continue
            figs = _nums(seg)
            if figs:
                hay = _nums(str(holder.get('quote', '')) + ' ' + repr(holder.get('value')))
                if not (figs & hay):
                    out.append(('FP2F1_ALT_LETTER', "the clause %r gives the figure %s with alternative %s, but the line of that letter (%s) carries %s" % (seg[-90:], sorted(figs)[0], let, holder.get('id'), sorted(hay)[:4])))
    return out


_STRIP = ' .,;:()[]"\''


def _plain(t):
    return re.sub(r'[\W_]', '', t).casefold()


def _row_words(s):
    words = set()
    ir = s.get('image_read')
    if isinstance(ir, dict):
        for ch in ir.get('changes') or []:
            if isinstance(ch, dict) and isinstance(ch.get('ocr'), str) and isinstance(ch.get('printed'), str) and _plain(ch['ocr']) != _plain(ch['printed']):
                words.add(ch['ocr'])
    for t in _texts(s):
        for rx in _WORDS_RX:
            for m in rx.finditer(t):
                if len(m.group(1).split()) <= 2:
                    words.add(m.group(1))
    return {w.strip(_STRIP) for w in words if len(w.strip(_STRIP)) >= 4}


def _named(w, mine):
    toks = [x.strip(_STRIP) for x in w.split() if len(x.strip(_STRIP)) >= 4] or [w]
    return any(t in mine for t in toks)


def _sibling_findings(o, lines):
    q = o.get('quote')
    if not isinstance(q, str) or o.get('quote_mode') == 'ocr_corrected' or not isinstance(o.get('offset'), int) or not isinstance(lines, dict):
        return []
    mine = ' '.join(_texts(o))
    out = []
    seen = set()
    for s in lines.values():
        if not isinstance(s, dict) or s.get('id') == o.get('id') or s.get('type') != 'evidence' or s.get('source_id') != o.get('source_id') or s.get('offset') != o['offset']:
            continue
        for w in _row_words(s):
            if w in seen or _named(w, mine):
                continue
            if re.search(r'(?<![A-Za-z0-9])' + re.escape(w) + r'(?![A-Za-z0-9])', q):
                seen.add(w)
                out.append(('FP2F1_SIBLING_ROW_SILENT', "the quote keeps %r, a word of the text layer that %s (same row: the same source and offset) has read on the scan, and no text of this line names it: say what the layer prints and what the scan prints, with the 300 dpi crop as a note reading" % (w, s.get('id'))))
    return out


_MARK_X = re.compile(r'(?:Brigade|Division|Corps)\.\s*X\b')
_MARK_T = re.compile(r'\b[A-Z],t\s+(?:Capt|Lieut|Col|Maj)')


def _mark_findings(o, texts):
    out = []
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    anc = ' '.join(a.get('text', '') for a in o.get('anchor') or [] if isinstance(a, dict))
    mine = ' '.join(t.replace(q, '') if q else t for t in texts)
    if (_MARK_X.search(anc) or (o.get('quote_mode') != 'ocr_corrected' and _MARK_X.search(q))) and not re.search(r'\bX\b', mine):
        out.append(('FP2F1_MARK_AS_X_SILENT', "the quote or an anchor keeps the text layer's X for the footnote mark (a double dagger) of the heading and no text of the line says so: say that the layer prints the mark as X and the scan as a double dagger"))
    if o.get('quote_mode') != 'ocr_corrected' and _MARK_T.search(q) and not re.search(r'["\u201c]t["\u201d]', mine):
        out.append(('FP2F1_MARK_AS_X_SILENT', "the quote keeps the text layer's t for the dagger after a battery letter and no text of the line says so: say that the layer prints the mark as \"t\" and the scan as a dagger"))
    return out


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2F1_FALSE_SENTENCE', 'the text holds a sentence that FP7 found false or unsupported (%s)' % why))
    if o.get('basis') == 'derived' and _STATE_VOL.search(all_text) and isinstance(lines, dict):
        deps = [lines.get(d) for d in o.get('derived_from') or []]
        if deps and all(isinstance(d, dict) for d in deps) and not any(d.get('basis') == 'state_volume' for d in deps):
            out.append(('FP2F1_FALSE_SENTENCE', 'the note names the state volumes, but no line of derived_from is a state-volume line (%s): name the sources of the lines that the sum rests on' % ', '.join(sorted({str(d.get('report_id') or d.get('source_id')) for d in deps}))))
    out.extend(_alt_findings(o, lines))
    out.extend(_sibling_findings(o, lines))
    out.extend(_mark_findings(o, texts))
    q = o.get('quote')
    if o.get('report_id') == 'OR27-1-R186' and o.get('tier') == 'documented':
        sup = (q if isinstance(q, str) else '') + ' ' + ' '.join(a.get('text', '') for a in o.get('anchor') or [] if isinstance(a, dict))
        if not re.search(r'Battery\s+K|Fourth\s+U\.?\s*S|4th\s+U', sup):
            out.append(('FP2F1_TIER_HEADING_ONLY', "tier documented, but neither the quote nor an anchor prints the designation of Battery K, Fourth U. S. Artillery (the report names it in its heading only): the line is inferred (DEC-QC19-TIER)"))
    return out
