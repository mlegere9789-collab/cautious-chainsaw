"""Applies registry_patch_proposal.json to the basemap1863 road and lane registry (KEYED files: run it only in the coordinator's frozen commit).
    python3 -I apply_patch.py                     dry run: prints what would change and the gate's start check on the result; writes nothing
    python3 -I apply_patch.py --apply             writes docs/basemap1863/features/roads-rail-water/{roads,lanes}{,.mercator}.geojson (compact JSON, the files' own form)
    python3 -I apply_patch.py --root DIR [--apply]  use DIR as the repository root (to test on a copy)
Only properties named in a patch's `set` are changed (period_note, built, notes, geometry_note); geometry and every other property are untouched. A feature id missing from a file is an error."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, 'tools', 'bt')):
    ROOT = os.path.dirname(ROOT)
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
APPLY = '--apply' in sys.argv
RRW = os.path.join(ROOT, 'docs', 'basemap1863', 'features', 'roads-rail-water')

def load(fn):
    raw = open(os.path.join(RRW, fn), encoding='utf-8').read()
    return json.loads(raw), raw

def main():
    patches = json.load(open(os.path.join(HERE, 'registry_patch_proposal.json'), encoding='utf-8'))['patches']
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates'))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
    import q03_structures as Q
    files = {}
    changed = 0
    bad = 0
    for p in patches:
        base = os.path.basename(p['file']).replace('.geojson', '')
        for variant in ('%s.geojson' % base, '%s.mercator.geojson' % base):
            if variant not in files:
                files[variant] = load(variant)[0]
            feats = [f for f in files[variant]['features'] if f['properties']['id'] == p['feature_id']]
            if len(feats) != 1:
                print('ERROR: %s not found once in %s' % (p['feature_id'], variant))
                bad += 1
                continue
            props = feats[0]['properties']
            for k, v in p['set'].items():
                if props.get(k) != v:
                    props[k] = v
                    changed += 1
            if variant.endswith('.mercator.geojson'):
                continue
            basis, problems = Q.start_basis({}, None, props, None)
            print('%-8s %-28s start check: %s' % (p['feature_id'], variant, 'OK ' + (basis or '')[:60] if not problems else 'PROBLEM ' + '; '.join(problems)[:120]))
            bad += 1 if problems else 0
    print('%d property values to set in %d files; %d problems' % (changed, len(files), bad))
    if APPLY and not bad and not changed:
        print('nothing to write (already applied)')
    elif APPLY and not bad:
        for fn, d in files.items():
            open(os.path.join(RRW, fn), 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
        print('written')
    elif APPLY:
        print('NOT written: problems above')
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())
