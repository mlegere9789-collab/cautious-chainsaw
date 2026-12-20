#!/usr/bin/env python3
"""Coverage reconciliation of the 18,718 queued context cards of us-art-corps and us-cav against the verdict files of the three reading lanes.

    python3 reconcile.py            writes uncovered.json, coverage_summary.json and coverage_by_card.json.gz next to this file

A card is the entry of ctx-unread-art-cav.json.gz. For each card the card key of the text segment (kit_gap_search2.card_key: the normalised text from 90 characters before the start to 90 after the end, 150 letters and digits, sha1)
is computed from the held text itself, in two forms: key_e = card_key(text, s, e) and key_10 = card_key(text, s, s+10). A lane covers a card when its verdict row matches by the lane's own grouping:
  first, first pass (ctx-read/first/verdicts-NNNNN-MMMMM.jsonl): row key == key_10 of the card (the row has no unit and no gap);
  first, sup and sup2 (verdicts-sup-*.jsonl, verdicts-sup2-*.jsonl): row key_e == key_e of the card and the row's gap is a gap of the card;
  second (ctx-read/second/*.jsonl): row key == key_e, the row's first gap == the card's lowest gap and the card's unit is in the row's units;
  third (ctx-read/third/verdicts.jsonl): the card itself (unit, text, start, end) is listed in the row.
The earlier round's 1,835 reads are not in the queue (the queue is what that round had not read: 20,553 context cards minus 1,835)."""
import collections, gzip, hashlib, json, os, re, glob, sys
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.abspath(os.path.join(KIT, '..', '..', '..', '..', '..'))


def card_key(text, s, e):
    seg = text[max(0, s - 90):e + 90]
    return hashlib.sha1(re.sub(r'[^a-z0-9]+', '', seg.lower())[:150].encode()).hexdigest()[:14]


def read_doc(rel):
    p = os.path.join(ROOT, rel)
    if rel.endswith('.gz'):
        b = open(p, 'rb').read()
        if b[:2] == b'\x1f\x8b':
            b = gzip.decompress(b)
        return b.decode('utf-8', errors='replace')
    with open(p, encoding='utf-8', errors='replace', newline='') as f:
        return f.read()


def rows(pat):
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, '..', pat))):
        with open(f, encoding='utf-8') as fh:
            out += [json.loads(l) for l in fh if l.strip()]
    return out


def load_cards():
    cards = json.load(gzip.open(os.path.join(KIT, 'ctx-unread-art-cav.json.gz')))['cards']
    byrel = collections.defaultdict(list)
    for i, c in enumerate(cards):
        byrel[c['rel']].append(i)
    for rel, ix in byrel.items():
        t = read_doc(rel)
        for i in ix:
            c = cards[i]
            c['ke'] = card_key(t, c['s'], c['e'])
            c['k10'] = card_key(t, c['s'], c['s'] + 10)
            c['lg'] = min(c['gaps'])
    return cards


def coverage(cards):
    L1a, L1b, L1c = rows('first/verdicts-0*.jsonl'), rows('first/verdicts-sup-*.jsonl'), rows('first/verdicts-sup2-*.jsonl')
    L2, L3 = rows('second/*.jsonl'), rows('third/verdicts.jsonl')
    idx = {(c['uid'], c['rel'], c['s'], c['e']): i for i, c in enumerate(cards)}
    lanes = collections.defaultdict(set)      # lane -> card indices
    A = {r['key'] for r in L1a}
    for i, c in enumerate(cards):
        if c['k10'] in A:
            lanes['first_pass'].add(i)
    for nm, L in (('first_sup', L1b), ('first_sup2', L1c)):
        d = collections.defaultdict(set)
        for r in L:
            d[r['key_e']].add(r['gap'])
        for i, c in enumerate(cards):
            if d.get(c['ke'], set()) & set(c['gaps']):
                lanes[nm].add(i)
    d2 = collections.defaultdict(list)
    for r in L2:
        d2[r['key']].append(r)
    for i, c in enumerate(cards):
        for r in d2.get(c['ke'], []):
            if c['uid'] in r['units'] and r['fg'] == c['lg']:
                lanes['second'].add(i)
    for r in L3:
        for c in r['cards']:
            lanes['third'].add(idx[(c['uid'], c['rel'], c['s'], c['e'])])
    return lanes, dict(first_pass=len(L1a), first_sup=len(L1b), first_sup2=len(L1c), second=len(L2), third=len(L3))


def main():
    cards = load_cards()
    lanes, nrows = coverage(cards)
    N = len(cards)
    by = collections.defaultdict(list)
    for nm, s in lanes.items():
        for i in s:
            by[i].append(nm)
    unc = [i for i in range(N) if i not in by]
    gaps = collections.defaultdict(lambda: collections.Counter())
    for i, c in enumerate(cards):
        for g in c['gaps']:
            gaps[g]['cards'] += 1
            gaps[g]['covered'] += i in by
            gaps[g]['uncovered'] += i not in by
            gaps[g]['lanes=' + '+'.join(sorted(by.get(i, ['none'])))] += 1
    summ = {'cards': N, 'lane_rows': nrows, 'cards_by_lane': {k: len(v) for k, v in lanes.items()},
            'covered_by_at_least_one': N - len(unc), 'uncovered': len(unc),
            'covered_by_exactly_one_lane': sum(1 for i in by if len(by[i]) == 1), 'covered_by_two_or_more': sum(1 for i in by if len(by[i]) > 1),
            'per_gap': {g: dict(v) for g, v in sorted(gaps.items())}}
    json.dump(summ, open(os.path.join(HERE, 'coverage_summary.json'), 'w'), indent=1)
    with gzip.GzipFile(os.path.join(HERE, 'coverage_by_card.json.gz'), 'wb', mtime=0) as fb:
        fb.write(json.dumps([[c['uid'], c['rel'], c['s'], c['e'], c['ke'], c['k10'], sorted(by.get(i, []))] for i, c in enumerate(cards)], separators=(',', ':')).encode())
    ug = collections.defaultdict(list)
    for i in unc:
        ug[(cards[i]['lg'], cards[i]['ke'])].append(i)
    out = {'_doc': 'The queued context cards (ctx-unread-art-cav.json.gz) that no verdict row of the three lanes covers, by the matching described in reconcile.py. Fields: index in the queue, unit, text, start, end, kind, form, gaps with the hit positions, card key (key_e, key_10); groups by (lowest gap, key_e).',
           'cards_in_queue': N, 'uncovered_cards': len(unc), 'uncovered_groups': len(ug),
           'by_lowest_gap': dict(collections.Counter(cards[i]['lg'] for i in unc)),
           'cards': [{'i': i, 'uid': cards[i]['uid'], 'rel': cards[i]['rel'], 's': cards[i]['s'], 'e': cards[i]['e'], 'kind': cards[i]['kind'], 'form': cards[i].get('form'),
                      'gaps': cards[i]['gaps'], 'key_e': cards[i]['ke'], 'key_10': cards[i]['k10']} for i in unc]}
    json.dump(out, open(os.path.join(HERE, 'uncovered.json'), 'w'), indent=0)
    print(json.dumps({k: v for k, v in summ.items() if k != 'per_gap'}, indent=1))
    print('uncovered', len(unc), 'groups', len(ug), out['by_lowest_gap'])


if __name__ == '__main__':
    main()
