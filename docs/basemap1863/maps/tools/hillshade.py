"""Hillshade of the 1 m 3DEP DEM (sigma 1.5 m smoothing) -> tmp/b1863/maps/ref/hs_1m.tif (uint8, 3 identical bands so viewers can treat it like RGB).

Memory: the AOI is 17,280 x 13,620 px (235 M cells).  The first version held many full-size float arrays at once and was killed by the kernel (out of memory) on a 15 GB machine
shared with other jobs (2026-12-23).  This version computes the same arithmetic in horizontal strips of STRIP rows with a HALO of rows on each side (the Gaussian of sigma 1.5 reaches 6 px, the
gradient one more), so every output cell is the value the whole-array computation gives (checked on a 2000 x 2500 crop of the real DEM: strips and whole array differ in 0 of 5,000,000 cells; docs/basemap1863/REBUILD-2026-12-24.md).  Peak memory measured 2.07 GB (13620 x 17280 DEM, 2026-12-23).
Optional argument: path of the DEM (default tmp/b1863/maps/ref/dem_1m.tif).
"""
import os, sys, numpy as np, rasterio
from rasterio.windows import Window
from scipy import ndimage as ndi
from common import *

STRIP, HALO = 1024, 16          # HALO must exceed truncate*sigma (4 * 1.5 = 6) + 1 for the gradient


def shade(z):
    """z: float32 [rows, cols] with NaN already filled -> uint8 hillshade of the same shape (the original arithmetic, unchanged)."""
    z = ndi.gaussian_filter(z, 1.5)
    dzdy, dzdx = np.gradient(z, 1.0)
    slope = np.arctan(np.hypot(dzdx, dzdy)); asp = np.arctan2(-dzdx, dzdy)
    hs = np.zeros_like(z)
    for az in (315, 45, 225, 135):
        a = np.radians(az); alt = np.radians(40)
        h = np.cos(alt) * np.cos(slope) + np.sin(alt) * np.sin(slope) * np.cos(a - asp)
        hs += h * (2 if az == 315 else 1)
    hs /= 5; hs = np.clip((hs - 0.45) / 0.45, 0, 1)
    return (hs * 255).astype(np.uint8)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(TMP, 'ref', 'dem_1m.tif')
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(TMP, 'ref', 'hs_1m.tif')
    with rasterio.open(src) as ds:
        prof = ds.profile
        H, W = ds.height, ds.width
        nodata = ds.nodata
        # mean of the valid cells (the original filled NaN with the global mean); computed in strips
        s = 0.0; n = 0
        for r0 in range(0, H, STRIP):
            a = ds.read(1, window=Window(0, r0, W, min(STRIP, H - r0))).astype(np.float64)
            if nodata is not None: a[a == nodata] = np.nan
            v = np.isfinite(a); s += float(a[v].sum()); n += int(v.sum())
        fill = np.float32(s / n)
        with rasterio.open(dst, 'w', driver='GTiff', width=W, height=H, count=3, dtype='uint8', crs=prof['crs'], transform=prof['transform'], compress='deflate', tiled=True) as o:
            for r0 in range(0, H, STRIP):
                r1 = min(H, r0 + STRIP)
                a0 = max(0, r0 - HALO); a1 = min(H, r1 + HALO)
                z = ds.read(1, window=Window(0, a0, W, a1 - a0)).astype(np.float32)
                if nodata is not None: z[z == nodata] = np.nan
                z = np.nan_to_num(z, nan=fill)
                u = shade(z)[r0 - a0:r0 - a0 + (r1 - r0)]
                for b in (1, 2, 3): o.write(u, b, window=Window(0, r0, W, r1 - r0))
    print('ok')


if __name__ == '__main__':
    main()
