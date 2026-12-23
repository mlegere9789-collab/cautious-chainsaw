"""Round 16 triage helper (read only): groups the FAIL / BLOCKED-INPUT items of the round 15 gate outputs (Q03, Q23, Q06 json.gz; Q05 and Q04 from a path given)
by the cause the repository's own classifiers (tools/bt/q03_triage.py, q456_triage.py, q2x_triage_lib.py, q23_triage.py) assign, with counts and example ids.
    python3 -I <this file>   -> prints count, (check, result, cause) and an example id per group; writes nothing. Re-run it when round 15's Q05 and Q04 outputs are merged."""
import collections, gzip, json, os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *['..'] * 6))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
G15 = os.path.join(HERE, '..', 'round15', 'gates')
BAD = ('FAIL', 'BLOCKED-INPUT', 'NOT-RUN')

def load(g):
    """round 15's output when it exists, else (Q05, Q04 until round 15's chunks are merged) round 13's, the last measured."""
    p = os.path.join(G15, g.lower(), g + '.json.gz')
    if not os.path.isfile(p):
        p = os.path.join(HERE, '..', 'round13', 'gates', g.lower(), g + '.json.gz')
    return json.load(gzip.open(p, 'rt', encoding='utf-8'))

def q03():
    import q03_triage as T
    out = collections.OrderedDict()
    for it in load('Q03')['items']:
        if it['result'] in BAD:
            out.setdefault((it['check'], it['result'], T.classify(it)), []).append(it)
    return out

def q06():
    import q456_triage as T
    FH = T.floor_hold_conflicts()
    out = collections.OrderedDict()
    for it in load('Q06')['items']:
        if it['result'] in BAD:
            out.setdefault((it['check'], it['result'], T.classify('Q06', it, FH, {})), []).append(it)
    return out

def q54(gate):
    """Q05 or Q04 (classifier of tools/bt/q456_triage.py; the arrivals ledger gives the conflict links Q04 needs)."""
    import q456_triage as T
    FH = T.floor_hold_conflicts(); links = T.linked_conflicts(json.load(open(T.ARR)))
    out = collections.OrderedDict()
    for it in load(gate)['items']:
        if it['result'] in BAD:
            out.setdefault((it['check'], it['result'], T.classify(gate, it, FH, links)), []).append(it)
    return out

def q23():
    import q2x_triage_lib as L, q23_triage as T
    out = collections.OrderedDict()
    res = load('Q23')
    for it in res['items']:
        if it['result'] in BAD:
            for c, m in L.item_causes(T.RULES, it, ROOT).items():
                out.setdefault((it['check'], it['result'], c), []).append((it, m))
    return out

if __name__ == '__main__':
    for name, f in (('Q03', q03), ('Q06', q06), ('Q23', q23), ('Q05', lambda: q54('Q05')), ('Q04', lambda: q54('Q04'))):
        print('==', name)
        for k, v in sorted(f().items(), key=lambda kv: -len(kv[1])):
            first = v[0][0] if isinstance(v[0], tuple) else v[0]
            print('%5d  %s  e.g. %s' % (len(v), k, first['id']))
