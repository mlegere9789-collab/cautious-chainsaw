"""FP9 fix lane rules of the kit evidence checker (hooked in kit_evidence_check.py beside kit_evidence_fp8r3.py).

FP9 drew 1000 uniform lines of the final tree (seed 20270301). The first readers and the second readers confirmed 3 substantive defects (army-hq:0211, us-art-reserve-horse:0201, cs-cav:0190), 13 fidelity defects and
16 borderline lines (5 substantive). The fix lane read each line against the source (300 dpi crops, note readings fp9fix-*), probed the 26 groups for the family of each confirmed defect and keeps the families
that a rule can see. Every rule stands at error: the 26 groups hold no hit after the lane's edits (fp9/fix/APPLIED.md).

    FP9_SAME_WORDS_CLAIM          a note that says another letter, report or passage 'gives the same figure in the same words' / 'gives the same words' (us-art-reserve-horse:0200 and 0201: the Battery C letter
                                  prints the figure in numerals, the Battery F letter spells it): say what each prints
    FP9_BASIS_TABLE_TOTAL         a strength line at basis present_for_duty whose value is the sum of the two figures before it in a bare table row ('Cavalry 9,536 756 10,292') while the quote and the note
                                  speak of no 'present for duty': in Taylor's table of SHSP vol. 5 p. 241 the sum stands in the column Effective Total (cs-cav:0190)
    FP9_PLACE_OTHER_DATE          a roster line dated outside 1863 whose value.place names a numbered brigade, division or army corps, taken from a source that is not an organization table, where the note does not say
                                  that the place is a later grouping (us-2c-2d3d:0327: the table of July 1863 put on a line of 2 September 1862)
    FP9_APOSTROPHE_SILENT         a quote that keeps a lost or spaced apostrophe of the text layer ('HETH S DIVISION', 'PICKETT S', 'M LAWS', 'Manly 's') where no text of the line names the apostrophe
    FP9_ORGROW_COLON_SILENT       a quote of two names of one row of the organization table with a colon or a semicolon between them ('Col. Strong Vincent: Col. James C. Rice.') where no text of the line names
                                  the colon (the page prints a full stop at the end of each name; us-5c:0014)
    FP9_STRAY_QUOTEMARK_SILENT    a quote that keeps a quotation mark or a double apostrophe of the layer where the page prints a speck or nothing ('Nevin. " Lieut. Col.', "some were'' armed") and no text of the
                                  line names the mark (us-6c:0094, army-hq:0044)
    FP9_OCR_TOKEN_SILENT          a quote that keeps a layer word that is no word of the page ('oi' and 'ot' for of, 'Ihe' for The, 'thts' for THIS, 'fiom' and 'fi-om' for from, 'oS' for off, 'jin' for in, 'sinall'
                                  for small, 'fownd' for found, 'Sharif' for Sharp: the table _OCR_TOKENS) and no text of the line names it (us-5c:0269, us-1c:0724, us-2c-2d3d:0447; the page probe of the other
                                  held volumes found three more: us-1c:0701, us-11c:0292, us-2c-2d3d:0489)
    FP9_HYPHEN_FOR_DOT_SILENT     a quote with a hyphen and a space between a function word and a capital ('Ruth and- Funk') where no text of the line names the hyphen (the page prints a raised dot; us-1c:0587)
    FP9_SHARE_FLAG_UNPRINTED      a flag or instrument item whose share is 'all' while the quote prints no word of quantity (DEC-FP2R-SHARE: a share that the source does not print is null; us-1c:0756)
    FP9_GENERIC_CORPS_DOCUMENTED  a documented line (not a table row) whose quote says 'the corps' and neither the quote nor an anchor prints a corps designation: the corps is read from the report heading,
                                  so the line is inferred (DEC-QC19-TIER; us-2c-1d:0138)
    FP9_TIER_REASON_SCAN          the sentence 'the name is read from the scan and the line is inferred': a name read from the scan is no reason for the tier (cs-rodes:0044)
    FP9_LAYER_ONLY_PAGE_UNSTATED  a line of a volume of the Official Records Series III vol. 2 or Series I vol. 29 part 2 (no page model) with no printed_page whose note names no page: the page is
                                  read from the scan or from the running heads of the text layer and the line says so (army-hq:0190, 0211)"""
import re

CODES = ('FP9_SAME_WORDS_CLAIM', 'FP9_BASIS_TABLE_TOTAL', 'FP9_PLACE_OTHER_DATE', 'FP9_APOSTROPHE_SILENT', 'FP9_ORGROW_COLON_SILENT', 'FP9_STRAY_QUOTEMARK_SILENT', 'FP9_OCR_TOKEN_SILENT',
         'FP9_HYPHEN_FOR_DOT_SILENT', 'FP9_SHARE_FLAG_UNPRINTED', 'FP9_GENERIC_CORPS_DOCUMENTED', 'FP9_TIER_REASON_SCAN', 'FP9_LAYER_ONLY_PAGE_UNSTATED')
LINE_CODES = CODES
GROUP_CODES = ()
FP9_WARNING_CODES = ()

_SAME_WORDS = re.compile(r"\b(?:gives|prints|has) the same (?:figure |figures |statement )?in the same words\b|\b(?:letter|report|statement|passage)\b[^.()]{0,60}\bgives the same words\b", re.I)
_NUMS = re.compile(r"\d[\d,]*")
_PLACE_NUMBERED = re.compile(r"\b(?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|\d+(?:st|d|nd|rd|th)) (?:Brigade|Division|Army Corps|Corps)\b")
_APOSTROPHE = re.compile(r"\b[A-Z]{2,} S\b(?= [A-Z]{3,})|\b[A-Za-z]{3,} 's\b|\bM LAWS\b")
_ORGROW_COLON = re.compile(r"\b(?:Col|Lieut|Maj|Capt|Brig)\.(?: [A-Z][A-Za-z.]*){1,4}[:;] (?:Col|Lieut|Maj|Capt|Brig)\.")
_STRAY = re.compile(r"[a-z]'' (?=[a-z])|[a-z]\. \" (?=(?:Col|Lieut|Maj|Capt|Brig)\.)")
_OCR_TOKENS = tuple((t, re.compile(r"(?<![A-Za-z])" + re.escape(t) + r"(?![A-Za-z])")) for t in ('oi', 'ot', 'Ihe', 'thts', 'fiom', 'oS', 'jin', 'sinall', 'fi-om', 'fownd', 'Sharif'))
_HYPHEN_DOT = re.compile(r"\b(?:and|of|the|or|to|in|by|for)- [A-Z]")
_QUANTITY = re.compile(r"\b(?:all|every|each|whole|entire|entirely|wholly|both|without exception|one|two|three|four|five|six|seven|eight|nine|ten|\d+)\b", re.I)
_GENERIC_CORPS = re.compile(r"\b(?:the|this|his|our) corps\b", re.I)
_CORPS_DESIG = re.compile(r"(?i:\b(?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|\d+(?:st|d|nd|rd|th)|Army)\s+(?:Army\s+)?Corps\b)|\bCorps\s+[A-Z]|\bCavalry Corps\b")
_TABLE = ('organization_table', 'casualty_return', 'corrected_return', 'abstract_return', 'ordnance_return', 'return', 'strength_return')
_TIER_SCAN = re.compile(r"the name is read from the scan and the line is inferred")
_LAYER_ONLY_SOURCES = ('ORSER3-v2', 'OR-29-1')
_PAGE_CITE = re.compile(r"\bpp?\. ?\d")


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
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def _nums(s):
    return [int(x.replace(',', '')) for x in _NUMS.findall(s)]


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    alltext = ' '.join(_texts(o))
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    m = _SAME_WORDS.search(alltext)
    if m:
        out.append(('FP9_SAME_WORDS_CLAIM', "the text says that another letter or passage %r: two printings of one figure rarely use the same words (the Battery C letter prints '5 officers and 100 men', the Battery F letter 'Five officers and 100 men'); say what each prints" % m.group(0)))
    if o.get('field') == 'strength' and o.get('basis') == 'present_for_duty' and v.get('men') == 'officers_and_men' and q and not re.search(r"(?i)present|duty|effective", q + ' ' + alltext):
        n = _nums(q)
        z = v.get('low')
        if any(n[i] + n[i + 1] == n[i + 2] == z for i in range(len(n) - 2)):
            out.append(('FP9_BASIS_TABLE_TOTAL', "the value %s is the sum of the two figures before it in the row %r, which a table of two Present for Duty columns and an Effective Total column prints in the last column: basis effective_total, with the columns named in the note (SHSP vol. 5 p. 241)" % (z, q[:60])))
    ao = o.get('as_of') if isinstance(o.get('as_of'), str) else ''
    if o.get('field') == 'roster' and ao and not ao.startswith('1863') and o.get('basis') != 'organization_table' and _PLACE_NUMBERED.search(str(v.get('place') or '')) and 'grouping' not in alltext:
        out.append(('FP9_PLACE_OTHER_DATE', "the line is dated %s and its value.place names a numbered brigade, division or corps that the quote does not print: say where the grouping is printed and of what date (a table of 1863 is no evidence of the place in another year)" % ao))
    if q:
        a = _APOSTROPHE.search(q)
        if a and 'apostrophe' not in alltext.lower():
            out.append(('FP9_APOSTROPHE_SILENT', "the quote keeps a lost or spaced apostrophe of the text layer (%r) and no text of the line names the apostrophe: say what the layer prints and what the page prints, with the 300 dpi crop as a note reading" % a.group()))
        c = _ORGROW_COLON.search(q)
        if c and not re.search(r"(?i)colon", alltext):
            out.append(('FP9_ORGROW_COLON_SILENT', "the quote has a colon or a semicolon between two names of one row of the table (%r) and no text of the line names the mark: the page prints a full stop after each name; say what the layer prints" % c.group()))
        s = _STRAY.search(q)
        if s and not re.search(r"(?i)quotation mark|apostrophes|speck", alltext):
            out.append(('FP9_STRAY_QUOTEMARK_SILENT', "the quote keeps a quotation mark or a double apostrophe of the text layer (%r) and no text of the line names it: say what the layer prints and what the page has there" % s.group()))
        for tok, rx in _OCR_TOKENS:
            if rx.search(q) and not re.search(r"(?<![A-Za-z])" + re.escape(tok) + r"(?![A-Za-z])", alltext):
                out.append(('FP9_OCR_TOKEN_SILENT', "the quote keeps the layer word %r, which is no word of the page, and no text of the line names it: say what the layer prints and what the scan prints" % tok))
                break
        if o.get('quote_mode') != 'ocr_corrected' and re.search(r"\bist U\. S\b", q) and not re.search(r"(?<![A-Za-z])ist(?![A-Za-z])", alltext):
            out.append(('FP9_OCR_TOKEN_SILENT', "the quote keeps the layer word 'ist' for the ordinal 1st and no text of the line names it: say what the layer prints and what the scan prints"))
        h = _HYPHEN_DOT.search(q)
        if h and not re.search(r"(?i)hyphen", alltext):
            out.append(('FP9_HYPHEN_FOR_DOT_SILENT', "the quote has a hyphen and a space after a function word (%r) and no text of the line names the hyphen: the page prints a raised dot there; say what the layer prints" % h.group()))
        if o.get('tier') == 'documented' and re.fullmatch(r'(?:us|cs)-\d+c', str(o.get('unit_id'))) and o.get('basis') not in _TABLE and o.get('quote_mode') != 'image_row' and _GENERIC_CORPS.search(q) \
                and not _CORPS_DESIG.search(q) and not any(isinstance(x, dict) and _CORPS_DESIG.search(x.get('text', '')) for x in (o.get('anchor') or [])):
            out.append(('FP9_GENERIC_CORPS_DOCUMENTED', "the quote says 'the corps' and neither the quote nor an anchor prints a corps designation: the corps is read from the report heading, so the line is inferred (DEC-QC19-TIER)"))
    if o.get('field') == 'dress' and o.get('kit_field') == 'flag_or_instrument' and q and not _QUANTITY.search(q):
        for it in (v.get('items') or []):
            if isinstance(it, dict) and it.get('share') == 'all':
                out.append(('FP9_SHARE_FLAG_UNPRINTED', "the item %r carries share 'all' but the quote prints no word of quantity: a share that the source does not print is null (DEC-FP2R-SHARE)" % str(it.get('printed'))[:50]))
                break
    if _TIER_SCAN.search(alltext):
        out.append(('FP9_TIER_REASON_SCAN', "'the name is read from the scan and the line is inferred' gives no reason for the tier: a name read from the scan is carried by image_read or a note reading; name the real reason (the quote does not name the unit, the man or the day) or set the tier the quote carries"))
    if o.get('source_id') in _LAYER_ONLY_SOURCES and o.get('printed_page') is None and not _PAGE_CITE.search(o.get('note') or ''):
        out.append(('FP9_LAYER_ONLY_PAGE_UNSTATED', "the volume has no page model and the line no printed_page: the note names the page of the passage, read from the running heads of the text layer, and says that no scan of the volume is read"))
    return out
