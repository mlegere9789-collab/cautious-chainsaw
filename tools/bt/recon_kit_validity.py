"""DEC-RECON-EXISTENCE-1, kit validity windows (K.9, gate Q03.2 `validity-census`): gives every kit item, weapon and artillery piece that has none a `valid_from` and a `valid_to`, marked.

    python3 -I tools/bt/recon_kit_validity.py [--apply] [--check] [--root DIR]

Rule RX-KIT (deterministic; the window is a BOUND, never a measurement, and no item is called documented by it):
  valid_from  the earliest pattern or designation year that the item's own label names (M1858, P1853, "1858 McDowell pattern", "Colt Army 1860"; with several years the earliest), as YYYY-01-01 ("not before the year it is designated");
              an item whose own printed text says it was not in issue until a later date takes that date (m1863_rifle_musket: "received it only in spring 1864" -> 1864-01-01);
              an item whose label names no year: 1861-04-12, the first day of the war (the kit holds the equipment of the armies of 1861-65; nothing earlier is claimed and nothing later is excluded).
  valid_to    "open": no held source ends the use of any item inside the scene (26 June to 20 November 1863), as for the limber and the caisson (DEC-DELEG-K K6).
  tier        inferred for a year the label names, plausible-procedural for the war-start bound and for "open".
Every item carries `validity_rule`, `validity_tier` and `validity_basis`. An item that already has valid_from/valid_to or valid_on is untouched.
HONEST LIMIT: for the items with no year in their label the window starts on the first day of the war and ends open: it contains every scene day by construction, so it does NOT show that the item existed on that day. What would show it (a dated
source per item) is the research the plan calls "per item"; this file lists those items in `validity_undated` of the register entry EG-RX-08 and the census stays a marked bound until then."""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
RX = re.compile(r'(?:\bM|\bP|\bModel |\bPattern )(\d{4})\b|\b(\d{4}) (?:\w+ )?(?:pattern|model)\b|\b(?:Colt|Remington|Sharps)[A-Za-z ]*?\b(\d{4})\b')
WAR_START = '1861-04-12'
LATER = {'m1863_rifle_musket': ('1864-01-01', 'its printed text says the Irish Brigade is documented as receiving it only in spring 1864 and that it was not in field issue at Gettysburg (barred by the anachronism list, PDF B.6.12 item 2)')}


def window(key, rec):
    if key in LATER:
        d, why = LATER[key]
        return d, 'inferred', why
    yrs = [int(x) for t in RX.findall(rec.get('label') or '') for x in t if x]
    if yrs:
        y = min(yrs)
        return '%d-01-01' % y, 'inferred', 'the earliest pattern or designation year that the item\'s label names (%s): not before the year it is designated' % ', '.join(str(v) for v in sorted(set(yrs)))
    return WAR_START, 'plausible-procedural', 'no year in the item\'s label: bounded only by the first day of the war (12 April 1861); no source dates the item itself'


def run(root, apply_, kit_dir=None):
    kit = kit_dir or os.path.join(root, 'docs', 'battle-theatre', 'kit')
    changed, undated, n_year = [], [], 0
    for fn, pools in (('kit_specs.json', lambda d: [('item', d['items'])]), ('weapons.json', lambda d: [('weapon', d['weapons']), ('artillery piece', d['artillery']['pieces'])])):
        path = os.path.join(kit, fn)
        raw = open(path, 'rb').read()
        d = json.loads(raw.decode('utf-8'))
        for kind, pool in pools(d):
            for k, v in sorted(pool.items()):
                if v.get('validity_rule') != 'RX-KIT' and ((v.get('valid_from') or v.get('valid_on')) and (v.get('valid_to') or v.get('valid_on'))):
                    continue
                vf, tier, why = window(k, v)
                v['valid_from'], v['valid_to'] = vf, 'open'
                v['validity_rule'], v['validity_tier'] = 'RX-KIT', tier
                v['validity_basis'] = '%s; valid_to open: no held source ends it inside the scene (DEC-RECON-EXISTENCE-1, rule RX-KIT)' % why
                if tier == 'inferred':
                    n_year += 1
                else:
                    undated.append(k)
        new = (json.dumps(d, indent=1, ensure_ascii=False) + '\n').encode('utf-8')
        if new != raw:
            changed.append(fn)
            if apply_:
                open(path, 'wb').write(new)
    return changed, n_year, undated


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--root', default=ROOT)
    a = ap.parse_args(argv)
    ch, n_year, undated = run(os.path.abspath(a.root), a.apply and not a.check)
    print(('would change' if not a.apply or a.check else 'changed'), ch, '| windows from a label year:', n_year, '| war-start bound:', len(undated))
    return 1 if (a.check and ch) else 0


if __name__ == '__main__':
    sys.exit(main())
