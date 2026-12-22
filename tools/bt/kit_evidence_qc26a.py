"""QC-26 mechanical rules of the kit evidence checker, part A (the evidence image, the locator of a note, the end of a volume, the figures a quote prints beside a kind), hooked in kit_evidence_check.py beside
kit_evidence_qc25b.py under --strict.

QC 26 read 300 lines independently (two readers) and confirmed 25 of the main sample (8.3%), 15 of the 150 lines that the QC-24/25 fix lanes had changed (10.0%) and 5 of the 60 image-read lines (8.3%); target 2%.
The second reader's population probes (qc26/second/s4.families.json) found four families that no earlier rule saw. Part A made them four rules, all ERROR and in RULE_CODES, so that a line can carry a
reasoned waiver (DEC-QC26A-CROPS, -LEAFNOTES, -BIGELOW, -KINDFIGURES):

    CROP_TOKEN_MISSING          an image_read line whose stored crop does not show the corrected token: the checker compared the hash and the render of the crop (both valid for a crop of another row) and could not
                                see that the crop shows the row above or below the quote (10 of the 240 image-read lines held the row of the neighbour). The crop is read by the second engine (tesseract, psm 6, 7 and 4; the
                                words are kept by the sha256 of the crop in qc26/CROPTOKENS.json, so the rule needs no engine at check time for a crop that is in the table); 0.5 of the words of printed_reading (three letters or more)
                                must be among the words (equal, or 0.8 alike for a word without a figure), and when the share is under 0.7 every printed side of the line's `changes` must be there too
                                (the crop of a neighbour row held 0.0 to 0.45 of the words, a crop of the row itself 0.5 and more)
    NOTE_LEAF_LOCATOR           a note, value note or detail that locates a passage by 'leaf N' (the 'leaf 523 of the item' of eleven Bates lines was the number of an entry of the volume's page index, 1 to 9 leaves
                                from the leaf, and no source prints it): cite the printed page; a sentence that names the held PDF or a scan ('the PDF of ..., leaf 975, printed page 418') is not read
    SOURCE_BEYOND_VOLUME_END    a line whose quote or anchor lies beyond the end of the volume that its source id names: the archive item finalreportonba00chatgoog binds Bigelow's The Campaign of Chancellorsville after New
                                York at Gettysburg vol. 2 and the index assigned every later offset to that volume's last section and page 933 (four lines). A volume of the index with a `range` ends where its work ends; one
                                without ends 12,000 characters after its last running head (four pages)
    VALUE_DATUM_NOT_CARRIED     a casualties line whose quote prints a figure beside a kind word (killed, wounded, missing, captured, prisoners: '4 Missing', 'Killed 16', 'Killed and died of wounds, 3 officers and 50 men')
                                while the value carries no figure at all for that kind (the kind is {} and no combined entry covers it): the figure is carried, or the line says in a waiver why the quote's figure is another
                                line's (a quote that lists several batteries). A note that mentions the figure does not carry it (us-3c-2d:0140 said 'only the total is entered' of a legible 4 missing)

The measure on the 26 groups at the QC-26 snapshot, the reading of every hit, the fixes and the waivers are in QC-SWEEP-4-LOG.md ('QC-26 fixes, part A') and qc26/APPLIED-PART-A.md.
"""
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_qc24c as Q24C

CODES = ('CROP_TOKEN_MISSING', 'NOTE_LEAF_LOCATOR', 'SOURCE_BEYOND_VOLUME_END', 'VALUE_DATUM_NOT_CARRIED')
LINE_CODES = CODES
GROUP_CODES = ()

QC26 = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'qc26')
CROP_TABLE = os.path.join(QC26, 'CROPTOKENS.json')
BEYOND_CHARS = 12000          # a volume without a stated range ends this far after its last running head
_STATE = {}


def reset():
    _STATE.clear()


# ---------------------------------------------------------------------------------------------------------------------------------- CROP_TOKEN_MISSING
_CONF = str.maketrans({'s': '5', 'o': '0', 'l': '1', 'i': '1', 'g': '6', 'b': '8', 'z': '2', 't': '7'})


def _norm(t):
    """a word of a crop or of a reading without its punctuation; a word with a figure is read with the engine's usual confusions (S for 5, l for 1, G for 6) put right on both sides"""
    t = re.sub(r'[^a-z0-9]', '', (t or '').lower())
    return t.translate(_CONF) if re.search(r'\d', t) else t


def _norm_plain(t):
    return re.sub(r'[^a-z0-9]', '', (t or '').lower())


def crop_table():
    if 'crops' not in _STATE:
        try:
            with open(CROP_TABLE, encoding='utf-8') as f:
                _STATE['crops'] = json.load(f).get('crops', {})
        except (OSError, ValueError):
            _STATE['crops'] = {}
    return _STATE['crops']


def read_crop(path):
    """the words of a crop, read by the second engine at three page-segmentation modes; None when the engine is not installed"""
    words = set()
    try:
        for psm in ('6', '7', '4'):
            p = subprocess.run(['tesseract', path, 'stdout', '--psm', psm], capture_output=True, text=True, timeout=90, env=dict(os.environ, OMP_THREAD_LIMIT='1'))
            words |= set(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.\-]*", p.stdout))
    except (OSError, subprocess.SubprocessError):
        return None
    return sorted(words)


def crop_words(ir):
    """(words or None, sha) of the crop that the image_read block names; the table first, then the engine"""
    crop = (ir or {}).get('crop') or {}
    f, sha = crop.get('file'), crop.get('sha256')
    if not (isinstance(f, str) and isinstance(sha, str)):
        return None, None
    tab = crop_table()
    if sha in tab:
        return tab[sha], sha
    p = os.path.join(K.ROOT, f)
    if not os.path.exists(p) or K.sha256_file(p) != sha:
        return None, sha                                     # IMAGE_READ says it
    got = read_crop(p)
    if got is not None:
        tab[sha] = got
    return got, sha


def token_in_words(tok, words):
    t = _norm(tok)
    if not t:
        return True
    nw = {_norm(w) for w in words}
    if t in nw:
        return True
    if re.search(r'\d', _norm_plain(tok)):
        return False                                           # a figure or an ordinal is read exactly: 125th is not 126th
    if len(t) >= 4:
        return any(difflib.SequenceMatcher(None, t, w).ratio() >= 0.8 for w in nw if w)
    return any(w and t in w and len(w) <= len(t) + 2 for w in nw)


def crop_findings(o):
    ir = o.get('image_read')
    if not isinstance(ir, dict):
        return []
    words, sha = crop_words(ir)
    if words is None:
        return []
    out = []
    miss = []
    for c in ir.get('changes') or []:
        if isinstance(c, dict) and isinstance(c.get('printed'), str):
            for tk in c['printed'].split():
                if not token_in_words(tk, words):
                    miss.append(tk)
    pt = [w for w in re.findall(r'[A-Za-z0-9]+', ir.get('printed_reading') or '') if len(w) >= 3]
    cov = (sum(1 for w in pt if token_in_words(w, words)) / len(pt)) if pt else 1.0
    if cov >= 0.5 and miss and cov < 0.7:
        out.append(('CROP_TOKEN_MISSING', 'the stored crop (%s) does not show the corrected token %s: the second engine reads %s in it; re-crop to the located row of the line\'s own quote at 300 dpi' %
                    ((ir.get('crop') or {}).get('file', '?').split('/')[-1], ', '.join(repr(m) for m in miss[:4]), ', '.join(words[:10]) or 'nothing')))
    elif cov < 0.5:
        out.append(('CROP_TOKEN_MISSING', 'the stored crop (%s) shows %d%% of the words of printed_reading: it is the crop of another row; re-crop to the located row of the line\'s own quote at 300 dpi' %
                    ((ir.get('crop') or {}).get('file', '?').split('/')[-1], int(cov * 100))))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- NOTE_LEAF_LOCATOR
LEAF = re.compile(r'\bleaf\s+(?:no\.?\s*)?\d+\b(?:\s+of\s+the\s+item)?', re.I)
HELD = re.compile(r'(?i)\bpdf\b|\bscan\b|held volume|held scan|archive item')


def _note_strings(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(('note', o['note']))
    if isinstance(o.get('distinct_basis'), str):
        out.append(('distinct_basis', o['distinct_basis']))
    if isinstance(o.get('value'), dict):
        out += Q24C._value_notes(o['value'])
    return out


def leaf_findings(o):
    out = []
    for path, t in _note_strings(o):
        for m in LEAF.finditer(t):
            s = max(t.rfind('.', 0, m.start()), t.rfind(';', 0, m.start())) + 1
            e = t.find('. ', m.end())
            sent = t[s:(len(t) if e < 0 else e)]
            if HELD.search(sent):
                continue
            out.append(('NOTE_LEAF_LOCATOR', '%s locates a passage by "%s": a leaf number is not printed in the book (the "leaf N of the item" of the Bates lines was the number of an entry of the volume\'s page index); cite the printed page (DEC-QC26A-LEAFNOTES)' % (path, m.group(0))))
            break
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- SOURCE_BEYOND_VOLUME_END
def beyond_findings(o, src):
    if src is None or getattr(src, 'kind', None) != 'statevol' or getattr(src, 'V', None) is None:
        return []
    V = src.V
    lo, hi = getattr(V, 'range', (0, len(V.text)))
    rng_stated = tuple(V.vrec.get('range') or ()) != ()
    anchors = V.vrec.get('anchors') or []
    last = anchors[-1][0] if anchors else None
    offs = [('quote', o.get('offset'))] + [('anchor', a.get('offset')) for a in (o.get('anchor') or []) if isinstance(a, dict)]
    out = []
    for what, off in offs:
        if not isinstance(off, int):
            continue
        if off < lo or off >= hi:
            out.append(('SOURCE_BEYOND_VOLUME_END', 'the %s lies at offset %d, outside the work that %s names (offsets %d to %d of the archive item): the item binds another work there; cite that work by its own source id' % (what, off, o.get('source_id'), lo, hi)))
            break
        if not rng_stated and last is not None and off > last + BEYOND_CHARS:
            out.append(('SOURCE_BEYOND_VOLUME_END', 'the %s lies at offset %d, more than %d characters after the last running head of %s (offset %d, p. %s): the volume ends there or the item binds another work' % (what, off, BEYOND_CHARS, o.get('source_id'), last, anchors[-1][1])))
            break
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- VALUE_DATUM_NOT_CARRIED
_KINDS = r'(killed|wounded|missing|captured|prisoners|died of wounds)'
_NUM = r'(\d[\d,]*)'
_KIND_OF = {'killed': 'killed', 'died of wounds': 'killed', 'wounded': 'wounded', 'missing': 'missing', 'captured': 'missing', 'prisoners': 'missing'}
_CHAIN = re.compile(r'(?i)\b' + _KINDS + r'\s*(?:,|and|,\s*and|or)\s*' + _KINDS + r'(?:\s*(?:,|and|,\s*and|or)\s*' + _KINDS + r')?')


def _numbers(x, out=None):
    out = set() if out is None else out
    if isinstance(x, dict):
        for y in x.values():
            _numbers(y, out)
    elif isinstance(x, list):
        for y in x:
            _numbers(y, out)
    elif isinstance(x, int) and not isinstance(x, bool):
        out.add(x)
    return out


def kind_figures(q):
    """[(figure, kind)] of the figures that the quote prints beside a kind word, in the commoner form of the quote ('3 killed, 42 wounded' or 'Killed 16, Wounded 86' or 'Killed, 3 officers and 50 men');
    a run of kind words before one figure ('in killed, wounded, and missing, 162') is a combined statement and gives none"""
    q = re.sub(r'\s+', ' ', q or '')
    q = re.sub(r'(?i)\bkilled and (?:mortally wounded|died of wounds)', 'killed', q)
    q = _CHAIN.sub('COMBINED', q)
    before, after = [], []
    for m in re.finditer(_NUM + r'\s+(?:(?:commissioned |non-commissioned |enlisted )?(?:officers?|men|privates))?\s*(?:and\s+\d[\d,]*\s+(?:officers?|men|enlisted men|privates)\s+)?' + _KINDS + r'\b', q, re.I):
        before.append((int(m.group(1).replace(',', '')), _KIND_OF[m.group(2).lower()]))
    for m in re.finditer(r'\b' + _KINDS + r'[:,;.]?\s+' + _NUM + r'(?!\s*(?:officers|men\b|enlisted|horses))', q, re.I):
        after.append((int(m.group(2).replace(',', '')), _KIND_OF[m.group(1).lower()]))
    for m in re.finditer(r'\b' + _KINDS + r'[^.;\d]{0,25}?' + _NUM + r'\s+(?:commissioned\s+)?officers?(?:\s+and\s+' + _NUM + r'\s+(?:men|enlisted men|privates))?', q, re.I):
        after.append((int(m.group(2).replace(',', '')), _KIND_OF[m.group(1).lower()]))
        if m.group(3):
            after.append((int(m.group(3).replace(',', '')), _KIND_OF[m.group(1).lower()]))
    return before if len(before) >= len(after) else after


def datum_findings(o):
    if o.get('field') != 'casualties' or not isinstance(o.get('value'), dict):
        return []
    v = o['value']
    if o.get('basis') in ('casualty_return', 'corrected_return') or v.get('row') or o.get('quote_mode') == 'image_row':
        return []
    out = []
    comb = set()
    for c in v.get('combined') or []:
        if isinstance(c, dict):
            comb |= set(c.get('kinds') or [])
    miss = []
    for n, kind in kind_figures(o.get('quote') or ''):
        if kind in comb or _numbers(v.get(kind)):
            continue
        miss.append((n, kind))
    if miss:
        out.append(('VALUE_DATUM_NOT_CARRIED', 'the quote prints %s but value.%s carries no figure: enter it (killed / wounded / missing with officers, enlisted or total), or say in a waiver why the quote\'s figure is not this line\'s (DEC-QC26A-KINDFIGURES)' %
                    (', '.join('%d %s' % (n, k) for n, k in miss[:4]), miss[0][1])))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the line
def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    out += crop_findings(o)
    out += leaf_findings(o)
    out += beyond_findings(o, src)
    out += datum_findings(o)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the table of crop words
def build_table(evdir=None, quiet=False):
    """read every stored crop of every image_read line of the 26 groups and write qc26/CROPTOKENS.json {crops: {sha256: [words]}}"""
    evdir = evdir or K.EV
    tab = {}
    for fn in sorted(os.listdir(evdir)):
        if not fn.endswith('.jsonl') or fn.startswith('examples'):
            continue
        with open(os.path.join(evdir, fn), encoding='utf-8') as f:
            for l in f:
                if not l.strip():
                    continue
                o = json.loads(l)
                ir = o.get('image_read')
                if isinstance(ir, dict):
                    crop = ir.get('crop') or {}
                    p = os.path.join(K.ROOT, crop.get('file', ''))
                    if os.path.exists(p) and crop.get('sha256') not in tab:
                        w = read_crop(p)
                        if w is None:
                            raise SystemExit('tesseract is not installed')
                        tab[crop['sha256']] = w
    os.makedirs(QC26, exist_ok=True)
    with open(CROP_TABLE, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'_doc': 'The words that the second engine (tesseract 5, psm 6, 7 and 4) reads in each stored crop of an image_read line, by the sha256 of the crop (tools/bt/kit_evidence_qc26a.py --crops; rule CROP_TOKEN_MISSING).', 'crops': tab}, f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write('\n')
    if not quiet:
        print('wrote', CROP_TABLE, len(tab), 'crops')
    return tab


if __name__ == '__main__':
    if '--crops' in sys.argv[1:]:
        build_table()
    else:
        print(__doc__)
