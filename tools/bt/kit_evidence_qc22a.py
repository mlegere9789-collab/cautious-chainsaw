"""QC-22 mechanical rules of the kit evidence checker, part A: notes, pages and families (hooked in kit_evidence_check.py beside the QC-13 to QC-21 rules, under --strict).

QC 22 read 300 lines independently (two readers): 63 lines confirmed defective or borderline (main sample 6.3%, changed lines 7.3%, image-read 1.7%; target 2%). The families of the confirmed lines were probed
over the whole population of the 26 groups, read, fixed and turned into the rules below (all ERROR, in RULE_CODES so that a line can carry a reasoned waiver). Measured on the groups as they stood at the QC-22
snapshot f3227c06 and after the fixes (QC-SWEEP-4-LOG.md, 'QC-22 fixes, part A'):

    NOTE_HUMPHREYS_MIDNIGHT       a note that gives Humphreys' report (OR27-1-R158) as the source of 'about midnight' (or of the division reaching the field at midnight): R158 prints 'bivouacking at 1 a. m. on
                                  July 2 about 1 mile from Gettysburg'; 'about midnight' is Brewster's (R169, 'reaching there about midnight'), Carr's report (R160) has 1.30 a. m.
    NOTE_ORGTABLE_PAGE            (group rule) a note that cites the organization table (OR27-1-R009 or OR27-2-R424) at a page that is none of the pages of the unit's own table lines of the group
                                  (a footnote of the table, the table of another report or a citation of the table's heading are not read)
    RETURN_ROW_FIRST_DAY_LATE     the rule RETURN_ROW_FIRST_DAY of kit_evidence_qc20b.py for the groups and units it did not read: the artillery brigades of the Second, Third, Fifth, Sixth and Twelfth Corps,
                                  the Cavalry Reserve Brigade and the Second and Third Cavalry Divisions, Johnson's and Anderson's divisions and their artillery, the First Corps artillery, Stuart's cavalry brigades and
                                  the First Virginia Artillery: a return row (or a table line of the First Virginia Artillery's batteries) whose note does not say that the unit was not on the field or not engaged on 1 July
    BRIGADE_NAME_NOT_PRINTED      a documented organization-table roster line whose value names the brigade by a commander's name with the table's ordinal heading in brackets ('McGowan's brigade (First Brigade,
                                  under Col. Perrin)') when that name is printed neither in the quote, an anchor, nor the 3,000 characters of the table before the quote: the page prints 'First Brigade. Col. Abner Perrin',
                                  the name McGowan is read from another passage and the line is inferred
"""
import re

CODES = ('NOTE_HUMPHREYS_MIDNIGHT', 'NOTE_ORGTABLE_PAGE', 'RETURN_ROW_FIRST_DAY_LATE', 'BRIGADE_NAME_NOT_PRINTED')
LINE_CODES = ('NOTE_HUMPHREYS_MIDNIGHT', 'RETURN_ROW_FIRST_DAY_LATE', 'BRIGADE_NAME_NOT_PRINTED')
GROUP_CODES = ('NOTE_ORGTABLE_PAGE',)

_SKIP = {'quote', 'id', 'unit_id', 'unit_ids', 'parent_unit_id', 'supersedes', 'derived_from', 'source_id', 'report_id', 'anchor', 'local_path', 'url', 'conflict', 'image_read', 'image', 'waive_rules', 'waive_numbers'}


def texts(o):
    """[(path, str)] of the free text of an evidence line (not its quote, anchors or ids)"""
    out = []

    def walk(x, p):
        if isinstance(x, str):
            out.append((p, x))
        elif isinstance(x, dict):
            for k, y in x.items():
                walk(y, p + '.' + k)
        elif isinstance(x, list):
            for n, y in enumerate(x):
                walk(y, '%s[%d]' % (p, n))
    for k, v in o.items():
        if k not in _SKIP:
            walk(v, k)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- Humphreys' 'about midnight'
_MID = re.compile(r'midnight', re.I)
_HUMPH = re.compile(r'Humphreys|R158', re.I)
_BREW = re.compile(r'Brewster|R169', re.I)


def humphreys_findings(o):
    out = []
    for p, t in texts(o):
        for m in _MID.finditer(t):
            w = t[max(0, m.start() - 260):m.end() + 260]
            near = t[max(0, m.start() - 150):m.end() + 60]                                          # Brewster's report is named beside the midnight (the commander's name in the note is not)
            if _HUMPH.search(w) and not _BREW.search(near):
                out.append(('NOTE_HUMPHREYS_MIDNIGHT', "%s gives Humphreys' report (OR27-1-R158) as the source of 'midnight': it prints 'bivouacking at 1 a. m. on July 2 about 1 mile from Gettysburg'; 'about midnight' is Brewster's (R169, 'reaching there about midnight') and Carr's report (R160) has 1.30 a. m.: say what each report prints" % p))
                return out
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the page of the organization table
TABLE_REPORTS = ('OR27-1-R009', 'OR27-2-R424')
_TRIG = re.compile(r'organization table|order of battle|OR27-[12]-R(?:009|424)', re.I)
_PAGE = re.compile(r'\bpp?\. ?(\d{2,3})(?:\s?[-\u2013]\s?(\d{2,3}))?')


def _pages(x):
    if isinstance(x, int):
        return {x}
    if isinstance(x, str):
        m = re.match(r'^(\d+)(?:-(\d+))?$', x)
        if m:
            return set(range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1))
    return set()


def orgtable_page_findings(lines):
    """{id: message} over the live evidence lines of a group (lines: [(id, obj)])"""
    own = {}
    for _lid, o in lines:
        if o.get('type') == 'evidence' and o.get('basis') == 'organization_table' and o.get('report_id') in TABLE_REPORTS and o.get('unit_id'):
            own.setdefault(o['unit_id'], set()).update(_pages(o.get('printed_page')))
    out = {}
    for lid, o in lines:
        pg = own.get(o.get('unit_id'))
        if o.get('type') != 'evidence' or not pg or o.get('basis') in ('footnote',):
            continue
        for p, t in texts(o):
            for m in _TRIG.finditer(t):
                seg = re.sub(r'^[\s(,:]+', '', t[m.end():m.end() + 130])                              # the pages named beside the table, up to the end of the bracket or sentence or a new bracket
                cut = re.search(r'\)|\s\(|;\s|\.\s+[A-Z]', seg)
                if cut:
                    seg = seg[:cut.start()]
                if 'footnote' in t[max(0, m.start() - 70):m.start() + 70].lower():
                    continue
                cited = set()
                for pm in _PAGE.finditer(seg):
                    cited |= set(range(int(pm.group(1)), int(pm.group(2) or pm.group(1)) + 1))
                if cited and not (cited & pg):
                    out[lid] = '%s cites the organization table at p. %s, but the unit\'s own table lines of the group print p. %s: cite the page of the unit\'s row (the heading of its division may be named beside it)' % (p, '-'.join(sorted({str(min(cited)), str(max(cited))}, key=int)), ', '.join(str(x) for x in sorted(pg)))
                    break
            if lid in out:
                break
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the first day of a late unit's return row
_FIRST_DAY = re.compile(r'not (?:on the field|engaged) on 1 July|reached (?:Gettysburg|the field|the ground)|arrived (?:on the field|at Gettysburg)|no loss of (?:it|this unit) is dated 1 July|first day on the field', re.I)
UNION_SPAN = '1863-07-01/1863-07-04'
CS_SPAN = '1863-07-01/1863-07-03'
# group -> unit_id pattern of the units that were not on the field (or not engaged) on 1 July and that RETURN_ROW_FIRST_DAY does not read
LATE_UNITS = {
    'us-art-corps': r'^us-(?:2c|3c|5c|6c|12c)-art',
    'us-1c': r'^us-1c-3d-stannard',
    'us-cav': r'^us-cav-(?:1d-merritt|2d|3d)',
    'cs-johnson': r'^cs-2c-johnson',
    'cs-anderson': r'^cs-3c-anderson',
    'cs-art-1c': r'^(?:cs-1c-|CS\.ART\.(?:Troup_GA|Pulaski_GA|1st_Richmond_Howitzers|1st_NC_A))',
    'cs-art-2c': r'^(?:cs-2c-johnson-andrews|cs-2c-res-art|CS\.ART\.(?:Chesapeake|Alleghany|1st_Md|Lee)$)',
    'cs-art-3c': r'^cs-3c-anderson-cutts',
    'cs-cav': r'^(?:cs-cav-hampton|cs-cav-flee|cs-cav-chambliss|CS\.CAV\.[67]VA|cs-cav-jones|cs-cav-div)',
}
# the batteries of the First Virginia Artillery in Gregory's table of guns engaged (a table of OR27-2 p. 458): the regiment reached the field on the evening of 1 July
GREGORY_LATE = ('CS.ART.Powhatan', 'CS.ART.Salem', 'CS.ART.Rockbridge', 'CS.ART.2nd_and_3rd_Richmond_Howitzers',
                'cs-2c-res-art-1vaartbn-powhatan', 'cs-2c-res-art-1vaartbn-salem', 'cs-2c-res-art-1vaartbn-rockbridge', 'cs-2c-res-art-1vaartbn-2and3rh')      # the same batteries under their roster ids (DEC-RECON-ROSTER-1)
_SUM_SPAN = re.compile(r"Sum of the guns")


def first_day_findings(o):
    if o.get('type') != 'evidence':
        return []
    gid = str(o.get('id') or '').split(':')[0]
    pat = LATE_UNITS.get(gid)
    if not pat:
        return []
    u = o.get('unit_id')
    n = o.get('note')
    row = o.get('field') == 'casualties' and o.get('basis') in ('casualty_return', 'corrected_return') and o.get('as_of') in (UNION_SPAN, CS_SPAN)
    gregory = gid == 'cs-art-2c' and o.get('field') == 'guns' and u in GREGORY_LATE and isinstance(n, str) and "Gregory's table" in n and not _SUM_SPAN.search(n) and str(o.get('as_of')).startswith('1863-07-01/')
    if not (row or gregory):
        return []
    if row and not (isinstance(u, str) and re.search(pat, u)) and not (gid == 'cs-art-3c' and u is None and (o.get('value') or {}).get('label_read', '').startswith('Company ')):
        return []
    if isinstance(n, str) and _FIRST_DAY.search(n):
        return []
    return [('RETURN_ROW_FIRST_DAY_LATE', 'a row of the return (or a table line of the First Virginia Artillery) of a unit that was not on the field or not engaged on 1 July carries the printed span, and the note does not say when the unit reached the field and that no loss of it is dated 1 July (DEC-QC19-HEADING, DEC-QC20-ROWDAY, DEC-QC22-ROWDAY2)')]


# ---------------------------------------------------------------------------------------------------------------------------------- a brigade named by a commander the table does not print
_BRIG = re.compile(r"([A-Z][A-Za-z']+?)(?:'s|') [Bb]rigade \((?:First|Second|Third|Fourth|Fifth|Sixth|Seventh) Brigade")


def brigade_findings(o, raw=None, start=None):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented' or o.get('field') != 'roster' or o.get('basis') != 'organization_table' or not isinstance(raw, str) or not isinstance(start, int):
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    s = ' | '.join(str(v.get(k) or '') for k in ('place', 'designation'))
    here = (o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict)) + ' ' + raw[max(0, start - 3000):start]
    for m in _BRIG.finditer(s):
        if not re.search(re.escape(m.group(1)), here, re.I):
            return [('BRIGADE_NAME_NOT_PRINTED', "the brigade is named %r with the table's ordinal heading in brackets, and %s is printed neither in the quote, an anchor nor the 3,000 characters of the table before it: the page prints the ordinal and the colonel; the name read from another passage makes the line inferred (as the line of the brigade is)" % (m.group(0), m.group(1)))]
    return []


def line_findings(o, raw=None, start=None, end=None):
    """All line rules of this file for one evidence line: [(code, message)]; raw/start/end: the source text and the quote's span in it"""
    if o.get('type') != 'evidence':
        return []
    return humphreys_findings(o) + first_day_findings(o) + brigade_findings(o, raw, start)
