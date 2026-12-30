#!/usr/bin/env python3
"""Source-table union of the kit files (DEC-STRUCT-WEAK-1, item 2): kit_specs.json `sources` holds every source key that kit_specs, weapons, artillery_batteries and cavalry_units cite.

    python3 -I tools/bt/recon_kit_sources_union.py --apply     add the keys that the three sibling tables hold and kit_specs.json does not (entry copied unchanged from the sibling's own table)
    python3 -I tools/bt/recon_kit_sources_union.py --check     exit 1 if kit_specs.json lacks one

The gate resolves every source id of a kit member against kit_specs.json `sources` (the kit Source Manifest); weapons.json, artillery_batteries.json and cavalry_units.json each carry their own table, and
23 keys of those tables (blogs and forums among them, weak or lead as their own `class` says) were in no manifest the gate reads. build_kit_data.py now builds the same union
(`union_sources`), so a rebuild gives the same file. No entry is invented, edited or re-classed; a key that two siblings hold differently stops the run. Idempotent."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from recon_q02q19 import load, dump, fmt_of  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
KIT = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit')
SIBLINGS = ('weapons.json', 'artillery_batteries.json', 'cavalry_units.json')


def missing(ks, siblings):
    out = {}
    for name, d in siblings:
        for k, v in (d.get('sources') or {}).items():
            if k in ks['sources']:
                continue
            if k in out and json.dumps(out[k], sort_keys=True) != json.dumps(v, sort_keys=True):
                raise SystemExit('key %s differs between sibling tables (%s)' % (k, name))
            out[k] = v
    return out


def main(argv):
    check = '--check' in argv
    if not check and '--apply' not in argv:
        print(__doc__)
        return 2
    p = os.path.join(KIT, 'kit_specs.json')
    ks = load(p)
    fmt = fmt_of(p)
    sib = [(n, load(os.path.join(KIT, n))) for n in SIBLINGS]
    add = missing(ks, sib)
    if not add:
        print('nothing (up to date)')
        return 0
    if check:
        print('stale: kit_specs.json lacks %d source keys: %s' % (len(add), ', '.join(sorted(add))))
        return 1
    ks['sources'] = {k: v for k, v in sorted({**ks['sources'], **add}.items())}
    dump(p, ks, fmt)
    print('written: kit_specs.json +%d source keys: %s' % (len(add), ', '.join(sorted(add))))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
