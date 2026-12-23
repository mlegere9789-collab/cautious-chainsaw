"""FP5 probe lane mechanical rules of the kit evidence checker (all 26 groups), hooked in kit_evidence_check.py beside kit_evidence_fp2z.py.

FP5 read a control sample of 500 lines (12 confirmed defects, 2.40 %) and the second readers named families that no rule caught. The probe scripts tools/bt/fp5_probe_<family>.py ran each family over every
line of the 26 groups; every hit was read against the held text and the scan, the true faults were fixed (docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp5/fix/APPLIED-PROBE-VERIFY.jsonl) and a rule
stands at error when no hit is left in the 26 groups. Hits on the ids that the fix lanes D1 to D3 own were not touched; they are listed in fp5/fix/PROBE-HANDOVER.json, and the three rules that still fire on such an id
are in FP5P_WARNING_CODES (warning) until the owner lane has fixed it (DEC-FP5P-RULES).

    FP5P_ROW_LABEL_PRINTED        F1: a note that says the text layer lacks, lost or misreads THIS row's label (a specific claim: 'lacks this row label', 'lost the row label of 5th Alabama') where the layer
                                  prints that label in the block of the quote, exactly or with the ordinal intact and the name damaged (cs-johnson:0102 '2d Virginia'; cs-hood:0108 '17th (leorgia'); FP4C3_ROW_LABEL_LOST_FALSE
                                  covers only the brigade headings of OR27-1
    FP5P_NOT_HELD_VOLUME_HELD     F2: a sentence that says a scan, text or history 'is not held' and names a volume that is held (the table HELD_VOLUMES: Ford's Fifteenth Massachusetts, Clark's volumes 2 to 4, ...)
    FP5P_CITE_OUTSIDE_REPORT      F3: a citation 'OR27-n-Rnnn p. N' or 'pp. N-M' whose pages are not inside the report record (first and last printed page of the record)
    FP5P_SUM_FALSE                F5: an 'a + b + c = S' or 'S = a + b + c' of a check or a note whose sum is not S, or a sum of a check that names a column of the row (killed officers ...) and differs from that cell
    FP5P_REPORT_RANK              F6: a text that names the author of the line's own report by a rank that the record of the report does not print ('Colonel Young's letter' for Capt. J. J. Young)
    FP5P_BRIGADE_OF_OTHER_DIVISION F6: 'the First Brigade of the Second Division' (unquoted) where the unit ids of the line carry another division
    FP5P_QUOTE_HIDDEN_CLAUSE      F4 (the exact part): a quotation of 8 or more words of a text of the line whose two halves (4 or more words each) stand in the line's own source within 120 characters of each other with 2 to 8
                                  words between them and no digit, where the whole quotation stands nowhere in the window of the line (cs-cav:0175 'forced the passage of the Rappahannock' for '... Rappahannock with infantry supports'):
                                  the note hides a clause without an ellipsis (DEC-QC24A-NOTEPRINT)
    FP5P_QUOTE_OMITS_BRACKET      F4 (the exact part): a quotation of 4 or more words (cut at ellipses) that stands in the window of the line in the source only when the source's bracketed insertions are removed: the printed
                                  text is 'Captain [G. M.] Patterson's battery', the note quotes 'Captain Patterson's battery' (cs-art-3c:0061, 0073, cs-cav:0168 to 0170)
    FP5P_QUOTE_EDITORIAL          F4: a quotation of 4 or more words that holds the note's own comment in parentheses ('July 1st (the OCR prints Ist), we received'): what stands inside quotation marks is the source's text
                                  alone (us-11c:0226)
    FP5P_FALSE_SENTENCE           a note, value note or waiver that holds a sentence that the FP5 readers found false and that was rewritten (the table FALSE_SENTENCES below)

F4 (a text in quotation marks that is not verbatim in the held source) is probed over all held texts by tools/bt/fp5_probe_f4.py (590 pieces of 357 lines were not found whole; the layer misprints and the page
breaks explain all of them but the hidden clause of cs-cav:0175 and the omitted bracket of cs-art-3c:0061): only the hidden-clause part could be made exact for the checker; the rest stays a probe (PROBE-HANDOVER.json, 'f4')."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fp5_probe_common as PC
import fp5_probe_f1 as F1
import fp5_probe_f3 as F3
import fp5_probe_f4 as F4
import fp5_probe_f5 as F5
import fp5_probe_f6 as F6
import kit_evidence_lib as K

CODES = ('FP5P_ROW_LABEL_PRINTED', 'FP5P_NOT_HELD_VOLUME_HELD', 'FP5P_CITE_OUTSIDE_REPORT', 'FP5P_SUM_FALSE', 'FP5P_REPORT_RANK', 'FP5P_BRIGADE_OF_OTHER_DIVISION', 'FP5P_QUOTE_HIDDEN_CLAUSE', 'FP5P_QUOTE_OMITS_BRACKET', 'FP5P_QUOTE_EDITORIAL', 'FP5P_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
# the rules whose last hits are on lines that the fix lanes D1 to D3 own (fp5/fix/PROBE-HANDOVER.json) stay at warning until those lanes have fixed the lines; promote them (empty this tuple) on the merged tree
# once the strict runs of cs-cav and cs-heth show no FP5P_* warning (FP5P_SUM_FALSE and FP5P_NOT_HELD_VOLUME_HELD were promoted when the lane D1 landed us-cav:0137 and us-2c-2d3d:0230, FP5P_BRIGADE_OF_OTHER_DIVISION when the lane D2 landed us-2c-1d:0121)
FP5P_WARNING_CODES = ('FP5P_REPORT_RANK', 'FP5P_QUOTE_HIDDEN_CLAUSE', 'FP5P_FALSE_SENTENCE')

# a claim about the whole table ('most row labels', 'the labels of three rows') is not a claim about this row
GENERAL_RX = re.compile(r"\b(?:most|many|some|several|three rows|four rows|first (?:rows|four rows)|labels? of (?:the )?(?:three|four|five)|labels of|row labels|division labels)\b", re.I)
SKIP_LABEL_RX = re.compile(r"^(?:total|staff|aggregate|grand)", re.I)

NOT_HELD_RX = re.compile(r"(?:no scan[^.;]{0,60}\bheld|scans?\b[^.;]{0,60}\bnot held|not held[^.;]{0,40}\bscan|no PDF[^.;]{0,40}\bheld|held (?:as )?(?:a )?text(?: layer)? only|\bnot in the volumes? of [A-Z][a-z]+ held|\bno narrative on disk\b)", re.I)
# (key, what is held): volumes whose scan is held under tmp/digits2/pdf (qc25/HELD-INVENTORY.json). A sentence that says 'not held' and names one of them (without the volume that is not held) is a hit.
HELD_VOLUMES = [
    (re.compile(r"\bFord(?:'s)?\b(?! Hall)"), "Ford, The Story of the Fifteenth Regiment Massachusetts (cu31924030906329.pdf, 442 pages)"),
    (re.compile(r"\bClark(?:'s)?\b(?![^.;]{0,40}\bvol(?:ume|\.)\s*(?:1|I|V|5|one|five)\b)"), "Clark, North Carolina regiments, volumes 2 to 4 (cu31924092908544, -551, -569)"),
    (re.compile(r"\bDawes(?:'s)?\b"), "Dawes, Service with the Sixth Wisconsin (servsixthwiscon00dawerich.pdf)"),
    (re.compile(r"\bHunton\b"), "Autobiography of Eppa Hunton (autobiographyofe00hunt.pdf)"),
    (re.compile(r"\bMcClellan(?:'s)?\b"), "McClellan, Life and campaigns of Stuart (lifecampaignsofm00mccl.pdf)"),
    (re.compile(r"\bVautier(?:'s)?\b"), "Vautier, 88th Pennsylvania (hist88thpennvol00vautrich.pdf)"),
    (re.compile(r"\bMulholland(?:'s)?\b"), "Mulholland, 116th Pennsylvania (storythregiment00mulhgoog.pdf)"),
    (re.compile(r"\bWeygant(?:'s)?\b"), "Weygant, 124th New York (historyofonehund00weyg.pdf)"),
    (re.compile(r"\bMarbaker(?:'s)?\b"), "Marbaker, 11th New Jersey (cu31924030908416.pdf)"),
    (re.compile(r"\bCowtan(?:'s)?\b"), "Cowtan, Tenth New York (servicesoftenthn00cowt.pdf)"),
    (re.compile(r"\bFremantle(?:'s)?\b"), "Fremantle, Three Months in the Southern States (threemonthsinsou00frem.pdf)"),
    (re.compile(r"\bBanes(?:'s)?\b"), "Banes, History of the Philadelphia Brigade (historyofphilade01bane.pdf)"),
]

OR_CITE_RX = re.compile(r"\b(OR27-[123])-(R\d{3})\b([^.;()\[\]]{0,40}?)\b" + F3.PG)
RANK_REPORT_RX = re.compile(r"\b(%s)\s+(?:[A-Z]\.\s*)*([A-Z][A-Za-z'-]{2,})(?:'s|\u2019s)\s+(?:own\s+|first\s+|second\s+)?(?:letter|report)\b" % F6.RANK_RX)
BRIGADE_DIV_RX = re.compile(r"\b(%s)\s+Brigade\s+of\s+the\s+(%s)\s+Division\b" % (F6.ORD_RX, F6.ORD_RX), re.I)

# (pattern, what is false, what the source prints): sentences found false by the FP5 readers or by the probe and rewritten
FALSE_SENTENCES = [
    (re.compile(r"Organization of the Army of Northern Virginia as printed in OR27-3 \(Correspondence, pp\. 1058-1063\)"),
     "the table of the organization of the Army of Northern Virginia of 31 July 1863 begins on OR27-3 p. 1058 and runs through the artillery to p. 1065, where the 'Abstract from return' follows Cutts' battalion: the range is pp. 1058-1065"),
    (re.compile(r"the 38th North Carolina history is not in the volumes of Clark held"),
     "Clark's volume 2 (cs-pender:0002, held) prints the Thirty-Eighth Regiment on pp. 675-698"),
    (re.compile(r"38th North Carolina: no narrative on disk"),
     "the narrative of the 38th North Carolina is in Clark's volume 2 (cs-pender:0002, held); volume 4 holds only the roll of the medical staff"),
]


def _texts(o):
    return PC.texts(o)


def _sentences(t):
    return re.split(r'(?<=[.;])\s+', t)


ORDINAL_LABEL_RX = re.compile(r"^\d+(?:st|d|nd|rd|th)\s+\S")


def _same_label(printed, lab):
    """True when the printed tokens are the label (same ordinal token, each other word at 0.65 or more of its letters, a one-letter word exactly)"""
    import difflib
    pw, lw = printed.split(), lab.split()
    if len(pw) != len(lw) or F1._norm_label(pw[0]) != F1._norm_label(lw[0]):
        return False
    for a, b in zip(pw[1:], lw[1:]):
        x, y = F1._norm_label(a), F1._norm_label(b)
        if len(y) <= 2 or len(x) <= 2:
            if x != y:
                return False
        elif x != y and difflib.SequenceMatcher(None, x, y).ratio() < 0.65:
            return False
    return True


def _row_label_findings(o, src):
    if o.get('quote_mode') != 'image_row' or src is None or not isinstance(o.get('offset'), int):
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    lab = v.get('label_read')
    if not isinstance(lab, str) or SKIP_LABEL_RX.match(lab.strip()) or not ORDINAL_LABEL_RX.match(lab.strip()):
        return []
    claims = [s for s in F1.claim_sentences(o) if not GENERAL_RX.search(s)]
    if not claims:
        return []
    for kind, printed in F1.find_label(F1.window(src, o), lab):
        if kind == 'exact' or _same_label(printed, lab):
            return [('FP5P_ROW_LABEL_PRINTED', "the note says the text layer lacks or loses the label of this row (%r), but the layer prints it in the block of the quote as %r: say what the layer prints (DEC-QC21-ROWLABEL, DEC-FP4C3-HEADINGS)" % (lab, printed))]
    return []


def _not_held_findings(o):
    """a held volume named before the words 'not held' in the same sentence, with no closed parenthesis between the name and the words"""
    out = []
    for w, t in _texts(o):
        for m in NOT_HELD_RX.finditer(t):
            a = max(0, m.start() - 260)
            cut = t.rfind('. ', a, m.start())
            if cut >= 0:
                a = cut + 2
            seg = t[a:m.end()]
            for rx, what in HELD_VOLUMES:
                for km in rx.finditer(seg):
                    between = seg[km.end(): m.start() - a]
                    if between.count(')') > between.count('('):
                        continue
                    return [('FP5P_NOT_HELD_VOLUME_HELD', "the text says that a scan, text or history is not held and names a volume that is held: %s; read the page and say what it prints (DEC-FP5P-F2)" % what)]
    return out


def _cite_findings(o):
    out = []
    for w, t in _texts(o):
        for m in OR_CITE_RX.finditer(t):
            sid, rid = m.group(1), m.group(2)
            a = int(m.group(4))
            b = int(m.group(5)) if m.group(5) else a
            hi = b if b >= a else a
            try:
                ext = F3.report_extent(K.get_source(sid), '%s-%s' % (sid, rid))
            except Exception:
                continue
            if ext and (a < ext[0] or hi > ext[1]):
                out.append(('FP5P_CITE_OUTSIDE_REPORT', "the text cites %s-%s at p%s %d%s, but the report stands on pp. %d-%d: cite the page of the passage" % (sid, rid, 'p' if b != a else '', a, '-%d' % b if b != a else '', ext[0], ext[1])))
    return out[:1]


def _sum_findings(o):
    out = []
    items = [c for c in (o.get('checks') or []) if isinstance(c, str)] + [t for _w, t in _texts(o)]
    for t in items:
        for expr, stated, comp in F5.sums(t):
            if stated != comp:
                out.append(('FP5P_SUM_FALSE', "the sum %r is %d, not %d" % (expr[:80], comp, stated)))
                return out
    for expr, sm, cell, col in F5.column_sums(o):
        if cell != 'nocol' and sm != cell:
            out.append(('FP5P_SUM_FALSE', "the check %r adds to %d, but the row's %s is %s" % (expr[:80], sm, col, cell)))
            return out
    return out


def _rank_findings(o, src):
    rid = o.get('report_id')
    if src is None or not rid or not str(rid).startswith('OR27') or src.kind != 'or27':
        return []
    ra = F6.report_author(src, rid)
    if not ra or not ra[1] or not ra[0]:
        return []
    rc = F6.rank_class(ra[0])
    parts = re.sub(r"[^A-Za-z' -]", '', ra[1]).split()
    if not rc or not parts:
        return []
    sur = parts[-1]
    out = []
    for w, t in _texts(o):
        for m in RANK_REPORT_RX.finditer(t):
            if m.group(2) == sur:
                c2 = F6.RANK_CLASS.get(m.group(1))
                if c2 and c2 != rc:
                    out.append(('FP5P_REPORT_RANK', "the text calls the author of the line's own report %s %s, but the record of the report prints %s %s" % (m.group(1), sur, ra[0], ra[1])))
                    return out
    return out


def _division_findings(o):
    uids = [o.get('unit_id'), o.get('parent_unit_id')] + list(o.get('unit_ids') or [])
    dcs = {F6.unit_div_corps(u) for u in uids if u} - {None}
    if len(dcs) != 1:
        return []
    dc = next(iter(dcs))
    for w, t in _texts(o):
        for m in BRIGADE_DIV_RX.finditer(t):
            before = t[max(0, m.start() - 2): m.start()]
            if "'" in before or '"' in before:
                continue
            d = F6.ORD.get(m.group(2).lower())
            if d and d != dc[1]:
                return [('FP5P_BRIGADE_OF_OTHER_DIVISION', "the text puts the brigade in the %s Division, but the unit ids of the line carry division %d of corps %d" % (m.group(2), dc[1], dc[0]))]
    return []


def _hidden_clause_findings(o, src):
    raw = getattr(src, 'raw', None)
    if raw is None:
        return []
    return [('FP5P_QUOTE_HIDDEN_CLAUSE', "the quotation %r leaves out %r, which the source prints between its halves: quote the whole sentence or mark the cut with an ellipsis" % (q[:70], gap[:50])) for q, gap in F4.hidden_clause(o, raw)][:1]


EDITORIAL_RX = re.compile(r"\((?:the |sic\b|read\b)?[^()]{0,30}?\b(?:OCR|text layer|layer|scan)\b[^()]{0,40}\b(?:prints|reads|misprints)\b[^()]{0,40}\)", re.I)


def _editorial_findings(o):
    for w, t in _texts(o):
        for q in F4.quoted(t):
            if '"' not in q and EDITORIAL_RX.search(q):
                return [('FP5P_QUOTE_EDITORIAL', "the quotation %r holds a comment of the note in parentheses: what stands inside quotation marks is the source's text alone; put the comment outside the marks" % q[:70])]
    return []


def _omits_bracket_findings(o, src):
    raw = getattr(src, 'raw', None)
    if raw is None:
        return []
    return [('FP5P_QUOTE_OMITS_BRACKET', "the quotation %r leaves out a bracketed insertion that the source prints inside it (e.g. 'Captain [G. M.] Patterson'): quote the brackets or mark the cut" % q[:70]) for q, _b in F4.omits_bracket(o, raw)][:1]


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    out += _row_label_findings(o, src)
    out += _not_held_findings(o)
    out += _cite_findings(o)
    out += _sum_findings(o)
    out += _rank_findings(o, src)
    out += _division_findings(o)
    out += _hidden_clause_findings(o, src)
    out += _omits_bracket_findings(o, src)
    out += _editorial_findings(o)
    all_text = ' '.join(t for _w, t in _texts(o))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP5P_FALSE_SENTENCE', 'the text holds a sentence that the FP5 readers or the probe found false (%s)' % why))
    return out


def gap_findings(o):
    """[(code, message)] for one gap line (the text rules only: a gap says what was searched and why nothing was found)"""
    if not isinstance(o, dict) or o.get('type') != 'gap':
        return []
    out = list(_not_held_findings(o))
    all_text = ' '.join(t for _w, t in _texts(o))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP5P_FALSE_SENTENCE', 'the text holds a sentence that the FP5 readers or the probe found false (%s)' % why))
    return out
