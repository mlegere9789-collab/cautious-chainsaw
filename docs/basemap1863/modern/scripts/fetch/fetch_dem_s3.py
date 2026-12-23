"""USGS 3DEP 1 m DEM (project PA_South_Central_B1_2017) over the AOI in EPSG:26918, from the public USGS staged-products bucket (plain HTTPS GET, no account, no key).

Why this file exists: fetch_dem.py reads the exportImage service of elevation.nationalmap.gov, a host that the cloud container's egress proxy refuses (403, final).  The same 1 m
DEM is published as 10 km GeoTIFF tiles (UTM 18N, 1 m cells, the same project) on https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/PA_South_Central_B1_2017/TIFF/ .
The tiles lie on the integer-metre grid of the AOI (tile bounds 299994 / 4399994 ...), so cutting the AOI out needs no resampling: the values are the published cell values
(the exportImage route resampled bilinearly at the same cell centres, which gives the same numbers on a grid that coincides).

Usage (from the repository root):
    python docs/basemap1863/modern/scripts/fetch/fetch_dem_s3.py [--tiles tmp/b1863/dem-3dep-s3] [--out tmp/b1863/dem/dem_1m_utm18.tif]
Polite: one request per 2 s, generic User-Agent, files already present are not fetched again (sha256 of every tile is printed).  Six tiles, about 2.8 GB, then 682 MB output.
Needs: numpy, rasterio.  The AOI constants are those of tools/b1863/common.py (X0, Y0, W, H).
"""
import argparse, glob, hashlib, os, sys, time, urllib.request
import numpy as np, rasterio
from rasterio.transform import from_origin
from rasterio.windows import Window

X0, Y0, W, H = 299220.0, 4416660.0, 17280, 13620
BASE = 'https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/PA_South_Central_B1_2017/TIFF/'
TILES = ['x29y441', 'x30y441', 'x31y441', 'x29y442', 'x30y442', 'x31y442']      # 10 km tiles (lower-left easting / 10 km, lower-left northing / 10 km) that cover the AOI
UA = 'generic-client/1.0'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def fetch(tdir):
    os.makedirs(tdir, exist_ok=True)
    for t in TILES:
        p = os.path.join(tdir, t + '.tif')
        if os.path.exists(p):
            continue
        time.sleep(2.0)
        rq = urllib.request.Request(BASE + 'USGS_one_meter_%s_PA_South_Central_B1_2017.tif' % t, headers={'User-Agent': UA})
        with urllib.request.urlopen(rq, timeout=900) as r, open(p + '.part', 'wb') as o:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                o.write(b)
        os.replace(p + '.part', p)
    for t in TILES:
        print(t, sha(os.path.join(tdir, t + '.tif')))


def mosaic(tdir, out_path):
    out = np.full((H, W), np.nan, np.float32)
    for f in sorted(glob.glob(os.path.join(tdir, '*.tif'))):
        with rasterio.open(f) as d:
            b = d.bounds
            l, r, bo, t = max(b.left, X0), min(b.right, X0 + W), max(b.bottom, Y0 - H), min(b.top, Y0)
            if l >= r or bo >= t:
                continue
            a = d.read(1, window=Window(int(round(l - b.left)), int(round(b.top - t)), int(round(r - l)), int(round(t - bo))))
            a = np.where(a < -1000, np.nan, a).astype(np.float32)          # nodata is -999999 (one tile says -3.4e38)
            c0, r0 = int(round(l - X0)), int(round(Y0 - t))
            sl = out[r0:r0 + a.shape[0], c0:c0 + a.shape[1]]
            m = np.isnan(sl)
            both = (~m) & ~np.isnan(a)
            if both.any():
                print(os.path.basename(f), 'overlap cells', int(both.sum()), 'max abs difference', float(np.abs(sl[both] - a[both]).max()))
            sl[m] = a[m]
    print('valid fraction %.6f  min %.2f  max %.2f  mean %.2f' % (np.isfinite(out).mean(), np.nanmin(out), np.nanmax(out), np.nanmean(out)))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with rasterio.open(out_path, 'w', driver='GTiff', height=H, width=W, count=1, dtype='float32', crs='EPSG:26918', transform=from_origin(X0, Y0, 1, 1),
                       compress='deflate', tiled=True, nodata=-9999) as o:
        o.write(np.nan_to_num(out, nan=-9999), 1)
    print('wrote', out_path, W, H)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--tiles', default=os.path.join('tmp', 'b1863', 'dem-3dep-s3'))
    ap.add_argument('--out', default=os.path.join('tmp', 'b1863', 'dem', 'dem_1m_utm18.tif'))
    a = ap.parse_args()
    fetch(a.tiles)
    mosaic(a.tiles, a.out)
