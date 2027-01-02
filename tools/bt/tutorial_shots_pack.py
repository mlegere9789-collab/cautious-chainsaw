#!/usr/bin/env python3
"""Turns the PNG files of tools/bt/tutorial_shots.mjs into the JPEG figures of the tutorial (docs/battle-theatre/app/docs/tutorial-shots/) and writes shots.json there.
   python3 tools/bt/tutorial_shots_pack.py <folder with the PNGs and shots.json> [--quality 80]
Each picture needs an entry in the CAPTIONS table below (a short visible caption): a picture without one is refused, so that no figure is used that nobody described.
The alt text of every figure is the text of its image line in TUTORIAL.md (checked by tools/accept/tutorial_pdf_check.py); it is written after looking at the picture.
The JPEG files carry no metadata (no EXIF, no comment)."""
import json, os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(REPO, 'docs/battle-theatre/app/docs/tutorial-shots')
CAPTIONS = {}
try:
    CAPTIONS = json.load(open(os.path.join(HERE, 'tutorial_shots_captions.json'), encoding='utf8'))
except FileNotFoundError:
    pass


def main(src, quality=80):
    meta = json.load(open(os.path.join(src, 'shots.json'), encoding='utf8')); os.makedirs(OUT, exist_ok=True); out = []
    for s in meta['shots']:
        cap = CAPTIONS.get(s['name'])
        if not cap:
            raise SystemExit('no caption for the picture %r in tools/bt/tutorial_shots_captions.json' % s['name'])
        im = Image.open(os.path.join(src, s['file'])).convert('RGB'); name = s['file'].rsplit('.', 1)[0] + '.jpg'
        im.save(os.path.join(OUT, name), 'JPEG', quality=quality, optimize=False, progressive=False, subsampling=0)
        out.append({'file': name, 'name': s['name'], 'caption': cap, 'size': list(im.size)})
    json.dump({'viewport': meta['viewport'], 'shots': out}, open(os.path.join(OUT, 'shots.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    print(len(out), 'figures written to', OUT)


if __name__ == '__main__':
    q = int(sys.argv[sys.argv.index('--quality') + 1]) if '--quality' in sys.argv else 80
    main(sys.argv[1], q)
