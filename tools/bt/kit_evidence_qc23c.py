"""QC-23 mechanical rule of the kit evidence checker, part C: a figure of a regiment on days that its own report says were without loss (hooked in kit_evidence_check.py beside the QC-23 part B rules, under --strict).

QC 23 part B narrowed the lines of the regiments whose held report dates the only fight to one day, and listed 117 strength, loss and roster lines in 39 units that it had not read against the report to its end. Part C read
them (qc23/APPLIED-C.md): 34 were changed, 83 kept with a reason. The class that was found most often was the figure or the man's loss that stands on the span of the battle (or of the two or three days of the unit)
while the regiment's own report says, in so many words, that the regiment lost nothing on one of those days and prints its fight on another:

    14th Connecticut    'During the day the regiment was at times under a heavy shell fire, but met with no loss' (2 July); the barn, the skirmish line and the repulse of 3 July
    26th Wisconsin      'During the artillery fire of July 2 and 3, the regiment suffered no loss'; the engagement of 1 July
    61st New York       'we remained here, exposed to a very heavy artillery fire from the enemy during the day, but without any loss to our number' (3 July); the engagement of 2 July
    120th New York      'We were ordered up to the front several times again, but the regiment sustained no further casualties'; the engagement of the afternoon of 2 July
    141st Pennsylvania  'The movements of the regiment on the 3d were unimportant'; the fight of 2 July (the Madill lines of part B stand on 2 July; two lines of Craft's address were left on 2 to 3 July)

    NOLOSS_DAY_IN_SPAN   a strength or casualties line of a regiment, or an officer line of a person event (killed, wounded, mortally wounded, captured, missing, died), whose as_of spans more than one day of 1 to 4 July
                         while the held report of that regiment (an OR27 record whose clean title names the regiment, matched as in ONEDAY_REPORT_WIDE and without the damage of 'sixth' for 'Twenty-sixth') prints
                         the regiment's fight on one day of the span (five or more words of fight in the day's paragraphs) and says of another day of the span that the regiment had no loss, no casualties, was not
                         actively engaged, or that its movements were unimportant ('no further casualties' reads for every day after the fight): the figure or the man's loss is of the day of the fight, at tier
                         inferred with the passage named in the note; a line that the report's other passages contradict carries a waiver that says where the report prints a loss on the other day
                         (DEC-QC22-ONEDAYREPORT, DEC-QC23-ONEDAYREGT, DEC-QC23C-NOLOSSDAY)

Measured on the 26 groups as they stood before the part C fixes: 8 hits, all read against the report and all true (us-2c-1d:0155, 0187; us-2c-2d3d:0175, 0316; us-3c-1d:0282, 0283; us-3c-2d:0146; us-11c:0199); after them
0 unwaived hits. us-11c:0199 is decided (1 July) and not applied: the file of the Eleventh Corps was held by another lane while part C ran, so the line is in KNOWN_PENDING (the test fails when the line no longer
hits, so the entry cannot outlive the fix).
"""
import datetime
import re

import kit_evidence_rules as RU

CODES = ('NOLOSS_DAY_IN_SPAN',)

TABLE_LIKE = set(RU.TABLE_BASES) | {'derived', 'organization_table'}
PERSON_EVENTS = {'killed', 'wounded', 'mortally_wounded', 'captured', 'missing', 'died'}

# lines decided in QC-23 part C and not applied because their file belonged to another lane while part C ran (qc23/PROPOSED-US11C-C.json): id -> why
KNOWN_PENDING = {
    'us-11c:0199': "decided 1 July (Jacobs, OR27-1-R263 pp. 746-747: 'During the artillery fire of July 2 and 3, the regiment suffered no loss'), not applied: us-11c.jsonl was held by another lane (QC-23 part C, qc23/PROPOSED-US11C-C.json)",
}

NOLOSS = re.compile(r"(?i)(?:suffer(?:ed)?|sustain(?:ed)?|met\s+with|incur(?:red)?|had|received)\s+(?:little\s+or\s+)?no\s+(?:further\s+|serious\s+)?(?:loss|casualt\w+|injur\w+)|\bno\s+further\s+casualt\w+|\bno\s+loss\b"
                    r"|\bwithout\s+(?:any\s+)?loss\b|(?:movements?|operations?)\s+[^.]{0,60}\bunimportant\b|\bnot\s+actively\s+engaged\b|\bno\s+casualties\b")
TENS = re.compile(r'(?i)\b(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)\b')
FIGHT_WORDS = 5

_PROBE = {}
_CUES = {}


def _probe():
    if not _PROBE:
        import os
        import kit_day_probe as P
        cache = {}

        def text_of(path):
            if path not in cache:
                with open(os.path.join(P.ROOT, path), encoding='utf-8', newline='') as f:
                    cache[path] = f.read()
            return cache[path]
        _PROBE.update({'P': P, 'sources': P.load_sources(), 'text_of': text_of})
    return _PROBE


def _strict_match(P, title, toc, kind, nums, st):
    """report_unit_match, and not a report of 'Twenty-sixth' for the unit 'sixth': a regiment below the twentieth is not named by a number with a tens word in its title"""
    if not P.report_unit_match(title, toc, kind, nums, st):
        return False
    t = toc or title or ''
    return not (min(nums) < 20 and TENS.search(t.split(',', 1)[-1][:60]))


def _cues(nums, st):
    """[(record id, title, {day: words of fight}, [(day or None, further, phrase)])] of the regiment's reports: the phrases of no loss with the day of the paragraph that holds them"""
    key = (tuple(sorted(nums)), st)
    if key in _CUES:
        return _CUES[key]
    s = _probe()
    P = s['P']
    out = []
    for part, L in P.or27_records().items():
        if part not in (1, 2):
            continue
        for s_, e_, rid, title, toc, kind in L:
            if not _strict_match(P, title, toc, kind, nums, st):
                continue
            path = s['sources'].get('OR27-%d' % part)
            if not path:
                continue
            txt = re.sub(r'(?<=[A-Za-z])-\s*\n\s*(?=[a-z])', '', s['text_of'](path)[s_:e_])
            sec = P.day_sections_seq(txt)
            cur, cues = None, []
            for par in re.split(r'\n\s*\n', txt):
                dw = [d for d, _a, _b, k in P.day_words(par) if k == 'abs' and 1 <= d <= 4]
                if dw:
                    cur = dw[0]
                for m in NOLOSS.finditer(par):
                    w = re.sub(r'\s+', ' ', m.group(0))
                    cues.append((cur, bool(re.search(r'(?i)further', w)), w))
            if cues:
                out.append((rid, toc or title, sec, cues))
    _CUES[key] = out
    return out


def noloss_findings(o):
    if o.get('type') != 'evidence' or o.get('tier') not in ('documented', 'inferred') or o.get('basis') in TABLE_LIKE or o.get('id') in KNOWN_PENDING:
        return []
    f = o.get('field')
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    ev = v.get('event') or (v.get('change') or {}).get('event')
    if not (f in ('strength', 'casualties') or (f == 'officer' and ev in PERSON_EVENTS)):
        return []
    a = RU.parse_asof(o.get('as_of'))
    if not a or a[0] == a[1] or not (datetime.date(1863, 7, 1) <= a[0] and a[1] <= datetime.date(1863, 7, 4)):
        return []
    P = _probe()['P']
    nums, st = P.unit_id_numbers(o.get('unit_id'))
    if not nums:
        return []
    span = [d for d in (1, 2, 3, 4) if a[0] <= datetime.date(1863, 7, d) <= a[1]]
    for rid, title, sec, cues in _cues(nums, st):
        strong = [d for d in span if sec.get(d, 0) >= FIGHT_WORDS]
        if not strong:
            continue
        for cur, further, phrase in cues:
            days = [d for d in span if d > min(strong)] if further else ([cur] if cur in span else [])
            days = [d for d in days if d not in strong]
            if days:
                return [('NOLOSS_DAY_IN_SPAN', 'as_of spans %s to %s, but the held report of the regiment (%s, %s) prints its fight on 1863-07-%02d and says of 1863-07-%02d "%s": the figure or the man\'s loss is of the day of the fight; '
                         'give as_of that day at tier inferred with the passage named in the note, or waive with the passage in which the report prints a loss on the other day (DEC-QC22-ONEDAYREPORT, DEC-QC23C-NOLOSSDAY)'
                         % (a[0].isoformat(), a[1].isoformat(), rid, re.sub(r'\s+', ' ', title)[:60], strong[0], days[0], phrase))]
    return []


def line_findings(o, entry=None, lines=None):
    """All line rules of this file for one evidence line: [(code, message)]"""
    if o.get('type') != 'evidence':
        return []
    return noloss_findings(o)
