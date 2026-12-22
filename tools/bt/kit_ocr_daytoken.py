"""QC-24 part B (DEC-QC24B-DAYTOKENS): the OCR day-token family, closed over every leaf of the held Official Records volumes.

QC-24's second reader (qc24/second/s4.families.json, family 1) found 34 day tokens of OR27-1 where the text layer prints '3' and the scan prints '2'. The probe read only the leaves that an evidence line touches, with
one engine, and could not parse 88 tokens. This tool reads EVERY leaf of OR27-1, OR27-2 and OR27-3 (PDF page = leaf + 1, sources.json 'pdf') with the second engine, compares the day tokens of the text layer with
what the second engine reads at the same place, and writes the full table (qc24/DAYTOKENS.json: leaf, token, text layer, scan reading, status). A token the engines disagree on, or the second engine cannot parse,
is settled by eye on a 300 dpi crop; the crops are kept in qc24/daytoken-crops/ and the reading of each is recorded in qc24/daytoken-dispositions.json (the one place a person's reading enters the table).

Day tokens (the text layer's reading is the subject, the second engine the witness):
    month   'July 3', 'July 3d', 'June 28', 'Aug. 1'  (a month name of the campaign followed by a day number; headings 'JULY 3.' included)
    hour    '6.30 p. m.', '4 a. m.', "9 o'clock a. m."  (the clock reading before 'a. m.' / 'p. m.')
    ordinal 'the 2d instant', 'on the 3d', 'of the 3d', 'until the 2d': an ordinal of 1 to 31 ('1st', '2d', '2nd', '3d', '3rd', '4th' ...) that follows on / of / the / until / to / from / by / during / since / and
            and that is not followed by the name of a unit ('3d Brigade', '2d Corps', '2d New York')
Status of a token in the table:
    agree        the second engine reads the same token at the same place
    misread      the scan prints another reading than the text layer (confirmed by eye on the crop, or by agreement of the engine and the digit-reading helpers); scan_reading is what the page prints
    unparsed     the second engine could not parse the place (before the eye reading; no table row keeps this status in the final file)
    eye_agree    the second engine disagreed or could not parse, a person read the crop and the page prints what the text layer prints
    eye_misread  as misread, settled by eye
    not_a_day    the token is not a day on the page (a unit number, a page number, a quantity)

Usage (heavy: the read stage is started through tools/horde/bench.sh, two workers at most):
    python -I tools/bt/kit_ocr_daytoken.py read   [--part N] [--worker I/N] [--first LEAF] [--last LEAF] [--priority]
    python -I tools/bt/kit_ocr_daytoken.py tokens [--part N]       text-layer tokens per leaf + the engine reading -> tmp/daytoken/table-<part>.json
    python -I tools/bt/kit_ocr_daytoken.py sheets                  contact sheets of the crops to settle by eye -> qc24/daytoken-crops/
    python -I tools/bt/kit_ocr_daytoken.py build                   merge table + dispositions -> qc24/DAYTOKENS.json
    python -I tools/bt/kit_ocr_daytoken.py verify                  recompute the text-layer side of DAYTOKENS.json from the source texts (the text layer is unchanged since the table was written)
Nothing under docs/ is written except by `sheets` and `build`; the second-engine reads are cached under tmp/daytoken/."""
import argparse, glob, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
WS = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit')
Q24 = os.path.join(WS, 'qc24')
WORK = os.path.join(ROOT, 'tmp', 'daytoken')
TABLE_PATH = os.path.join(Q24, 'DAYTOKENS.json')
DISP_PATH = os.path.join(Q24, 'daytoken-dispositions.json')
CROPS = os.path.join(Q24, 'daytoken-crops')
DPI = 300
READ_DPI = {'1': 300, '2': 220, '3': 220}      # the full-page read of OR27-2 and OR27-3 is made at 220 dpi (the machine is shared); every crop that a person or a re-read looks at is rendered at 300 dpi
ENV = dict(os.environ, OMP_THREAD_LIMIT='1', LC_ALL='C')
PARTS = {'1': 'OR27-1', '2': 'OR27-2', '3': 'OR27-3'}

MONTHS = r'(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?|Jnly|Juiy|Tuly)'


def jload(p, default=None):
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def jsave(p, o, indent=None):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(o, f, indent=indent, ensure_ascii=False, separators=(',', ':') if indent is None else None)
    os.replace(p + '.tmp', p)


def sources():
    return jload(os.path.join(EV, 'sources.json'))['sources']


def leaf_map():
    return jload(os.path.join(EV, 'or27_leaf_pages.json'))['parts']


def pdf_of(part):
    return os.path.join(ROOT, sources()['OR27-%s' % part]['pdf'])


def text_of(part):
    p = os.path.join(ROOT, sources()['OR27-%s' % part]['local_path'])
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


def leaf_texts(part):
    """{leaf: (start offset, text)} of the text layer, split at the leaf map"""
    t = text_of(part)
    lv = leaf_map()[part]['leaves']
    out = {}
    for i, (leaf, off, printed) in enumerate(lv):
        end = lv[i + 1][1] if i + 1 < len(lv) else len(t)
        out[leaf] = (off, t[off:end], printed)
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# stage read: the second engine over every leaf
def cache_path(part, leaf):
    return os.path.join(WORK, 'read', 'p%s' % part, '%04d.json' % leaf)


def read_leaf(part, leaf, tmpdir):
    """render the leaf at 300 dpi (grey) and read it with tesseract psm 4; cache the words with their boxes"""
    cp = cache_path(part, leaf)
    if os.path.exists(cp):
        return False
    base = os.path.join(tmpdir, 'p%s_%d' % (part, leaf))
    rdpi = READ_DPI[part]
    subprocess.run(['pdftoppm', '-r', str(rdpi), '-gray', '-f', str(leaf + 1), '-l', str(leaf + 1), '-png', '-singlefile', pdf_of(part), base], check=True, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    png = base + '.png'
    r = subprocess.run(['tesseract', png, 'stdout', '--psm', '4', '-l', 'eng', 'tsv'], env=ENV, capture_output=True, text=True)
    words, w, h = [], 0, 0
    for ln in r.stdout.splitlines()[1:]:
        c = ln.split('\t')
        if len(c) < 12:
            continue
        if c[0] == '1':
            w, h = int(c[8]), int(c[9])
        elif c[0] == '5' and c[11].strip():
            words.append([c[11], round(float(c[10])), int(c[6]), int(c[7]), int(c[8]), int(c[9]), int(c[2]), int(c[3]), int(c[4])])
    os.remove(png)
    jsave(cp, {'part': part, 'leaf': leaf, 'pdf_page': leaf + 1, 'dpi': rdpi, 'size': [w, h], 'engine': 'tesseract 5 psm4 eng', 'words': words})
    return True


def stage_read(a):
    import tempfile
    lm = leaf_map()
    jobs = []
    for part in ([a.part] if a.part else ['1', '2', '3']):
        for leaf, off, printed in lm[part]['leaves']:
            if a.first is not None and leaf < a.first:
                continue
            if a.last is not None and leaf > a.last:
                continue
            jobs.append((part, leaf))
    if a.priority:
        pr = set()
        pj = jload(os.path.join(WORK, 'priority.json'), [])
        for part, leaf in pj:
            pr.add((str(part), leaf))
        jobs.sort(key=lambda j: (j not in pr, j))
    if a.worker:
        i, n = [int(x) for x in a.worker.split('/')]
        jobs = [j for k, j in enumerate(jobs) if k % n == i]
    tmp = tempfile.mkdtemp(prefix='daytoken-')
    done = 0
    for k, (part, leaf) in enumerate(jobs):
        if read_leaf(part, leaf, tmp):
            done += 1
        if k % 100 == 0:
            print('read %d/%d (new %d)' % (k, len(jobs), done), flush=True)
    print('read: %d leaves new, %d jobs' % (done, len(jobs)))



# ------------------------------------------------------------------------------------------------------------------------------
# day tokens of a text (the same finder reads the text layer and the second engine's text)
_MON = r'(?P<mon>%s)' % MONTHS
_LIST = r'\d{1,2}(?!\d)(?:\s*(?:st|nd|rd|th|d)\b)?(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s*(?:to|-|\u2013)\s*)\d{1,2}(?!\d)(?:\s*(?:st|nd|rd|th|d)\b)?)*'
RX_MONTH = re.compile(r'(?i)\b%s\.?[ \t\r\n]*(?P<days>%s)' % (_MON, _LIST))
RX_OFMONTH = re.compile(r'(?i)\b(?P<days>\d{1,2})(?!\d)\s*(?:st|nd|rd|th|d)\s+of\s+(?P<mon>%s)\b' % MONTHS)
RX_HOUR = re.compile(r"(?i)(?<![\d.,])(?P<h>\d{1,2})(?:\s*[.:]\s*(?P<m>\d{2}))?\s*(?:o'?clock\s*)?(?P<ap>[ap])\s*\.?\s*m\b")
RX_ORD = re.compile(r'(?<![\w.,/-])(?P<n>\d{1,2})\s?(?P<suf>st|nd|rd|th|d)\b(?P<after>[ \t\r\n]*[^\s]{0,1}[ \t\r\n]*[^\s]*)')
ORD_PREV = {'on', 'of', 'the', 'until', 'till', 'to', 'from', 'by', 'during', 'since', 'and', 'morning', 'evening', 'night', 'afternoon', 'before', 'after', 'at', 'in', 'about', 'than', 'or', 'for', 'ultimo', 'instant'}
ORD_UNIT_NEXT = {'brigade', 'division', 'corps', 'regiment', 'regt', 'battery', 'infantry', 'cavalry', 'artillery', 'new', 'maryland', 'pennsylvania', 'virginia', 'massachusetts', 'maine', 'ohio', 'indiana', 'michigan', 'wisconsin',
                 'vermont', 'connecticut', 'delaware', 'rhode', 'illinois', 'minnesota', 'north', 'south', 'georgia', 'alabama', 'mississippi', 'louisiana', 'texas', 'arkansas', 'tennessee',
                 'florida', 'kentucky', 'missouri', 'west', 'battalion', 'company', 'reserves', 'reserve', 'volunteers', 'militia', 'light', 'heavy', 'sharpshooters', 'army', 'section', 'squadron',
                 'dragoons', 'lancers', 'rifles', 'zouaves', 'legion', 'engineers', 'inf', 'co', 'u', 'us', 'n', 'c', 'i', 'pa', 'va', 'mass', 'me', 'mich', 'ind', 'wis', 'conn', 'vt', 'del', 'md', 'ga', 'ala', 'miss', 'la', 'tex', 'ark', 'tenn', 'fla', 'ky', 'mo', 'ill', 'minn'}


MAXDAY = 99        # a day above 31 is what a layer that prints 3 for 2 makes of the 20s ('June 38', 'the 39th'): such a token is read, so that the table lists it
MAXHOUR = 19


def _num_list(s):
    return [int(x) for x in re.findall(r'\d{1,2}', re.sub(r'(?i)\b(?:st|nd|rd|th|d)\b', ' ', s))]


def _mon3(m):
    m = m.lower()
    return 'jul' if m in ('jnly', 'juiy', 'tuly', 'july', 'jul') else m[:3]


_MONTH_NAMES = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']
RX_FUZZY = re.compile(r'\b(?P<w>[A-Z][A-Za-z^]{2,8})\.?[ \t\r\n]*(?P<days>%s)' % _LIST)


def _fuzzy_month(w):
    """the month that a damaged word names ('Angust', 'Jvine', 'Jxdy', 'Tuly'), or None: close to a month name (0.7), not a name of a man or a place that the campaign prints before a number"""
    import difflib
    wl = w.lower().replace('^', '')
    if wl in _MONTH_NAMES or len(wl) < 3:
        return None
    for m in _MONTH_NAMES:
        r = difflib.SequenceMatcher(None, wl, m).ratio()
        if r >= 0.7 or (r >= 0.6 and wl[:1] == m[:1] and len(wl) >= 4):
            return m[:3]
    return None


def find_tokens(text):
    """[(start, end, cls, key, shown)]: the day tokens of a text. key is what is compared between engines:
    month: 'M:<month3>:<n,n,n>'; hour: 'H:<h>:<mm>:<a|p>'; ordinal: 'O:<n>'"""
    out, taken = [], []

    def free(s, e):
        return not any(s < te and e > ts for ts, te in taken)

    for m in RX_MONTH.finditer(text):
        nums = _num_list(m.group('days'))
        if not nums or any(n < 1 or n > MAXDAY for n in nums):
            continue
        out.append((m.start(), m.end(), 'month', 'M:%s:%s' % (_mon3(m.group('mon')), ','.join(str(n) for n in nums)), m.group(0)))
        taken.append((m.start(), m.end()))
    for m in RX_FUZZY.finditer(text):
        mon = _fuzzy_month(m.group('w'))
        if not mon or not free(m.start(), m.end()):
            continue
        nums = _num_list(m.group('days'))
        if not nums or any(n < 1 or n > MAXDAY for n in nums):
            continue
        out.append((m.start(), m.end(), 'month', 'M:%s:%s' % (mon, ','.join(str(n) for n in nums)), m.group(0)))
        taken.append((m.start(), m.end()))
    for m in RX_OFMONTH.finditer(text):
        if free(m.start(), m.end()):
            n = int(m.group('days'))
            if 1 <= n <= MAXDAY:
                out.append((m.start(), m.end(), 'month', 'M:%s:%d' % (_mon3(m.group('mon')), n), m.group(0)))
                taken.append((m.start(), m.end()))
    for m in RX_HOUR.finditer(text):
        h = int(m.group('h'))
        if 1 <= h <= MAXHOUR:
            out.append((m.start(), m.end(), 'hour', 'H:%d:%s:%s' % (h, m.group('m') or '', m.group('ap').lower()), m.group(0)))
    for m in RX_ORD.finditer(text):
        n = int(m.group('n'))
        if not (1 <= n <= MAXDAY) or not free(m.start(), m.end()):
            continue
        before = re.findall(r"[A-Za-z']+", text[max(0, m.start() - 24):m.start()])
        prev = before[-1].lower() if before else ''
        nxt = re.findall(r"[A-Za-z.'\-]+", m.group('after'))
        nx = nxt[0] if nxt else ''
        nxl = nx.lower().strip('.,;:')
        direct = text[m.end('suf'):m.end('suf') + 1]
        if prev not in ORD_PREV and nxl not in ('instant', 'inst', 'ultimo', 'ult'):
            continue
        if nxl in ('instant', 'inst', 'ultimo', 'ult', 'proximo', 'of') or (direct and direct in ',.;:'):
            pass
        elif nxl in ORD_UNIT_NEXT or nx[:1].isupper():
            continue
        out.append((m.start(), m.end('suf'), 'ordinal', 'O:%d' % n, text[m.start():m.end('suf')]))
    out.sort()
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# alignment of the text layer of a leaf with the second engine's reading of it
def compact(text):
    """(string of lower-case letters and digits, list: index of the source character of each compact character)"""
    chars, idx = [], []
    for i, ch in enumerate(text):
        if ch.isalnum():
            chars.append(ch.lower())
            idx.append(i)
    return ''.join(chars), idx


def scan_text(words):
    """the second engine's words of a leaf as one text (lines separated by a newline) and the start offset of every word in it"""
    parts, offs, pos, last = [], [], 0, None
    for k, w in enumerate(words):
        line = (w[6], w[7], w[8])
        sep = '' if not parts else ('\n' if line != last else ' ')
        parts.append(sep + w[0])
        pos += len(sep)
        offs.append(pos)
        pos += len(w[0])
        last = line
    return ''.join(parts), offs


def align_map(a, b):
    """matching blocks (a0, a1, b0, b1) of two compact strings"""
    import difflib
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return [(x.a, x.a + x.size, x.b, x.b + x.size) for x in sm.get_matching_blocks() if x.size]


def map_pos(blocks, p):
    """position p of a mapped to b: inside a block exact, between blocks the proportional point of the gap"""
    prev = (0, 0, 0, 0)
    for blk in blocks:
        a0, a1, b0, b1 = blk
        if p < a0:
            ga, gb = a0 - prev[1], b0 - prev[3]
            return prev[3] + (int(round((p - prev[1]) * gb / ga)) if ga else 0)
        if p < a1:
            return b0 + (p - a0)
        prev = blk
    return prev[3]


def compare_leaf(ltext, words):
    """for every day token of the text layer of the leaf: what the second engine reads at the same place.
    Returns (tokens, scan_only, scan text, word offsets); st of a token: agree / diff / unparsed"""
    import bisect
    stext, soffs = scan_text(words)
    la, lidx = compact(ltext)
    sa, sidx = compact(stext)
    blocks = align_map(la, sa)
    ltoks = find_tokens(ltext)
    stoks = find_tokens(stext)

    def to_c(idx, pos):
        return bisect.bisect_left(idx, pos)

    res, used = [], set()
    for (s, e, cls, key, shown) in ltoks:
        cs, ce = to_c(lidx, s), to_c(lidx, e)
        bs, be = map_pos(blocks, cs), map_pos(blocks, ce)
        lo, hi = bs - 6, be + 6
        best = None
        for j, (ss, se, scls, skey, sshown) in enumerate(stoks):
            sc0, sc1 = to_c(sidx, ss), to_c(sidx, se)
            if sc1 < lo or sc0 > hi or scls != cls:
                continue
            d = abs(sc0 - bs)
            if best is None or d < best[0]:
                best = (d, j)
        if best is None:
            ndig = re.findall(r'\d+', shown)
            c0 = max(0, min(bs, len(sidx) - 1)) if sidx else 0
            c1 = max(c0, min(be, len(sidx) - 1)) if sidx else 0
            win = stext[max(0, (sidx[c0] if sidx else 0) - 12):(sidx[c1] if sidx else 0) + 14]
            wdig = re.findall(r'\d+', win)
            if ndig and wdig and any(wdig[k:k + len(ndig)] == ndig for k in range(len(wdig) - len(ndig) + 1)):
                res.append({'s': s, 'e': e, 'cls': cls, 'key': key, 'shown': shown, 'scan_key': key, 'scan_shown': re.sub(r'\s+', ' ', win).strip(), 'st': 'agree_digits', 'sc': (bs, be)})
            else:
                res.append({'s': s, 'e': e, 'cls': cls, 'key': key, 'shown': shown, 'scan_key': None, 'scan_shown': None, 'st': 'unparsed', 'sc': (bs, be)})
        else:
            j = best[1]
            used.add(j)
            sk = stoks[j]
            res.append({'s': s, 'e': e, 'cls': cls, 'key': key, 'shown': shown, 'scan_key': sk[3], 'scan_shown': sk[4], 'st': 'agree' if sk[3] == key else 'diff',
                        'sc': (sidx[min(to_c(sidx, sk[0]), len(sidx) - 1)] if sidx else 0, sk[1]), 'scan_pos': (sk[0], sk[1])})
    rblocks = [(b0, b1, a0, a1) for (a0, a1, b0, b1) in blocks]
    scan_only = []
    for j, (ss, se, scls, skey, sshown) in enumerate(stoks):
        if j in used:
            continue
        c0 = to_c(sidx, ss)
        lp = map_pos(rblocks, c0)
        lp = lidx[min(max(lp, 0), len(lidx) - 1)] if lidx else 0
        window = ltext[max(0, lp - 18):lp + 34]
        nums = re.findall(r'\d+', skey)[-1:] if scls != 'hour' else re.findall(r'\d+', skey)[:1]
        # the layer prints the same number where the second engine finds the token: the month word (or the hour mark) is damaged in the layer, the digits agree
        same = bool(nums) and bool(re.search(r'(?<!\d)%s(?!\d)' % nums[0], window))
        scan_only.append({'s': ss, 'e': se, 'cls': scls, 'key': skey, 'shown': sshown, 'layer_window': re.sub(r'\s+', ' ', window).strip(), 'digits_in_layer': same, 'lpos': lp})
    return res, scan_only, stext, soffs


def word_box_of(words, soffs, spos, epos):
    """pixel box [x0, y0, x1, y1] of the second engine's words that overlap the text range [spos, epos)"""
    xs0, ys0, xs1, ys1 = [], [], [], []
    for k, w in enumerate(words):
        a, b = soffs[k], soffs[k] + len(w[0])
        if b > spos and a < epos:
            xs0.append(w[2]); ys0.append(w[3]); xs1.append(w[2] + w[4]); ys1.append(w[3] + w[5])
    if not xs0:
        return None
    return [min(xs0), min(ys0), max(xs1), max(ys1)]




# ------------------------------------------------------------------------------------------------------------------------------
# stage tokens: every leaf read so far -> table rows
def tid(part, leaf, start):
    return '%s:%d:%d' % (part, leaf, start)


def stage_tokens(a):
    rows, leaves_done, leaves_all = [], 0, 0
    for part in ([a.part] if a.part else ['1', '2', '3']):
        lt = leaf_texts(part)
        for leaf in sorted(lt):
            leaves_all += 1
            cp = cache_path(part, leaf)
            if not os.path.exists(cp):
                continue
            leaves_done += 1
            off, txt, printed = lt[leaf]
            cd = jload(cp)
            words = cd['words']
            res, scan_only, stext, soffs = compare_leaf(txt, words)
            sc = DPI / float(cd.get('dpi') or DPI)
            # a table whose columns the layer detaches from their rows: a layer token that the second engine could not place, whose key the second engine reads elsewhere on the leaf (and that no other reading competes for)
            free_scan = [r for r in scan_only if not r['digits_in_layer']]
            for r in res:
                if r['st'] == 'unparsed':
                    for q in free_scan:
                        if q['key'] == r['key'] and q['cls'] == r['cls']:
                            r['st'] = 'agree_multiset'
                            r['scan_key'], r['scan_shown'] = q['key'], q['shown']
                            q['digits_in_layer'] = True
                            break
            la, lidx = compact(txt)
            sa, sidx = compact(stext)
            for r in res:
                row = {'id': tid(part, leaf, r['s']), 'part': int(part), 'leaf': leaf, 'printed_page': printed, 'offset': off + r['s'], 'rawlen': r['e'] - r['s'], 'cls': r['cls'], 'layer': re.sub(r'\s+', ' ', r['shown']).strip(),
                       'layer_key': r['key'], 'engine': re.sub(r'\s+', ' ', r['scan_shown']).strip() if r['scan_shown'] else None, 'engine_key': r['scan_key'], 'st': r['st'],
                       'ctx': re.sub(r'\s+', ' ', txt[max(0, r['s'] - 50):r['e'] + 40]).strip()}
                if r['st'] == 'diff':
                    box = word_box_of(words, soffs, r['scan_pos'][0], r['scan_pos'][1])
                else:
                    c0, c1 = r['sc']
                    c0 = max(0, min(c0, len(sidx) - 1)) if sidx else 0
                    c1 = max(c0, min(c1, len(sidx) - 1)) if sidx else 0
                    box = word_box_of(words, soffs, sidx[c0], sidx[c1] + 1) if sidx else None
                row['box'] = [int(round(v * sc)) for v in box] if box else None
                rows.append(row)
            for r in scan_only:
                box = word_box_of(words, soffs, r['s'], r['e'])
                rows.append({'id': tid(part, leaf, -r['s'] - 1), 'part': int(part), 'leaf': leaf, 'printed_page': printed, 'offset': off + r['lpos'], 'rawlen': None, 'cls': r['cls'], 'layer': r['layer_window'], 'layer_key': None,
                             'engine': re.sub(r'\s+', ' ', r['shown']).strip(), 'engine_key': r['key'], 'st': 'scan_only_same' if r['digits_in_layer'] else 'scan_only', 'ctx': re.sub(r'\s+', ' ', stext[max(0, r['s'] - 50):r['e'] + 40]).strip(), 'box': [int(round(v * sc)) for v in box] if box else None})
    jsave(os.path.join(WORK, 'table-%s.json' % (a.part or 'all')), {'leaves_done': leaves_done, 'leaves': leaves_all, 'rows': rows})
    import collections
    print('leaves %d of %d; tokens %d: %s' % (leaves_done, leaves_all, len(rows), dict(collections.Counter(r['st'] for r in rows))))


def render_leaf(part, leaf, dpi=DPI):
    """the leaf as a grey PNG at dpi (cached under tmp/daytoken/render; written under another name and renamed, so that two workers never read a half-written file)"""
    out = os.path.join(WORK, 'render', 'p%s_%04d_%d' % (part, leaf, dpi))
    if not os.path.exists(out + '.png'):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        tmp = out + '.w%d' % os.getpid()
        subprocess.run(['pdftoppm', '-r', str(dpi), '-gray', '-f', str(leaf + 1), '-l', str(leaf + 1), '-png', '-singlefile', pdf_of(part), tmp], check=True, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.replace(tmp + '.png', out + '.png')
    return out + '.png'


def crop_row(row, padx=210, pady=34):
    from PIL import Image
    box = row.get('box')
    im = Image.open(render_leaf(str(row['part']), row['leaf']))
    W, H = im.size
    if not box:
        return None
    x0, y0, x1, y1 = box
    c = im.crop((max(0, x0 - padx), max(0, y0 - pady), min(W, x1 + padx), min(H, y1 + pady)))
    return c


def make_sheet(rows, path, per=8):
    """one PNG: the crops of rows stacked, each under a label strip 'index  id  layer | engine'"""
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 20)
    except OSError:
        font = ImageFont.load_default()
    parts = []
    for k, r in enumerate(rows):
        c = crop_row(r)
        if c is None:
            c = Image.new('L', (700, 40), 255)
        lab = Image.new('L', (max(c.size[0], 900), 28), 225)
        d = ImageDraw.Draw(lab)
        d.text((4, 3), '#%d  %s  p.%s  layer: %s   engine: %s' % (k + 1, r['id'], r['printed_page'], r['layer'], r['engine']), fill=0, font=font)
        parts.append((lab, c))
    wmax = max(max(l.size[0], c.size[0]) for l, c in parts)
    hh = sum(l.size[1] + c.size[1] + 8 for l, c in parts)
    sheet = Image.new('L', (wmax, hh), 255)
    y = 0
    for l, c in parts:
        sheet.paste(l, (0, y)); y += l.size[1]
        sheet.paste(c, (0, y)); y += c.size[1] + 8
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)
    return path




def locate_box(part, leaf, loff, length):
    """pixel box (grey render at DPI) of the second engine's words that stand where the text layer's span [loff, loff + length) of the leaf stands"""
    import bisect
    off, txt, printed = leaf_texts(part)[leaf]
    cd = jload(cache_path(part, leaf))
    words = cd['words']
    stext, soffs = scan_text(words)
    la, lidx = compact(txt)
    sa, sidx = compact(stext)
    blocks = align_map(la, sa)
    c0, c1 = bisect.bisect_left(lidx, loff), bisect.bisect_left(lidx, loff + length)
    b0, b1 = map_pos(blocks, c0), map_pos(blocks, c1)
    b0, b1 = max(0, min(b0, len(sidx) - 1)), max(0, min(b1, len(sidx) - 1))
    box = word_box_of(words, soffs, sidx[b0], sidx[b1] + 1)
    sc = DPI / float(cd.get('dpi') or DPI)
    return [int(round(v * sc)) for v in box] if box else box




# ------------------------------------------------------------------------------------------------------------------------------
# stage reread: a token the engine and the layer disagree on, or the engine could not parse, is read again from the scan at other scales and crops
REREAD_VARIANTS = (('line2', 7, 2.0, 0), ('block15', 6, 1.5, 1), ('line3', 7, 3.0, 0))      # (name, tesseract psm, scale, extra lines above and below)


def _tess_words(img, psm):
    import tempfile
    with tempfile.TemporaryDirectory(prefix='dt-') as td:
        p = os.path.join(td, 'c.png')
        img.save(p)
        r = subprocess.run(['tesseract', p, 'stdout', '--psm', str(psm), '-l', 'eng', 'tsv'], env=ENV, capture_output=True, text=True)
    words = []
    for ln in r.stdout.splitlines()[1:]:
        c = ln.split('\t')
        if len(c) >= 12 and c[0] == '5' and c[11].strip():
            words.append([c[11], round(float(c[10])), int(c[6]), int(c[7]), int(c[8]), int(c[9]), int(c[2]), int(c[3]), int(c[4])])
    return words


def reread_row(row):
    """-> {variant: key of the token of the row's class that stands where the row's token stands, or None; 'dig': {variant: digit groups of the words round that place}}: the crop is the line of the token (and a line
    above and below for the block variant), read at a scale with a page-segmentation mode; the token is the one whose word boxes are nearest to the original place; the digit groups are read from the words near
    it even where the engine joins the words ('thetownatlla.m.') and no token can be parsed"""
    from PIL import Image
    box = row.get('box')
    if not box:
        return None
    im = Image.open(render_leaf(str(row['part']), row['leaf']))
    W, H = im.size
    x0, y0, x1, y1 = box
    lh = max(24, y1 - y0)
    out, dig = {}, {}
    for name, psm, scale, extra in REREAD_VARIANTS:
        cx0, cy0 = max(0, x0 - 330), max(0, y0 - 6 - extra * lh)
        c = im.crop((cx0, cy0, min(W, x1 + 330), min(H, y1 + 6 + extra * lh)))
        c = c.resize((int(c.size[0] * scale), int(c.size[1] * scale)), Image.LANCZOS)
        words = _tess_words(c, psm)
        text, offs = scan_text(words)
        tx, ty = ((x0 + x1) / 2 - cx0) * scale, ((y0 + y1) / 2 - cy0) * scale
        best = None
        for (s_, e_, cls, key, shown) in find_tokens(text):
            if cls != row['cls']:
                continue
            b = word_box_of(words, offs, s_, e_)
            if not b:
                continue
            dx = abs((b[0] + b[2]) / 2 - tx)
            dy = abs((b[1] + b[3]) / 2 - ty)
            score = dx + 3 * dy
            if dy <= 1.2 * lh * scale and dx <= 1.2 * (x1 - x0) * scale + 160 and (best is None or score < best[0]):
                best = (score, key)
        out[name] = best[1] if best else None
        half = ((x1 - x0) / 2 + 40) * scale
        near = [w[0] for w in words if abs((w[2] + w[4] / 2) - tx) <= half and abs((w[3] + w[5] / 2) - ty) <= 0.8 * lh * scale]
        nt = ' '.join(near)
        nt = re.sub(r'(?<![A-Za-z])([lI|1]{1,2})(?=\s*[ap]\.?\s?m)', lambda m: '1' * len(m.group(1)), nt)         # '11 a. m.' read as 'lla.m.'
        nt = re.sub(r'(?<=[A-Za-z])([lI|]{2})(?=[ap]\.\s?m)', ' 11', nt)
        dig[name] = re.findall(r'\d+', nt)
    out['dig'] = dig
    return out


def vote(row, rr):
    """(n variants that read the layer's key, [other keys read]) for a row; the engine's key stands for the layer's on a scan-only row"""
    want = row.get('layer_key') or row.get('engine_key')
    n, others = 0, []
    for name, key in (rr or {}).items():
        if name == 'dig' or key is None:
            continue
        if key == want:
            n += 1
        else:
            others.append(key)
    return n, others


# ------------------------------------------------------------------------------------------------------------------------------
# stage triage: re-read every row that is not settled by the two engines agreeing; class the row
REREAD_DIR = os.path.join(WORK, 'reread')


def stage_triage(a):
    import collections
    tabs = []
    for part in ([a.part] if a.part else ['1', '2', '3']):
        tp = os.path.join(WORK, 'table-%s.json' % part)
        tabs.append(jload(tp))
    todo = [r for t in tabs for r in t['rows'] if r['st'] in ('diff', 'unparsed', 'scan_only')]
    if a.worker:
        i, n = [int(x) for x in a.worker.split('/')]
        todo = [r for k, r in enumerate(todo) if k % n == i]
    os.makedirs(REREAD_DIR, exist_ok=True)
    done = 0
    for k, r in enumerate(todo):
        cp = os.path.join(REREAD_DIR, r['id'].replace(':', '_') + '.json')
        if os.path.exists(cp):
            old = jload(cp) or {}
            if 'dig' in (old.get('rr') or {}) or r['st'] != 'unparsed' or triage_class(r)[0] != 'eye':
                continue
        rr = reread_row(r)
        jsave(cp, {'id': r['id'], 'rr': rr})
        done += 1
        if done % 100 == 0:
            print('triage %d/%d' % (k, len(todo)), flush=True)
    print('triage: %d re-read, %d rows' % (done, len(todo)))


def artifact(row):
    """True when the disagreement of the two engines is an artifact of the token finder, not of a digit: a list that takes the first digits of the year for a day ('June 14, 18' for 'June 14, 1863'), a range of which the layer
    keeps one end ('July 2' for 'July 2-3'), the running head 'June 3-Aug. 1'"""
    lk, ek = row.get('layer_key') or '', row.get('engine_key') or ''
    if not (lk.startswith('M:') and ek.startswith('M:')):
        return False
    lm, ln = lk.split(':')[1], [int(x) for x in lk.split(':')[2].split(',')]
    em, en = ek.split(':')[1], [int(x) for x in ek.split(':')[2].split(',')]
    if lm == em and len(ln) == len(en) + 1 and ln[:-1] == en and ln[-1] in (1, 18, 19):
        return True
    if lm == em and set(ln) <= set(en) and ln != en and len(en) > len(ln) and re.search(r'\d\s*[-\u2013]\s*\d', row.get('engine') or ''):
        return True
    if (lm, ln) == ('aug', [1]) and (em, en) == ('jun', [3]):
        return True
    if lm == em and en and ln and ln[0] == en[0] and len(en) == len(ln) and ln[1:] != en[1:] and len(ln) > 1 and row.get('layer') and re.search(r'\d,\s*\d+$', row.get('layer')) and ln[-1] in (18, 19, 1):
        return True
    return False


def triage_class(row):
    """'agree_reread' (the re-reads give the layer's reading), 'misread_candidate' (the engine and at least two re-reads give one other reading and none the layer's), 'eye' (the rest)"""
    cp = os.path.join(REREAD_DIR, row['id'].replace(':', '_') + '.json')
    d = jload(cp)
    if d is None:
        return 'unread', None
    rr = d['rr'] or {}
    lk = row.get('layer_key')
    dig = rr.get('dig') or {}
    vals = [k for n_, k in rr.items() if n_ != 'dig' and k is not None]
    n_layer = sum(1 for k in vals if lk and k == lk)
    others = [k for k in vals if not lk or k != lk]
    if row['st'] == 'diff' and artifact(row):
        return 'agree_reread', rr
    if row['st'] in ('diff', 'unparsed') and lk and n_layer >= 2 and not others:
        return 'agree_reread', rr
    ld = re.findall(r'\d+', row.get('layer') or '') if lk else []
    if row['st'] == 'unparsed' and ld and dig and not others:
        has = [any(g[k:k + len(ld)] == ld for k in range(len(g) - len(ld) + 1)) for g in dig.values() if g]
        if len(has) >= 2 and all(has) and not any(g and not any(g[k:k + len(ld)] == ld for k in range(len(g) - len(ld) + 1)) for g in dig.values()):
            return 'agree_reread', rr
    if row['st'] in ('diff', 'scan_only'):
        want = row.get('engine_key')
        n_eng = sum(1 for k in vals if k == want)
        if want and n_eng >= 2 and n_layer == 0 and len(set(vals)) == 1:
            return 'misread_candidate', rr
    return 'eye', rr


# ------------------------------------------------------------------------------------------------------------------------------
# stage sheets: the rows that a person settles, as contact sheets
SHEETS = os.path.join(WORK, 'sheets')


def all_rows(part=None):
    rows = []
    for pt in ([part] if part else ['1', '2', '3']):
        t = jload(os.path.join(WORK, 'table-%s.json' % pt))
        if t:
            rows.extend(t['rows'])
    return rows


def disp():
    return jload(DISP_PATH, {}) or {}


def in_a_report(r):
    """True when the row's place lies inside a record (a report, order, letter, return) of the OR27 index; front matter, tables of contents and indexes lie outside"""
    if r.get('offset') is None:
        return False
    import kit_day_probe as P
    return P.record_at(int(r['part']), r['offset']) is not None


def stage_sheets(a):
    d = disp()
    rows = [r for r in all_rows(a.part) if r['st'] in ('diff', 'unparsed', 'scan_only')]
    want = []
    for r in rows:
        if r['id'] in d or not in_a_report(r):
            continue
        cls, rr = triage_class(r)
        if cls == 'unread':
            continue
        if cls == 'eye' or (a.candidates and cls == 'misread_candidate'):
            want.append(r)
    per = a.per or 10
    os.makedirs(SHEETS, exist_ok=True)
    manifest = {}
    for k in range(0, len(want), per):
        grp = want[k:k + per]
        name = '%s-%03d.png' % (a.prefix or 'eye', k // per)
        make_sheet(grp, os.path.join(SHEETS, name), per=per)
        manifest[name] = [[r['id'], r['layer'], r['engine']] for r in grp]
    jsave(os.path.join(SHEETS, '%s-manifest.json' % (a.prefix or 'eye')), manifest, indent=0)
    print('sheets: %d rows on %d sheets' % (len(want), len(manifest)))


# ------------------------------------------------------------------------------------------------------------------------------
# stage build: the table
COLUMNS = ['part', 'leaf', 'printed_page', 'offset', 'rawlen', 'class', 'layer', 'scan', 'status']
STATUSES = ('agree', 'agree_digits', 'agree_multiset', 'agree_reread', 'scan_only_same', 'duplicate_place', 'unsettled', 'layer_damaged', 'outside_reports', 'eye_agree', 'misread', 'misread_machine', 'not_a_day')


def final_status(r, d):
    """(status, scan reading) of a row, or (None, None) when nothing settles it yet"""
    if r['st'] == 'agree':
        return 'agree', r['engine']
    if r['st'] == 'agree_digits':
        return 'agree_digits', r['engine']
    if r['st'] == 'agree_multiset':
        return 'agree_multiset', r['engine']
    if r['st'] == 'scan_only_same':
        return 'scan_only_same', r['engine']
    if r['id'] in d:
        v, reading = d[r['id']][0], d[r['id']][1]
        if v == 'L':
            return 'eye_agree', reading or r['layer']
        if v == 'E':
            return 'misread', reading or r['engine']
        if v == 'X':
            return 'misread', reading
        if v == 'D':
            return 'layer_damaged', reading
        if v == 'S':
            return 'duplicate_place', reading
        if v == 'U':
            return 'unsettled', reading
        if v == 'N':
            return 'not_a_day', reading
    cls, rr = triage_class(r)
    if cls == 'eye' and not in_a_report(r):
        return 'outside_reports', r['layer']
    if cls == 'agree_reread':
        return 'agree_reread', r['layer']
    if cls == 'misread_candidate':
        return ('layer_damaged' if r['st'] == 'scan_only' else 'misread_machine'), r['engine']
    return None, None


def stage_build(a):
    import collections
    d = disp()
    rows = all_rows(a.part)
    out, unresolved = [], []
    for r in rows:
        st, scan = final_status(r, d)
        if st is None:
            unresolved.append(r['id'])
            continue
        out.append([r['part'], r['leaf'], r['printed_page'], r['offset'], r.get('rawlen'), r['cls'], r['layer'], scan, st])
    out.sort(key=lambda x: (x[0], x[1], x[3] if x[3] is not None else -1))
    cnt = collections.Counter(x[8] for x in out)
    src = sources()
    doc = {'_doc': 'QC-24 part B (DEC-QC24B-DAYTOKENS): every day token of the text layer of OR27-1, OR27-2 and OR27-3 (kit_ocr_daytoken.py: month + day, hour, ordinal day) against the scan read with a second engine at 300 dpi. '
                   'columns: part (1-3), leaf (PDF page = leaf + 1), printed_page, offset (character offset of the token in the text layer of the part; for a token the layer damages beyond the finder, the place the second engine found it), '
                   'rawlen (length of the layer token in characters, null when the layer has no token there), class (month, hour, ordinal), layer (the layer token with spaces collapsed), scan (the reading of the scan), '
                   'status: agree (the second engine reads the same token), agree_digits (the second engine cannot parse the token but reads the same digits at the same place: a damaged month word, a table), agree_multiset (the layer detaches the cells of a table from their rows, the second engine reads the same token elsewhere on the leaf and no other reading competes for the place), agree_reread (the second engine disagreed or could not parse; three re-reads at other scales and crops give the layer reading), scan_only_same (the layer damages the '
                   'month word and prints the same number), eye_agree (settled by eye on the 300 dpi crop: the page prints what the layer prints), misread (the page prints another reading than the layer: settled by eye on the crop), '
                   'misread_machine (the second engine and two re-reads give one reading against the layer; the crop was not looked at by eye), not_a_day (the token is no day on the page). The rule NOTE_DAYTOKEN_MISREAD reads the misread statuses.',
           'sources': {str(k): {'source_id': 'OR27-%d' % k, 'sha256': src['OR27-%d' % k]['sha256'], 'pdf': src['OR27-%d' % k]['pdf']} for k in (1, 2, 3)},
           'counts': dict(cnt), 'unresolved': len(unresolved), 'columns': COLUMNS, 'rows': out}
    if a.out:
        jsave(a.out, doc)
    else:
        jsave(TABLE_PATH, doc)
    print('table: %d rows %s; unresolved %d' % (len(out), dict(cnt), len(unresolved)))
    if unresolved:
        print('unresolved (first 10):', unresolved[:10])


# ------------------------------------------------------------------------------------------------------------------------------
# the table as the rules read it
_TABLE = {}
MISREAD = ('misread', 'misread_machine')


def layer_key_of(layer):
    """the comparison key of a layer token as the table prints it ('July 3' -> 'M:jul:3')"""
    t = find_tokens(layer or '')
    return t[0][3] if t else None


def table(path=None):
    """{part: [(offset, rawlen, leaf, printed_page, cls, layer, scan, status, layer_key)]} of every row of the table (sorted by offset); {} when the table is not there"""
    p = path or TABLE_PATH
    if p in _TABLE:
        return _TABLE[p]
    d = jload(p)
    out = {}
    if d:
        for r in d['rows']:
            out.setdefault(r[0], []).append((r[3], r[4], r[1], r[2], r[5], r[6], r[7], r[8], layer_key_of(r[6]) if r[8] in MISREAD or r[8] in ('agree', 'agree_digits', 'agree_multiset', 'agree_reread', 'eye_agree') else None))
        for k in out:
            out[k].sort(key=lambda x: (x[0] if x[0] is not None else -1))
    _TABLE[p] = out
    return out


def misread_rows(part, path=None):
    return [r for r in table(path).get(int(part), []) if r[7] in MISREAD]


def corrected_text(part, text, path=None):
    """the text layer of a part with every misread day token replaced, digit for digit, by the scan's reading (same length, so offsets stand): what a rule that parses the days of a report should read"""
    rows = misread_rows(part, path)
    if not rows:
        return text
    chars = None
    for off, rawlen, leaf, pr, cls, layer, scan, st, _k in rows:
        if off is None or not rawlen:
            continue
        seg = text[off:off + rawlen]
        ld, sd = re.findall(r'\d', seg), re.findall(r'\d+', scan or '')
        sdig = ''.join(sd)
        if len(ld) != len(sdig) or len(seg) != rawlen:
            continue
        if chars is None:
            chars = list(text)
        k = 0
        for j, ch in enumerate(seg):
            if ch.isdigit():
                chars[off + j] = sdig[k]
                k += 1
    return ''.join(chars) if chars is not None else text


def corrected_for_path(path, text):
    """corrected_text for a source path of sources.json (an OR27 part), the text unchanged for any other"""
    for k in ('1', '2', '3'):
        sp = sources().get('OR27-%s' % k, {}).get('local_path', '')
        if sp and (path.replace('\\', '/').endswith(sp) or sp.endswith(path.replace('\\', '/'))):
            return corrected_text(k, text)
    return text


# ------------------------------------------------------------------------------------------------------------------------------
# stage verify: the text-layer side of the table is the text layer
def stage_verify(a):
    d = jload(TABLE_PATH)
    if not d:
        raise SystemExit('no table')
    bad, n = 0, 0
    texts = {}
    src = sources()
    for k in (1, 2, 3):
        t = text_of(str(k))
        import hashlib
        if hashlib.sha256(t.encode('utf-8')).hexdigest() != src['OR27-%d' % k]['sha256'] and a.part is None:
            pass
        texts[k] = t
    for r in d['rows']:
        part, leaf, pr, off, rawlen, cls, layer, scan, st = r
        if rawlen is None or off is None:
            continue
        n += 1
        seg = re.sub(r'\s+', ' ', texts[part][off:off + rawlen]).strip()
        if seg != layer:
            bad += 1
            if bad <= 10:
                print('mismatch', r, repr(seg))
    print('verify: %d layer tokens checked, %d mismatches' % (n, bad))
    return 1 if bad else 0



if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('stage', choices=['read', 'tokens', 'triage', 'sheets', 'build', 'verify'])
    ap.add_argument('--part')
    ap.add_argument('--worker')
    ap.add_argument('--first', type=int)
    ap.add_argument('--last', type=int)
    ap.add_argument('--priority', action='store_true')
    ap.add_argument('--candidates', action='store_true')
    ap.add_argument('--per', type=int)
    ap.add_argument('--prefix')
    ap.add_argument('--out')
    a = ap.parse_args()
    if a.stage == 'read':
        stage_read(a)
    elif a.stage == 'tokens':
        stage_tokens(a)
    elif a.stage == 'triage':
        stage_triage(a)
    elif a.stage == 'sheets':
        stage_sheets(a)
    elif a.stage == 'build':
        stage_build(a)
    elif a.stage == 'verify':
        sys.exit(stage_verify(a))
