"""QC 15 (part 2), DEC-OCR-DIGIT: a quote that corrects a digit or an ordinal to the scan's printed reading.

The `ocr_corrected` mode matches a corrected quote to the text layer token by token and asks 0.5 similarity of every token (kit_evidence_lib.Source.fuzzy), so a figure the OCR prints as '3' where the
page prints '2', or an ordinal '2il' for '2d', could not be corrected: the line had to keep the text layer's quote and a waiver. A line may now correct such a token when it carries

    image_read   {"pdf_page", "dpi" (>= 300), "pdf", "pdf_sha256", "crop": {"file", "sha256", "box"}, "ocr_reading", "printed_reading", "changes": [{"ocr", "printed"}]}
                 pdf + pdf_sha256: the volume the page is of; crop.file: the crop of the page at that dpi (a PNG kept under GOVERNANCE/horde/ws-kit/digit-reads/, its sha256 checked), crop.box = [x0, y0, x1, y1]
                 in pixels of the grey render of the page; ocr_reading = the text layer's words (found exactly in the source at the offset); printed_reading = what the page prints (must be the quote);
                 changes = every place where the two differ (the OCR tokens, the printed tokens)
    a matching entry in GOVERNANCE/horde/ws-kit/digit-scan-record.json   {"sha" (of the quote), "verdict": "corrected", "pdf_page", "crop_sha256", "corrections": [the same changes], ...}

and the rules are these (code IMAGE_READ; none can be waived):
  1. quote_mode is ocr_corrected, an `image` block with the same pdf_page and dpi is present, and the crop file exists and has the stated hash;
  2. the OCR reading is in the source text exactly at the stated offset (so the quote is anchored where the text layer is);
  3. the token difference between the OCR reading and the quote is exactly `changes`, nothing more: every change is a replacement whose printed side is made of digit tokens (a figure, a figure with commas,
     an ordinal such as 2d / 3rd / 86th, a calibre such as 3-inch), or, token for token, of a digit token or a punctuation-only difference of a word ('Hurtt,' for 'Hurtt.', ';' for ':': a mark the OCR
     misread beside the digits it corrects); a word or a name cannot be changed this way (use the plain ocr_corrected mode, whose tokens must match the text layer closely);
  4. printed_reading is the quote;
  5. the scan record holds the same correction for this quote (its hash), the same crop and the same changes.

DEC-OCR-NAME extends the same mechanism to NAME tokens and to spelled numbers, with the same safeguards. A change may carry `"kind"`: absent or "digit" (the rule above), "name", or "numberword":
  kind "name"        the printed side is made of name tokens (a capitalized word, an initial, a rank word) and each of them is a token the line itself states: a word of value.name, value.rank / rank_printed,
                     value.company, or a designation word (a state, an arm, 'Regiment', 'Legion', 'Battery' ...), so the scan can restore a damaged name but cannot introduce one the value does not carry;
  kind "notename"    (DEC-OCR-NAME-NOTE) one damaged name token -> one printed name token that is a whole word of the line's own note (near-miss ratio >= 0.75, same punctuation): 'Cliristie.' -> 'Christie.';
  kind "mark"        (DEC-OCR-NAME-NOTE) a garbled footnote mark -> one dagger or double dagger with punctuation only, the line's note naming 'dagger': ': :j:' -> ':\u2021';
  kind "numberword"  the printed side is made of number words ('seventy-five', 'three hundred', 'twenty-first'); the figure that the words spell is read by NUMBERS against the value, as for any spelled quote.
  Limits for a quote with name or number-word changes: at most 8 changes, and at least 1 token of the quote that stands unchanged in the text layer at the stated offset (the line stays anchored in the text it quotes).
  A word that is neither a name nor a number word (e.g. 'dvity' for 'duty') still cannot be changed: cut the quote short of it, or keep the text layer's own words.
NUMBERS and every rule that reads the quote then read the corrected text. `python tools/bt/kit_evidence_digitread.py --verify-images` re-renders each page from the volume at the stated dpi and compares the crop
pixel by pixel (the volume lives under tmp/ and is not always present: the lines whose volume is missing are listed, not failed)."""
import difflib, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_qc12 as Q12

ROOT = K.ROOT
READ_DIR = os.path.join('docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'digit-reads')
MIN_DPI = 300
_PUNCT = ".,;:()[]'\"!?"
_PRINTED_TOKEN = re.compile(r'^\d+(?:,\d{3})*(?:\.\d+)?(?:st|nd|rd|th|d)?(?:-(?:inch|pounder|pdr))?$', re.I)
KEYS = {'pdf_page', 'dpi', 'pdf', 'pdf_sha256', 'crop', 'ocr_reading', 'printed_reading', 'changes'}
CHANGE_KINDS = ('digit', 'name', 'numberword', 'notename', 'mark')
FOOTNOTE_MARKS = {'\u2020': 'dagger', '\u2021': 'dagger'}
NOTENAME_MIN_RATIO = 0.75
MAX_NAME_CHANGES = 8
MIN_UNCHANGED = 1
_NAME_TOKEN = re.compile(r"^(?:[A-Z]|[A-Z][A-Za-z'\u2019\-]*[a-z][A-Za-z'\u2019\-]*)$")
STATES = {'alabama', 'arkansas', 'california', 'connecticut', 'delaware', 'florida', 'georgia', 'illinois', 'indiana', 'iowa', 'kansas', 'kentucky', 'louisiana', 'maine', 'maryland', 'massachusetts', 'michigan',
          'minnesota', 'mississippi', 'missouri', 'nevada', 'hampshire', 'jersey', 'york', 'carolina', 'north', 'south', 'ohio', 'oregon', 'pennsylvania', 'rhode', 'island', 'tennessee', 'texas', 'vermont', 'virginia',
          'west', 'wisconsin', 'new', 'columbia', 'district', 'united', 'states'}
DESIGNATION = {'regiment', 'battalion', 'legion', 'brigade', 'division', 'corps', 'infantry', 'cavalry', 'artillery', 'battery', 'volunteers', 'militia', 'sharpshooters', 'reserves', 'reserve', 'rifles', 'zouaves',
               'light', 'heavy', 'engineers', 'army', 'staff', 'company'}
RANK_WORDS = {'col', 'colonel', 'lieut', 'lieutenant', 'lt', 'maj', 'major', 'capt', 'captain', 'gen', 'general', 'brig', 'brigadier', 'adjt', 'adjutant', 'surg', 'surgeon', 'asst', 'assistant', 'chaplain', 'serg',
              'sergt', 'sergeant', 'sgt', 'corp', 'corpl', 'corporal', 'cpl', 'pvt', 'private', 'commanding', 'bvt', 'brevet', 'jr', 'sr'}
_NUM_WORDS = {'zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty',
              'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety', 'hundred', 'thousand', 'and', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh',
              'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth', 'twentieth', 'thirtieth', 'fortieth', 'fiftieth', 'sixtieth', 'seventieth', 'eightieth',
              'ninetieth', 'hundredth', 'thousandth'}
SHA_RE = re.compile(r'^[0-9a-f]{64}$')


def printed_token_ok(tok):
    t = tok.strip(_PUNCT)
    return bool(t) and bool(_PRINTED_TOKEN.match(t))


def punct_only(a, b):
    """True when two tokens without a digit differ only in punctuation or case-less marks ('Hurtt,' and 'Hurtt.', ';' and ':')."""
    if re.search(r'\d', a) or re.search(r'\d', b) or a == b:
        return False
    return re.sub(r'[\W_]', '', a).casefold() == re.sub(r'[\W_]', '', b).casefold()


def change_ok(a, b):
    """A change is allowed when every printed token is a digit token, or the two sides have the same number of tokens and each pair is a digit token or a punctuation-only difference."""
    at, bt = a.split(), b.split()
    if bt and all(printed_token_ok(t) for t in bt):
        return True
    return len(at) == len(bt) and all(printed_token_ok(y) or punct_only(x, y) for x, y in zip(at, bt))


def _words(x):
    return [w for w in re.split(r"[^A-Za-z'\u2019]+", x.replace('\u2019', "'")) if w]


def name_pool(o, entry=None):
    """The lower-case words a name change may print: the words of the line's own value (name, rank, rank_printed, company, role) plus designation, state and rank words."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    pool = set(STATES) | DESIGNATION | RANK_WORDS
    for k in ('name', 'rank', 'rank_printed', 'company', 'role', 'detail', 'note'):
        if isinstance(v.get(k), str):
            pool |= {w.lower().strip("'") for w in _words(v[k])}
    if o.get('field') == 'roster':                                    # a roster line states the unit by its designation and its unit_name (QC-19: Company A (Ross), Sumter Battalion)
        for x in (v.get('designation'), o.get('unit_name')):
            if isinstance(x, str):
                pool |= {w.lower().strip("'") for w in _words(x)}
    return pool


def name_token_ok(tok, pool):
    t = tok.strip(_PUNCT)
    return bool(t) and bool(_NAME_TOKEN.match(t)) and t.lower().strip("'") in pool


def change_name_ok(a, b, pool):
    """kind name: every printed token is a name token of the pool or a digit token (the number of a regiment printed beside its name), or (same number of tokens) a punctuation-only difference of a word."""
    at, bt = a.split(), b.split()
    if bt and all(name_token_ok(t, pool) or printed_token_ok(t) for t in bt):
        return True
    return len(at) == len(bt) and all(name_token_ok(y, pool) or printed_token_ok(y) or punct_only(x, y) for x, y in zip(at, bt))


def _note_words(o):
    n = o.get('note')
    return {w.lower().strip("'") for w in _words(n)} if isinstance(n, str) else set()


def change_notename_ok(a, b, o):
    """DEC-OCR-NAME-NOTE, kind notename: ONE damaged name token becomes ONE printed name token (same case-folded letters apart from a near-miss: difflib ratio >= 0.75, e.g. Cliristie -> Christie) and the
    printed token is a whole word of the line's own note, which says what the page prints. It adds no word the line does not already write down; the rest of DEC-OCR-NAME (crop, record, hash, 8 changes) stands."""
    at, bt = a.split(), b.split()
    if len(at) != 1 or len(bt) != 1:
        return False
    x, y = at[0].strip(_PUNCT), bt[0].strip(_PUNCT)
    if not (x and y and len(y) > 1 and _NAME_TOKEN.match(y) and y.lower().strip("'") in _note_words(o)) or x.lower() == y.lower():
        return False
    if re.sub(r'\w', '', at[0]) != re.sub(r'\w', '', bt[0]):                       # the same punctuation round the word
        return False
    return difflib.SequenceMatcher(None, x.lower(), y.lower()).ratio() >= NOTENAME_MIN_RATIO


def change_mark_ok(a, b, o):
    """DEC-OCR-NAME-NOTE, kind mark: a footnote mark (dagger, double dagger) the text layer garbles ('j:' for the double dagger). The printed side holds exactly one mark character and punctuation only; the
    OCR side holds no digit and no word longer than 3 characters; the line's note must name the mark (the word 'dagger'). Nothing else may change this way."""
    marks = [c for c in b if c in FOOTNOTE_MARKS]
    if len(marks) != 1 or re.sub(r'[\u2020\u2021\s.,;:]', '', b) or re.search(r'\d', a):
        return False
    if any(len(re.sub(r'[\W_]', '', t)) > 3 for t in a.split()):
        return False
    return FOOTNOTE_MARKS[marks[0]] in _note_words(o) or FOOTNOTE_MARKS[marks[0]] in (o.get('note') or '').lower()


def numberword_token_ok(tok):
    t = tok.strip(_PUNCT)
    parts = [p for p in re.split(r'[-\s]+', t.lower()) if p]
    return bool(parts) and all(p in _NUM_WORDS for p in parts)


def change_numberword_ok(a, b):
    at, bt = a.split(), b.split()
    if bt and all(numberword_token_ok(t) for t in bt):
        return True
    return len(at) == len(bt) and all(numberword_token_ok(y) or punct_only(x, y) for x, y in zip(at, bt))


def token_diff(ocr_text, printed_text):
    """[(ocr tokens joined, printed tokens joined, kind)] for every place where the two texts differ; kind 'replace', 'insert' or 'delete'."""
    a, b = K.norm(ocr_text).split(), K.norm(printed_text).split()
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != 'equal':
            out.append((' '.join(a[i1:i2]), ' '.join(b[j1:j2]), tag))
    return out


def crop_path(rel):
    return os.path.join(ROOT, rel)


def verify(o, src, lid, off, entry=None):
    """-> (start, end, errors) for an ocr_corrected line that carries image_read. start, end = the text layer's span of the OCR reading (None when it was not found); errors = [message]."""
    err = []
    ir = o.get('image_read')
    if not isinstance(ir, dict) or set(ir) != KEYS:
        return None, None, ['image_read is {%s}' % ', '.join(sorted(KEYS))]
    q = o.get('quote')
    im = o.get('image')
    if not (isinstance(im, dict) and im.get('pdf_page') == ir['pdf_page'] and im.get('dpi') == ir['dpi']):
        err.append('image_read.pdf_page and dpi are those of the image block of the line')
    if not (isinstance(ir['dpi'], int) and MIN_DPI <= ir['dpi'] <= 600 and isinstance(ir['pdf_page'], int)):
        err.append('image_read.dpi is an integer from %d to 600 (the page was read at 300 dpi or more), pdf_page an integer' % MIN_DPI)
    if not (isinstance(ir['pdf'], str) and ir['pdf'] and isinstance(ir['pdf_sha256'], str) and SHA_RE.match(ir['pdf_sha256'])):
        err.append('image_read.pdf names the volume (path) and pdf_sha256 is its sha256')
    cr = ir['crop']
    if not (isinstance(cr, dict) and set(cr) == {'file', 'sha256', 'box'} and isinstance(cr['file'], str) and isinstance(cr['sha256'], str) and SHA_RE.match(cr['sha256'])
            and isinstance(cr['box'], list) and len(cr['box']) == 4 and all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in cr['box']) and cr['box'][0] < cr['box'][2] and cr['box'][1] < cr['box'][3]):
        err.append('image_read.crop is {"file", "sha256", "box": [x0, y0, x1, y1]} (pixels of the grey render of the page at the stated dpi)')
    else:
        if not cr['file'].replace('\\', '/').startswith(READ_DIR.replace('\\', '/') + '/') or '..' in cr['file']:
            err.append('image_read.crop.file lies under %s' % READ_DIR.replace('\\', '/'))
        else:
            p = crop_path(cr['file'])
            if not os.path.isfile(p):
                err.append('the crop %s does not exist' % cr['file'])
            elif K.sha256_file(p) != cr['sha256']:
                err.append('the crop %s has not the stated sha256' % cr['file'])
    ocr, printed, changes = ir['ocr_reading'], ir['printed_reading'], ir['changes']
    if not (isinstance(ocr, str) and isinstance(printed, str) and isinstance(changes, list) and changes and all(isinstance(c, dict) and set(c) in ({'ocr', 'printed'}, {'ocr', 'printed', 'kind'}) and isinstance(c['ocr'], str)
                                                                                                             and isinstance(c['printed'], str) and c['ocr'] and c['printed'] and c.get('kind', 'digit') in CHANGE_KINDS for c in changes)):
        err.append('image_read.ocr_reading and printed_reading are strings and changes is a non-empty list of {"ocr", "printed"} (with an optional "kind": %s)' % ', '.join(CHANGE_KINDS))
        return None, None, err
    if not isinstance(q, str) or K.norm(printed) != K.norm(q):
        err.append('image_read.printed_reading is not the quote (the quote is what the page prints)')
    hits = src.locate(ocr)
    good = [h for h in hits if h['start'] == off]
    start = end = None
    if not good:
        err.append('image_read.ocr_reading is not in the text layer at offset %d (it is the words of the text layer, copied exactly, OCR errors and all)' % off)
    else:
        start, end = good[0]['start'], good[0]['end']
    diff = token_diff(ocr, q if isinstance(q, str) else printed)
    declared = [(K.norm(c['ocr']), K.norm(c['printed'])) for c in changes]
    kinds = [c.get('kind', 'digit') for c in changes]
    found = [(a, b) for a, b, _t in diff]
    if any(t != 'replace' for _a, _b, t in diff):
        err.append('the quote and the OCR reading differ by an inserted or a deleted word (%s): only a replaced digit or ordinal can be corrected this way' % '; '.join('%r -> %r' % (a, b) for a, b, t in diff if t != 'replace'))
    elif found != declared:
        err.append('the difference between the OCR reading and the quote is %s; image_read.changes declares %s: the quote may differ from the text layer by the declared digits and ordinals and by nothing else' % (found, declared))
    else:
        pool = name_pool(o, entry)
        for (a, b), kd in zip(found, kinds):
            if kd == 'name':
                if not change_name_ok(a, b, pool):
                    err.append('the change %r -> %r (kind name) is not made of name tokens (a capitalized word or an initial) that the line itself states: a word of value.name, the rank, the company, a state or a designation word' % (a, b))
            elif kd == 'notename':
                if not change_notename_ok(a, b, o):
                    err.append('the change %r -> %r (kind notename) is not one near-miss name token (ratio >= %.2f) whose printed word stands in the line\'s own note' % (a, b, NOTENAME_MIN_RATIO))
            elif kd == 'mark':
                if not change_mark_ok(a, b, o):
                    err.append('the change %r -> %r (kind mark) is not one footnote mark (dagger, double dagger) with punctuation only, named in the line\'s note' % (a, b))
            elif kd == 'numberword':
                if not change_numberword_ok(a, b):
                    err.append('the change %r -> %r (kind numberword) is not made of number words (seventy-five, three hundred, twenty-first)' % (a, b))
            elif not change_ok(a, b):
                err.append('the change %r -> %r is not a digit or an ordinal (a figure, a figure with commas, 2d, 3rd, 86th, 3-inch) or a punctuation mark of a word: declare kind "name" for a name, kind "numberword" for a spelled number; any other word is corrected in the plain ocr_corrected mode' % (a, b))
            if K.norm(a) == K.norm(b):
                err.append('a change %r -> %r changes nothing' % (a, b))
        if any(k != 'digit' for k in kinds):
            if len(found) > MAX_NAME_CHANGES:
                err.append('a quote with name or number-word changes has at most %d changes (it has %d)' % (MAX_NAME_CHANGES, len(found)))
            unchanged = sum(1 for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, K.norm(ocr).split(), K.norm(q if isinstance(q, str) else printed).split(), autojunk=False).get_opcodes() if tag == 'equal' for _ in range(i2 - i1))
            if unchanged < MIN_UNCHANGED:
                err.append('a quote with name or number-word changes keeps at least %d tokens of the text layer unchanged (it keeps %d): the quote must stay anchored in the words the text layer prints' % (MIN_UNCHANGED, unchanged))
    # the scan record
    ent = Q12.load_scan_record().get(lid)
    if not isinstance(ent, dict):
        err.append('digit-scan-record.json has no entry for %s: the correction is recorded there (verdict corrected, the hash of the quote, the crop and the changes)' % lid)
    else:
        if ent.get('sha') != Q12.quote_sha(q):
            err.append('the entry of %s in digit-scan-record.json is for another quote (sha %s, the quote now is %s)' % (lid, ent.get('sha'), Q12.quote_sha(q)))
        if ent.get('verdict') != 'corrected':
            err.append('the entry of %s in digit-scan-record.json has verdict %r, not corrected' % (lid, ent.get('verdict')))
        if isinstance(cr, dict) and ent.get('crop_sha256') != cr.get('sha256'):
            err.append('the entry of %s in digit-scan-record.json names another crop' % lid)
        if ent.get('corrections') != changes:
            err.append('the corrections of the entry of %s in digit-scan-record.json are not the changes of the line' % lid)
        if ent.get('pdf_page') != ir['pdf_page']:
            err.append('the entry of %s in digit-scan-record.json is for another page (%s)' % (lid, ent.get('pdf_page')))
    return start, end, err


# --- re-rendering (not part of the check run: the volumes live under tmp/) ---------------------------------------------------------------------------------------------------------------------
def render_gray(pdf, page, dpi):
    import tempfile
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        pre = os.path.join(td, 'p')
        subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(dpi), '-gray', '-png', '-singlefile', pdf, pre], check=True)
        im = Image.open(pre + '.png')
        im.load()
        return im


def verify_image(o):
    """-> (status, message) for one line with image_read: 'ok', 'pdf_missing', or 'FAIL'. Re-renders the page and compares the crop with the stored file pixel by pixel."""
    from PIL import Image
    ir = o['image_read']
    pdf = os.path.join(ROOT, ir['pdf'])
    if not os.path.isfile(pdf):
        return 'pdf_missing', '%s is not held here' % ir['pdf']
    if K.sha256_file(pdf) != ir['pdf_sha256']:
        return 'FAIL', 'the volume %s has not the stated sha256' % ir['pdf']
    pg = render_gray(pdf, ir['pdf_page'], ir['dpi'])
    x0, y0, x1, y1 = ir['crop']['box']
    if x1 > pg.width or y1 > pg.height:
        return 'FAIL', 'the crop box %s is outside the page (%d x %d)' % (ir['crop']['box'], pg.width, pg.height)
    mine = pg.crop((x0, y0, x1, y1)).convert('L')
    theirs = Image.open(crop_path(ir['crop']['file'])).convert('L')
    if mine.size != theirs.size or mine.tobytes() != theirs.tobytes():
        return 'FAIL', 'the stored crop is not the stated box of page %d of %s at %d dpi' % (ir['pdf_page'], ir['pdf'], ir['dpi'])
    return 'ok', ''


def main(argv):
    import glob
    if argv[:1] != ['--verify-images']:
        print(__doc__)
        return 2
    ids = set(argv[1:])
    bad = miss = ok = 0
    for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        for ln in open(f, encoding='utf-8'):
            if not ln.strip():
                continue
            o = json.loads(ln)
            if o.get('type') != 'evidence' or 'image_read' not in o or (ids and o['id'] not in ids):
                continue
            st, msg = verify_image(o)
            print('%-28s %s %s' % (o['id'], st, msg))
            ok += st == 'ok'
            miss += st == 'pdf_missing'
            bad += st == 'FAIL'
    print('image_read lines: %d verified, %d volume not held, %d FAILED' % (ok, miss, bad))
    if not ids:                                         # the roll readings (kit_rollread.py): every row of every record is re-rendered from its volume and compared
        import kit_rollread as RR
        rb = rm = rk = 0
        for f in sorted(glob.glob(os.path.join(ROOT, RR.ROLL_DIR, '*.record.json'))):
            roll = os.path.basename(f)[:-len('.record.json')]
            st, errs = RR.verify_pages(roll)
            print('roll reading %-28s %s %s' % (roll, st, '; '.join(errs)[:300]))
            rk += st == 'ok'
            rm += st == 'pdf_missing'
            rb += st == 'FAIL'
        print('roll readings: %d verified, %d volume not held, %d FAILED' % (rk, rm, rb))
        bad += rb
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
