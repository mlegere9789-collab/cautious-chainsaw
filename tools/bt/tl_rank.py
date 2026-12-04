"""Rank not-yet-verified timeline rows of given shards by number of still-unsupported sub-claims (fewest first).
Usage: python3 -I tools/bt/tl_rank.py A tl-01 tl-02 ... > RANK.md"""
import json, os, sys, re
sys.path.insert(0, os.path.dirname(__file__))
import merge_timeline_verification as M
group, shards = sys.argv[1], sys.argv[2:]
seed = {r['id']: r for r in M.load_jsonl(M.SEED)}
overlay = {r['id']: r['conflict_updates'] for r in M.load_jsonl(M.OVERLAY)}
rows = []
for sh in shards:
    for c in M.load_jsonl(os.path.join(M.CORR, sh + '.jsonl')):
        s = seed[c['id']]
        if s.get('status') != 'seeded_unverified':
            continue
        cites = {x['key']: x for x in c.get('citations') or [] if 'key' in x}
        bad = []
        for sc in c.get('sub_claims') or []:
            good = [cites[k] for k in sc.get('citations') or [] if k in cites and not M.is_lead(cites[k]) and not M.is_secondary(cites[k])]
            if sc.get('tier') != 'documented' or sc.get('support') != 'supported' or not good:
                bad.append(sc['n'])
        conflict = bool(c.get('scenarios')) or any((u.get('class') or '') not in M.SETTLED_CLASSES for u in overlay.get(c['id'], []))
        computed_only = all((x.get('source_id') in M.NOT_SOURCES) for x in cites.values()) if cites else True
        rows.append((len(bad), c['id'], sh, c.get('verdict'), bad, conflict, computed_only, len(c.get('sub_claims') or []), s.get('tier')))
rows.sort(key=lambda r: (r[5] or r[6], r[0], r[1]))
print('# %s RANK: not-yet-verified rows, fewest unsupported sub-claims first\n' % group)
print('Skipped to the bottom: rows with a carried source conflict/scenarios, computed-only rows.\n')
print('| id | shard | verdict | unsupported sub-claims (n) | of | conflict | computed-only | seed tier |\n|---|---|---|---|---|---|---|---|')
for r in rows:
    print('| %s | %s | %s | %d %s | %d | %s | %s | %s |' % (r[1], r[2], r[3], r[0], r[4], r[7], 'YES' if r[5] else '', 'YES' if r[6] else '', r[8]))
