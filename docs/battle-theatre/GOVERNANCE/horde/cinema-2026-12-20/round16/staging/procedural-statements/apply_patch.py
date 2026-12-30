#!/usr/bin/env python3
"""Q02.5 `data.placement_claims` (freeze step 6.5): the three plausible-procedural readings of the road conflicts carry the procedural block and the register id the gate asks for.

    python3 -I apply_patch.py [--root DIR]            DRY RUN (default)
    python3 -I apply_patch.py [--root DIR] --apply    writes
The data is written by step 6 (road-conflicts/curation.road_conflicts.json now holds, in each of the three plausible-procedural readings, `procedural` {generator, seed, distribution, documented_context, substitute} and `register`
([EG-0947], an open entry: the sibling formations of the corps name different roads); statements.json is the same text, kept here as the reviewable statement). This step CHECKS that claim-curation.json carries them (it writes no data: step 6 is
its only writer, so step 6 stays idempotent) and, before step 8 (build-claim-placement.mjs writes placement-claims.json), edits
  1. app/tools/build-claim-placement.mjs: the readings map passes `procedural` and `register` through (one exact string replaced; refuses if the string is not found).
No gate, threshold or test of the gate is changed. The statements say what the record documents and what is the plausible-procedural part; nothing is invented (no seed exists: the gate's key is filled by the sentence that says so)."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
APPLY = '--apply' in sys.argv
APP = os.path.join(ROOT, 'docs', 'battle-theatre', 'app')
CUR = os.path.join(APP, 'data', 'claim-curation.json')
BUILD = os.path.join(APP, 'tools', 'build-claim-placement.mjs')
OLD = "...(rd.from ? { from: rd.from } : {}), words: [] }))"
NEW = "...(rd.from ? { from: rd.from } : {}), ...(rd.procedural ? { procedural: rd.procedural } : {}), ...(rd.register ? { register: rd.register } : {}), words: [] }))"


def manifest_note():
    """After a run: do the files the step touches equal the hashes of manifest.json (the files as the full freeze leaves them)?  Informative, never fatal."""
    import hashlib
    man = json.load(open(os.path.join(HERE, 'manifest.json'), encoding='utf-8'))['sha256']
    off = [f for f, h in man.items() if not os.path.exists(os.path.join(ROOT, f)) or hashlib.sha256(open(os.path.join(ROOT, f), 'rb').read()).hexdigest() != h]
    print('files match manifest.json' if not off else 'WARNING: files differ from manifest.json: %s (expected before the later steps of the freeze have run, or after a hand edit)' % ', '.join(off))


def main():
    st = json.load(open(os.path.join(HERE, 'statements.json'), encoding='utf-8'))
    doc = json.loads(open(CUR, 'rb').read().decode('utf-8'))
    rcs = {r['id']: r for r in doc.get('road_conflicts', [])}
    bad = 0
    for k, v in st.items():
        cid, key = k.split('/')
        rd = next((x for x in (rcs.get(cid) or {}).get('readings', []) if x['key'] == key), None)
        if rd is None:
            print('PROBLEM  no reading %s in claim-curation.json (step 6 not applied?)' % k)
            bad += 1
        elif rd.get('tier') != 'plausible-procedural':
            print('PROBLEM  %s is %s, not plausible-procedural' % (k, rd.get('tier')))
            bad += 1
        elif rd.get('procedural') != v['procedural'] or rd.get('register') != v['register']:
            print('PROBLEM  %s does not carry the statement of statements.json (step 6 wrote an older curation.road_conflicts.json?)' % k)
            bad += 1
        else:
            print('OK       %s carries its procedural block and register %s' % (k, v['register']))
    if bad:
        return 1
    src = open(BUILD, 'rb').read().decode('utf-8')
    if NEW in src:
        print('ALREADY  build-claim-placement.mjs passes procedural and register')
        manifest_note()
    elif src.count(OLD) == 1:
        print('EDIT     build-claim-placement.mjs: the readings map passes procedural and register')
        if APPLY:
            tmp = BUILD + '.tmp'
            open(tmp, 'wb').write(src.replace(OLD, NEW).encode('utf-8'))
            os.replace(tmp, BUILD)
            print('written  %s' % os.path.relpath(BUILD, ROOT))
            manifest_note()
    else:
        print('PROBLEM  build-claim-placement.mjs: the readings map was not found exactly once')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
