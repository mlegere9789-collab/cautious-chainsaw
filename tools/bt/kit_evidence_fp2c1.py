"""FP4 fix lane C1 mechanical rules of the kit evidence checker (group us-1c), hooked in kit_evidence_check.py beside kit_evidence_fp2u.py.

FP4 re-read the 471 lines that the FP3 fix lanes changed, 42 family candidates and 400 control lines; the second readers confirmed 78 defects and 133 borderline lines. Lane C1 holds the group us-1c.
The families below repeat as a template in the lines of us-1c and were probed over every line of the 26 groups (hits outside us-1c are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp4/fix/FAMILIES-OTHER-C1.json):

    FP4C1_PAGE_NULL_SCAN_HELD       a line of us-1c whose source is a volume held as a scan (the table HELD_SOURCES_C1) with printed_page null: the folio or running head of the scan gives the page
                                    (DEC-FP3Z-PAGES; the 172 lines of 18 volumes that lane C1 read)
    FP4C1_BRACKET_MISREAD_SILENT    a quote that keeps the text layer's reading of the printed brackets of a given name ('[Clinton H.J Meneely', '[Charles E." Livingston', '[Robert C]') where no note or value note
                                    says that the layer prints it so and what the scan prints (the 1863 report of the First Corps and its brigades; DEC-QC24A-SCANNOTE)
    FP4C1_RANK_ABBR_LAYER_SILENT    a quote that keeps the layer's 'Gten.' or 'Gren.' for the rank 'Gen.' of the order of battle where no note names the layer's word (DEC-FP1A-NAMELETTER)
    FP4C1_DITTO_PRINTED_AS_RANK     a roll row whose rank cell is a ditto (the quote gives 'do. [As. Sur.]') and whose note or value note says that the roll 'prints him as As. Sur.': the cell prints a ditto and the
                                    reader's bracket expansion is not the printed form
    FP4C1_LABEL_OF_OTHER_ROW        a row of the casualty return of Stone's brigade (OR27-1 p. 174) whose quote opens with the damaged label of the 143d Pennsylvania (']4-3tl Pennsylvania') and whose notes say nothing of
                                    that label: the label belongs to the first row of the brigade, not to the row of the line
    FP4C1_SHARE_ALL_BAYONET_CHARGE  a bayonet item with share 'all' on a quote that prints only 'a bayonet charge' of a regiment: no share of the men who carried bayonets is printed (DEC-FP2R-SHARE)
    FP4C1_FALSE_SENTENCE            a note, value note or waiver that holds a sentence that the second readers of FP4 found false and that was rewritten (the table FALSE_SENTENCES names each and what the source prints)

FP4C1_BRACKET_MISREAD_SILENT stands at warning (FP4C1_WARNING_CODES): four lines of cs-cav and cs-rodes (groups of other lanes) hold the same misprint of '[A. E.J D' and '[D. R. E.J W' without a note
(fp4/fix/FAMILIES-OTHER-C1.json); the coordinator promotes it by emptying FP4C1_WARNING_CODES and the ADVISORY entry of kit_evidence_rules.py once those lines are fixed. The other six stand at error with no hit in the 26 groups."""
import re

CODES = ('FP4C1_PAGE_NULL_SCAN_HELD', 'FP4C1_BRACKET_MISREAD_SILENT', 'FP4C1_RANK_ABBR_LAYER_SILENT', 'FP4C1_DITTO_PRINTED_AS_RANK', 'FP4C1_LABEL_OF_OTHER_ROW', 'FP4C1_SHARE_ALL_BAYONET_CHARGE', 'FP4C1_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP4C1_WARNING_CODES = ()          # promoted to error by the coordinator after the FP4 clean-up lanes (DEC-FP4-PROMOTE)

# the sources of us-1c whose volume is held as a scan (qc25/HELD-INVENTORY.json): Bates vols 1, 3 and 4 and the rolls read from them, the roster of Wisconsin volunteers, Chamberlin, Vautier, Dawes, Benedict,
# Cook, the 142d reunions, the 13th Vermont, the 20th New York State Militia, the 9th New York State Militia, the 14th Brooklyn souvenir and the two parts of A Common Pride and Fame
HELD_SOURCES_C1 = {'us-1c:0846', 'us-1c:0812', 'us-1c:0783', 'us-1c:0473', 'us-1c:0489', 'us-1c:0215', 'us-1c:0221', 'us-1c:0217', 'us-1c:0689', 'us-1c:0488', 'us-1c:0493', 'us-1c:0738', 'us-1c:0490', 'us-1c:0686',
                   'us-1c:0746', 'us-1c:0491', 'us-1c:0492', 'us-1c:0745'}

BRACKET_RXS = (re.compile(r"\[[A-Z][\w.' ]{1,30}\.[JI]\s+[A-Z]"),                  # '[Clinton H.J Meneely': the closing bracket read as J or I
               re.compile(r"\[[A-Z][\w.' ]{1,30}\.\"\s+[A-Z]"),                     # '[Charles E." Livingston'
               re.compile(r"\[[A-Z][a-z]+ [A-Z]\](?!\w)"),                           # '[Robert C]' and '[Harry C]': the period of the initial dropped
               re.compile(r"\b(?:Captain|Lieutenant|Major|Colonel) \[[A-Z][a-z]+ [A-Z]\. [A-Z][a-z]+"))   # 'Captain [Edward C. Baird': the closing bracket dropped
RANK_RX = re.compile(r"\b(?:Brig|Maj|Lieut)\.?\s+G(?:t|r|c|u|a|ie|i)en\.")
LAYER_WORDS_RX = re.compile(r"text layer|the OCR|OCR (?:reads|prints)|layer prints|layer reads")
DITTO_RX = re.compile(r"\bdo\.? \[([^\]]+)\]")
PRINTS_AS_RX = re.compile(r"the roll prints (?:him|her|[A-Z][\w.' ]{2,40}?) as ")

# (pattern of the text, pattern of the quote or None, what is false, what the source prints): sentences found false by the second readers of FP4 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"The quote and the text around it state no day"), re.compile(r"after my capture"),
     "the report of the 97th New York (OR27-1-R053 p. 310) prints 'the second and third days' in the sentence before the quote and has the capture in the retreat of 1 July"),
    (re.compile(r"The label is lost in the OCR; the quote is the first run of figures of the brigade"), None,
     "the quote opens with the damaged label of the first row of the brigade (']4-3tl Pennsylvania', the 143d), which a reader takes for the label of this row"),
    (re.compile(r"places the action in the first day's fight on Oak Ridge"), None,
     "Vautier pp. 143-144 print 'Oak Hill' (p. 143) and no 'Oak Ridge'; the section is 'Rodes overwhelms Paul' of the account of the first day"),
    (re.compile(r"it begins \"Among others who were' severely"), None,
     "Chamberlin p. 126 prints 'Among others who were severely wounded'; the apostrophe is a speck that the text layer reads"),
    (re.compile(r"the author calls them a muzzle-loader, of too limited a range"), None,
     "the words are on p. 30 of Chamberlin, after the footnote and the running head, and say that the Enfield 'was open, however, to some of the same objections ... being a muzzle-loader'"),
]


def _texts(o):
    """[text] of the note, the value note and detail and the item notes of weapons and items"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for key in ('weapons', 'items'):
        for w in (v.get(key) or []):
            if isinstance(w, dict) and isinstance(w.get('note'), str):
                out.append(w['note'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    return out


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    lid = str(o.get('id') or '')
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    texts = _texts(o)
    alltext = ' '.join(texts)
    if lid.startswith('us-1c:') and o.get('source_id') in HELD_SOURCES_C1 and o.get('printed_page') is None:
        out.append(('FP4C1_PAGE_NULL_SCAN_HELD', 'the scan of %s is held and the line carries printed_page null: read the folio or the running head of the page on which the quote stands (DEC-FP3Z-PAGES)' % o.get('source_id')))
    if quote and o.get('quote_mode') in (None, 'exact'):
        for rx in BRACKET_RXS:
            m = rx.search(quote)
            if m and not LAYER_WORDS_RX.search(alltext):
                out.append(('FP4C1_BRACKET_MISREAD_SILENT', 'the quote keeps the text layer\'s %r for a printed bracket of a given name and no note says that the layer prints it so and what the scan prints (DEC-QC24A-SCANNOTE)' % m.group(0)))
                break
        m = RANK_RX.search(quote)
        if m and not LAYER_WORDS_RX.search(alltext):
            out.append(('FP4C1_RANK_ABBR_LAYER_SILENT', 'the quote keeps the layer\'s %r for the rank "Gen." and no note names the layer\'s word (DEC-FP1A-NAMELETTER)' % m.group(0)))
    if quote and DITTO_RX.search(quote) and PRINTS_AS_RX.search(alltext) and 'ditto' not in alltext.lower():
        out.append(('FP4C1_DITTO_PRINTED_AS_RANK', 'the rank cell of the row is a ditto (the quote gives "%s") and the note says that the roll prints the rank: say that the cell prints a ditto and that the bracket is the reader\'s expansion' % DITTO_RX.search(quote).group(0)))
    if quote.startswith(']4-3tl Pennsylvania'):
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if not str(v.get('label_read') or '').startswith('143') and '143d' not in alltext:
            out.append(('FP4C1_LABEL_OF_OTHER_ROW', "the quote opens with the damaged label of the 143d Pennsylvania (']4-3tl Pennsylvania') and the line's row is the %s: say whose label it is" % (v.get('label_read') or 'other row')))
    if o.get('kit_field') == 'bayonet' and 'bayonet charge' in quote:
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if any(isinstance(w, dict) and w.get('share') == 'all' for w in (v.get('weapons') or [])):
            out.append(('FP4C1_SHARE_ALL_BAYONET_CHARGE', "a bayonet charge of a regiment prints no share of the men who carried bayonets: share is null (DEC-FP2R-SHARE)"))
    for rx, qrx, why in FALSE_SENTENCES:
        if qrx is not None and not qrx.search(quote):
            continue
        if any(rx.search(t) for t in texts):
            out.append(('FP4C1_FALSE_SENTENCE', 'the text holds a sentence that FP4 found false (%s)' % why))
    return out
