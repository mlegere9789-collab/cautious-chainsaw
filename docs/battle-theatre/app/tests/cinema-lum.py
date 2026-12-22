"""Luminance statistics of the cinema review frames (PNG, 2880x1800): the scene region only (right of the panels, between the bars), so a picture with panels and a picture without can be compared.
   python3 -I docs/battle-theatre/app/tests/cinema-lum.py <dir> [<dir> ...]   prints mean luma, 5th percentile and the share of near-black pixels (<8/255) per frame."""
import sys, os
from PIL import Image
import numpy as np
REGION = (1000, 320, 2800, 1480)     # x0, y0, x1, y1 at deviceScaleFactor 2: clear of the left panels, the top bar, the dock and the letterbox bars of a 16:10 window
for d in sys.argv[1:]:
    for f in sorted(os.listdir(d)):
        if not f.endswith('.png'): continue
        im = Image.open(os.path.join(d, f)).convert('RGB'); a = np.asarray(im.crop(REGION), dtype=np.float32)
        y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
        print(f"{os.path.basename(d.rstrip('/'))}/{f[:-4]:<18} mean {y.mean():6.1f}  p5 {np.percentile(y, 5):5.1f}  p50 {np.percentile(y, 50):5.1f}  near-black {100 * (y < 8).mean():5.2f}%")
