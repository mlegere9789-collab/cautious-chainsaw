"""Round 16 freeze rehearsal: the Q03 and Q06 groups of triage16.py for two gate outputs (before, after), side by side.
    python3 -I triage_diff16.py <Q03.json before> <Q03.json after> <Q06.json before> <Q06.json after>      (json or json.gz; writes nothing)
The classifiers are the repository's own (tools/bt/q03_triage.py, q456_triage.py), as in triage16.py."""
import collections, gzip, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *['..'] * 6))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
BAD = ('FAIL', 'BLOCKED-INPUT', 'NOT-RUN')
load = lambda p: json.load(gzip.open(p, 'rt', encoding='utf-8') if p.endswith('.gz') else open(p, encoding='utf-8'))

def groups(items, classify):
    out = collections.Counter()
    for it in items:
        if it['result'] in BAD:
            out[(it['check'], it['result'], classify(it))] += 1
    return out

def show(name, a, b):
    print('==', name, '(FAIL-class items %d -> %d)' % (sum(a.values()), sum(b.values())))
    for k in sorted(set(a) | set(b), key=lambda k: -max(a.get(k, 0), b.get(k, 0))):
        if a.get(k, 0) != b.get(k, 0):
            print('%5d -> %-5d %s' % (a.get(k, 0), b.get(k, 0), k))

if __name__ == '__main__':
    import q03_triage, q456_triage
    q3 = [groups(load(p)['items'], q03_triage.classify) for p in sys.argv[1:3]]
    show('Q03', *q3)
    FH = q456_triage.floor_hold_conflicts()
    q6 = [groups(load(p)['items'], lambda it: q456_triage.classify('Q06', it, FH, {})) for p in sys.argv[3:5]]
    show('Q06', *q6)
