#!/usr/bin/env python3
"""Applies the staged tier-statement patch (DEC-CIN16-TIER-1). DRY RUN by default: it prints what each edit would do and writes nothing.
  python3 -I apply_tier_statements.py [--root REPO] [--groups A,B] [--apply]
  --root     the repository root to patch (default: the checkout this file sits in). Test it on a copy first (see README).
  --groups   A = not keyed (any time), B = keyed (only inside the frozen commit); default A,B
  --apply    write the files (each one atomically, byte for byte what the dry run planned). Without it nothing is written.
Exit 0 when every edit is applicable or already applied; 1 when an edit cannot be planned (nothing is written then, even with --apply)."""
import argparse
import difflib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tsp  # noqa: E402


def default_root():
    p = HERE
    for _ in range(12):
        if os.path.isdir(os.path.join(p, 'docs', 'battle-theatre')) and os.path.isdir(os.path.join(p, 'tools', 'bt')):
            return p
        p = os.path.dirname(p)
    return os.getcwd()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=default_root())
    ap.add_argument('--groups', default='A,B')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--spec', default=os.path.join(HERE, 'patches', 'tier-statements.patch.json'))
    ap.add_argument('--diff', action='store_true', help='print a unified diff of each small file')
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    spec = tsp.load_spec(a.spec)
    plans = tsp.plan(root, spec, set(a.groups.split(',')))
    bad = 0
    for p in plans:
        print('%-8s %-26s %s' % (p['status'].upper(), p['id'], p['file']))
        if p['status'] == 'error':
            bad += 1
            print('         ' + p['detail'])
    files = tsp.final_texts(plans)
    for f, (old, new) in sorted(files.items()):
        if old != new:
            print('  %s: %d -> %d characters' % (f, len(old), len(new)))
            if a.diff and len(old) < 400000:
                for line in list(difflib.unified_diff(old.splitlines(), new.splitlines(), 'a/' + f, 'b/' + f, lineterm='', n=0))[:40]:
                    print('    ' + line[:260])
    if bad:
        print('NOTHING WRITTEN: %d edit(s) cannot be planned' % bad)
        return 1
    changed = {f: n for f, (o, n) in files.items() if o != n}
    if not a.apply:
        print('DRY RUN: %d file(s) would change (use --apply to write them)' % len(changed))
        return 0
    for f, new in changed.items():
        p = os.path.join(root, *f.split('/'))
        tmp = p + '.tsp.tmp'
        with open(tmp, 'w', encoding='utf-8', newline='') as fh:
            fh.write(new)
        os.replace(tmp, p)
        print('WROTE %s' % f)
    print('applied: %d file(s) written' % len(changed))
    return 0


if __name__ == '__main__':
    sys.exit(main())
