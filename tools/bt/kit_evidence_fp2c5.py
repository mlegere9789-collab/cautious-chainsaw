"""FP4 fix lane C5 rules of the kit evidence checker (groups cs-cav, cs-johnson, cs-pender, cs-anderson, cs-early, cs-pickett, cs-hood, cs-art-1c, cs-art-2c, cs-rodes, cs-mclaws, cs-heth),
hooked in kit_evidence_check.py beside kit_evidence_fp2y.py.

FP4 re-read the lines that the FP3 lanes changed and 400 control lines; its second readers confirmed defects and borderline lines in the twelve groups of lane C5. The families below repeat as a template and
were probed over every line of the 26 groups (hits outside the twelve groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp4/fix/FAMILIES-OTHER-C5.json):

    FP2C5_PAGE_NULL_SCAN_HELD         a line of one of the 41 (group, source) pairs of the table HELD_PAGE_SOURCES (sources of the twelve groups whose scan is held under tmp/) with printed_page null: the
                                      running heads of the scan give the page (the 331 lines of the twelve groups were read page by page; DEC-FP4C5-PAGES)
    FP2C5_QUOTE_DAMAGED_WORD_SILENT   an exact-mode quote (no ocr_corrected, image_row or image_read) that keeps a word the text layer damaged (the table DAMAGED_WORDS: 'Ool.' for 'Col.', 'Avith' for 'with',
                                      'se(;()nd', 'subsetiuentlv' ...) where no note, value note or waiver names the word: say that the layer prints it (DEC-QC24A-SCANNOTE)
    FP2C5_FALSE_SENTENCE              a note, value note or waiver that holds one of the sentences that the second readers of FP4 found false and that were rewritten (the table FALSE_SENTENCES names each
                                      and what the source prints)

FP2C5_PAGE_NULL_SCAN_HELD and FP2C5_FALSE_SENTENCE stand at error with no hit in the 26 groups. FP2C5_QUOTE_DAMAGED_WORD_SILENT stands at warning (FP2C5_WARNING_CODES) while us-12c:0299 and us-1c:0155, lines
of groups of other lanes, hold a hit (fp4/fix/FAMILIES-OTHER-C5.json); the coordinator promotes it by emptying FP2C5_WARNING_CODES and the ADVISORY entry in kit_evidence_rules.py once those lines are fixed."""
import re

CODES = ('FP2C5_PAGE_NULL_SCAN_HELD', 'FP2C5_QUOTE_DAMAGED_WORD_SILENT', 'FP2C5_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP2C5_WARNING_CODES = ()          # promoted to error by the coordinator after the FP4 clean-up lanes (DEC-FP4-PROMOTE)

# (group, source id) of the lines whose scan is held (the volume is under tmp/digits2/pdf or tmp/library/web/nps) and whose printed page the running heads of the scan give
HELD_PAGE_SOURCES = {('cs-anderson', 'ALEXANDER-1907'), ('cs-anderson', 'cs-anderson:0143'), ('cs-art-1c', 'ALEXANDER-1907'),
                     ('cs-art-2c', 'ALEXANDER-1907'), ('cs-cav', 'SHSP-04'), ('cs-cav', 'SHSP-05'),
                     ('cs-cav', 'cs-cav:0001'), ('cs-cav', 'cs-cav:0003'), ('cs-cav', 'cs-cav:0009'),
                     ('cs-cav', 'cs-cav:0011'), ('cs-cav', 'cs-cav:0015'), ('cs-cav', 'cs-cav:0016'),
                     ('cs-early', 'ALEXANDER-1907'), ('cs-early', 'SHSP-04'), ('cs-early', 'cs-early:0131'),
                     ('cs-heth', 'ALEXANDER-1907'), ('cs-heth', 'NY-GB-1900'), ('cs-heth', 'cs-heth:0097'),
                     ('cs-heth', 'cs-heth:0098'), ('cs-heth', 'cs-heth:0193'), ('cs-hood', 'ALEXANDER-1907'),
                     ('cs-hood', 'SHSP-05'), ('cs-johnson', 'SHSP-05'), ('cs-johnson', 'cs-johnson:0148'),
                     ('cs-mclaws', 'ALEXANDER-1907'), ('cs-mclaws', 'FREMANTLE-1864'), ('cs-pender', 'cs-pender:0002'),
                     ('cs-pender', 'cs-pender:0005'), ('cs-pender', 'cs-pender:0007'), ('cs-pickett', 'ALEXANDER-1907'),
                     ('cs-pickett', 'FREMANTLE-1864'), ('cs-pickett', 'SHSP-04'), ('cs-pickett', 'SHSP-05'),
                     ('cs-pickett', 'cs-pickett:0001'), ('cs-pickett', 'cs-pickett:0139'), ('cs-pickett', 'cs-pickett:0140'),
                     ('cs-pickett', 'cs-pickett:0141'), ('cs-rodes', 'SHSP-04'), ('cs-rodes', 'cs-rodes:0135'),
                     ('cs-rodes', 'cs-rodes:0137'), ('cs-rodes', 'cs-rodes:0139')}

# the layer's damaged words that exact-mode quotes of the twelve groups keep: the word and the word the page prints (the layer's reading is a misprint of it)
DAMAGED_WORDS = {'Ool.': 'Col.', 'Avith': 'with', 'Avounded': 'wounded', 'Gcneral': 'General', "oft'er": 'offer', 'subsetiuentlv': 'subsequently', 'se(;()nd': 'second', 'officfer': 'officer',
                 'havmg': 'having', 'ujjon': 'upon', 'tliis': 'this', 'ccjmmand': 'command', 'CabeU': 'Cabell', 'wouiided': 'wounded', 'ofiicer': 'officer', 'legiment': 'regiment', 'ojjened': 'opened'}

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP4 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"the chapter counts the days of the battle"),
     "Confederate Military History vol. XI p. 155 dates Major Moore, wounded in the same charge as Captain Gardner, to 'the first day': its ordinals are not a calendar count; 2 July is read from Lang's letter on p. 152"),
    (re.compile(r"at early dawn of the 15th' stands"),
     "'at early dawn of the 15th' in Goldsborough's text is 15 September 1862 (Harper's Ferry), 12,000 characters before the quote: it dates nothing of June 1863"),
    (re.compile(r"in the sentence after this one and is not part of this line"),
     "Anderson's report (OR27-2 p. 615): the wounding of Colonel Walker is two sentences after the one quoted"),
    (re.compile(r"the brigade quiet on 3 July"),
     "Wright's report (OR27-2 p. 625) has the brigade quiet only in the morning of the 3d and then moved forward and to the right in support"),
    (re.compile(r"at the lateness of the hour'"),
     "Jones' report (OR27-2 p. 532) prints 'from the lateness of the hour at which the advance was made, the darkness in the woods'; it prints no 'evening'"),
    (re.compile(r"the article gives 9 P\.M\. July 2d to 10 A\.M\. July 3d"),
     "SHSP vol. 5 p. 297 note f gives 9 P. M. July 2d to 10 A. M. July 3d as the time the captured works were held, not the time of the attack or of the loss; p. 300 prints 'a conflict of ten hours duration'"),
    (re.compile(r"(?s)McKim.*the report names other days within 700 characters of the quotation, for other matter"),
     "McKim prints 'July 4' in the sentence that introduces the quotation: it dates the diary entry that the quotation gives"),
]


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'scope'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    all_text = ' '.join(_texts(o))
    if o.get('printed_page') is None and o.get('id') and (str(o['id']).split(':')[0], o.get('source_id')) in HELD_PAGE_SOURCES:
        out.append(('FP2C5_PAGE_NULL_SCAN_HELD', "printed_page is null although the scan of the source is held: read the printed page from the running heads of the scan"))
    if o.get('quote_mode') not in ('ocr_corrected', 'image_row') and not o.get('image_read'):
        for w, right in DAMAGED_WORDS.items():
            if w in quote and w not in all_text:
                out.append(('FP2C5_QUOTE_DAMAGED_WORD_SILENT', "the quote keeps the text layer's damaged word %r (a misprint of %r) and no note, value note or waiver says so: say that the layer prints it" % (w, right)))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2C5_FALSE_SENTENCE', 'the text holds a sentence that FP4 found false (%s)' % why))
    return out
