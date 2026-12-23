"""FP1 fix lane H mechanical rules of the kit evidence checker (groups cs-heth, cs-hood, cs-johnson, cs-mclaws, cs-pender, cs-pickett, cs-rodes), hooked in kit_evidence_check.py beside kit_evidence_qc27a.py.

The full-population read of FP1 (7,032 lines, two readers) confirmed 614 defective lines; the families below repeat as a template in the lines of lane H and were probed over every line of the seven groups
(and over the other 19 groups, whose hits are listed in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp1/fix/FAMILIES-OTHER-H.json):

    FP1H_ORDINAL_LABEL_ND       value.label_read of an Official Records line that reads an ordinal as 2nd, 3rd, 22nd, 42nd: the Official Records print 2d, 3d, 22d, 42d (label_read carries what the scan prints)
    FP1H_ROW_LABEL_CALLED_HEADING  a note that says 'the quote is a heading and the row is read from the scan' where the quote is the row's own label (label_read): the own-label sentence is the true one (DEC-QC21-ROWLABEL)
    FP1H_PLACE_NOT_PRINTED      an Official Records note that names Willoughby Run: no report of the volume prints the name (Jones calls the stream 'the branch')
    FP1H_EARLY_WAIVER_ONLY_DAY  a waiver that says 11 June is 'the only day near' Early's shoe or arms sentence: the page prints 10 June before it and 11 June after it
    FP1H_NOTE_QUOTATION_INSIDE_REPORT  a note that calls Shepard's flag paragraph 'quoted as written by the brigade's regimental commander' or 'a quotation inside another officer's report': it is Shepard's own account
    FP1H_ALEXANDER_PAGE_ADDS    a note that says 'the page adds that the figures are the returns ... on May 31' for Alexander's table of the reorganized army: the sentence is the first of the next page (p. 369)
    FP1H_BENNING_ORDER          a note that says Benning's report 'puts the order to attack, which he received from Hood': the report prints that Hood informed him that the division was about to attack

FP1H_ORDINAL_LABEL_ND, FP1H_ALEXANDER_PAGE_ADDS and FP1H_EARLY_WAIVER_ONLY_DAY still have hits in groups that lane H does not own (cs-anderson, cs-early, us-1c); they stand at warning in this lane
(FP1H_WARNING_CODES) until those groups are fixed: the coordinator promotes them to error by emptying FP1H_WARNING_CODES. The others stand at error and have no hit in the 26 groups."""
import re

CODES = ('FP1H_ORDINAL_LABEL_ND', 'FP1H_ROW_LABEL_CALLED_HEADING', 'FP1H_PLACE_NOT_PRINTED', 'FP1H_EARLY_WAIVER_ONLY_DAY', 'FP1H_NOTE_QUOTATION_INSIDE_REPORT', 'FP1H_ALEXANDER_PAGE_ADDS', 'FP1H_BENNING_ORDER')
LINE_CODES = CODES
GROUP_CODES = ()
FP1H_WARNING_CODES = ('FP1H_ORDINAL_LABEL_ND',)      # FP1H_ALEXANDER_PAGE_ADDS and FP1H_EARLY_WAIVER_ONLY_DAY promoted to error (FP2 lane S: no hit in the 26 groups)

_ND = re.compile(r'\b\d+(?:nd|rd)\b')
_HEADING = 'the quote is a heading and the row is read from the scan'
_QUOTATION = re.compile(r"quoted as written by the brigade's regimental commander|quotation inside another officer's report")


def _norm(s):
    return re.sub(r'\W', '', str(s or '').lower())


def line_findings(o):
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    sid = str(o.get('source_id') or '')
    lr = v.get('label_read')
    if sid.startswith('OR27') and isinstance(lr, str) and _ND.search(lr):
        out.append(('FP1H_ORDINAL_LABEL_ND', 'label_read %r reads an ordinal as 2nd/3rd/22nd: the Official Records print 2d, 3d, 22d, 42d (label_read carries what the scan prints)' % lr))
    if _HEADING in note and lr and _norm(o.get('quote')) == _norm(lr):
        out.append(('FP1H_ROW_LABEL_CALLED_HEADING', "the note says the quote is a heading, but the quote is the row's own label (label_read): say 'The quote is this row's own printed label, as the text layer reads it; the row's figures were read from the scan.'"))
    if sid.startswith('OR27') and 'Willoughby Run' in note:
        out.append(('FP1H_PLACE_NOT_PRINTED', "the note names Willoughby Run, which no report of the Official Records vol. 27 prints (Jones calls the stream 'the branch'): say what the report prints"))
    w = o.get('waive_rules')
    if isinstance(w, dict) and any('the only day near it is 11 June' in str(t) for t in w.values()):
        out.append(('FP1H_EARLY_WAIVER_ONLY_DAY', "the waiver says that 11 June is the only day near Early's sentence: the page prints 10 June (tri-monthly report, brigade inspection reports) before it and 11 June after it"))
    if _QUOTATION.search(note):
        out.append(('FP1H_NOTE_QUOTATION_INSIDE_REPORT', "the note calls Shepard's flag paragraph a quotation inside another officer's report: it is Shepard's own account (R552 p. 647, 'upon my own observation and the testimony of the officers of each of the regiments')"))
    if note.startswith('Alexander, Military Memoirs') and 'the page adds that the figures' in note:
        out.append(('FP1H_ALEXANDER_PAGE_ADDS', "the sentence 'The figures given are the returns ... on May 31' is the first of the next page (p. 369), not of the page of the table (p. 368)"))
    if 'puts the order to attack, which he received from Hood' in note:
        out.append(('FP1H_BENNING_ORDER', "Benning's report (R458 p. 414) prints that Hood informed him that the division was about to attack and that his brigade would follow Law's; it prints no order"))
    return out
