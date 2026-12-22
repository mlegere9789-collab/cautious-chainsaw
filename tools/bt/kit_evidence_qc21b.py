"""QC-21 mechanical rules of the kit evidence checker, part B: days, tiers and conflict membership (hooked in kit_evidence_check.py beside the QC-20 rules, under --strict).

QC 21 read 300 lines independently (two readers) and confirmed 53 lines (main sample 7.3%, changed lines 5.3%, image-read 0%); the defects of the day, tier and conflict classes were: a derived badge line whose
day is a convention that its note did not declare (29 lines of the First Corps against DEC-QC20-BADGE), a statement of a seven-week period filed as a rival of the loss of 1-3 July (Guild's return, cs-cav), a
documented line whose year or rank comes from another passage (us-3c-1d:0235, us-12c:0094). The classes that a token check can see are rules here (all ERROR, in RULE_CODES so that a line can carry a reasoned
waiver). Each was measured on the lines of the 26 groups as they stood before the QC-21 fixes (the snapshot d688adf8) and after them (QC-SWEEP-4-LOG.md, 'QC-21 fixes, part B'):

    BADGE_DAY_CHOICE        a derived badge line (field dress, kit_field badge, basis derived) states its as_of as a declared choice (the note says 'a declared choice of the day'), and the day is the first day of
                            the unit in the fight: 1 July 1863 for the First and Eleventh Corps (us-1c, us-11c), 2 July for every other group (DEC-QC21-BADGE; DEC-QC20-BADGE read as 'the day the unit came into
                            the fight')
    CONFLICT_PERIOD_KEY     a casualties line of a conflict set whose key names the days of the battle ('loss-1863-07-01_to_1863-07-03') whose as_of begins before 1 July 1863: a count of the whole return
                            period (Guild's 9 June to 1 August) contains other fights and is not a rival value of the loss of the battle; it carries distinct_basis and no key (DEC-QC21-PERIODKEY)
    DOC_YEAR_UNPRINTED      a documented line whose as_of names a year other than 1863 that neither the quote, an anchor, an as_of_basis item nor value.text_figure prints: a year read from another passage
                            is inferred, or the sentence that prints it is an anchor (DEC-QC19-TIER, DEC-QC21-TIER)
    DOC_RANK_OUTSIDE        a documented officer or commander line whose value.rank is not printed in the quote or an anchor (the OCR's spellings of the rank are read: 'Brg. Gen.', 'Ideut. Col.', 'Cajjtain'):
                            the rank read from the organization table or another passage makes the line inferred (DEC-QC19-TIER, DEC-QC21-TIER)
"""
import datetime
import re

# ------------------------------------------------------------------------------------------------------------------------------
# BADGE_DAY_CHOICE
FIRST_DAY_GROUPS = ('us-1c', 'us-11c')              # the First and Eleventh Corps fought on 1 July; every other group's units came into the fight on 2 July or later
_DECLARED = re.compile(r'a declared choice of the days? on which the derived state is stated', re.I)


def _group(o):
    return str(o.get('id') or '').split(':')[0]


def badge_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'dress' or o.get('kit_field') != 'badge' or o.get('basis') != 'derived':
        return []
    out = []
    a = str(o.get('as_of') or '')
    if not _DECLARED.search(o.get('note') or ''):
        out.append(('BADGE_DAY_CHOICE', "a derived badge line says in its note that as_of is 'a declared choice of the day on which the derived state is stated, not a day any source gives for the badge' (DEC-QC21-BADGE)"))
    want = '1863-07-01' if _group(o) in FIRST_DAY_GROUPS else '1863-07-02'
    if a[:10] != want:
        out.append(('BADGE_DAY_CHOICE', 'a derived badge line of %s begins on %s, the first day of its units in the fight (DEC-QC21-BADGE): as_of is %s' % (_group(o), want, a or 'missing')))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# CONFLICT_PERIOD_KEY
_KEY_BATTLE = re.compile(r'\|casualties\|(?:loss-)?1863-07-0[1-4]')


def conflict_period_findings(lines):
    """{id: message}: a casualties line keyed to a set that names the days of the battle but whose own as_of begins before 1 July 1863"""
    out = {}
    for lid, o in lines:
        c = o.get('conflict')
        if not (isinstance(c, dict) and isinstance(c.get('key'), str) and o.get('field') == 'casualties' and _KEY_BATTLE.search(c['key'])):
            continue
        a = str(o.get('as_of') or '')[:10]
        if re.match(r'^\d{4}-\d{2}-\d{2}$', a) and a < '1863-07-01':
            out[lid] = ("as_of %s begins before the battle, but the conflict set %r names the days of the battle: a count of a longer period holds other fights and is not a rival value of the loss at Gettysburg "
                        "(take the key off this line and give it a distinct_basis that names its period)" % (o.get('as_of'), c['key']))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# DOC_YEAR_UNPRINTED and DOC_RANK_OUTSIDE
def _support(o):
    t = [o.get('quote') or '']
    for a in o.get('anchor') or []:
        if isinstance(a, dict):
            t.append(a.get('text') or '')
    for b in o.get('as_of_basis') or []:
        if isinstance(b, dict):
            t.append(b.get('text') or '')
            c = b.get('context')
            if isinstance(c, dict):
                t.append(c.get('text') or '')
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    t.append(str(v.get('text_figure') or ''))
    return ' '.join(t)


def year_findings(o):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented':
        return []
    s = _support(o)
    out = []
    for y in sorted(set(re.findall(r'\d{4}', str(o.get('as_of') or '')))):
        if y != '1863' and y not in s:
            out.append(('DOC_YEAR_UNPRINTED', 'as_of names the year %s but neither the quote, an anchor nor an as_of_basis item prints it: a year read from another passage is inferred (or anchor the sentence that prints it)' % y))
    return out


# the OCR's spellings of a rank: 'Brg. Gen.', 'Bri.g.', 'Ideut. Col.', 'lieut.', 'Cajjtain', 'Gten.'
_RANK = {
    'Brigadier General': (r'\bBr[a-z.]{0,3}[\s.,-]+G[a-z]?en', r'Brigadier'),
    'Major General': (r'\bMaj[a-z.]{0,3}[\s.,-]+G[a-z]?en', r'Major-?\s*General'),
    'Lieutenant Colonel': (r'eut[.,]?[\s.,-]*Col', r'Lieutenant[- ]?Colonel', r'Lt\.?[\s.-]*Col'),
    'Colonel': (r'Col\b', r'Colonel', r'Col\.'),
    'Major': (r'Maj\b', r'Major', r'Maj\.'),
    'Captain': (r'Cap[tj]', r'Ca[jp]+tain'),
    'Lieutenant': (r'ieut', r'\bLt\b', r'Lieutenant'),
}


def rank_findings(o):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented' or o.get('field') not in ('officer', 'commander') or o.get('image'):
        return []                       # a line read on the scan carries more print than the text layer's quote
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    pats = _RANK.get(v.get('rank'))
    if not pats:
        return []
    s = _support(o)
    if any(re.search(p, s, re.I) for p in pats):
        return []
    rp = v.get('rank_printed')
    if isinstance(rp, str) and rp and rp in s:
        return []
    return [('DOC_RANK_OUTSIDE', 'value.rank %s is not printed in the quote or an anchor (the organization table or another passage prints it): a rank read from another passage is inferred' % v.get('rank'))]


def line_findings(o):
    """All line rules of this file for one evidence line"""
    return badge_findings(o) + year_findings(o) + rank_findings(o)


CODES = ('BADGE_DAY_CHOICE', 'CONFLICT_PERIOD_KEY', 'DOC_YEAR_UNPRINTED', 'DOC_RANK_OUTSIDE')
LINE_CODES = ('BADGE_DAY_CHOICE', 'DOC_YEAR_UNPRINTED', 'DOC_RANK_OUTSIDE')
GROUP_CODES = ('CONFLICT_PERIOD_KEY',)
