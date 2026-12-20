"""QC-12 rules of the kit evidence checker (group rules, read over the live lines of one group; hooked in kit_evidence_check.py).

    DISTINCT_BASIS_VS_CONFLICT  a line that is an alternative of a conflict set and says in distinct_basis that its figure is 'not a rival value' of another line, where that other line is in the
                                same set, or restates the figure of an alternative of the set (so the set itself carries the pair as rivals): the sentence is false (delete it; put the other line in the set)
"""
import re

import kit_evidence_rules as RU

ID_RE = re.compile(r'\b[a-z][a-z0-9-]*:\d{4}\b')


def _sets(lines):
    sets = {}
    for lid, o in lines:
        c = o.get('conflict')
        if isinstance(c, dict) and isinstance(c.get('key'), str) and o.get('type') == 'evidence' and isinstance(o.get('value'), dict) and o.get('unit_id'):
            sets.setdefault(c['key'], []).append((lid, o))
    return sets


def _restates(x, m):
    """Line x states the figure of line m (same unit and field, overlapping dates, nothing that differs)."""
    if x.get('field') != m.get('field') or x.get('unit_id') != m.get('unit_id'):
        return False
    try:
        return RU._differ(x, m) is None and RU._overlap(RU._dates(x, True), RU._dates(m, True)) and RU._sig(x)[1:2] == RU._sig(m)[1:2] and RU._figs(x) == RU._figs(m) and RU._figs(x) is not None
    except (KeyError, TypeError):
        return False


def distinct_basis_findings(lines):
    """{id: message}: DISTINCT_BASIS_VS_CONFLICT."""
    out = {}
    byid = dict(lines)
    for key, ms in _sets(lines).items():
        members = {lid for lid, _o in ms}
        for lid, o in ms:
            db = o.get('distinct_basis')
            if not (isinstance(db, str) and db.strip()):
                continue
            cited = [c for c in ID_RE.findall(db) if c != lid]
            hit = [c for c in cited if c in members]
            if hit:
                out[lid] = 'distinct_basis says the figure is not a rival value of %s, but %s is an alternative of the same conflict set %r: the set carries the pair as rivals, so the sentence is false (delete the distinct_basis)' % (hit[0], hit[0], key)
                continue
            for xid in cited:
                x = byid.get(xid)
                if x is None or xid in members:
                    continue
                for mid, m in ms:
                    if mid != lid and _restates(x, m):
                        out[lid] = 'distinct_basis says the figure is not a rival value of %s, but %s states the figure of %s, an alternative of the conflict set %r: the set carries it as a rival of this line, so the sentence is false (delete the distinct_basis and give %s a place in the set)' % (xid, xid, mid, key, xid)
                        break
                if lid in out:
                    break
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# GAP_TERMS_COVER_FIELD: a gap (result not_found) for a field must have searched for the words of that field
# (cs-pender:0166 said the bayonet of every regiment was not stated, but its searched regex never held 'bayonet'; us-12c:0260 searched dress words for a flag)
_G = {
    'bayonet': r'bayonet',
    'sidearm_sword': r'sword|sabre|saber|pistol|revolver|side.?arm',
    'weapon': r'rifle|musket|enfield|springfield|smooth|calib|armed|carbine|austrian|lorenz|mississippi|arms\b',
    'flag_or_instrument': r'flag|colou?rs?\b|banner|standard|guidon|drum|bugle|fife|band\b|instrument',
    'coat': r'coat|jacket|blouse|uniform|frock|clothing',
    'trousers': r'trouser|pants|breeches|uniform|clothing',
    'shirt': r'shirt|uniform|clothing',
    'shoes': r'shoe|boot|barefoot|brogan|footwear',
    'headgear': r'\bhats?\b|\bcaps?\b|kepi|headgear|helmet|uniform',
    'badge': r'badge|insignia|corps.?mark|\bdisk|trefoil|diamond|\bstar\b|\bcross\b',
    'sash': r'sash|uniform|clothing',
    'accoutrements': r'accoutrement|cartridge.?box|\bbelt|haversack|canteen|knapsack|equipment|cap.?box',
    'pack_state': r'knapsack|blanket|overcoat|haversack|\bpack|shelter|\btent|clothing',
    '*': r'uniform|jacket|blouse|clothing|shoe|barefoot|coat|\bhat|\bcap\b|knapsack|blanket|overcoat|trouser|badge|dress',
}
_F = {
    'strength': r'strength|\bmen\b|muskets|numbered|effective|present for duty|rifles|officers|engaged|aggregate|\d+ (?:men|muskets)',
    'casualties': r'kill|wound|loss|casualt|missing|captured',
    'horses': r'horse|mule',
    'guns': r'\bgun|\bpiece|cannon|howitzer|napoleon|parrott|battery|rifle',
    'commander': r'command|\bcol\b|colonel|\bmaj|captain|lieut|general|\bgen\b',
    'officer': r'officer|\bcol\b|colonel|\bmaj|captain|lieut|\bcapt\b|surgeon|adjutant',
    'roster': r'roster|designation|regiment|brigade|organization|engaged',
    'arms': '|'.join(_G[k] for k in ('bayonet', 'sidearm_sword', 'weapon')),
    'dress': _G['*'] + '|' + _G['flag_or_instrument'],
}


def field_terms(field, kit_field):
    """The regex of the words a search for (field, kit_field) must hold, or None (no list for it)."""
    if kit_field in _G:
        return _G[kit_field]
    return _F.get(field)


def gap_terms_findings(gap):
    """-> message or None: GAP_TERMS_COVER_FIELD for one gap line (a dict of type gap)."""
    if gap.get('type') != 'gap' or gap.get('result') != 'not_found':
        return None
    rx = field_terms(gap.get('field'), gap.get('kit_field'))
    if rx is None:
        return None
    s = gap.get('searched')
    text = ' '.join(str(x.get('terms') or '') for x in s if isinstance(x, dict)).lower() if isinstance(s, list) else ''
    if not re.search(rx, text):
        return 'the gap says %s%s was not found, but no searched.terms names a word of that field (%s): a gap searched with other words says nothing of this field (search for the field\'s words and state them)' % (gap.get('field') or '', ('/' + gap['kit_field']) if gap.get('kit_field') else '', rx.replace('\\b', '').replace('\\', '')[:80])
    return None


# ------------------------------------------------------------------------------------------------------------------------------
# SAME_PASSAGE_TIER: lines of one unit that quote one passage (one text, one offset, one opening of the quote) and carry one as_of must carry one tier
# (cs-rodes:0200 was made inferred because its days come from other sources; 0201 quotes the same sentence with the same days and stayed documented)
def _qkey(o, paths):
    p = paths.get(o.get('source_id'))
    q = ' '.join(str(o.get('quote') or '').split()).lower()[:60]
    return (p, o.get('offset'), q) if p and isinstance(o.get('offset'), int) and q else None


TIER_FIELDS = ('strength', 'casualties', 'guns', 'horses', 'ammunition', 'arms', 'dress')      # figures and items of one sentence: its unit and its days are the same for every line made of it (a person or a roster line has its own naming)


def same_passage_tier_findings(lines, paths):
    """{id: message}: SAME_PASSAGE_TIER. Lines of one unit with the same passage, the same as_of and different tiers (figure, arms and dress lines: a person or a roster line has its own naming). The line with the stronger tier is named."""
    by = {}
    for lid, o in lines:
        if o.get('type') != 'evidence' or o.get('tier') not in ('documented', 'inferred') or o.get('quote_mode') == 'image_row' or not isinstance(o.get('as_of'), str) or o.get('field') not in TIER_FIELDS:
            continue
        k = _qkey(o, paths)
        if k:
            by.setdefault((k, o.get('unit_id'), o.get('as_of'), o.get('field')), []).append((lid, o))
    out = {}
    for _k, ms in by.items():
        tiers = {o['tier'] for _l, o in ms}
        if len(tiers) > 1:
            weak = [l for l, o in ms if o['tier'] == 'inferred']
            for lid, o in ms:
                if o['tier'] == 'documented':
                    out[lid] = 'quotes the same passage as %s (same unit, same as_of, same basis) which is inferred: one passage, one tier (make this line inferred for the same reason, or say in waive_rules why the two lines rest on different grounds)' % weak[0]
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# DETAIL_UNITS_IN_QUOTE: a roster line whose detail lists regiments or batteries that neither the quote nor an anchor prints must say that the list is read from the entries that follow the heading
_ORD = re.compile(r'\b\d{1,3}(?:st|d|nd|rd|th)\b', re.I)
_DETAIL_MARK = re.compile(r'table entries (?:that follow|below) the heading', re.I)


def detail_units_findings(lines):
    out = {}
    for lid, o in lines:
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if o.get('type') != 'evidence' or o.get('field') != 'roster' or not isinstance(v.get('detail'), str):
            continue
        det = v['detail']
        if _DETAIL_MARK.search(det):
            continue
        text = (o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        miss = [x for x in _ORD.findall(det) if x.lower() not in text.lower()]
        if len(miss) >= 2 or (miss and det.lower().startswith('regiments')):
            out[lid] = 'value.detail names units (%s) that neither the quote nor an anchor prints: begin it with "Read from the table entries that follow the heading (each regiment has its own line in this group), not from the quoted words:" or trim it to what the quote prints' % ', '.join(dict.fromkeys(miss))[:60]
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# RANK_PRINTED_FORM and RANK_NOT_PRINTED
# (cs-art-2c:0021 carried 'Cul. J. Thompson Beown.', the OCR of the name and rank, as the printed rank; us-art-corps lines made 'First Lieutenant' of a printed 'Lieut.')
_RANKWORDS = set(RU.RANKS) | {'cpl', 'lieut', 'lieuts', 'lt', 'col', 'cols', 'capts', 'capt', 'maj', 'gen', 'gens', 'jr', 'sr', 'now', 'mustered', 'commission', 'not', 'july', 'of', 'in', 'and', 'the', 'a', 'dr', 'adjutant', 'chaplain', 'quartermaster', 'regimental', 'assistant', 'acting', 'surgeons', 'lieutenants', 'captains', 'field', 'officers', 'first', 'second', 'brigade', 'asst', 'surg', 'lieutenant', 'colonel', 'comdg', 'cmdg', 'staff', 'weed', 'mustered'}


def _n(s):
    return ' '.join(str(s).split()).lower().replace('\u2019', "'")


def rank_printed_findings(lines):
    """{id: message}: RANK_PRINTED_FORM: a value.rank_printed that carries a name (a word that is no rank word) must stand in the quote or an anchor as written; a garbled name or rank (the OCR of the line, not the printed text) is not 'printed'.
    A stray symbol (> \\ ^) is garble whatever the quote says. RANK_NOT_PRINTED: value.rank First or Second Lieutenant where neither rank_printed, quote nor anchor prints first/1st/second/2d beside Lieut."""
    out = {}
    for lid, o in lines:
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if o.get('type') != 'evidence' or not isinstance(v, dict):
            continue
        rp = v.get('rank_printed')
        text = _n((o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict)))
        if isinstance(rp, str) and rp.strip():
            toks = re.findall(r"[A-Za-z]+", rp)
            extra = [t for t in toks if t.lower() not in _RANKWORDS and len(t) > 1]
            if re.search(r'[>\\^]', rp) or (extra and _n(rp).rstrip('.') not in text):
                out[lid] = 'RANK_PRINTED_FORM: rank_printed %r is not the printed rank as the quote reads (a name or a garbled word: %s): give the rank as printed (Col., Capt., Lieut.) and read the scan' % (rp, ', '.join(extra)[:50] or 'a stray symbol')
        r = v.get('rank')
        if isinstance(r, str) and re.match(r'(First|Second) Lieutenant$', r):
            t2 = text + ' ' + _n(rp or '')
            if not re.search(r'\b(?:first|1st|second|2d|2nd)\.?\s+lieut', t2):
                out.setdefault(lid, 'RANK_NOT_PRINTED: value.rank is %s but neither rank_printed, the quote nor an anchor prints first or second before Lieut.: the table prints Lieut. for both (rank Lieutenant)' % r)
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# DIGITS_WAIVER_NOT_SCANNED: waive_numbers on a quote taken from the OCR text layer of an Official Records volume needs a scan check
# (us-12c:0148 waived 'the sum of 21 and 339' and so no check reached the scan, which prints 239)
import hashlib, json, os

SCAN_RECORD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'digit-scan-record.json')
_SCAN_WORD = re.compile(r'\bscan(?:s|ned)?\b|page image|facsimile', re.I)
_rec_cache = {}


def quote_sha(q):
    return hashlib.sha256(' '.join(str(q or '').split()).encode('utf-8')).hexdigest()[:16]


def load_scan_record(path=None):
    p = os.path.abspath(path or SCAN_RECORD)
    if p not in _rec_cache:
        try:
            with open(p, encoding='utf-8') as f:
                _rec_cache[p] = json.load(f).get('lines', {})
        except (OSError, ValueError):
            _rec_cache[p] = {}
    return _rec_cache[p]


def digits_waiver_findings(lines, record=None):
    """{id: message}: DIGITS_WAIVER_NOT_SCANNED. A line with waive_numbers whose quote was taken from a printed source (an Official Records volume, a state volume, a regimental history, Fox, SHSP ...: the text layer of the
    scan misreads digits and spells numbers wrongly, whatever the book) is accepted when the waiver says the scan was read or digit-scan-record.json holds a record for the line whose sha is that of the quote now.
    Every quote mode (exact, ocr_corrected, image_row) and a quote with spelled-out numbers are covered: the waiver says a figure is not in the quote as the text layer has it, which is the case where the scan must have
    been read. Lines with no source_id (derived lines) quote no page."""
    rec = load_scan_record() if record is None else record
    out = {}
    for lid, o in lines:
        if o.get('type') != 'evidence' or not isinstance(o.get('waive_numbers'), str) or not o.get('source_id') or o.get('example'):
            continue
        if _SCAN_WORD.search(o['waive_numbers']):
            continue
        r = rec.get(lid)
        if isinstance(r, dict) and r.get('sha') == quote_sha(o.get('quote')):
            continue
        out[lid] = 'waive_numbers waives the number check on a quote of the text layer of a printed source, and the scan was not read for it (the waiver does not say so and digit-scan-record.json has no record for this quote): read the scan (kit_digit_scan_all.py, kit_digit_recheck.py) and record it, or correct the quote'
    return out
