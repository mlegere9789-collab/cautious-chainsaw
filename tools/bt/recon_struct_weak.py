#!/usr/bin/env python3
"""DEC-STRUCT-WEAK-1: keys ECW-* (Emerging Civil War blog posts) are weak sources of the structures layer, as Wiki-*, CWT*, WHB* and SS-* already are.

    python3 -I tools/bt/recon_struct_weak.py --apply     bring the committed structures files in line with structures_common.WEAK_PATTERNS
    python3 -I tools/bt/recon_struct_weak.py --check     exit 1 if a file differs from what --apply would write

The committed structures files carry later steps of other lanes, so they are not rebuilt from the tables; this tool applies the builder's own rule (structures_common.classify, the same
function build_structures.py calls: a member is `documented` only if at least one cited key is outside the weak set) to the members that cite an ECW-* key, and no other member:
tier (only ever lowered, documented to inferred), weak_source, weak_keys and tier_reason of structures.json records and state_schedule.json rows; weak_source of hospital records; and the
`weak_patterns` / `tier_rule` of each file's meta. Nothing is raised, no source is added or removed. Idempotent."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from structures_common import classify, weak_kind, WEAK_PATTERNS  # noqa: E402
from recon_q02q19 import load, dump, fmt_of  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
STR = os.path.join(ROOT, 'docs', 'battle-theatre', 'structures')
OLD_RULE = 'Stone Sentinels (SS-*, SStone-*). Mechanical only'
NEW_RULE = 'Stone Sentinels (SS-*, SStone-*), Emerging Civil War blog posts (ECW-*, DEC-STRUCT-WEAK-1). Mechanical only'
RANK = {'documented': 0, 'inferred': 1, 'plausible-procedural': 2}


def cites_ecw(r):
    return any(str(k).startswith('ECW-') for k in (r.get('source_keys') or []))


def patch_meta(d):
    m = d['meta']
    m['weak_patterns'] = [p for p, _ in WEAK_PATTERNS]
    if OLD_RULE in m.get('tier_rule', ''):
        m['tier_rule'] = m['tier_rule'].replace(OLD_RULE, NEW_RULE)


def patch_member(r, log):
    keys = r.get('source_keys') or []
    c = classify(r.get('tier_printed'), keys)
    new_tier = c['tier'] if RANK.get(c['tier'], -1) > RANK.get(r.get('tier'), 99) else r.get('tier')   # never raise
    if r.get('tier') == 'documented' and c['tier'] == 'inferred':
        new_tier = 'inferred'
    want = {'tier': new_tier, 'weak_source': c['weak_source'], 'weak_keys': c['weak_keys']}
    if new_tier != r.get('tier'):
        want['tier_reason'] = c['tier_reason']
    ch = {k: v for k, v in want.items() if r.get(k) != v}
    if ch:
        r.update(ch)
        log.append((r['id'], sorted(ch)))


def patch(name, d):
    log = []
    patch_meta(d)
    if name == 'structures':
        for r in d['structures']:
            if cites_ecw(r) and r.get('tier_printed') is not None:
                patch_member(r, log)
    elif name == 'state_schedule':
        for r in d['rows']:
            if cites_ecw(r) and r.get('tier_printed') is not None:
                patch_member(r, log)
    elif name == 'hospitals':
        for r in d['hospitals']:
            keys = r.get('source_keys') or []
            if any(k.startswith('ECW-') for k in keys):
                w = bool(keys) and all(weak_kind(k) for k in keys)
                if r.get('weak_source') != w:
                    r['weak_source'] = w
                    log.append((r['id'], ['weak_source']))
    return log


def main(argv):
    check = '--check' in argv
    if not check and '--apply' not in argv:
        print(__doc__)
        return 2
    stale = []
    for name in ('structures', 'state_schedule', 'hospitals', 'works_stages'):
        p = os.path.join(STR, name + '.json')
        d = load(p)
        fmt = fmt_of(p)
        before = json.dumps(d, sort_keys=True)
        log = patch(name, d)
        if json.dumps(d, sort_keys=True) != before:
            stale.append(name + ' ' + ', '.join('%s(%s)' % (i, '/'.join(f)) for i, f in log))
            if not check:
                dump(p, d, fmt)
    print(('stale: ' if check else 'written: ') + ('; '.join(stale) if stale else 'nothing (up to date)'))
    return 1 if (check and stale) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
