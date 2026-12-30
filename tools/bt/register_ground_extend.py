#!/usr/bin/env python3
"""Register entry and dated search log of DEC-GROUND-EXTEND-1 (idempotent).

    python3 -I tools/bt/register_ground_extend.py     writes register/EG-GROUND-EXTEND-1.md, its search log and its row of register_index.json

The loaded ground was extended east and north (render/prototype/tools/extend-terrain.py). What is measured, what is continued and what is filled is stated here; nothing is invented, a failed lookup is a row `negative`."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import register_open1 as R

DATE = '2026-12-30'
def row(src, loc, result, note): return {'source_id': src, 'locator': loc, 'date_searched': DATE, 'result': result, 'note': note}
E = dict(
    id='EG-GROUND-EXTEND-1', title="The loaded ground extended 2.86 km east and 2.84 km north: heights continued from the edge, not measured; part of the aerial filled", rids=['R04', 'R10', 'R16'], cat='evidence missing (reconstructed)',
    desc="The ground of the Battle Theatre (render/prototype/data: height.bin, aerial.jpg, terrain.json) ended at lng -77.2 and lat 39.838. The East Cavalry Field and the label of Krzyzanowski lay outside it, so 35 units (Q06.3) had a road and no place the ground could hold. The ground is now 2,249 x 2,249 samples (9,021 x 8,967 m): 713 columns east (to lng -77.16652) and 713 rows north (to lat 39.86354) were added; the west and south edges, the sample spacing, hmin and hmax and every old sample are unchanged (sha256 in terrain.json).",
    why="The USGS 3DEP elevation of the strips is not held in the repository and no network is used, so the strips carry no measured height: each strip sample is the height of the nearest sample of the old edge (the value the loader's clamp already gave outside the ground), a flat continuation. The NAIP 2022 z15 tiles of docs/pitch/anim2/basemap hold 90 percent of the new box (92 of 110 tiles); the 18 missing tiles (the north-east corner and the south-east strip) are filled from the nearest held pixel and blurred. The ground stays the modern landscape (2022 aerial, modern bare earth), not 1863; nothing is derived from a modern rebuilt wall or profile. The east edge cannot go farther than the road data of the repository (lng -77.166, the basemap clip): a road that does not cross the edge would break Q06.5.",
    searched="register/search_logs/EG-GROUND-EXTEND-1.json: the committed terrain.json and height.bin (hash), the DEM cache (tmp/look-dev/basemap/cache/dem) absent, the 3DEP fetch tool docs/pitch/anim2/basemap/tools/fetch-dem.py (a network step, not run), the NAIP tile manifest (docs/pitch/anim2/basemap/assets/manifest.json: 92 of the 110 z15 tiles of the box held), the extent of every road line of the gazetteer.",
    subst="Edge-continued heights (plausible-procedural, flat out from the old edge), the held NAIP tiles, a blurred nearest-pixel fill for the missing tiles (10.0 percent of the new box); the product's ground note says so (app/src/config.mjs GROUND_NOTE); terrain.json carries an `extension` block and a procedural statement.",
    recon="Fetch the 3DEP DEM blocks of the strips (fetch-dem.py, owner's machine or a session with network), fetch the missing NAIP tiles, run build-terrain.py with the extended box (lng -77.272 to -77.1665, lat 39.783 to 39.8635, N 2249): measured heights and a complete aerial replace the continuation and the fill; no loader or data file changes.",
    tier='plausible-procedural', competing='none: the strips hold no measured height, so no value competes', marking="The ground note of the product names the strips, the flat heights and the filled aerial corner; the Q03 ground-disclosure item stays FAIL (a disclosure is not a pass: the whole ground is modern).",
    impact="Q06.3 default 34 FAIL to 4; Q01.5 6 to 4 (with EG-RECON-ARRIVALS-2-08); the render bounds, the camera limits and every x/z origin move with the box centre (all data are stored as lng/lat); the terrain files grow from 4.7 to 10.1 MB and the aerial from 1.1 to 2.2 MB.",
    owner_q='none (reversible: git revert the commit; the old files are in history and the old samples are a sub-grid of the new).', rec="Fetch the DEM blocks and NAIP tiles and rebuild; until then the cavalry on the east strip stands on a flat plain.", status='open')
LOG = [row('TERRAIN-OLD', 'render/prototype/data/height.bin (git blob at origin/main-2hmypf), terrain.json', 'found', 'N 1536, box lng -77.272..-77.2, lat 39.783..39.838, sampleM 4.0128 x 3.9889, hmin 72, hmax 240; sha256 of the grid a0a00ba5...'),
       row('DEM-CACHE', 'tmp/look-dev/basemap/cache/dem (the cached 3DEP float32 blocks that build-terrain.py reads)', 'negative', 'Absent in this checkout; fetch-dem.py needs the 3DEP image service (network): not run. The extension therefore carries no measured height.'),
       row('NAIP-TILES', 'docs/pitch/anim2/basemap/assets/aerial/15 and manifest.json', 'found', '92 of the 110 z15 tiles of the extended box are held (the 18 missing are the north-east corner and the south-east strip): 10.0 percent of the box is filled.'),
       row('ROAD-DATA', 'docs/basemap1863/features/roads-rail-water/roads.geojson', 'found', 'Baltimore Pike, Hanover Road, York Pike and Low Dutch Road end at lng -77.166; Hunterstown Road, Harrisburg Road and the Chambersburg Pike end at lat 39.8702: the extended box (lng -77.16652, lat 39.86354) stays inside them so that every approach road still crosses the edge (Q06.5).')]
def main():
    with open(os.path.join(R.REG, E['id'] + '.md'), 'w', encoding='utf-8', newline='\n') as f: f.write(R.md(E))
    with open(os.path.join(R.SL, E['id'] + '.json'), 'w', encoding='utf-8', newline='\n') as f: json.dump(LOG, f, indent=1, ensure_ascii=False); f.write('\n')
    idx_path = os.path.join(R.G, 'register_index.json'); idx = json.load(open(idx_path, encoding='utf-8'))
    r = {k: E[k] for k in ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status')}; r['source_file'] = 'tools/bt/register_ground_extend.py'
    idx = [x for x in idx if x.get('id') != E['id']] + [r]
    with open(idx_path, 'w', encoding='utf-8') as f: json.dump(idx, f, indent=1, ensure_ascii=False)
    print('registered %s; index %d' % (E['id'], len(idx))); return 0
if __name__ == '__main__': sys.exit(main())
