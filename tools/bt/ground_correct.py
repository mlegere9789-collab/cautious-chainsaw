#!/usr/bin/env python3
"""Ground correction (DEC-GROUND-CORRECT-1): writes the corrected aerial.jpg and height.bin the page loads, from the held sources, with a record per feature.

Usage: python3 -I tools/bt/ground_correct.py [--root DIR] [--dry]
Offline, deterministic (no random draw: every choice is a fixed hash of the pixel position), numpy + Pillow only. It reads
  data/source/aerial_naip2022_src.jpg        the NAIP 2022 aerial as it was loaded before (byte-identical copy, hashed as the source)
  data/source/height_3dep2017_ext_src.bin    the 3DEP 2017 bare earth, extended (DEC-GROUND-EXTEND-1), as loaded before
  docs/basemap1863/modern/data/*             the held inventory of modern features (REMOVE / REMOVE_REPLACE classes), detected-unmapped components
  docs/basemap1863/features/landcover/*      the held 1863 land-cover layers (woods, orchards, open ground ..., modern canopy to remove)
  docs/battle-theatre/terrain/elev1863/demodernization_polygons.json, docs/basemap1863/modern/data/terrain_candidates.geojson.gz
and writes data/aerial.jpg, data/height.bin (the corrected files, same paths, so the page loads them) and GOVERNANCE/ground_audit/{aerial_features.jsonl.gz, aerial_class_mask.png,
height_features.json, correction_summary.json}. tools/bt/ground_audit.py turns those into audit.json.

AERIAL. Every inventory feature of a class the held base-map build marks REMOVE / REMOVE_REPLACE that touches the page ground, every held detected-unmapped component and every polygon of the held
'modern canopy absent in 1863' layer is rasterised onto the aerial grid (lines at a painting width per class, points as a disc, at least the pixel that holds the feature) and replaced by the
surface the same photograph shows on the neighbouring ground of the same 1863 land-cover group (woods / open; the held 1863 layers decide the group): a multi-scale fill from the unmasked
neighbouring pixels of that group, plus fine texture taken at a fixed pseudo-offset from unmasked pixels of that group inside big areas. It is a RECONSTRUCTION (plausible-procedural), not a record of 1863.
HEIGHT. The held de-modernization polygons (371) and terrain-change candidates (287) that lie on the measured grid are replaced by the harmonic (Laplace) surface that the unmasked ground around
them defines; polygons that Warren cannot resolve (contrast below its placebo threshold: Warren neither shows nor refutes the change) are replaced too and the open conflict is recorded on each record (DEC-GROUND-CORRECT-2); polygons and candidates whose every cell lies in the unmeasured strips are not changed: the strip height is itself the flat continuation of the measured edge, so it holds no relief of the feature (checked cell by cell on the written grid, record status not_applicable_in_derived_strip, only if the check passes; otherwise an open gap); features outside the grid are not the page's ground.
"""
import argparse, collections, gzip, hashlib, io, json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
ROOT0 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TILE, Z = 512, 15
WORLD = TILE * 2 ** Z

# painting parameters (procedural render parameters, NOT measured widths of anything): metres across for line classes, radius in metres for point classes
LINE_W = {'ROAD_ARTERIAL': 14.0, 'ROAD_LOCAL': 8.0, 'ROAD_SERVICE': 4.0, 'PATH': 2.5, 'POWER_LINE': 2.0, 'AIRFIELD': 20.0, 'POWER_SITE': 4.0, 'STRUCTURE_OTHER': 4.0}
POINT_R = {'MONUMENT': 2.5, 'INFO_SIGN': 2.0, 'TOWER_COMM': 4.0, 'TOWER_OBS': 4.0, 'WATER_TOWER': 5.0, 'POWER_SUPPORT': 2.0, 'POWER_SITE': 4.0, 'FLAGPOLE': 1.5, 'SITE_FURNITURE': 1.5, 'STRUCTURE_OTHER': 3.0, 'BUILDING': 5.0}
DILATE_BUILDING = 1   # px: roof plus cast shadow (MODERN-FEATURES.md: roofs, walls and cast shadows are cut out)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def sha_b(b):
    return hashlib.sha256(b).hexdigest()


def jl(path, gz=False):
    with (gzip.open(path, 'rt', encoding='utf-8') if gz else open(path, encoding='utf-8')) as f:
        return json.load(f)


def utm18_to_lnglat(E, Nn):
    a, e2, k0 = 6378137.0, 0.00669437999014, 0.9996
    x, y = E - 500000.0, Nn
    M = y / k0
    mu = M / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2))
    phi1 = (mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu) + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu)
            + (151 * e1 ** 3 / 96) * math.sin(6 * mu) + (1097 * e1 ** 4 / 512) * math.sin(8 * mu))
    ep2 = e2 / (1 - e2)
    s, c, t = math.sin(phi1), math.cos(phi1), math.tan(phi1)
    C1, T1 = ep2 * c * c, t * t
    N1 = a / math.sqrt(1 - e2 * s * s)
    R1 = a * (1 - e2) / (1 - e2 * s * s) ** 1.5
    D = x / (N1 * k0)
    lat = phi1 - (N1 * t / R1) * (D ** 2 / 2 - (5 + 3 * T1 + 10 * C1 - 4 * C1 ** 2 - 9 * ep2) * D ** 4 / 24 + (61 + 90 * T1 + 298 * C1 + 45 * T1 ** 2 - 252 * ep2 - 3 * C1 ** 2) * D ** 6 / 720)
    lon = math.radians(-75.0) + (D - (1 + 2 * T1 + C1) * D ** 3 / 6 + (5 - 2 * C1 + 28 * T1 - 3 * C1 ** 2 + 8 * ep2 + 24 * T1 ** 2) * D ** 5 / 120) / c
    return math.degrees(lon), math.degrees(lat)


def parse_wkt(w):
    """POLYGON / MULTIPOLYGON (UTM 18N) -> list of polygons, each a list of rings of (E,N)."""
    w = w.strip()
    kind = w.split('(')[0].strip().upper()
    body = w[w.index('('):]
    rp = lambda r: [tuple(float(v) for v in p.split()[:2]) for p in r.strip().strip('()').split(',')]
    if kind == 'POLYGON':
        return [[rp(r) for r in re.split(r'\)\s*,\s*\(', body[1:-1].strip()[1:-1])]]
    inner = body[1:-1].strip()
    return [[rp(r) for r in re.split(r'\)\s*,\s*\(', pm.strip()[1:-1])] for pm in re.split(r'\)\)\s*,\s*\(\(', '(' + inner[1:-1] + ')' ) ] if False else [[rp(r) for r in re.split(r'\)\s*,\s*\(', pm)] for pm in re.split(r'\)\)\s*,\s*\(\(', inner[2:-2])]


class Grid:
    def __init__(self, meta, aerial_px):
        self.meta = meta
        self.N = meta['N']
        self.X0, self.Y0, self.W, self.H = meta['z15box']
        self.A = aerial_px

    @staticmethod
    def worldpx(lng, lat):
        s = math.sin(math.radians(lat))
        return (lng + 180) / 360 * WORLD, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * WORLD

    def apx(self, lng, lat):        # continuous aerial pixel coordinates (pixel i covers [i, i+1))
        wx, wy = self.worldpx(lng, lat)
        return (wx - self.X0) / self.W * self.A, (wy - self.Y0) / self.H * self.A

    def gcell(self, lng, lat):      # continuous height-grid coordinates (sample i at i)
        wx, wy = self.worldpx(lng, lat)
        return (wx - self.X0) / self.W * (self.N - 1), (wy - self.Y0) / self.H * (self.N - 1)


def coords_parts(g):
    """GeoJSON geometry -> ('poly', [rings]) / ('line', [pts]) / ('point', pt) parts."""
    t, c = g['type'], g['coordinates']
    if t == 'Point':
        return [('point', c)]
    if t == 'LineString':
        return [('line', c)]
    if t == 'MultiLineString':
        return [('line', l) for l in c]
    if t == 'Polygon':
        return [('poly', c)]
    if t == 'MultiPolygon':
        return [('poly', p) for p in c]
    return []


def raster_feature(parts, cls, to_px, size, min_one=True, dilate=0, line_px=None, point_r_px=None):
    """Rasterise parts into a local boolean mask: returns (y0, x0, mask) clipped to the image, or None if it does not touch it."""
    pts_all = []
    for kind, geo in parts:
        if kind == 'point':
            pts_all.append(to_px(*geo[:2]))
        elif kind == 'line':
            pts_all.extend(to_px(*p[:2]) for p in geo)
        else:
            pts_all.extend(to_px(*p[:2]) for p in geo[0])
    if not pts_all:
        return None
    xs = [p[0] for p in pts_all]; ys = [p[1] for p in pts_all]
    pad = int(4 + (line_px or 1) + math.ceil(point_r_px or 0) + dilate)
    bx0, by0 = int(math.floor(min(xs))) - pad, int(math.floor(min(ys))) - pad
    bx1, by1 = int(math.floor(max(xs))) + pad + 1, int(math.floor(max(ys))) + pad + 1
    cx0, cy0, cx1, cy1 = max(bx0, 0), max(by0, 0), min(bx1, size), min(by1, size)
    if cx1 <= cx0 or cy1 <= cy0:
        return None
    w, h = bx1 - bx0, by1 - by0
    if w * h > 12_000_000:   # an area this big is drawn at full size only inside the image
        bx0, by0, bx1, by1, w, h = cx0, cy0, cx1, cy1, cx1 - cx0, cy1 - cy0
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    loc = lambda p: (p[0] - bx0 - 0.5, p[1] - by0 - 0.5)
    for kind, geo in parts:
        if kind == 'point':
            x, y = to_px(*geo[:2])
            r = point_r_px or 0
            if r > 0.5:
                d.ellipse([x - bx0 - 0.5 - r, y - by0 - 0.5 - r, x - bx0 - 0.5 + r, y - by0 - 0.5 + r], fill=255)
            d.point([(int(math.floor(x)) - bx0, int(math.floor(y)) - by0)], fill=255)
        elif kind == 'line':
            p = [loc(to_px(*q[:2])) for q in geo]
            if len(p) >= 2:
                d.line(p, fill=255, width=max(1, line_px or 1), joint='curve')
            for q in geo[:1]:
                x, y = to_px(*q[:2]); d.point([(int(math.floor(x)) - bx0, int(math.floor(y)) - by0)], fill=255)
        else:
            ex = [loc(to_px(*q[:2])) for q in geo[0]]
            if len(ex) >= 3:
                d.polygon(ex, fill=255)
            for hole in geo[1:]:
                hp = [loc(to_px(*q[:2])) for q in hole]
                if len(hp) >= 3:
                    d.polygon(hp, fill=0)
            x, y = to_px(*geo[0][0][:2]); d.point([(int(math.floor(x)) - bx0, int(math.floor(y)) - by0)], fill=255)
    m = np.asarray(im) > 0
    if dilate:
        for _ in range(dilate):
            n = m.copy()
            n[1:, :] |= m[:-1, :]; n[:-1, :] |= m[1:, :]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
            n[1:, 1:] |= m[:-1, :-1]; n[:-1, :-1] |= m[1:, 1:]; n[1:, :-1] |= m[:-1, 1:]; n[:-1, 1:] |= m[1:, :-1]
            m = n
    # clip to the image
    sx0, sy0 = cx0 - bx0, cy0 - by0
    m = m[sy0:sy0 + (cy1 - cy0), sx0:sx0 + (cx1 - cx0)]
    if not m.any():
        return None
    return cy0, cx0, m


# ---------------------------------------------------------------------------------------------------------------- inpainting
def pushpull(img, valid):
    """Multi-scale fill: returns an image whose unmasked pixels are the input and whose other pixels come from the nearest valid neighbourhoods (sums over 2x2 blocks, then upsampled)."""
    H, W, _ = img.shape
    lv = [(img * valid[:, :, None], valid.astype(np.float32))]
    while min(lv[-1][1].shape) > 1:
        sc, sw = lv[-1]
        h, w = sw.shape
        ph, pw = h % 2, w % 2
        if ph or pw:
            sc = np.pad(sc, ((0, ph), (0, pw), (0, 0))); sw = np.pad(sw, ((0, ph), (0, pw)))
        sc = sc[0::2, 0::2] + sc[1::2, 0::2] + sc[0::2, 1::2] + sc[1::2, 1::2]
        sw = sw[0::2, 0::2] + sw[1::2, 0::2] + sw[0::2, 1::2] + sw[1::2, 1::2]
        lv.append((sc, sw))
    sc, sw = lv[-1]
    cur = np.where(sw[:, :, None] > 0, sc / np.maximum(sw[:, :, None], 1e-9), 0.0)
    for sc, sw in reversed(lv[:-1]):
        h, w = sw.shape
        up = np.repeat(np.repeat(cur, 2, axis=0), 2, axis=1)[:h, :w]
        # smooth the upsample a little (3x3 box) so the fill has no 2-px blocks
        p = np.pad(up, ((1, 1), (1, 1), (0, 0)), mode='edge')
        up = (p[:-2, :-2] + p[:-2, 1:-1] + p[:-2, 2:] + p[1:-1, :-2] + p[1:-1, 1:-1] + p[1:-1, 2:] + p[2:, :-2] + p[2:, 1:-1] + p[2:, 2:]) / 9.0
        cur = np.where(sw[:, :, None] > 0, sc / np.maximum(sw[:, :, None], 1e-9), up)
    return cur


def blur(a, sigma):
    """Separable Gaussian blur of a 2-D or 3-D float array (edge-replicated), numpy only."""
    r = max(1, int(math.ceil(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    out = a.astype(np.float32)
    for ax in (0, 1):
        pad = [(0, 0)] * out.ndim; pad[ax] = (r, r)
        p = np.pad(out, pad, mode='edge')
        acc = np.zeros_like(out)
        for i, w in enumerate(k):
            sl = [slice(None)] * out.ndim; sl[ax] = slice(i, i + out.shape[ax])
            acc += np.float32(w) * p[tuple(sl)]
        out = acc
    return out


def gauss_norm(img, valid, sigma):
    """Normalised Gaussian blur of the valid pixels only."""
    wv = blur(valid.astype(np.float32), sigma)
    out = blur(img * valid[:, :, None], sigma) / np.maximum(wv, 1e-6)[:, :, None]
    return out, wv


def dilate_n(m, n):
    for _ in range(n):
        d = m.copy()
        d[1:, :] |= m[:-1, :]; d[:-1, :] |= m[1:, :]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
        m = d
    return m


def inpaint(img, mask, group, town=None):
    """img float HxWx3, mask bool (to replace), group int HxW (0 open-like, 1 woods-like), town bool HxW (the held 1863 built-up block: its pixels are never donors). Returns the corrected float image.
    Colour: the multi-scale fill of the CLEAN unmasked ground of the same 1863 group (open ground: smooth, vegetated, not near any masked feature, not the town block; woods: woods-group pixels
    not near any masked feature), so the replaced area takes the colour the same photograph shows on the ground around it. Texture inside big areas: the high-pass detail (zero mean, so no seams)
    of a clean patch of the same group found block by block at a fixed pseudo-offset (hash of the block position; no random draw), accepted if >= 70 percent of the patch is clean."""
    H, W, _ = img.shape
    B = 16
    res = img.copy()
    mx = img.max(axis=2); mn = img.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1.0)
    lum = img.mean(axis=2)
    lm = blur(lum, 1.5); lv = blur((lum - lm) ** 2, 1.5)
    clean_all = (~dilate_n(mask, 2)) & (mx > 45)
    clean_open = clean_all & ~town if town is not None else clean_all
    frac = blur(mask.astype(np.float32), 2.0)
    detail = img - blur(img, 2.0)
    for g in (0, 1):
        sel = mask & (group == g)
        if not sel.any():
            continue
        if g == 0:
            pool = clean_open & (group == 0) & (sat > 0.12) & (lv < 40.0)
        else:
            pool = clean_all & (group == 1) & (sat > 0.05)
        if pool.sum() < 1000:
            pool = clean_all & (group == g)
        if pool.sum() < 1000:
            pool = ~mask
        base = pushpull(img, pool)
        fill = np.where(mask[:, :, None], base, img)
        amp = np.clip((frac - 0.25) / 0.35, 0, 1) * sel
        ys, xs = np.nonzero(amp > 0)
        if len(ys):
            S = np.zeros((H + 1, W + 1), np.int64); S[1:, 1:] = np.cumsum(np.cumsum(pool.astype(np.int64), axis=0), axis=1)
            bys, bxs = np.unique(np.stack([ys // B, xs // B], 1), axis=0).T
            by0, bx0 = bys * B, bxs * B
            offy = np.zeros(len(bys), np.int64); offx = np.zeros(len(bys), np.int64)
            best = np.full(len(bys), -1.0); done = np.zeros(len(bys), bool)
            for k in range(96):
                hsh = (bys.astype(np.int64) * 73856093 ^ bxs.astype(np.int64) * 19349663 ^ (k + 1) * 83492791) & 0x7fffffff
                R = 60 + 6 * k
                dy = (hsh % (2 * R + 1)) - R; dx = ((hsh // (2 * R + 1)) % (2 * R + 1)) - R
                cy = np.clip(by0 + dy, 0, H - B); cx = np.clip(bx0 + dx, 0, W - B)
                cov = (S[cy + B, cx + B] - S[cy, cx + B] - S[cy + B, cx] + S[cy, cx]) / float(B * B)
                imp = (cov > best) & ~done
                offy[imp] = (cy - by0)[imp]; offx[imp] = (cx - bx0)[imp]; best[imp] = cov[imp]
                done |= best >= 0.7
                if done.all():
                    break
            okb = best >= 0.5
            bidx = {(int(a_), int(b_)): i for i, (a_, b_) in enumerate(zip(bys, bxs))}
            bi = np.array([bidx[(int(y // B), int(x // B))] for y, x in zip(ys, xs)])
            yy = np.clip(ys + offy[bi], 0, H - 1); xx = np.clip(xs + offx[bi], 0, W - 1)
            fill[ys, xs] += detail[yy, xx] * (amp[ys, xs] * okb[bi])[:, None]
        res = np.where(sel[:, :, None], fill, res)
    return res


# ---------------------------------------------------------------------------------------------------------------- height fill
def harmonic_fill(z, mask, iters=1500):
    """Replace z inside mask by the harmonic surface defined by the unmasked values around it (Dirichlet on the ring). Works in clusters of nearby masked cells."""
    N = z.shape[0]
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return z
    # cluster masked cells by a coarse label: connected components of the mask dilated by 6 cells, via union on 16-cell blocks
    blk = 16
    bm = np.zeros(((N + blk - 1) // blk, (N + blk - 1) // blk), bool)
    bm[ys // blk, xs // blk] = True
    lab = -np.ones(bm.shape, int); nl = 0
    for i, j in zip(*np.nonzero(bm)):
        if lab[i, j] >= 0:
            continue
        st = [(i, j)]; lab[i, j] = nl
        while st:
            a, b = st.pop()
            for da in (-1, 0, 1):
                for db in (-1, 0, 1):
                    u, v = a + da, b + db
                    if 0 <= u < bm.shape[0] and 0 <= v < bm.shape[1] and bm[u, v] and lab[u, v] < 0:
                        lab[u, v] = nl; st.append((u, v))
        nl += 1
    out = z.copy()
    for L in range(nl):
        bi, bj = np.nonzero(lab == L)
        y0, y1 = max(bi.min() * blk - 24, 0), min((bi.max() + 1) * blk + 24, N)
        x0, x1 = max(bj.min() * blk - 24, 0), min((bj.max() + 1) * blk + 24, N)
        m = mask[y0:y1, x0:x1]
        w = out[y0:y1, x0:x1].astype(np.float64)
        known = ~m
        if known.sum() < 10:
            continue
        init = pushpull(w[:, :, None], known)[:, :, 0]
        u = np.where(m, init, w)
        for it in range(iters):
            p = np.pad(u, 1, mode='edge')
            nu = 0.25 * (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:])
            d = np.where(m, nu, u)
            if it % 100 == 99 and np.abs(d - u).max() < 2e-4:
                u = d; break
            u = d
        out[y0:y1, x0:x1] = np.where(m, u, w)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=ROOT0)
    ap.add_argument('--dry', action='store_true', help='compute and print, write nothing')
    a = ap.parse_args()
    R = a.root
    BT = os.path.join(R, 'docs', 'battle-theatre')
    D = os.path.join(BT, 'render', 'prototype', 'data')
    SRC = os.path.join(D, 'source')
    GA = os.path.join(BT, 'GOVERNANCE', 'ground_audit')
    MOD = os.path.join(R, 'docs', 'basemap1863', 'modern')
    LC = os.path.join(R, 'docs', 'basemap1863', 'features', 'landcover')
    meta = jl(os.path.join(SRC, 'terrain_src.json'))
    A = 3072
    G = Grid(meta, A)
    mpp_px = meta['widthM'] / A

    # ---------------------------------------------------------------- 1863 land-cover groups on the aerial grid (0 open-like, 1 woods-like) and classes
    lc_px = lambda lng, lat: G.apx(lng, lat)
    cls_img = Image.new('L', (A, A), 0)
    dr = ImageDraw.Draw(cls_img)

    def draw_lc(name, code):
        d = jl(os.path.join(LC, name + '.geojson'))
        for f in d['features']:
            for kind, geo in coords_parts(f['geometry']):
                if kind != 'poly':
                    continue
                ex = [(p[0] - 0.5, p[1] - 0.5) for p in (lc_px(*q[:2]) for q in geo[0])]
                if len(ex) >= 3:
                    dr.polygon(ex, fill=code)
                for hole in geo[1:]:
                    hp = [(p[0] - 0.5, p[1] - 0.5) for p in (lc_px(*q[:2]) for q in hole)]
                    if len(hp) >= 3:
                        dr.polygon(hp, fill=1 if code != 1 else 1)
    LCCODE = collections.OrderedDict([('coverage_warren_sheet', 1), ('open_ground_1863', 1), ('open_cleared_1863', 1), ('fields_documented_1863', 1), ('woods_1863', 2), ('orchards_1863', 3),
                                      ('scattered_trees_1863', 4), ('marsh_wetland_1863', 5), ('boulder_fields_1863', 6), ('excluded_town_zone', 8)])
    for n, c in LCCODE.items():
        draw_lc(n, c)
    lc = np.asarray(cls_img)
    group = np.isin(lc, (2, 3, 4, 5, 6)).astype(np.uint8)

    # ---------------------------------------------------------------- the features
    policy = {}
    for line in open(os.path.join(MOD, 'MODERN-FEATURES.md'), encoding='utf-8'):
        if line.startswith('| ') and '|' in line[2:]:
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) >= 7 and re.match(r'^[A-Z_]+$', cells[0]):
                policy[cells[0]] = cells[5]
    inv = jl(os.path.join(MOD, 'data', 'inventory_features.geojson.gz'), gz=True)['features']
    feats = []   # (id, cls, action, parts, raster kwargs, source note)
    for f in inv:
        c = f['properties']['cls']
        pol = policy.get(c, '')
        if not pol.startswith('REMOVE'):
            continue
        kw = {}
        if c == 'BUILDING':
            kw['dilate'] = DILATE_BUILDING
        parts = coords_parts(f['geometry'])
        for kind, _ in parts[:1]:
            if kind == 'line':
                kw['line_px'] = max(1, int(round(LINE_W.get(c, 3.0) / mpp_px)))
            if kind == 'point':
                kw['point_r_px'] = POINT_R.get(c, 2.0) / mpp_px
        if any(k == 'line' for k, _ in parts):
            kw['line_px'] = max(1, int(round(LINE_W.get(c, 3.0) / mpp_px)))
        if any(k == 'point' for k, _ in parts):
            kw['point_r_px'] = POINT_R.get(c, 2.0) / mpp_px
        feats.append((f['properties']['id'], c, 'replaced' if pol == 'REMOVE_REPLACE' else 'painted_out', parts, kw, 'inventory_features.geojson.gz (%s %s)' % (f['properties'].get('src'), f['properties'].get('srcid'))))
    du = jl(os.path.join(MOD, 'data', 'detected_unmapped.geojson.gz'), gz=True)['features']
    for f in du:
        feats.append((f['properties']['id'], 'DETECTED_UNMAPPED', 'painted_out', coords_parts(f['geometry']), {}, 'detected_unmapped.geojson.gz (pixel detector, precision by eye 15 of 24 confirmed modern surface, 6 false)'))
    cp = jl(os.path.join(LC, 'change_remove_modern_canopy.geojson'))['features']
    for f in cp:
        feats.append((f['properties']['id'], 'MODERN_CANOPY_NOT_1863', 'replaced', coords_parts(f['geometry']), {}, 'features/landcover/change_remove_modern_canopy.geojson (lidar 2017 canopy outside every 1863 tree-cover polygon + 12 m)'))

    src_jpg = os.path.join(SRC, 'aerial_naip2022_src.jpg')
    src_img = np.asarray(Image.open(src_jpg).convert('RGB')).astype(np.float32)
    assert src_img.shape[:2] == (A, A)
    mask = np.zeros((A, A), bool)
    classes = sorted({f[1] for f in feats})
    code_of = {c: i + 1 for i, c in enumerate(classes)}
    class_mask = np.zeros((A, A), np.uint8)
    rasters = []
    for fid, c, act, parts, kw, note in feats:
        r = raster_feature(parts, c, lambda lng, lat: G.apx(lng, lat), A, **kw)
        rasters.append(r)
        if r is None:
            continue
        y0, x0, m = r
        mask[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] |= m
        sub = class_mask[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
        sub[m & (sub == 0)] = code_of[c]
    print('features', len(feats), 'touching the aerial', sum(r is not None for r in rasters), '| painted pixels', int(mask.sum()), 'of', A * A, '(%.2f %%)' % (100 * mask.mean()))

    # residual modern surface next to mapped features: grey (low-saturation) or shadow pixels touching a masked pixel are part of the same paved or roofed surface (4 passes, 1 px each)
    mxv = src_img.max(axis=2); mnv = src_img.min(axis=2); satv = (mxv - mnv) / np.maximum(mxv, 1.0); lumv = src_img.mean(axis=2)
    imperv = (satv < 0.13) | ((lumv < 55) & (group == 0))
    halo = np.zeros_like(mask)
    cur = mask.copy()
    for _ in range(4):
        cand = dilate_n(cur, 1) & ~cur & imperv
        halo |= cand; cur |= cand
    mask_core = mask.copy()
    mask = mask | halo
    print('halo pixels', int(halo.sum()))
    out_img = inpaint(src_img, mask, group, town=(lc == 8))
    out_u8 = np.clip(np.rint(out_img), 0, 255).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(out_u8).save(buf, format='JPEG', quality=86, optimize=True)
    jpg_bytes = buf.getvalue()
    dec = np.asarray(Image.open(io.BytesIO(jpg_bytes)).convert('RGB'))
    src_dec = src_img.astype(np.uint8)
    _lum = src_img.mean(axis=2); _lvs = blur((_lum - blur(_lum, 1.5)) ** 2, 1.5)     # local variance of the source: ~0 where the aerial is the blurred fill of a corner with no held tile (EG-GROUND-EXTEND-1)

    # ---------------------------------------------------------------- per-feature aerial records
    recs = []
    unchanged = 0
    _l = src_dec.astype(np.float32).mean(axis=2) if False else None
    for (fid, c, act, parts, kw, note), r in zip(feats, rasters):
        if r is None:
            recs.append({'id': fid, 'class': c, 'action': 'none', 'reason': 'the feature lies outside the aerial (the page ground box)', 'pixels': 0})
            continue
        y0, x0, m = r
        ys, xs = np.nonzero(m)
        ys = ys + y0; xs = xs + x0
        new = dec[ys, xs]; old = src_dec[ys, xs]
        changed = int((np.abs(new.astype(int) - old.astype(int)).sum(axis=1) > 0).sum())
        if changed == 0:
            unpictured = bool((_lvs[ys, xs] < 1.0).all())
            if unpictured:
                recs.append({'id': fid, 'class': c, 'action': 'none', 'status': 'not_pictured', 'pixels': int(len(ys)), 'changed_pixels': 0, 'bbox_px': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                             'reason': 'every pixel of the feature lies in the part of the aerial that is the blurred nearest-pixel fill of a corner with no held NAIP tile (EG-GROUND-EXTEND-1, local variance < 1): nothing of the feature is pictured, nothing to paint out',
                             'source_pixels_sha256': sha_b(old.tobytes()), 'corrected_pixels_sha256': sha_b(new.tobytes()), 'source': note})
                continue
            unchanged += 1
        gcount = collections.Counter(int(v) for v in lc[ys, xs])
        recs.append({'id': fid, 'class': c, 'action': act if changed else 'none', 'pixels': int(len(ys)), 'changed_pixels': changed,
                     'bbox_px': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                     'land_cover_1863_at_feature': {str(k): v for k, v in sorted(gcount.items())},
                     'source_pixels_sha256': sha_b(old.tobytes()), 'corrected_pixels_sha256': sha_b(new.tobytes()),
                     'replacement': '1863 land-cover group %s neighbour fill of the same photograph' % ('woods-like' if gcount and max(gcount, key=gcount.get) in (2, 3, 4, 5, 6) else 'open-like'),
                     'source': note})
    hy, hx = np.nonzero(halo)
    hcode = len(code_of) + 1
    code_of['MODERN_SURFACE_HALO'] = hcode
    class_mask[halo & (class_mask == 0)] = hcode
    hnew = dec[hy, hx]; hold = src_dec[hy, hx]
    hch = int((np.abs(hnew.astype(int) - hold.astype(int)).sum(axis=1) > 0).sum())
    recs.append({'id': 'GROUND-HALO-1', 'class': 'MODERN_SURFACE_HALO', 'action': 'painted_out' if hch else 'none', 'pixels': int(len(hy)), 'changed_pixels': hch,
                 'bbox_px': [int(hx.min()), int(hy.min()), int(hx.max()), int(hy.max())], 'source_pixels_sha256': sha_b(hold.tobytes()), 'corrected_pixels_sha256': sha_b(hnew.tobytes()),
                 'replacement': 'neighbour fill of the same photograph (as the mapped feature it touches)',
                 'source': 'pixel rule on the 2022 photograph: pixels with saturation < 0.13 (or luminance < 55 on open ground) that touch a masked pixel, 4 passes of 1 px; surface of the same paved or roofed feature (residual roof edge, shadow, pavement) that the mapped outline misses'})
    print('records', len(recs), 'with no pixel changed:', unchanged)

    # ---------------------------------------------------------------- height
    N = meta['N']
    u0 = np.fromfile(os.path.join(SRC, 'height_3dep2017_ext_src.bin'), dtype='<u2').reshape(N, N)
    ADD = meta['extension']['added_columns_east']; N0 = meta['extension']['old_N']
    old = u0[ADD:, :N0].astype(np.float64)        # the measured old ground (rows ADD.. = old rows; columns 0..N0-1)
    hsc = (meta['hmax'] - meta['hmin']) / 65535.0
    to_cell = lambda lng, lat: G.gcell(lng, lat)
    measured = np.zeros((N, N), bool); measured[ADD:, :N0] = True
    hmask = np.zeros((N, N), bool)
    hrecs = []
    dm = jl(os.path.join(BT, 'terrain', 'elev1863', 'demodernization_polygons.json'))['polygons']
    cand = jl(os.path.join(MOD, 'data', 'terrain_candidates.geojson.gz'), gz=True)['features']
    cand_by_id = {f['properties']['id']: f for f in cand}
    poly_source_ids = set()
    uncorrected = np.zeros((N, N), bool)     # measured-grid cells inside a held feature that is left uncorrected (candidates within their own error)

    def cells_poly(polys_lnglat):
        ps = []
        for poly in polys_lnglat:
            ps.append(poly)
        r = raster_feature([('poly', p) for p in ps], 'x', lambda lng, lat: to_cell(lng, lat), N)
        return r

    def to_lnglat_poly(rings):
        return [[utm18_to_lnglat(e, n) for e, n in ring] for ring in rings]

    for p in dm:
        polys = parse_wkt(p['geometry_wkt_utm18n'])
        ll = [to_lnglat_poly(rings) for rings in polys]
        r = raster_feature([('poly', rings) for rings in ll], p['kind'], to_cell, N)
        tested_unsupported = p['edit_applied'] is None and p['n_valid_warren_cells'] >= 300
        rec = {'id': p['id'], 'kind': p['kind'], 'source_feature_id': p['source_feature_id'], 'warren_decision': p['edit_decision'], 'area_m2': p['area_m2']}
        if p.get('source_feature_id', '').startswith('MOD-TERRAIN'):
            poly_source_ids.add(p['source_feature_id'])
        if r is None:
            rec.update(action='none', status='open_gap', gap_kind='outside_grid', reason='the polygon lies outside the height grid the page loads'); hrecs.append(rec); continue
        y0, x0, m = r
        full = np.zeros((N, N), bool); full[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = m
        cov = full & measured
        rec['cells_on_grid'] = int(full.sum()); rec['cells_on_measured_grid'] = int(cov.sum())
        if not cov.any():
            rec.update(action='none', status='open_gap', gap_kind='unmeasured_strip', reason='every cell the polygon covers lies in the unmeasured strips (flat continuation, EG-GROUND-EXTEND-1)', _strip=np.flatnonzero(full)); hrecs.append(rec); continue
        if tested_unsupported:
            rec['warren_conflict'] = {'n_valid_warren_cells': p['n_valid_warren_cells'], 'warren_decision': p['edit_decision'],
                                      'statement': 'OPEN CONFLICT, no default chosen: the Warren 1868-69 surface was tested inside this polygon and its local contrast is below the placebo threshold, so Warren neither shows the change nor refutes it (ELEV-NOTES.md section 5: at its measured accuracy Warren cannot confirm cuts, fills and pads of 1 to 4 m); the held inventory dates the feature after 1863. The smooth surface of the ground around the polygon is applied (same method as every other polygon); the Warren-derived raster dem_1863_candidate.tif is not held, so the two cannot be compared cell by cell.'}
        rec.update(action='replaced', status='applied', cells_applied=int(cov.sum()), _cov=np.flatnonzero(cov))
        hmask |= cov
        hrecs.append(rec)
    # terrain-change candidates that are road cut/fill or basin/quarry and not already a polygon
    widths = []
    for p in dm:
        if p['kind'] == 'RDC' and p['source_feature_id'] in cand_by_id:
            L = cand_by_id[p['source_feature_id']]['properties'].get('length_m')
            if L:
                widths.append(p['area_m2'] / L)
    road_w = float(np.median(widths)) if widths else 10.0
    cell_m = meta['sampleM'][0]
    crecs = []
    for f in cand:
        pr = f['properties']; cid = pr['id']
        rec = {'id': cid, 'kind': pr['kind'], 'depth_or_median_m': pr.get('median_h_m', pr.get('depth_m')), 'error_m': pr.get('error_m')}
        if cid in poly_source_ids:
            rec.update(action='none', status='carried_by_polygon', reason='already a de-modernization polygon (see DM records); not applied twice'); crecs.append(rec); continue
        est = pr.get('median_h_m') if pr['kind'] in ('road_cut', 'road_fill') else pr.get('depth_m')
        if est is None or abs(est) < (pr.get('error_m') or 1.2):
            rec.update(action='none', status='open_gap', gap_kind='within_error', reason='the estimate (%s m) is within its own stated error (%s m): it is not distinguishable from zero, nothing applied' % (est, pr.get('error_m'))); crecs.append(rec)
            _r = raster_feature(coords_parts(f['geometry']), pr['kind'], to_cell, N, line_px=max(1, int(round(road_w / cell_m))))
            if _r is not None:
                _y0, _x0, _m = _r
                _full = np.zeros((N, N), bool); _full[_y0:_y0 + _m.shape[0], _x0:_x0 + _m.shape[1]] = _m
                uncorrected |= (_full & measured)
            continue
        parts = coords_parts(f['geometry'])
        lw = max(1, int(round(road_w / cell_m)))
        r = raster_feature(parts, pr['kind'], to_cell, N, line_px=lw)
        if r is None:
            rec.update(action='none', status='open_gap', gap_kind='outside_grid', reason='outside the height grid'); crecs.append(rec); continue
        y0, x0, m = r
        full = np.zeros((N, N), bool); full[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = m
        cov = full & measured
        if not cov.any():
            rec.update(action='none', status='open_gap', gap_kind='unmeasured_strip', reason='only in the unmeasured strips', _strip=np.flatnonzero(full)); crecs.append(rec); continue
        rec.update(action='replaced', status='applied', cells_applied=int(cov.sum()), buffer_m=round(road_w, 1), _cov=np.flatnonzero(cov))
        hmask |= cov; crecs.append(rec)
    # solve on the measured old ground only (the strips are re-derived from its edge afterwards)
    z = u0.astype(np.float64).copy()
    zo = z[ADD:, :N0].copy()
    mo = hmask[ADD:, :N0]
    zfix = harmonic_fill(zo, mo)
    zfix = np.clip(np.rint(zfix), 0, 65535)
    z[ADD:, :N0] = zfix
    ri = np.clip(np.arange(N) - ADD, 0, N0 - 1); ci = np.clip(np.arange(N), 0, N0 - 1)
    newgrid = z[ADD:, :N0]
    u1 = newgrid[np.ix_(ri, ci)].astype('<u2')
    assert np.array_equal(u1[ADD:, :N0], newgrid.astype('<u2'))
    delta_m = (u1.astype(np.float64) - u0.astype(np.float64)) * hsc
    dflat, u0f, u1f = delta_m.ravel(), u0.ravel(), u1.ravel()
    for rec in hrecs + crecs:
        cov = rec.pop('_cov', None)
        if cov is None:
            continue
        d = dflat[cov]
        rec['mean_change_m'] = round(float(d.mean()), 3); rec['max_abs_change_m'] = round(float(np.abs(d).max()), 3)
        rec['source_cells_sha256'] = sha_b(u0f[cov].tobytes()); rec['corrected_cells_sha256'] = sha_b(u1f[cov].tobytes())
        rec['cells_changed'] = int((u1f[cov] != u0f[cov]).sum())
        if rec['cells_changed'] == 0:
            rec['action'] = 'none'; rec['status'] = 'open_gap'; rec['gap_kind'] = 'no_change'; rec['reason'] = 'the surface that the surrounding ground defines equals the modern surface: no cell changed'
    # features whose every cell lies in the derived strips: the height there is the nearest-edge continuation of the measured grid. Not applicable only if MEASURED so on the grid written below:
    #  (1) every strip cell of the feature equals the continued edge sample (no relief of the feature is in the loaded height), (2) the edge samples it continues from lie in no uncorrected held feature
    #  (after the corrections above the edge samples inside applied footprints are the corrected surface), (3) the cell is in the strip (row < ADD or column >= N0). Otherwise the feature stays an open gap, counted unhandled.
    for rec in hrecs + crecs:
        idx = rec.pop('_strip', None)
        if idx is None:
            continue
        rr, cc = idx // N, idx % N
        in_strip = (rr < ADD) | (cc >= N0)
        er, ec = np.maximum(rr, ADD), np.minimum(cc, N0 - 1)          # the measured edge sample each strip cell continues
        same = u1[rr, cc] == u1[er, ec]
        src_bad = uncorrected[er, ec]
        rec['strip_check'] = {'cells_in_strip': int(in_strip.sum()), 'cells_on_grid': int(len(idx)), 'cells_equal_to_continued_edge_sample': int(same.sum()),
                              'distinct_edge_samples_continued': int(np.unique(er * N + ec).size), 'edge_samples_inside_an_uncorrected_held_feature': int(np.unique(er[src_bad] * N + ec[src_bad]).size),
                              'height_range_m_in_strip_cells': round(float((int(u1[rr, cc].max()) - int(u1[rr, cc].min())) * hsc), 3),
                              'cells_sha256': sha_b(u1[rr, cc].tobytes())}
        sc = rec['strip_check']
        if sc['cells_in_strip'] == sc['cells_on_grid'] and sc['cells_equal_to_continued_edge_sample'] == sc['cells_on_grid'] and sc['edge_samples_inside_an_uncorrected_held_feature'] == 0:
            rec['action'] = 'none'; rec['status'] = 'not_applicable_in_derived_strip'; rec['gap_kind'] = 'unmeasured_strip'
            rec['reason'] = ('every cell of the feature on the page grid lies in the derived strip, where the loaded height is the flat continuation of the measured edge (checked: all %d cells equal the edge sample they continue, none of the %d edge samples lies in an uncorrected held feature): '
                             'the loaded height carries no relief of this feature, so there is nothing to level. The 1863 ground of the strip is NOT known (strip heights are not measured, EG-GROUND-EXTEND-1)') % (sc['cells_on_grid'], sc['distinct_edge_samples_continued'])
    # cross-check against the four Warren-edited polygons (the recorded mean offsets are from the Warren surface, not held; compare, do not copy)
    xcheck = []
    for p in dm:
        if p['edit_applied']:
            rr = next(h for h in hrecs if h['id'] == p['id'])
            xcheck.append({'id': p['id'], 'warren_recorded_mean_offset_m': round(p['edit_applied']['mean_offset_m'], 3), 'this_fill_mean_change_m': rr.get('mean_change_m'), 'note': 'the Warren-derived surface itself (dem_1863_candidate.tif) is not held in the repository; the comparison is of means only'})

    # ---------------------------------------------------------------- write
    summary = {
        'schema': 'bt-ground-correction/1', 'generated_by': 'tools/bt/ground_correct.py (deterministic, offline)',
        'aerial': {'source_path': 'docs/battle-theatre/render/prototype/data/source/aerial_naip2022_src.jpg', 'source_sha256': sha(src_jpg), 'corrected_path': 'docs/battle-theatre/render/prototype/data/aerial.jpg',
                   'corrected_sha256': sha_b(jpg_bytes), 'px': A, 'jpeg_quality': 86, 'features_total': len(feats), 'features_touching_aerial': sum(r is not None for r in rasters), 'painted_pixels': int(mask.sum()),
                   'painted_fraction': float(mask.mean()), 'halo_pixels': int(halo.sum()), 'features_not_pictured': sum(1 for r in recs if r.get('status') == 'not_pictured'), 'features_with_no_pixel_changed': unchanged, 'classes': {c: sum(1 for f in feats if f[1] == c) for c in classes}, 'class_codes': code_of,
                   'line_width_m': LINE_W, 'point_radius_m': POINT_R, 'building_dilate_px': DILATE_BUILDING, 'aerial_m_per_px': round(mpp_px, 3)},
        'height': {'source_path': 'docs/battle-theatre/render/prototype/data/source/height_3dep2017_ext_src.bin', 'source_sha256': sha(os.path.join(SRC, 'height_3dep2017_ext_src.bin')),
                   'corrected_path': 'docs/battle-theatre/render/prototype/data/height.bin', 'corrected_sha256': sha_b(u1.tobytes()), 'cells_changed': int((u1 != u0).sum()),
                   'polygons': len(hrecs), 'polygons_applied': sum(1 for h in hrecs if h['status'] == 'applied'), 'polygons_open_gap': sum(1 for h in hrecs if h['status'] == 'open_gap'),
                   'candidates': len(crecs), 'candidates_applied': sum(1 for h in crecs if h['status'] == 'applied'), 'candidates_carried_by_polygon': sum(1 for h in crecs if h['status'] == 'carried_by_polygon'),
                   'candidates_open_gap': sum(1 for h in crecs if h['status'] == 'open_gap'), 'gap_kinds_polygons': dict(collections.Counter(h.get('gap_kind') for h in hrecs if h['status'] == 'open_gap')), 'gap_kinds_candidates': dict(collections.Counter(h.get('gap_kind') for h in crecs if h['status'] == 'open_gap')), 'road_buffer_m': round(road_w, 2), 'warren_cross_check': xcheck,
                   'max_abs_change_m': round(float(np.abs(delta_m).max()), 3), 'method': 'harmonic (Laplace) surface from the unmasked ground around the masked cells, clusters solved separately; strips re-derived as the nearest-edge continuation'},
    }
    if a.dry:
        print(json.dumps(summary, indent=1)[:3000]); return 0
    os.makedirs(GA, exist_ok=True)
    with open(os.path.join(D, 'aerial.jpg'), 'wb') as f:
        f.write(jpg_bytes)
    u1.tofile(os.path.join(D, 'height.bin'))
    Image.fromarray(class_mask, 'L').save(os.path.join(GA, 'aerial_class_mask.png'), optimize=True)
    _rec_fn = os.path.join(GA, 'aerial_features.jsonl.gz')
    _rec_txt = ''.join(json.dumps(r, sort_keys=True, separators=(',', ':')) + '\n' for r in recs)
    _same = False
    if os.path.isfile(_rec_fn):       # the gzip header carries a time stamp: an unchanged record set keeps its file (and its sha256)
        with gzip.open(_rec_fn, 'rt', encoding='utf-8') as f:
            _same = f.read() == _rec_txt
    if not _same:
        with gzip.open(_rec_fn, 'wt', encoding='utf-8', newline='\n', compresslevel=9) as f:
            f.write(_rec_txt)
    summary['aerial']['class_mask_path'] = 'docs/battle-theatre/GOVERNANCE/ground_audit/aerial_class_mask.png'
    summary['aerial']['class_mask_sha256'] = sha(os.path.join(GA, 'aerial_class_mask.png'))
    summary['aerial']['records_path'] = 'docs/battle-theatre/GOVERNANCE/ground_audit/aerial_features.jsonl.gz'
    summary['aerial']['records_sha256'] = sha(os.path.join(GA, 'aerial_features.jsonl.gz'))
    hf = {'polygons': hrecs, 'candidates': crecs}
    with open(os.path.join(GA, 'height_features.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(hf, f, indent=1, sort_keys=True); f.write('\n')
    summary['height']['records_path'] = 'docs/battle-theatre/GOVERNANCE/ground_audit/height_features.json'
    summary['height']['records_sha256'] = sha(os.path.join(GA, 'height_features.json'))
    with open(os.path.join(GA, 'correction_summary.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(summary, f, indent=1, sort_keys=True); f.write('\n')
    print(json.dumps({k: v for k, v in summary['height'].items() if k not in ('warren_cross_check',)}, indent=1))
    print(json.dumps(summary['height']['warren_cross_check'], indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
