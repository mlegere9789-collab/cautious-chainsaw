"""FP8 fix lane B rules of the kit evidence checker (groups cs-cav, cs-johnson, cs-art-1c, cs-art-2c, cs-art-3c, cs-mclaws, cs-pickett, cs-rodes, cs-heth, cs-anderson, cs-early, cs-hood, cs-pender),
hooked in kit_evidence_check.py beside kit_evidence_fp7bR2.py.

FP8 read a uniform sample of 1000 lines of the final tree; its second readers confirmed 35 defects, 11 of them one cluster in cs-cav: the stock sentence 'The OCR of this page misprints some names and the
order of its two columns' stood in the note of the 90 lines of the organization table of the cavalry (OR27-2 pp. 290-291), and the text layer of p. 291 reads its two columns in the printed order (only the
heading of Stuart's Division on p. 290 is split around the left-hand column). Lane B fixed the ids of its 13 groups and probed the 26 groups for the families below (fp8/fix/APPLIED-B.md,
fp8/fix/FAMILIES-OTHER-B.json):

    FP8B_STOCK_COLUMN_ORDER        a note that says the text layer misprints the order of the columns of a page (the stock sentence of the cavalry table): say what the layer does on the page instead
    FP8B_ORGROW_END_COMMA          a line of the organization table of the Army of Northern Virginia (OR27-2-R424) whose exact quote ends on a comma while its note does not name the comma: the rows of that table end on a
                                   full stop, the text layer prints the full stop as a comma at the foot of a row (Mayo, Stone, Burke, Ramseur, Moore on the scans) and the quote must stop before the mark or the note
                                   must say what the page prints
    FP8B_ENGAGED_NOT_CARRIED       a guns line at tier documented whose value.state is engaged while neither the quote nor an anchor says that the guns fired or fought (cs-cav:0262: the quote was the morning
                                   position of the battery and the fire is printed three sentences lower); either anchor the sentence or set the state present, or lower the tier

FP8B_STOCK_COLUMN_ORDER and FP8B_ORGROW_END_COMMA stand at error with no hit in the 26 groups. FP8B_ENGAGED_NOT_CARRIED stands at error since FP8 residual lane R3 (us-art-corps:0278, the one hit, carries its anchor)
(fp8/fix/FAMILIES-OTHER-B.json)."""
import re

CODES = ('FP8B_STOCK_COLUMN_ORDER', 'FP8B_ORGROW_END_COMMA', 'FP8B_ENGAGED_NOT_CARRIED')
LINE_CODES = CODES
GROUP_CODES = ()
FP8B_WARNING_CODES = ()          # promoted to error by FP8 residual lane R3 (DEC-FP8R3-PROMOTE): us-art-corps:0278 carries its anchor; the 26 groups hold no hit

COLUMN_RX = re.compile(r"misprints?[^.;]{0,60}\border of (?:its|the|these)(?: two)? columns|reads the columns in the wrong order", re.I)
ENGAGED_RX = re.compile(r"engag|\bfire[ds]?\b|firing|\bopened\b|\baction\b|skirmish|cannonad|shell|\bfought\b|fight|attack|charge|assault|repuls|\bloss|\blost\b|killed|wound|struck|poured|replied|struggle|combat|contest|drove|driven", re.I)


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'scope'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    return out


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    text = ' '.join(_texts(o))
    if COLUMN_RX.search(text):
        out.append(('FP8B_STOCK_COLUMN_ORDER', "the note says that the text layer misprints the order of the columns of a page: FP8 found the stock sentence false for OR27-2 p. 291 (the layer reads Jones' and W. H. F. Lee's columns in the printed order); "
                    "say what the layer prints on the page (p. 290: the end of the heading of Stuart's Division stands after the left-hand column)"))
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if o.get('report_id') == 'OR27-2-R424' and o.get('quote_mode', 'exact') == 'exact' and q.rstrip().endswith(',') and not re.search(r'\bcommas?\b', text):
        out.append(('FP8B_ORGROW_END_COMMA', "the exact quote of a row of the organization table (OR27-2-R424) ends on a comma and the note does not name it: the rows end on a full stop that the layer often prints as a comma; "
                    "cut the quote before the mark or say what the page prints (note reading)"))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') == 'guns' and o.get('tier') == 'documented' and v.get('state') == 'engaged':
        supp = q + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        if not ENGAGED_RX.search(supp):
            out.append(('FP8B_ENGAGED_NOT_CARRIED', 'value.state engaged at tier documented: neither the quote nor an anchor says that the guns fired or fought; anchor the sentence, set the state present or lower the tier (cs-cav:0262)'))
    return out
