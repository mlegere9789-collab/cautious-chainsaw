#!/usr/bin/env python3
"""DEC-STRUCT-WEAK-1, item 3: per-member procedural statements of the 373 plausible-procedural woods and orchard members of app/data/vegetation.json.

    python3 -I tools/bt/recon_veg_procedural.py --apply     write the statements into the committed file
    python3 -I tools/bt/recon_veg_procedural.py --check     exit 1 if the file differs from what --apply would write

The statements come from tools/bt/vegetation/veg_procedural.py, which build_vegetation.py calls on the finished document: the committed file is what a rebuild gives (the builder needs a
geometry library that this checkout may lack, so the same function is applied to the committed file here). Each member gets `procedural` (generator, seed, distribution, documented_context,
substitute) and the open register entry EG-VEG-G06. No value, tier or number of the data is changed. Idempotent."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'vegetation'))
import veg_procedural as VP  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
PATH = os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'data', 'vegetation.json')


def main(argv):
    check = '--check' in argv
    if not check and '--apply' not in argv:
        print(__doc__)
        return 2
    old = open(PATH, encoding='utf-8', newline='').read()
    doc = json.loads(old)
    n = VP.add_procedural(doc)
    done, unsolved = VP.add_member_statements(doc)
    if unsolved:
        print('no statement could be made from the record for: %s' % unsolved)
        return 3
    text = json.dumps(doc, ensure_ascii=False, separators=(',', ':'))
    if text == old:
        print('nothing (up to date); %d unit members and %d other members carry a statement' % (n, len(done)))
        return 0
    if check:
        print('stale: vegetation.json lacks or differs in the statements of %d unit members and %d other members' % (n, len(done)))
        return 1
    with open(PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    print('written: vegetation.json, %d unit members, %d other members' % (n, len(done)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
