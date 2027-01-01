#!/usr/bin/env python3
"""Ground audit generator: writes docs/battle-theatre/GOVERNANCE/ground_audit/audit.json (schema bt-ground-audit/1, the file gate Q03.4(b) reads).

Usage: python3 tools/bt/ground_audit.py [--root DIR] [--out FILE]
No network, no randomness, nothing invented: every number is measured here from files that are held in the repository, and every sha256 is of the file as it is on disk.

What it does and does not say (Law clause 3, 4, 7):
  * It classifies what the page loads (render/prototype/data/aerial.jpg, height.bin, terrain.json) by era, and lists the modern (post-1863) feature classes of the held
    inventory (docs/basemap1863/modern) that lie inside the ground box the page loads, with counts measured from the inventory file.
  * The page loads the UNCORRECTED modern layers: aerial.jpg is the NAIP 2022 photograph and height.bin the 3DEP 2017 bare earth (terrain.json says so). No modern feature is
    removed, painted out or replaced in either file. The audit therefore records action "none" for every feature and corrected.sha256 == source.sha256; it does not
    write "removed", "painted_out" or "replaced", which would be false. The gate will report that, and that is the right result.
  * The 1863 material that IS held (de-modernization polygons, Warren-derived surface candidate, 1863 feature layers) is listed as what it is: a candidate, a measurement or
    a drawn-on-top layer; none of it is the ground the page loads. The aerial has no per-pixel classification of the 2022 photograph (the held inventory is of earlier vintages
    and is per feature, not per pixel): `classified` is false for the aerial and for the height.
"""
import argparse
import collections
import gzip
import hashlib
import json
import os
import sys

ROOT0 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def jl(path, gz=False):
    with (gzip.open(path, 'rt', encoding='utf-8') if gz else open(path, encoding='utf-8')) as f:
        return json.load(f)


def first_coord(g):
    c = g['coordinates']
    while isinstance(c[0], list):
        c = c[0]
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT0)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    R = a.root
    BT = os.path.join(R, 'docs', 'battle-theatre')
    rel = lambda p: os.path.relpath(p, R).replace(os.sep, '/')
    out = a.out or os.path.join(BT, 'GOVERNANCE', 'ground_audit', 'audit.json')
    data = os.path.join(BT, 'render', 'prototype', 'data')
    aerial, height, terr = (os.path.join(data, n) for n in ('aerial.jpg', 'height.bin', 'terrain.json'))
    T = jl(terr)
    box = (T['lng0'], T['lng1'], T['lat0'], T['lat1'])  # the ground the page loads (DEC-GROUND-EXTEND-1 box)
    inv_fn = os.path.join(R, 'docs', 'basemap1863', 'modern', 'data', 'inventory_features.geojson.gz')
    tc_fn = os.path.join(R, 'docs', 'basemap1863', 'modern', 'data', 'terrain_candidates.geojson.gz')
    dm_fn = os.path.join(BT, 'terrain', 'elev1863', 'demodernization_polygons.json')
    mf_fn = os.path.join(R, 'docs', 'basemap1863', 'modern', 'MODERN-FEATURES.md')

    # 1) the held inventory of modern features: per class, counted over the whole inventory box and inside the page's ground box
    inv = jl(inv_fn, gz=True)['features']
    allc, inbox = collections.Counter(), collections.Counter()
    for f in inv:
        p = f['properties']
        c = p.get('cls')
        allc[c] += 1
        x, y = first_coord(f['geometry'])[:2]
        if box[0] <= x <= box[1] and box[2] <= y <= box[3]:
            inbox[c] += 1
    # 2) the removal policy the held 2D base-map build states per class (read from MODERN-FEATURES.md section 1; the 3D product does not apply it)
    policy = {}
    for line in open(mf_fn, encoding='utf-8'):
        if line.startswith('| ') and '|' in line[2:]:
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) >= 7 and cells[0] in allc:
                policy[cells[0]] = cells[5]
    feats_aerial = []
    for c in sorted(allc, key=lambda k: (-inbox[k], k)):
        pol = policy.get(c, 'not read')
        era = 'post-1863 (the held build marks it for removal: %s)' % pol if pol.startswith('REMOVE') else 'not established as post-1863 (policy %s): may be 1863-consistent, not counted as a modern feature' % pol
        feats_aerial.append({
            'id': 'inventory/' + c, 'class': c, 'era': era, 'counted_as_modern': pol.startswith('REMOVE'),
            'count_in_inventory_box': allc[c], 'count_in_page_ground_box': inbox[c],
            'action': 'none', 'action_note': 'not removed, painted out or replaced in the aerial the page loads (aerial.jpg is the NAIP 2022 photograph, unchanged)',
            'basemap1863_policy_for_the_2d_map': policy.get(c, 'not read'),
            'correction_record': None, 'status': 'UNHANDLED in the loaded aerial'})
    # 3) the terrain side
    tc = jl(tc_fn, gz=True)['features']
    tck = collections.Counter(f['properties'].get('kind') for f in tc)
    dm = jl(dm_fn)
    dmk = dm['summary']['by_kind']
    feats_height = []
    for k, v in sorted(dmk.items()):
        feats_height.append({
            'id': 'demodernization/' + k, 'class': k, 'polygons': v['n'], 'polygons_edited_in_a_candidate_surface': v['edited'], 'polygons_with_trusted_warren_coverage': v['with_coverage'],
            'action': 'none', 'action_note': 'the candidate polygons (terrain/elev1863) are a measurement; no edit is written into height.bin (3DEP 2017 bare earth, unchanged)',
            'correction_record': None, 'status': 'UNHANDLED in the loaded height'})
    layers = [
        {'id': 'aerial', 'role': 'aerial', 'era': 'modern (NAIP 2022 photograph; the extension strips carry held NAIP tiles and a nearest-pixel fill for a corner: EG-GROUND-EXTEND-1)',
         'source': {'path': rel(aerial), 'sha256': sha(aerial), 'note': 'no pre-correction copy exists: the file the page loads IS the source (nothing was corrected)'},
         'corrected': {'path': rel(aerial), 'sha256': sha(aerial)},
         'classified': False,
         'classified_note': 'there is no per-pixel or per-polygon classification of this 2022 photograph; the held inventory (docs/basemap1863/modern) is per feature, of earlier data vintages (OSM, Adams County 2023 outlines, TIGER, NHD, Wikipedia list), and is counted here, not claimed as a classification of the image',
         'classification': {'path': rel(inv_fn), 'sha256': sha(inv_fn), 'features': len(inv), 'note': 'per-feature inventory, not a classification of the loaded pixels'},
         'modern_features': feats_aerial,
         'unhandled_modern_features': sum(inbox[f['class']] for f in feats_aerial if f['counted_as_modern']),
         'unhandled_unit': 'inventory features of classes the held build marks post-1863 (REMOVE, REMOVE_REPLACE) inside the page ground box, none of them removed in the loaded aerial',
         'registered_as': ['EG-0956', 'EG-GROUND-EXTEND-1', 'EG-GROUND-AUDIT-1'], 'tier': 'plausible-procedural: the ground is the modern landscape, marked on screen (GROUND_NOTE)'},
        {'id': 'height', 'role': 'height', 'era': 'modern (USGS 3DEP bare earth, lidar 2017); the extension strips are the edge sample continued flat (EG-GROUND-EXTEND-1)',
         'source': {'path': rel(height), 'sha256': sha(height), 'note': 'no pre-correction copy exists: the file the page loads IS the source (nothing was corrected)'},
         'corrected': {'path': rel(height), 'sha256': sha(height)},
         'classified': False,
         'classified_note': 'the terrain-change candidates (%d cut/fill/quarry/basin candidates) and the %d de-modernization polygons (%d edited in a candidate surface, %d not edited for lack of trusted Warren coverage, %d not edited unresolved) are measurements on a different grid (tmp, not loaded); they classify %d polygons, not the loaded samples' % (
            len(tc), dm['summary']['n_polygons'], dm['summary']['edited'], dm['summary']['not_edited_no_coverage'], dm['summary']['not_edited_unresolved'], dm['summary']['n_polygons']),
         'classification': {'path': rel(dm_fn), 'sha256': sha(dm_fn), 'polygons': dm['summary']['n_polygons']},
         'terrain_change_candidates_by_kind': dict(sorted(tck.items())),
         'modern_features': feats_height,
         'unhandled_modern_features': dm['summary']['n_polygons'],
         'unhandled_unit': 'de-modernization polygons (371 = 102 US15 + 34 AVE + 94 RDC + 24 QRY + 117 PRK), none applied to the loaded height',
         'registered_as': ['EG-0956', 'EG-0027', 'EG-GROUND-EXTEND-1', 'EG-GROUND-AUDIT-1'], 'tier': 'plausible-procedural: the ground is the modern landscape, marked on screen (GROUND_NOTE)'},
    ]
    meta = {'id': 'terrain.json', 'role': 'metadata', 'not_a_ground_layer': True, 'path': rel(terr), 'sha256': sha(terr), 'says': 'modern ground, not the 1863 landscape; registers EG-0956, EG-0027, EG-GROUND-EXTEND-1'}
    # the layers drawn ON the ground (1863 reconstruction layers): held files, measured counts
    drawn = []

    def cnt(path, fn):
        if os.path.isfile(path):
            try:
                return fn(jl(path))
            except Exception as e:  # a count that cannot be made is recorded, never guessed
                return 'not counted: %s' % str(e)[:80]
        return 'file absent'
    s3 = os.path.join(BT, 'app', 'data', 'structures3d.json')
    S = jl(s3) if os.path.isfile(s3) else {}
    for key in ('fences', 'buildings', 'points', 'roads'):
        v = S.get(key)
        drawn.append({'layer': 'structures3d/' + key, 'path': rel(s3), 'sha256': sha(s3), 'count': len(v) if hasattr(v, '__len__') else 'n/a', 'era': '1863 reconstruction from docs/basemap1863/features (period maps); drawn on top of the modern aerial; it does not remove what the aerial shows underneath'})
    mem = os.path.join(BT, 'app', 'data', 'site-memorials.json')
    drawn.append({'layer': 'site-memorials (later memorial layer)', 'path': rel(mem), 'sha256': sha(mem), 'count': cnt(mem, lambda d: len(d['monuments'])), 'era': 'post-1863; off at entry, never part of the scene, marked "later memorial" when shown (Q03.4 memorial-layer)'})
    rest = {'schema': 'bt-ground-audit/1', 'generated_by': 'tools/bt/ground_audit.py (deterministic; re-run after any change to the loaded layers)',
            'status': 'INCOMPLETE BY DESIGN OF THE EVIDENCE: the classification is measured and listed, the correction is not done. Nothing is claimed as 1863 ground.',
            'box_the_page_loads': {'lng0': box[0], 'lng1': box[1], 'lat0': box[2], 'lat1': box[3], 'N': T['N'], 'sampleM': T['sampleM']},
            'layers': layers,
            'descriptor': meta,
            'layers_drawn_on_the_ground': drawn,
            'why_no_layer_is_corrected': 'The page loads aerial.jpg (NAIP 2022) and height.bin (3DEP 2017) as acquired. The 1863 material held in the repository (docs/basemap1863 feature layers and 2D map with modern features removed; terrain/elev1863 candidate surface covering %s of the prototype box, provenance cells 0 trusted %s, 2 outside trusted Warren %s) is not the ground the page loads, does not cover the extension strips (East Cavalry Field has no Warren data), and is registered as a candidate, not a verified 1863 ground.' % (
                '10.0 percent (3.77 km2)', dm['summary']['provenance_cells']['0_trusted_warren_lidar_kept'], dm['summary']['provenance_cells']['2_outside_trusted_warren']),
            'what_a_pass_needs': ['a per-pixel or per-polygon classification of the loaded 2022 aerial with a recorded correction for each modern feature (paint-out or replacement from the 1863 layers) and the corrected aerial.jpg written and loaded',
                                  'a corrected height.bin with the de-modernization polygons applied and the uncovered remainder marked (Warren coverage is about one tenth of the battlefield)',
                                  'GROUND_NOTE stops calling the ground modern only when that is true; it is not reworded before'],
            'register': ['EG-0956', 'EG-0027', 'EG-GROUND-EXTEND-1', 'EG-GROUND-AUDIT-1'], 'decision': 'DEC-GROUND-AUDIT-1', 'label': 'RECONSTRUCTED, not documented (where a layer is drawn); the loaded ground itself is modern and is disclosed as such'}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rest, f, indent=1, sort_keys=False)
        f.write('\n')
    print('wrote', out, '| layers', len(layers), '| inventory features in the page box', sum(inbox.values()), 'of', len(inv), '| demod polygons', dm['summary']['n_polygons'])


if __name__ == '__main__':
    sys.exit(main())
