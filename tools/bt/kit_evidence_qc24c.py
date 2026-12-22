"""QC-24 mechanical rules of the kit evidence checker, part C: values the passage does not print (hooked in kit_evidence_check.py beside the QC-23 rules, under --strict).

QC 24 read 300 lines independently (two readers) and confirmed 24 of the main sample (8.0%), 5 of the 150 changed lines (3.3%) and none of the 60 image-read lines; the target is 2%. Part C took the day, tier and
value lines and four families that the second reader's probes (qc24/second/s4.families.json) and the day probe over the 26 groups found. The families were probed over the 26 groups as they stood at the QC-24
snapshot, every hit was read against the source, the true ones were fixed, and the classes a check can see are the rules below (all ERROR, in RULE_CODES so that a line can carry a reasoned waiver). Measured on the
groups before the part C fixes and after them (QC-SWEEP-4-LOG.md, 'QC-24 fixes, part C'):

    MEN_SPLIT_UNPRINTED               a strength line of a statement basis (taken_into_action, estimate_in_report, muster_or_roll) whose value.men is officers_and_men while neither the quote, an anchor, value.text_figure
                                      nor a breakdown in the value (officers, enlisted) prints a split of officers and men ('Number engaged, 275', 'out of 382 engaged', 'numbered about three hundred and fifty'): 'engaged'
                                      and 'numbered' do not say who was counted, so the value is not_stated; where the sentence before the quote prints the split ('The number of officers and men carried into action ...'), that
                                      sentence is an anchor (DEC-QC24C-MENSPLIT)
    DOC_TABLE_DESIGNATION_UNANCHORED  a documented organization-table roster line whose value.designation (or, for a line whose unit_id is null, the top-level unit_name) names the unit with a proper name (a battalion, a
                                      nickname, an ordinal of a nickname: 'Company A, Sumter Battalion', '73d New York Infantry (4th Excelsior)') that neither the quote nor an anchor prints and that neither value.detail nor
                                      the note says where it comes from: the heading that prints the name is an anchor of the row (same report), or a name read from another passage leaves the designation for value.detail with its
                                      source named. The grouping of a row under its heading (value.place) is the table's printed structure (DEC-QC19-HEADING) and is not read (DEC-QC24C-TABLEHEADING)
    VALUE_NOTE_GLOSS                  a note inside the value of a line (value.note, value.detail, value.items[].note, value.weapons[].note) that (a) says what 'the kit' marks, holds or has (a statement about the product's own tables, not about the
                                      source), or (b) of an arms, dress, ammunition or gun line, says that the catalog has no item for a thing described with a word that neither the quote, an anchor nor the printed words of the
                                      value print ('flintlock-converted' for 'altered smooth-bore muskets'): the note says what the source prints and what the catalog lacks, nothing more (DEC-QC24C-VALUEGLOSS)
"""
import difflib
import re

import kit_evidence_rules as RU

CODES = ('MEN_SPLIT_UNPRINTED', 'DOC_TABLE_DESIGNATION_UNANCHORED', 'VALUE_NOTE_GLOSS')

STATEMENT_BASES = {'taken_into_action', 'estimate_in_report', 'muster_or_roll'}


def _anchor_text(o):
    return ' '.join(a.get('text', '') for a in o.get('anchor') or [] if isinstance(a, dict))


# ------------------------------------------------------------------------------------------------------------------------------
# MEN_SPLIT_UNPRINTED
SPLIT = re.compile(r"(?i)\b(?:o[fil1]{1,3}[a-z]{0,2}[ci]{1,2}[eo]rs?|officers?|enlisted|non-?commissioned|commissioned|privates?|rank and file|musicians?|all told|of all ranks)\b")


def men_split_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'strength' or o.get('basis') not in STATEMENT_BASES or o.get('tier') not in ('documented', 'inferred'):
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if v.get('men') != 'officers_and_men' or 'officers' in v or 'enlisted' in v:
        return []
    text = ' '.join([o.get('quote') or '', _anchor_text(o), str(v.get('text_figure') or '')])
    if SPLIT.search(text):
        return []
    return [('MEN_SPLIT_UNPRINTED', 'value.men is officers_and_men, but the quote, the anchors and value.text_figure print no split of officers and men (%r): "engaged", "numbered" and "men" do not say who was counted; '
             'set value.men to not_stated, or anchor the sentence that prints the split (DEC-QC24C-MENSPLIT)' % (o.get('quote') or '')[:80])]


# ------------------------------------------------------------------------------------------------------------------------------
# DOC_TABLE_DESIGNATION_UNANCHORED
_GENERIC = {
    'brigade', 'division', 'corps', 'army', 'battalion', 'battalions', 'regiment', 'regiments', 'company', 'companies', 'battery', 'batteries', 'artillery', 'cavalry', 'infantry', 'light', 'heavy', 'reserve', 'horse', 'volunteer',
    'volunteers', 'militia', 'legion', 'sharpshooters', 'headquarters', 'staff', 'guard', 'provost', 'engineer', 'engineers', 'regulars', 'regular', 'the', 'and', 'of', 'united', 'states', 'potomac', 'northern', 'virginia',
    'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth', 'north', 'south', 'west', 'east', 'new', 'old', 'jr', 'sr', 'capt', 'col', 'maj', 'gen', 'lieut',
    'carolina', 'georgia', 'alabama', 'mississippi', 'louisiana', 'florida', 'texas', 'maryland', 'tennessee', 'kentucky', 'arkansas', 'pennsylvania', 'york', 'jersey', 'ohio', 'indiana', 'illinois', 'michigan',
    'wisconsin', 'maine', 'massachusetts', 'connecticut', 'vermont', 'hampshire', 'island', 'rhode', 'delaware', 'minnesota', 'missouri', 'iowa', 'california', 'oregon', 'virginia', 'district', 'columbia'}


def _alnum(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def _printed(word, support_words, support_flat):
    w = _alnum(re.sub(r"'s?$", '', word))
    if not w:
        return True
    if w in support_flat:
        return True                                         # also a name that the text layer breaks over two words ('Donaldson ville')
    return any(difflib.SequenceMatcher(None, w, s).ratio() >= 0.8 for s in support_words if abs(len(s) - len(w)) <= 3)


def designation_findings(o):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented' or o.get('basis') != 'organization_table':
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') == 'roster' and isinstance(v.get('designation'), str):
        label = v['designation']
    elif o.get('unit_id') is None and isinstance(o.get('unit_name'), str) and o.get('field') in ('roster', 'commander'):
        label = o['unit_name']
    else:
        return []
    names = [w for w in re.findall(r"[A-Z][A-Za-z\-']{2,}|\b\d+(?:st|d|nd|rd|th)\b", label) if _alnum(re.sub(r"'s?$", '', w)) not in _GENERIC and not re.match(r'^\d', w)]
    if not names:
        return []
    support = ' '.join([o.get('quote') or '', _anchor_text(o)])
    swords = [_alnum(w) for w in re.findall(r"[A-Za-z][A-Za-z\-']+", support)]
    sflat = _alnum(support)
    disclose = ' '.join([str(v.get('detail') or ''), o.get('note') or ''])
    miss = [w for w in names if not _printed(w, swords, sflat) and _alnum(re.sub(r"'s?$", '', w)) not in _alnum(disclose)]
    if not miss:
        return []
    return [('DOC_TABLE_DESIGNATION_UNANCHORED', 'the designation %r of a documented table row names the unit with %s, which neither the quote nor an anchor prints and neither value.detail nor the note says where it comes from: '
             'anchor the heading line that prints it (same report), or leave the name out of the designation and name its source in value.detail (DEC-QC24C-TABLEHEADING)' % (label, ', '.join(miss)))]


# ------------------------------------------------------------------------------------------------------------------------------
# VALUE_NOTE_GLOSS
PRODUCT = re.compile(r"(?i)\bthe kit(?:'s)?\s+(?:marks?|holds?|table|treats?|rates?|has\b|record)")
CATALOG_NONE = re.compile(r"(?i)(?:catalog(?:ue)?|kit)[^;()]{0,30}?\b(?:has|holds|carries|lists) no\b([^;()]*)|\bno (?:catalog|kit) item (?:for|of)\b([^;()]*)")
_CAT_GENERIC = {'item', 'items', 'entry', 'such', 'name', 'that', 'this', 'pattern', 'model', 'same', 'kind', 'type', 'sort', 'with', 'from', 'which', 'their', 'there', 'where', 'for', 'the', 'and', 'musket', 'muskets', 'rifle', 'rifles'}
EQUIPMENT_FIELDS = ('arms', 'dress', 'ammunition', 'guns', 'horses')


def _value_notes(v):
    out = []

    def walk(x, path):
        if isinstance(x, dict):
            for k, y in x.items():
                if k in ('note', 'detail') and isinstance(y, str):         # value.detail too (QC 26, part A: 'Two companies (A and C in the kit record)')
                    out.append((path + '.' + k, y))
                else:
                    walk(y, path + '.' + k)
        elif isinstance(x, list):
            for j, y in enumerate(x):
                walk(y, '%s[%d]' % (path, j))
    walk(v, 'value')
    return out


def _printed_words(o, v):
    s = (o.get('quote') or '') + ' ' + _anchor_text(o)

    def walk(x):
        nonlocal s
        if isinstance(x, dict):
            for k, y in x.items():
                if k in ('printed', 'text_figure', 'exchange', 'statement'):
                    s += ' ' + str(y)
                else:
                    walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    walk(v)
    return s.lower()


def gloss_findings(o):
    if o.get('type') != 'evidence' or not isinstance(o.get('value'), dict):
        return []
    v = o['value']
    out = []
    notes = _value_notes(v)
    for path, t in notes:
        m = PRODUCT.search(t)
        if m:
            out.append(('VALUE_NOTE_GLOSS', '%s says what the kit %s ("%s"): a statement about the product\'s own tables, not about the source; say what the passage prints and, if the catalog has no item, that it has none' % (path, m.group(0).split()[-1], t[max(0, m.start() - 20):m.end() + 40].strip())))
    if o.get('field') in EQUIPMENT_FIELDS:
        printed = _printed_words(o, v)
        for path, t in notes:
            for m in CATALOG_NONE.finditer(t):
                phrase = (m.group(1) or m.group(2) or '').strip()
                words = [w for w in re.findall(r"[A-Za-z][A-Za-z']{3,}", phrase.replace('-', ' ')) if w.lower() not in _CAT_GENERIC]
                miss = [w for w in words if w.lower().rstrip('s') not in printed and w.lower() not in printed]
                if miss:
                    out.append(('VALUE_NOTE_GLOSS', '%s says the catalog has no item for "%s": %s neither the quote, an anchor nor the printed words of the value print; the note says what the source prints (DEC-QC24C-VALUEGLOSS)' % (path, phrase[:60], ', '.join(miss))))
    return out


def line_findings(o, entry=None, lines=None):
    """All line rules of this file for one evidence line: [(code, message)]"""
    if o.get('type') != 'evidence':
        return []
    return men_split_findings(o) + designation_findings(o) + gloss_findings(o)
