"""FP3 risk model: naive-Bayes log-odds of a confirmed defect from line features, fitted on the FP1 and FP2 confirmed labels.
usage: python tools/bt/fp3_risk.py --cv      (cross-validate on the FP1 population: how many defects the top x % hold)"""
import json, subprocess, sys, math, random, collections
KIT = 'docs/battle-theatre/GOVERNANCE/horde/ws-kit/'
D = 'docs/battle-theatre/kit/evidence/'
def show(c, p):
    try: return subprocess.check_output(['git', 'show', f'{c}:{p}'], stderr=subprocess.DEVNULL).decode()
    except Exception: return ''
def lines_at(c):
    out = {}
    names = [n for n in subprocess.check_output(['git', 'ls-tree', '--name-only', c, D]).decode().split() if n.endswith('.jsonl') and not n.endswith('examples.jsonl')]
    for p in names:
        for l in show(c, p).splitlines():
            if l.strip():
                r = json.loads(l)
                if r.get('type') == 'evidence': out[r['id']] = r
    return out
def feats(r):
    v = r.get('value') or {}
    f = ['grp=' + r['id'].split(':')[0], 'src=' + str(r.get('source_id')), 'field=' + str(r.get('field')), 'basis=' + str(r.get('basis')), 'tier=' + str(r.get('tier'))]
    f += ['vk=' + k for k in v if isinstance(v, dict)]
    f.append('note=' + ('none' if not v.get('note') else 'long' if len(str(v.get('note'))) > 400 else 'mid' if len(str(v.get('note'))) > 120 else 'short') if isinstance(v, dict) else 'note=na')
    f.append('quote=' + ('long' if len(r.get('quote') or '') > 400 else 'mid' if len(r.get('quote') or '') > 120 else 'short'))
    f.append('waive=' + ('y' if r.get('waive_rules') else 'n'))
    f.append('img=' + ('y' if r.get('image_read') or 'image_read' in json.dumps(r)[:4000] else 'n'))
    f.append('asof=' + ('range' if '/' in str(r.get('as_of')) else 'day' if r.get('as_of') else 'none'))
    f.append('conf=' + ('y' if r.get('conflict_key') or (isinstance(v, dict) and v.get('conflict_key')) else 'n'))
    return f
def fit(rows, labels):
    n = len(rows); pos = sum(labels); base = (pos + 1) / (n + 2)
    cnt = collections.defaultdict(lambda: [0, 0])
    for r, y in zip(rows, labels):
        for f in feats(r): cnt[f][y] += 1
    w = {}
    for f, (a, b) in cnt.items():
        rate = (b + 20 * base) / (a + b + 20)   # shrunk toward the base rate
        w[f] = math.log(rate / base) - math.log((1 - rate) / (1 - base))
    return w, base
def score(w, r): return sum(w.get(f, 0.0) for f in feats(r))
def labelled():
    fp1 = json.load(open(KIT + 'fp1/confirmed.json')); fp2 = json.load(open(KIT + 'fp2/confirmed.json'))
    seed1 = json.load(open(KIT + 'fp1/seed.json'))['snapshot']
    rows1 = lines_at(seed1); d1 = set(fp1['confirmed_defect_ids'])
    return rows1, d1
if __name__ == '__main__':
    rows1, d1 = labelled(); ids = sorted(rows1); rnd = random.Random(7); rnd.shuffle(ids)
    h = len(ids) // 2; A, B = ids[:h], ids[h:]
    w, base = fit([rows1[i] for i in A], [1 if i in d1 else 0 for i in A])
    sc = sorted(((score(w, rows1[i]), i in d1) for i in B), reverse=True)
    tot = sum(y for _, y in sc); print('holdout', len(B), 'lines', tot, 'defects, base rate %.3f' % (tot / len(B)))
    for q in (0.1, 0.2, 0.3, 0.5):
        k = int(len(sc) * q); got = sum(y for _, y in sc[:k]); print('top %d%%: %d lines hold %d defects (%.0f%%), rate %.1f%%' % (q * 100, k, got, 100 * got / tot, 100 * got / k))
