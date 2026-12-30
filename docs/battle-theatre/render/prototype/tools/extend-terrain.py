"""DEC-GROUND-EXTEND-1: extends the loaded ground of the prototype to the east and the north (about 2.86 km each), offline.

    python3 -I docs/battle-theatre/render/prototype/tools/extend-terrain.py            write height.bin, aerial.jpg, terrain.json (refuses a ground that is already extended; tests/ground-extend.test.mjs checks the result: the old samples by their sha256, the strips by the nearest-edge rule)

What it does, and what it does not claim (Law cl. 3, 4, 7):
  * The west and south edges, the sample spacing (4.0128 m east-west, 3.9889 m north-south), hmin and hmax are unchanged, so every height of the old ground keeps its exact value (the old samples are a sub-grid of the new);
    N goes from 1536 to 2249 (the grid stays square: the loaders index it with one N), 713 columns are added on the east and 713 rows on the north.
  * HEIGHTS of the strips are NOT measured: the USGS 3DEP elevation of the strips is not held in the repository and no network is used here, so each strip sample takes the height of the nearest sample of the old edge (the same
    value the loader's clamp already gave outside the old ground). Plausible-procedural, flat out from the edge; the terrain.json `extension` block says so. When the DEM blocks of the strips are fetched
    (docs/pitch/anim2/basemap/tools/fetch-dem.py, a network step for the owner's machine), build-terrain.py with the extended box replaces this by the measured heights.
  * AERIAL of the strips is the USDA NAIP 2022 z15 tiles of docs/pitch/anim2/basemap/assets/aerial/15, where held; the 18 tiles of that set that are missing (north-east corner) are filled from the nearest held pixel (blurred) and
    the fill is recorded as a percentage of the strip in terrain.json. The old ground is re-stitched from the same tiles.
  * The ground stays the MODERN landscape (2022 aerial, modern bare-earth heights), not 1863 (GROUND_NOTE); nothing here is derived from a modern rebuilt wall or profile.
Needs numpy and Pillow with AVIF (python 3.11+). Public-domain sources only."""
import base64, hashlib, json, math, os, sys
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data'); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
AER = os.path.join(ROOT, 'docs', 'pitch', 'anim2', 'basemap', 'assets')
TILE, Z = 512, 15; WORLD = TILE * 2 ** Z
ADD = 713                                                        # samples added east and north: 4.0128 m x 713 = 2861 m east (to lng -77.1666, 50 m inside the ends of the basemap roads at -77.166), 3.9889 m x 713 = 2844 m north (to lat 39.8637)
AER_PX = 3072                                                    # the old aerial was 2048 px over 3357 px of z15 (0.61); the new one is 3072 over about 4916 (0.62)
def lnglat(px, py):
    return px / WORLD * 360 - 180, math.degrees(math.atan(math.sinh(math.pi - 2 * math.pi * py / WORLD)))
def build():
    meta0 = json.load(open(os.path.join(DATA, 'terrain.json')))
    if 'extension' in meta0: raise SystemExit('the ground is already extended (terrain.json has an extension block); restore the committed old files first')
    N0 = meta0['N']; N1 = N0 + ADD; X0, Y0, W0, H0 = meta0['z15box']; mpp = meta0['groundMPerZ15Px']
    u0 = np.fromfile(os.path.join(DATA, 'height.bin'), dtype='<u2').reshape(N0, N0)
    # row 0 = north: the old rows go to the bottom, the old columns to the left; every new sample is the nearest old sample (the clamp the loader applied outside the ground)
    ri = np.clip(np.arange(N1) - ADD, 0, N0 - 1); ci = np.clip(np.arange(N1), 0, N0 - 1)
    u1 = u0[np.ix_(ri, ci)]
    assert np.array_equal(u1[ADD:, :N0], u0), 'the old ground must keep its exact samples'
    W1 = W0 * (N1 - 1) / (N0 - 1); H1 = H0 * (N1 - 1) / (N0 - 1); Y1 = Y0 + H0 - H1                 # south and west edges fixed
    lng1, lat1 = lnglat(X0 + W1, Y1)[0], lnglat(X0, Y1)[1]
    # aerial: stitch the held z15 tiles (520 px, 4 px gutter) over the new box
    man = json.load(open(os.path.join(AER, 'manifest.json')))['layers']['aerial']['levels']['15']; bits = base64.b64decode(man['bits'])
    held = lambda tx, ty: 0 <= tx - man['x0'] < man['cols'] and 0 <= ty - man['y0'] < man['rows'] and (bits[((ty - man['y0']) * man['cols'] + tx - man['x0']) // 8] >> (((ty - man['y0']) * man['cols'] + tx - man['x0']) % 8)) & 1
    xa, ya, xb, yb = int(math.floor(X0)), int(math.floor(Y1)), int(math.ceil(X0 + W1)), int(math.ceil(Y0 + H0))
    w, h = xb - xa, yb - ya; mos = np.zeros((h, w, 3), np.uint8); have = np.zeros((h, w), bool)
    for ty in range(ya // TILE, (yb - 1) // TILE + 1):
        for tx in range(xa // TILE, (xb - 1) // TILE + 1):
            if not held(tx, ty): continue
            p = os.path.join(AER, 'aerial', str(Z), f'{tx}_{ty}.avif')
            if not os.path.exists(p): continue
            im = np.asarray(Image.open(p).convert('RGB').crop((4, 4, 516, 516)))
            x0, y0 = tx * TILE - xa, ty * TILE - ya; sx0, sy0 = max(0, -x0), max(0, -y0); ex, ey = min(TILE, w - x0), min(TILE, h - y0)
            mos[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex] = im[sy0:ey, sx0:ex]; have[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex] = True
    miss = float((~have).mean())
    if miss:                                                     # nearest held pixel (rows then columns), then a blur, so the fill reads as an even muted tone and is never mistaken for imagery
        idx = np.where(have, np.arange(w)[None, :], -1); idx = np.maximum.accumulate(idx, axis=1)
        idx2 = np.where(have, np.arange(w)[None, :], 10 ** 9); idx2 = np.minimum.accumulate(idx2[:, ::-1], axis=1)[:, ::-1]
        pick = np.where(idx >= 0, idx, np.where(idx2 < 10 ** 9, idx2, 0)); filled = np.take_along_axis(mos, pick[:, :, None], axis=1)
        gap = ~(have.any(axis=1)); filled[gap] = mos[have.any(axis=1)][0] if (~gap).any() else 0
        col = np.where(have[:, :, None], mos, filled); blur = np.asarray(Image.fromarray(col).filter(ImageFilter.GaussianBlur(40)))
        mos = np.where(have[:, :, None], mos, blur)
    aer = Image.fromarray(mos).crop((0, 0, w, h)).resize((AER_PX, AER_PX), Image.LANCZOS)
    meta = dict(meta0); meta.update(N=N1, widthM=W1 * mpp, heightM=H1 * mpp, lng1=lng1, lat1=lat1, z15box=[X0, Y1, W1, H1], sampleM=[W1 * mpp / (N1 - 1), H1 * mpp / (N1 - 1)])
    meta['extension'] = dict(decision='DEC-GROUND-EXTEND-1', register='EG-GROUND-EXTEND-1', tier='plausible-procedural', old_N=N0, old_widthM=meta0['widthM'], old_heightM=meta0['heightM'], old_z15box=meta0['z15box'], old_height_sha256=hashlib.sha256(u0.astype('<u2').tobytes()).hexdigest(), old_box=dict(lng0=meta0['lng0'], lng1=meta0['lng1'], lat0=meta0['lat0'], lat1=meta0['lat1']), added_columns_east=ADD, added_rows_north=ADD,
        heights='the strips east and north of the old ground take the height of the nearest sample of the old edge (not measured: the 3DEP elevation of the strips is not held); the old ground keeps its exact samples',
        aerial='USDA NAIP 2022 z15 tiles held in docs/pitch/anim2/basemap/assets/aerial/15; %.1f percent of the new box has no held tile and is filled from the nearest held pixel, blurred' % (100 * miss), aerial_px=AER_PX, aerial_fill_fraction=round(miss, 4))
    meta['procedural'] = dict(meta0['procedural']); meta['procedural'].update(
        generator='docs/battle-theatre/render/prototype/tools/extend-terrain.py: the old grid (3DEP resampled, N=1536) is kept sample for sample; %d columns east and %d rows north are added by copying the nearest edge sample (N=%d, sampleM about 4.0 m)' % (ADD, ADD, N1),
        substitute='the modern ground stands in for the ground of 1863, which is not recorded as a raster (EG-0956, EG-0027); the added strips carry no measured height: flat continuation of the edge (EG-GROUND-EXTEND-1)')
    meta['tier'] = meta0['tier'] + '; the strips added east and north (DEC-GROUND-EXTEND-1) have continued, not measured, heights and a filled aerial corner (EG-GROUND-EXTEND-1)'
    meta['register'] = list(meta0['register']) + ['EG-GROUND-EXTEND-1']
    return u1.astype('<u2'), aer, meta
if __name__ == '__main__':
    u16, aer, meta = build(); text = json.dumps(meta, indent=1)
    u16.tofile(os.path.join(DATA, 'height.bin')); aer.save(os.path.join(DATA, 'aerial.jpg'), quality=82, optimize=True); open(os.path.join(DATA, 'terrain.json'), 'w', newline='\r\n').write(text + '\n')   # the committed terrain.json is CRLF
    print('N', meta['N'], 'box', meta['lng0'], meta['lng1'], meta['lat0'], meta['lat1'], 'widthM', round(meta['widthM']), 'heightM', round(meta['heightM']), 'aerial fill', meta['extension']['aerial_fill_fraction'])
