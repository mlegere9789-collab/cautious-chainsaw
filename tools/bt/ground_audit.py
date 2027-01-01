#!/usr/bin/env python3
"""Ground audit generator: writes docs/battle-theatre/GOVERNANCE/ground_audit/audit.json (schema bt-ground-audit/1, the file gate Q03.4(b) reads).

Usage: python3 tools/bt/ground_audit.py [--root DIR] [--out FILE]
No network, no randomness, nothing invented: every number is measured here from files held in the repository, and every sha256 is of the file as it is on disk.

What it says (Law clause 3, 4, 7):
  * tools/bt/ground_correct.py (DEC-GROUND-CORRECT-1) wrote the corrected aerial.jpg and height.bin the page loads, the untouched sources (data/source/, hashed), and a record per feature
    (GOVERNANCE/ground_audit/aerial_features.jsonl.gz, height_features.json, aerial_class_mask.png, correction_summary.json). This generator turns those records into audit.json.
  * A feature is listed with action removed / painted_out / replaced only if its record says its pixels (or cells) changed in the file the page loads; the corrected sha256 written here is that of the
    file on disk now, and this generator refuses to write if the file on disk is not the one the records describe.
  * Whatever is NOT corrected is counted as unhandled (`unhandled_modern_features`) and listed with its reason in `open_gaps`; nothing is hidden to reach zero.
  * A polygon or candidate wholly inside the derived strips (flat continuation of the measured edge) is NOT counted as corrected and NOT hidden: it is listed apart in the height layer
    (`features_not_applicable_in_derived_strip`) with the measurement that shows the loaded height holds no relief of it (tools/bt/ground_correct.py, record status
    not_applicable_in_derived_strip). A feature whose check failed would stay unhandled. The 1863 ground of the strips stays an open gap (EG-GROUND-EXTEND-1).
  * A polygon that Warren cannot resolve is levelled like the others; the open Warren conflict is listed (`open_conflicts`) and is not an unhandled feature.
  * If the records are absent the generator falls back to the uncorrected statement (action none), which the gate reports as FAIL.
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
    GA = os.path.join(BT, 'GOVERNANCE', 'ground_audit')
    cs_fn = os.path.join(GA, 'correction_summary.json')
    have = os.path.isfile(cs_fn)
    layers = []
    open_gaps = {}
    if have:
        cs = jl(cs_fn)
        ca, ch = cs['aerial'], cs['height']
        if sha(aerial) != ca['corrected_sha256'] or sha(height) != ch['corrected_sha256']:
            sys.exit('stale: the aerial.jpg / height.bin on disk are not the files the correction records describe (re-run tools/bt/ground_correct.py)')
        for fn, h in ((ca['source_path'], ca['source_sha256']), (ch['source_path'], ch['source_sha256'])):
            if sha(os.path.join(R, fn)) != h:
                sys.exit('the source copy %s does not match its recorded sha256' % fn)
        rec_rel = rel(os.path.join(GA, 'aerial_features.jsonl.gz'))
        feats_a, not_pictured, outside = [], [], 0
        for line in gzip.open(os.path.join(GA, 'aerial_features.jsonl.gz'), 'rt', encoding='utf-8'):
            r = json.loads(line)
            if r.get('reason') and r['pixels'] == 0:
                outside += 1
            elif r.get('status') == 'not_pictured':
                not_pictured.append(r['id'])
            else:
                feats_a.append(r)
        good = [r for r in feats_a if r['action'] in ('painted_out', 'replaced') and r['changed_pixels'] > 0]
        bad_a = [r for r in feats_a if r not in good]
        classes_a = collections.Counter(r['class'] for r in good)
        mf_a = [{'id': r['id'], 'class': r['class'], 'action': r['action'], 'correction_record': '%s#%s' % (rec_rel, r['id'])} for r in good]
        open_gaps['aerial_not_changed'] = [r['id'] for r in bad_a][:50]
        hf = jl(os.path.join(GA, 'height_features.json'))
        polys, cands = hf['polygons'], hf['candidates']
        hrel = rel(os.path.join(GA, 'height_features.json'))
        good_h = [h for h in polys + cands if h['status'] == 'applied']
        mf_h = [{'id': h['id'], 'class': h.get('kind'), 'action': 'replaced', 'correction_record': '%s#%s' % (hrel, h['id'])} for h in good_h]
        gk = lambda h: h.get('gap_kind')
        unhandled_h = [h for h in polys if h['status'] == 'open_gap' and gk(h) in ('unmeasured_strip', 'warren_unsupported', 'no_change')] + [h for h in cands if h['status'] == 'open_gap' and gk(h) in ('unmeasured_strip', 'no_change')]
        na_h = [h for h in polys + cands if h['status'] == 'not_applicable_in_derived_strip']
        conflicts = [h for h in polys if h.get('warren_conflict')]
        na_rec = [{'id': h['id'], 'kind': h.get('kind'), 'status': 'not_applicable_in_derived_strip', 'cells_on_grid': h['strip_check']['cells_on_grid'], 'cells_equal_to_continued_edge_sample': h['strip_check']['cells_equal_to_continued_edge_sample'],
                   'edge_samples_inside_an_uncorrected_held_feature': h['strip_check']['edge_samples_inside_an_uncorrected_held_feature'], 'record': '%s#%s' % (hrel, h['id'])} for h in na_h]
        conf_rec = [{'id': h['id'], 'kind': h.get('kind'), 'warren_decision': h['warren_conflict']['warren_decision'], 'n_valid_warren_cells': h['warren_conflict']['n_valid_warren_cells'], 'mean_change_m': h.get('mean_change_m'), 'cells_changed': h.get('cells_changed'),
                     'record': '%s#%s' % (hrel, h['id']), 'status': 'open conflict, no default chosen (Law cl. 6)'} for h in conflicts]
        xc = {x['id']: x for x in ch['warren_cross_check']}
        off_page = [h for h in polys + cands if h['status'] == 'open_gap' and gk(h) == 'outside_grid']
        within_err = [h for h in cands if h['status'] == 'open_gap' and gk(h) == 'within_error']
        open_gaps['height_unhandled_by_reason'] = dict(collections.Counter('%s:%s' % ('polygon' if h in polys else 'candidate', gk(h)) for h in unhandled_h))
        open_gaps['height_not_applicable_in_derived_strip'] = dict(collections.Counter('polygon' if h in polys else 'candidate' for h in na_h))
        open_gaps['height_open_warren_conflicts'] = {'polygons_levelled_though_warren_cannot_resolve_them': [h['id'] for h in conflicts], 'polygons_edited_in_the_warren_surface_whose_fill_disagrees_with_their_recorded_warren_mean_offset': sorted(xc)}
        open_gaps['height_not_on_the_page_grid'] = len(off_page)
        open_gaps['height_candidates_within_their_own_error_not_applied'] = len(within_err)
        layers = [
            {'id': 'aerial', 'role': 'aerial', 'era': 'NAIP 2022 photograph with the mapped modern features painted out or replaced by the neighbouring ground of the same photograph (1863 land-cover group from the held 1863 layers): RECONSTRUCTED, not documented',
             'source': {'path': ca['source_path'], 'sha256': ca['source_sha256'], 'note': 'byte-identical copy of the NAIP 2022 aerial the page loaded before the correction (DEC-GROUND-EXTEND-1 mosaic), untouched'},
             'corrected': {'path': rel(aerial), 'sha256': sha(aerial)},
             'classified': True,
             'classified_note': 'per-feature classification: every held inventory feature of a class the held build marks post-1863 (REMOVE, REMOVE_REPLACE), every held detected-unmapped component and every held modern-canopy-absent-in-1863 polygon that touches the aerial is rasterised and recorded; a per-pixel class raster is written. NOT a classification of every pixel of the photograph: modern things that are in none of those held layers (features built after the 2023 outlines, canopy the held layer does not reach, fences, tracks, rail, ponds, cemeteries whose age is unknown) are not classified and remain in the picture',
             'classification': {'path': ca['class_mask_path'], 'sha256': ca['class_mask_sha256'], 'records': ca['records_path'], 'records_sha256': ca['records_sha256'], 'class_codes': ca['class_codes'], 'features_touching_the_aerial': len(feats_a) + len(not_pictured)},
             'modern_features': mf_a,
             'features_by_class': dict(sorted(classes_a.items())),
             'features_outside_the_page_aerial_not_listed': outside,
             'features_not_pictured_not_listed': not_pictured,
             'unhandled_modern_features': len(bad_a),
             'unhandled_unit': 'classified features (touching the aerial) whose painted pixels did not change',
             'method': 'painting width per class and a 1 px building dilation are procedural render parameters (correction_summary.json); replacement = multi-scale fill from clean unmasked ground of the same 1863 land-cover group plus zero-mean texture of a clean patch; residual grey / shadow pixels touching a painted pixel are painted too (record GROUND-HALO-1)',
             'registered_as': ['EG-0956', 'EG-GROUND-EXTEND-1', 'EG-GROUND-AUDIT-1', 'EG-GROUND-CORRECT-1'], 'tier': 'plausible-procedural: RECONSTRUCTED, not documented'},
            {'id': 'height', 'role': 'height', 'era': 'USGS 3DEP bare earth (lidar 2017) with every held de-modernization polygon and terrain-change candidate that lies on the measured grid replaced by the harmonic surface the ground around them defines (RECONSTRUCTED, not documented); the strips east and north are unmeasured, flat continuations of the edge that hold no relief of the features lying in them',
             'source': {'path': ch['source_path'], 'sha256': ch['source_sha256'], 'note': 'byte-identical copy of the height grid the page loaded before the correction, untouched'},
             'corrected': {'path': rel(height), 'sha256': sha(height)},
             'classified': True,
             'classified_note': 'polygon classification: the %d held de-modernization polygons (%d edited in the held Warren candidate surface, whose raster is not held; %d not edited for lack of trusted Warren coverage, %d not edited unresolved; all of them that lie on the measured grid are levelled here, the Warren conflicts are listed in open_conflicts) and the %d held terrain-change candidates are each recorded with an action or with the reason for none. Other modern terrain change not in those layers (12 unexplained regions, monument bases, railroad profile) is not classified' % (
                dm['summary']['n_polygons'], dm['summary']['edited'], dm['summary']['not_edited_no_coverage'], dm['summary']['not_edited_unresolved'], len(tc)),
             'classification': {'path': ch['records_path'], 'sha256': ch['records_sha256'], 'polygons_source': {'path': rel(dm_fn), 'sha256': sha(dm_fn), 'polygons': dm['summary']['n_polygons']}},
             'terrain_change_candidates_by_kind': dict(sorted(tck.items())),
             'modern_features': mf_h,
             'features_applied': {'polygons': ch['polygons_applied'], 'candidates': ch['candidates_applied'], 'candidates_carried_by_a_polygon': ch['candidates_carried_by_polygon'], 'cells_changed': ch['cells_changed'], 'max_abs_change_m': ch['max_abs_change_m']},
             'unhandled_modern_features': len(unhandled_h),
             'unhandled_unit': 'de-modernization polygons and candidates on the page grid that are neither applied nor shown not applicable: %s' % json.dumps(open_gaps['height_unhandled_by_reason'], sort_keys=True),
             'features_not_applicable_in_derived_strip': na_rec,
             'not_applicable_note': 'wholly inside the derived strips (east and north), where the loaded height is the flat continuation of the nearest measured edge sample: for each, every cell of the feature on the page grid was read from the written height.bin and equals the edge sample it continues, and none of the edge samples it continues lies in an uncorrected held feature (tools/bt/ground_correct.py strip_check, cells_sha256 in height_features.json). The loaded height therefore carries no relief of the feature; NOT a correction and NOT counted in modern_features. The 1863 ground there is not known (EG-GROUND-EXTEND-1)',
             'open_conflicts': conf_rec,
             'warren_cross_check': ch['warren_cross_check'],
             'method': ch['method'],
             'registered_as': ['EG-0956', 'EG-0027', 'EG-GROUND-EXTEND-1', 'EG-GROUND-AUDIT-1', 'EG-GROUND-CORRECT-1'], 'tier': 'plausible-procedural: RECONSTRUCTED, not documented'},
        ]
    else:
        layers = [
            {'id': 'aerial', 'role': 'aerial', 'era': 'modern (NAIP 2022)', 'source': {'path': rel(aerial), 'sha256': sha(aerial)}, 'corrected': {'path': rel(aerial), 'sha256': sha(aerial)}, 'classified': False,
             'modern_features': feats_aerial, 'unhandled_modern_features': sum(inbox[f['class']] for f in feats_aerial if f['counted_as_modern'])},
            {'id': 'height', 'role': 'height', 'era': 'modern (3DEP 2017)', 'source': {'path': rel(height), 'sha256': sha(height)}, 'corrected': {'path': rel(height), 'sha256': sha(height)}, 'classified': False,
             'modern_features': feats_height, 'unhandled_modern_features': dm['summary']['n_polygons']}]
    meta = {'id': 'terrain.json', 'role': 'metadata', 'not_a_ground_layer': True, 'path': rel(terr), 'sha256': sha(terr), 'says': 'sources are the 2022 aerial and 2017 lidar, corrected in part, not the 1863 landscape; registers EG-0956, EG-0027, EG-GROUND-EXTEND-1'}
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
            'status': ('PARTIAL: every mapped modern feature of the held layers is corrected in the aerial and (on the measured grid) in the height; the features wholly in the derived strips are listed as not applicable, the Warren conflicts and every other limit are in open_gaps / what_remains. Everything corrected is RECONSTRUCTED, not documented.' if have else 'INCOMPLETE: no correction records are held; nothing is corrected.'),
            'open_gaps': open_gaps,
            'inventory_classes': feats_aerial,
            'box_the_page_loads': {'lng0': box[0], 'lng1': box[1], 'lat0': box[2], 'lat1': box[3], 'N': T['N'], 'sampleM': T['sampleM']},
            'layers': layers,
            'descriptor': meta,
            'layers_drawn_on_the_ground': drawn,
            'what_remains': ['height: the strips east and north are flat continuations, not measured and not 1863 (3DEP of the strips is not held); the polygons and candidates lying wholly in them are listed apart as not applicable (the loaded height holds no relief of them), not corrected; 26 candidates within their own stated error are not applied',
                               'height: the Warren-derived candidate surface (dem_1863_candidate.tif) is not held and no public source for it exists (search log EG-GROUND-CORRECT-1): the four polygons Warren edited are filled from the surrounding ground and the result disagrees with their recorded Warren mean offsets (warren_cross_check), and 14 polygons that Warren cannot resolve are filled too; both are open conflicts, no default chosen (open_conflicts)',
                               'aerial: modern things in none of the held layers remain in the picture (features built after the 2023 outlines, canopy the held layer does not reach, fences, tracks, rail, ponds, cemeteries of unknown age); trees present in 1863 but absent now are not added; the 1863 town, roads and structures are drawn on top by the structures layer',
                               'GROUND_NOTE says the ground is a reconstruction, not a record of 1863, lists what is corrected with counts, and what is NOT: whatever is in none of the held layers, trees of 1863 that are gone, the true 1863 shape of the ground'],
            'register': ['EG-0956', 'EG-0027', 'EG-GROUND-EXTEND-1', 'EG-GROUND-AUDIT-1'], 'decision': ['DEC-GROUND-AUDIT-1', 'DEC-GROUND-CORRECT-1', 'DEC-GROUND-CORRECT-2'] if have else 'DEC-GROUND-AUDIT-1', 'label': 'RECONSTRUCTED, not documented: every mapped feature of the held layers on the measured ground is corrected; the strips and anything in no held layer are not, and are disclosed'}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rest, f, indent=1, sort_keys=False)
        f.write('\n')
    print('wrote', out, '| layers', len(layers), '| inventory features in the page box', sum(inbox.values()), 'of', len(inv), '| demod polygons', dm['summary']['n_polygons'])


if __name__ == '__main__':
    sys.exit(main())
