"""GAP_SEARCH_ALL_SOURCES, second generation: what the checker reads of the precision search (tools/bt/kit_gap_search2.py).

A not_found gap of the Union groups carries `scope.precision` {engine, index, sig, candidates, read, set_aside}; the record (gap-search-record.json.gz, section `precision`) holds
    corpus     {id, files, bytes}                                           the held texts the first search ran over (the first index held 2,143 files; the texts fetched by the workstreams were added)
    corpora    {id: {files, bytes}}                                         every corpus a later search ran over (a gap's scope names one of them; `corpus` stays the first)
    rules      {rule id: {text, population, sample, seed, misses, lower95, upper95, method}}    each rule that sets a mention aside, with the miss rate measured by reading a seeded random sample of
                                                                                                   at least 300 mentions it set aside (a miss is a statement of the gap's field for the gap's unit
                                                                                                   that the rule hid); a rule counts only with upper95 under 1%
    passages   {ck: {source, offset, unit_id, verdict, reason}}              every passage read (verdict one of GAP_VERDICTS; a passage that states the field is an evidence line, not a gap)
    gaps       {gap id: {sig, candidates, read, set_aside {rule: n}, passages [ck]}}

The checker finds an error when: the record has no entry of the gap or an older one (sig); a passage of the gap is not in `passages` or has a verdict outside GAP_VERDICTS; a rule that set mentions aside is
not in `rules`, or its recorded interval is not that of its counts (it is recomputed here), or its sample is under 300, or its upper bound is not under 1%; or the counts of the scope are not those of the record
(candidates = read + the sum of set_aside).
"""
import math

GAP_VERDICTS = ('not_this_unit', 'not_this_field', 'not_a_statement', 'no_figure', 'other_period', 'lead_only')
PRECISION_KEYS = {'engine', 'index', 'sig', 'candidates', 'read', 'set_aside'}
MIN_SAMPLE = 300
MAX_UPPER = 0.01


def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-30 else 1e-30)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-30 else 1e-30)
        c = 1 + aa / c
        c = c if abs(c) > 1e-30 else 1e-30
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-30 else 1e-30)
        c = 1 + aa / c
        c = c if abs(c) > 1e-30 else 1e-30
        de = d * c
        h *= de
        if abs(de - 1) < 3e-14:
            break
    return h


def _betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1 - bt * _betacf(b, a, 1 - x) / b


def _inv(p, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if _betai(a, b, mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def clopper_pearson(k, n, conf=0.95):
    """Two-sided exact (Clopper-Pearson) interval of k misses in n draws."""
    al = 1 - conf
    lo = 0.0 if k == 0 else _inv(al / 2, k, n - k + 1)
    hi = 1.0 if k == n else _inv(1 - al / 2, k + 1, n - k)
    return lo, hi


def rule_findings(rule_id, r):
    """Problems of one rule entry of the record (empty when the rule is accepted)."""
    out = []
    if not isinstance(r, dict):
        return ['rule %s is not in the record' % rule_id]
    n, k = r.get('sample'), r.get('misses')
    if not isinstance(n, int) or not isinstance(k, int) or n < MIN_SAMPLE or k < 0 or k > n:
        return ['rule %s: the sample (%r) and misses (%r) are not counts of a sample of at least %d' % (rule_id, n, k, MIN_SAMPLE)]
    lo, hi = clopper_pearson(k, n)
    if abs(hi - r.get('upper95', -1)) > 5e-4 or abs(lo - r.get('lower95', -1)) > 5e-4:
        out.append('rule %s: the recorded interval (%s to %s) is not that of %d misses in %d (%.4f to %.4f)' % (rule_id, r.get('lower95'), r.get('upper95'), k, n, lo, hi))
    if hi >= MAX_UPPER:
        out.append('rule %s: the upper bound of the miss rate (%.4f) is not under %.2f' % (rule_id, hi, MAX_UPPER))
    return out


def precision_findings(gap, record):
    """[(code, message)] for a not_found gap whose scope declares a precision search."""
    sc = gap.get('scope') or {}
    pv = sc.get('precision')
    code = 'GAP_SEARCH_ALL_SOURCES'
    if not isinstance(pv, dict) or not PRECISION_KEYS >= set(pv) or not {'engine', 'index', 'sig', 'candidates', 'read', 'set_aside'} <= set(pv):
        return [(code, 'scope.precision must be {"engine", "index", "sig", "candidates", "read", "set_aside": {rule: n}}')]
    P = (record or {}).get('precision')
    if not isinstance(P, dict) or P.get('engine') != pv['engine']:
        return [(code, 'gap-search-record.json holds no precision search of engine %s' % pv['engine'])]
    out = []
    known = {(P.get('corpus') or {}).get('id')} | set((P.get('corpora') or {}))      # the record names the corpus of its first search and every later corpus a search ran over (a held text added later is a new corpus, not an edit of the old one)
    if pv['index'] not in known:
        out.append('the gap names corpus %s but the record was made with %s' % (pv['index'], (P.get('corpus') or {}).get('id')))
    r = (P.get('gaps') or {}).get(gap.get('id'))
    if not isinstance(r, dict):
        return [(code, 'gap-search-record.json holds no precision search of this gap')]
    if r.get('sig') != pv['sig']:
        out.append('the record of the precision search is older than the gap (sig %s against %s)' % (r.get('sig'), pv['sig']))
    pas = P.get('passages') or {}
    cks = r.get('passages') or []
    bad = [ck for ck in cks if (pas.get(ck) or {}).get('verdict') not in GAP_VERDICTS]
    if bad:
        out.append('%d passage%s read without a verdict that leaves the gap standing (first: %s)' % (len(bad), 's' if len(bad) > 1 else '', bad[0][:60]))
    if pv['read'] != len(cks) or r.get('read') != len(cks):
        out.append('scope.precision.read (%s) is not the number of passages of the record (%d)' % (pv['read'], len(cks)))
    sa = r.get('set_aside') or {}
    if pv['set_aside'] != sa:
        out.append('scope.precision.set_aside (%s) is not that of the record (%s)' % (pv['set_aside'], sa))
    if pv['candidates'] != len(cks) + sum(sa.values()) or r.get('candidates') != pv['candidates']:
        out.append('scope.precision.candidates (%s) is not the passages read plus the mentions set aside (%d)' % (pv['candidates'], len(cks) + sum(sa.values())))
    rules = P.get('rules') or {}
    for rid, n in sa.items():
        if n:
            out += rule_findings(rid, rules.get(rid))
    return [(code, '; '.join(out))] if out else []


def has_precision(gap):
    return gap.get('type') == 'gap' and gap.get('result') == 'not_found' and isinstance((gap.get('scope') or {}).get('precision'), dict)


def union_group(group):
    return isinstance(group, str) and (group.startswith('us-') or group.startswith('cs-') or group == 'army-hq')


# the Confederate groups in which every not_found gap carries a valid precision record: there GAP_SEARCH_ALL_SOURCES is an error for every not_found gap, with a record or without one
STRICT_GROUPS = ('cs-art-3c', 'cs-art-2c', 'cs-pickett', 'cs-art-1c', 'cs-johnson', 'cs-rodes', 'cs-cav', 'cs-hood', 'cs-pender', 'cs-early', 'cs-heth', 'cs-anderson', 'cs-mclaws', 'army-hq')


def error_level(group, gap):
    """GAP_SEARCH_ALL_SOURCES is an error for a gap of a Union group once the gap is dispositioned by the precision search (its scope declares it): every passage the search surfaced is read or set aside by a rule
    whose miss rate was measured. A gap not yet dispositioned stays at the level of the first index (a warning) until its passages are read."""
    if group in STRICT_GROUPS and gap.get('type') == 'gap' and gap.get('result') == 'not_found':
        return True
    return union_group(group) and has_precision(gap)
