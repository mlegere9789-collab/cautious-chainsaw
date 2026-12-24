"""Shared library of the kit evidence pass: the contract of an evidence line, the citable texts, and the helper commands of the research groups.

Everything here is deterministic and offline. The contract (CONTRACT, FIELD_SPECS, BASES, ERRORS) is the single source of the rules that
tools/bt/kit_evidence_check.py enforces and that docs/battle-theatre/kit/evidence/PLAN.md prints.

Helper commands (run with python -I; a research group needs only these three):
    python -I tools/bt/kit_evidence_lib.py find  <source_id> "<regex>" [-C 160] [--max 20] [--fuzzy]     search a source, print each hit as a citation
    python -I tools/bt/kit_evidence_lib.py cite  <source_id> "<exact quote>" [--offset N]                  locate a quote and print the citation fields of an evidence line
    python -I tools/bt/kit_evidence_lib.py image <source_id> <printed_page> [--dpi 130] [--out DIR]       render one scanned page of an Official Records part to a PNG
    python -I tools/bt/kit_evidence_lib.py group <group_id>                                              your working sheet: reading list, tables with pages, one line per unit
    python -I tools/bt/kit_evidence_lib.py unit  <unit_id>                                                what the plan says about a unit (group, kit record, fields still open, reading list)
    python -I tools/bt/kit_evidence_lib.py template <field>                                               a valid example line for a field
    python -I tools/bt/kit_evidence_lib.py sources                                                        the citable sources and their page models
Offsets are CHARACTER offsets into the source file decoded as UTF-8 with newline='' (the or27_lib convention). Matching is on a normalized view
(whitespace collapsed, end-of-line hyphenation joined, running heads removed, typographic quotes and dashes folded), case-sensitive.
Printed pages of the Official Records come from the scan-leaf map (docs/battle-theatre/kit/evidence/or27_leaf_pages.json), not from the running heads."""
import bisect, collections, hashlib, json, os, pickle, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
EV = os.path.join(BT, 'kit', 'evidence')
CACHE = os.path.join(ROOT, 'tmp', 'kit-plan', 'cache')
sys.path.insert(0, HERE)

SCHEMA_VERSION = 1

# ---------------------------------------------------------------------------------------------------------------------
# The contract
LINE_TYPES = {
    'evidence': 'one datum about one unit, with its citation',
    'gap': 'a failed lookup: what was searched and not found (Law cl.4: a failed lookup is recorded as failed; cl.7: a gap is visible)',
    'source': 'declaration of a citable text that sources.json does not list yet',
}
TIERS = ('documented', 'inferred', 'plausible-procedural')
FIELDS = {
    'roster': 'the unit as the record names it: designation, kind, place in the organization, engaged or not',
    'commander': 'one commander of the unit, with rank, order of succession and what happened to the man',
    'officer': 'any other officer the record names with the unit (field, staff or company officer, lieutenant upwards)',
    'strength': 'men taken into action, present for duty or aggregate, as a range with the kind of figure',
    'casualties': 'killed, wounded, captured or missing as the record prints them',
    'arms': 'the weapons of the unit as the source states them (shoulder arms, bayonets, side arms)',
    'guns': 'the pieces of a battery (or the total of a battalion): type and count as the source states them',
    'dress': 'dress or equipment the record states, tied to one kit field',
    'horses': 'horses present, serviceable, unserviceable or lost',
    'ammunition': 'rounds carried or expended',
    'detachment': 'companies or parties absent, detached or attached, and whether the strength includes them',
}
KIT_FIELDS = ['headgear', 'coat', 'shirt', 'trousers', 'shoes', 'accoutrements', 'weapon', 'bayonet', 'sidearm_sword', 'sash', 'pack_state', 'badge', 'flag_or_instrument']
ARMS_KIT_FIELDS = ('weapon', 'bayonet', 'sidearm_sword')
DRESS_KIT_FIELDS = tuple(f for f in KIT_FIELDS if f not in ARMS_KIT_FIELDS)
SHARES = ('all', 'most', 'majority', 'minority', 'some', 'few', 'rare')
UNIT_KINDS = ('army', 'corps', 'division', 'brigade', 'regiment', 'battalion', 'battery', 'company', 'detachment', 'headquarters', 'artillery_brigade', 'artillery_battalion', 'artillery_group', 'group', 'command', 'other')

BASES = {
    'roster': {'organization_table': 'listed in the organization table', 'report_heading': 'named in the heading or signature of a report', 'report_text': 'named in the text of a report',
               'casualty_return': 'listed in a return of casualties', 'abstract_return': 'listed in an abstract from returns', 'footnote': 'stated in a footnote of a table', 'state_volume': 'a state volume names it'},
    'commander': {'organization_table': 'listed in the organization table (first named = commander at the start, later names = succession)', 'report_signature': 'signed a report as commanding',
                  'report_text': 'named as commanding in the text of a report', 'casualty_return': 'named in a heading of a return of casualties', 'state_volume': 'a state volume names him', 'abstract_return': 'named in an abstract from returns'},
    'officer': {'report_text': 'named in a report', 'casualty_list': 'named in a list of casualties', 'organization_table': 'named in the organization table', 'state_volume': 'named in a state volume'},
    'strength': {'taken_into_action': 'the report says the unit went into action with N', 'present_for_duty': 'present for duty on the date of a return', 'effective_total': 'effective total of a return',
                 'aggregate_present': 'aggregate present of a return', 'aggregate_present_and_absent': 'aggregate present and absent', 'estimate_in_report': 'an estimate or round figure given in a report ("about", "less than")',
                 'muster_or_roll': 'from muster or roll counts', 'derived': 'computed from other lines (see derived_from)'},
    'casualties': {'casualty_return': 'a row of the Return of Casualties', 'report_statement': 'stated in a report', 'corrected_return': 'a corrected or revised return', 'state_volume': 'a state volume prints it', 'derived': 'computed from other lines'},
    'arms': {'report_text': 'stated in a report', 'ordnance_return': 'stated in an ordnance or inspection return', 'regimental_history': 'a regimental history prints it', 'state_volume': 'a state volume prints it', 'derived': 'computed from other lines'},
    'guns': {'report_text': 'stated in a report', 'organization_table': 'stated in an organization table', 'ordnance_return': 'stated in an ordnance return', 'casualty_return': 'stated in a return', 'state_volume': 'a state volume prints it', 'derived': 'computed from other lines'},
    'dress': {'report_text': 'stated in a report', 'state_volume': 'a state volume prints it', 'regimental_history': 'a regimental history prints it', 'newspaper_1863': 'an 1863 newspaper prints it', 'derived': 'computed from other lines'},
    'horses': {'report_text': 'stated in a report', 'return': 'stated in a return', 'derived': 'computed from other lines'},
    'ammunition': {'report_text': 'stated in a report', 'return': 'stated in a return', 'derived': 'computed from other lines'},
    'detachment': {'organization_table': 'stated in the organization table', 'footnote': 'stated in a footnote', 'report_text': 'stated in a report', 'state_volume': 'a state volume prints it'},
}
QUOTE_MODES = {
    'exact': 'the quote is the text of the source (whitespace collapsed); it must be found, exactly and case-sensitively, at the stated offset',
    'ocr_corrected': 'the quote is the text with OCR errors corrected after reading the scanned page; it must match the source text closely at the stated offset (image block required)',
    'image_row': 'a row of a printed table (a return of casualties; a row of an abstract of strength) whose figures were read from the scanned page; the quote is the printed row label as the OCR has it (exact); value.row and value.row_columns give the figures in print order and are checked arithmetically (image block required)',
}
QUOTE_MIN, QUOTE_MAX = 12, 600

# --- a tiny schema language for the value of a line ------------------------------------------------------------------
INT, STR, BOOL, DATE = ('int',), ('str',), ('bool',), ('date',)


def i(lo=0, hi=2000000):
    return ('int', lo, hi)


def s(maxlen=400):
    return ('str', maxlen)


def en(*vals):
    return ('enum', tuple(vals))


def lst(item, lo=0, hi=60):
    return ('list', item, lo, hi)


def obj(req=None, opt=None):
    return ('obj', req or {}, opt or {})


def nul(t):
    return ('null', t)


SHARE = nul(en(*SHARES))
DATE_T = ('date',)
KILLED_T = obj(opt={'officers': nul(i()), 'enlisted': nul(i()), 'total': nul(i())})
COMBINED_T = obj(req={'kinds': lst(en('killed', 'wounded', 'missing'), 2, 3), 'total': i()}, opt={'officers': nul(i()), 'enlisted': nul(i())})     # a statement that gives two or three kinds together ("killed and wounded", "officers and men lost")
CAS_COLUMNS = ('killed_officers', 'killed_enlisted', 'wounded_officers', 'wounded_enlisted', 'missing_officers', 'missing_enlisted', 'killed', 'wounded', 'missing', 'aggregate')
CAS_LAYOUTS = (('killed_officers', 'killed_enlisted', 'wounded_officers', 'wounded_enlisted', 'missing_officers', 'missing_enlisted', 'aggregate'), ('killed', 'wounded', 'missing', 'aggregate'), ('killed', 'wounded', 'aggregate'))
WEAPON_ITEM = obj(req={'printed': s(300)}, opt={'weapon_id': nul(s(80)), 'caliber_in': nul(('num', 0.2, 12.0)), 'share': SHARE, 'count': nul(i()), 'companies': nul(s(40)), 'note': s(300)})
DRESS_ITEM = obj(req={'printed': s(300)}, opt={'item_id': nul(s(80)), 'share': SHARE, 'note': s(300)})
PIECE = obj(req={'printed': s(200), 'count': nul(i(0, 400))}, opt={'type_id': nul(s(80)), 'type_candidates': lst(s(80), 0, 8), 'note': s(300)})

FIELD_SPECS = {
    'roster': obj(req={'designation': s(200), 'kind': en(*UNIT_KINDS)},
                  opt={'place': s(300), 'engaged': en('yes', 'no', 'partly', 'not_stated'), 'detail': s(400)}),
    'commander': obj(req={'name': s(120), 'rank': s(60), 'order': i(1, 20)},
                     opt={'rank_printed': s(60), 'role': s(80), 'from': nul(DATE_T), 'to': nul(DATE_T),
                          'change': nul(obj(req={'event': en('killed', 'mortally_wounded', 'wounded', 'captured', 'relieved', 'assumed_command', 'temporarily_absent', 'died', 'other')},
                                            opt={'date': nul(DATE_T), 'detail': s(300)})), 'note': s(300)}),
    'officer': obj(req={'name': s(120), 'rank': s(60), 'role': en('field', 'staff', 'company', 'aide', 'chief_of_artillery', 'surgeon', 'other')},
                   opt={'rank_printed': s(60), 'company': nul(s(10)), 'event': nul(en('killed', 'mortally_wounded', 'wounded', 'captured', 'missing', 'other')), 'note': s(300)}),
    'strength': obj(req={'low': i(), 'high': nul(i()), 'men': en('officers_and_men', 'enlisted_only', 'officers_only', 'rank_and_file', 'aggregate', 'not_stated')},
                    opt={'officers': nul(i()), 'enlisted': nul(i()), 'companies': nul(i(1, 20)), 'scope': s(120), 'text_figure': s(160), 'note': s(300),
                         'row': lst(nul(i()), 2, 14), 'row_columns': lst(s(60), 2, 14), 'identity': nul(obj(req={'sum': lst(i(0, 13), 1, 13), 'equals': i(0, 13)})), 'label_read': s(160)}),
    'casualties': obj(req={'killed': KILLED_T, 'wounded': KILLED_T, 'missing': KILLED_T, 'total': nul(i()), 'period': DATE_T},
                      opt={'scope': s(120), 'row': lst(nul(i()), 3, 7), 'row_columns': lst(en(*CAS_COLUMNS), 3, 7), 'label_read': s(160), 'note': s(300), 'combined': lst(COMBINED_T, 1, 4)}),
    'arms': obj(req={'weapons': lst(WEAPON_ITEM, 1, 12)}, opt={'exchange': s(300), 'note': s(300)}),
    'guns': obj(req={'pieces': lst(PIECE, 1, 12), 'total': nul(i(0, 400)), 'state': en('present', 'engaged', 'lost', 'captured', 'disabled', 'recovered', 'detached')},
                opt={'scope': en('battery', 'section', 'battalion', 'brigade', 'corps', 'other'), 'note': s(300)}),
    'dress': obj(req={'items': lst(DRESS_ITEM, 1, 12)}, opt={'statement': s(400), 'note': s(300)}),
    'horses': obj(opt={'present': nul(i()), 'serviceable': nul(i()), 'unserviceable': nul(i()), 'lost': nul(i()), 'killed': nul(i()), 'note': s(300)}),
    'ammunition': obj(opt={'rounds_expended': nul(i()), 'rounds_on_hand': nul(i()), 'by_type': ('map', i()), 'note': s(300)}),
    'detachment': obj(opt={'companies_absent': lst(s(12), 0, 20), 'companies_present': nul(i(0, 40)), 'attached': nul(s(300)), 'strength_includes_detachment': nul(BOOL), 'detail': s(400)}),
}
# value paths whose numbers must be found in the quote of a text-mode documented line (derived totals are exempt)
NUMBER_PATHS = {
    'strength': ['officers', 'enlisted', 'low', 'high'],
    'casualties': ['killed.officers', 'killed.enlisted', 'killed.total', 'wounded.officers', 'wounded.enlisted', 'wounded.total', 'missing.officers', 'missing.enlisted', 'missing.total', 'combined.*.total', 'combined.*.officers', 'combined.*.enlisted'],
    'guns': ['pieces.*.count'],
    'horses': ['present', 'serviceable', 'unserviceable', 'lost', 'killed'],
    'ammunition': ['rounds_expended', 'rounds_on_hand'],
    'detachment': ['companies_present'],
}
CONFLICT_RE = re.compile(r'^[a-z0-9][a-z0-9:_.\-|]{3,160}$')
ID_RE = re.compile(r'^[a-z0-9][a-z0-9\-]{1,60}:[0-9]{3,6}$')
DATE_RE = re.compile(r'^(18[56][0-9])-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(T([01][0-9]|2[0-3]):[0-5][0-9])?(/(18[56][0-9])-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])(T([01][0-9]|2[0-3]):[0-5][0-9])?)?$')

ERRORS = collections.OrderedDict([
    ('JSON', 'the line is not a JSON object'), ('TYPE', 'type is not one of evidence, gap, source'), ('KEYS', 'a key is missing or not allowed for this line type'),
    ('ID', 'id is missing, malformed (<group>:<4 digits>), duplicated or of another group'), ('UNIT', 'unit_id is not a unit of this group (use unit_id null with unit_name and parent_unit_id for a unit the plan lacks)'),
    ('FIELD', 'field is not in the vocabulary'), ('KITFIELD', 'kit_field is required for arms and dress and must be one of the kit fields of that field'), ('TIER', 'tier is not allowed here'),
    ('BASIS', 'basis is not a token of this field'), ('VALUE', 'value does not fit the schema of the field'), ('DATE', 'as_of or a date inside value is not an ISO date, minute or range'),
    ('SOURCE', 'source_id is not in sources.json and not declared by a source line'), ('LEAD', 'a documented or inferred line cites a lead-class source'),
    ('PART', 'part does not match the source (1, 2 or 3 for Official Records, null otherwise)'), ('QUOTE', 'quote is missing, too short or too long'), ('QUOTE_NOT_FOUND', 'the quote is not in the source text'),
    ('OFFSET', 'offset is missing or is not where the quote starts'), ('PAGE', 'printed_page does not match the leaf map (or the page model of the volume)'), ('REPORT', 'report_id is not the report (or section) that contains the quote'),
    ('NUMBERS', 'a number of value is not in the quote (spelled-out numbers count); use quote_mode image_row or ocr_corrected, or waive_numbers with the reason'), ('IMAGE', 'quote_mode needs an image block (pdf_page, dpi) and, for image_row, value.row with value.row_columns for casualties or strength'),
    ('CHECK', 'an arithmetic identity of a table row fails (the figures were misread)'), ('DERIVED', 'a derived or inferred line has no derived_from or note, or cites an unknown line'), ('SUPERSEDES', 'supersedes names an unknown line'),
    ('CONFLICT', 'conflict is malformed, or two active lines of one quantity disagree and no conflict is declared'), ('GAP', 'a gap line needs searched (source ids and terms) and result'), ('DECLARE', 'a source declaration is malformed or its file is missing or its sha256 differs'),
    ('IMAGE_READ', 'a digit or an ordinal corrected to the scan (image_read, DEC-OCR-DIGIT): the page was read at 300 dpi or more; the crop file exists with its hash; the OCR reading is in the text layer at the offset; the quote differs from it only by the declared digit or ordinal tokens (or, DEC-OCR-NAME, by declared name tokens that the value of the line states and spelled numbers: at most 8, at least 1 token unchanged); digit-scan-record.json holds the same correction (verdict corrected); image_read is for quote_mode ocr_corrected only (no waiver)'),
    ('PROCEDURAL', 'a plausible-procedural line needs a note and a register_proposal'), ('TABLE', 'a documented line quotes a table row whose figures the OCR scrambled: use quote_mode image_row'),
    ('ASOF_NARROW', 'as_of (or its hour) is narrower than what the quote and note state: a point date for a stated span, an hour the text does not state, a range that misses days the text names, or an as_of that does not cover the period of the value (waive_rules)'),
    ('ASOF_HOUR', 'an hour in as_of that neither the quote, an anchor nor the text around the quote states: an hour the source does not give is invented; no waiver'),
    ('ASOF_WIDE', 'as_of is a range but the quote, an anchor or the 400 characters before and 300 after the quote name one day of it, or the value carries a single day (change.date, from, to, a one-day period) that the text does not state, or the value scope names exactly one day of the range (QC 10: "Second Division on 1 July" beside the span 1 to 3 July; waive_rules)'),
    ('ASOF_POINT', 'a point as_of on a narrative statement whose quote and note do not name that day (waive_rules)'),
    ('ASOF_REPORT_DAY', 'as_of is a range of up to four days, the 400 and 300 characters around the quote name no day, but the 6,000 characters before the quote, the opening of the report or the line\'s scope name exactly one day of it (waive_rules, with a reason that names a month and day of the range; a reason that the day "dates other matter" is read against the paragraph, see WAIVER_TRUTH)'),
    ('ASOF_PERIOD', 'value.period is a single day but as_of is a range: as_of is that day; no waiver'),
    ('CONFLICT_MEMBER', 'an alternative of a conflict set that is a component of another alternative\'s total (one day inside the return of the whole battle) or that agrees with every other member (waive_rules)'),
    ('ASOF_ARRIVAL', 'as_of begins before the day the unit\'s own lines (quote, anchor, note) give for its arrival on the field (waive_rules)'),
    ('ASOF_REPORT_ARRIVAL', 'the report of the quote has a sentence whose subject names the unit of the line, with an arrival word (arrived, reached, came, entered) directly before the field, the battle-field or Gettysburg and exactly one day of 1 to 4 July, and as_of begins earlier; a report with two such days is not judged (waive_rules)'),
    ('TIER_UNIT', 'tier documented for a unit that neither the quote nor a verified anchor names (waive_rules)'),
    ('ASOF_DAY_IN_SUPPORT', 'a day of as_of (its ends, or its one day) or the date of value.change.date stands in neither the quote, an anchor nor a verified item of as_of_basis; an inferred line may instead name the day in its note (waive_rules)'),
    ('AS_OF_BASIS', 'an as_of_basis item whose text is not in the source at its offset, lies in another report (a plain text: more than 6,000 characters from the quote), prints no such day, prints a bare day ("the 3d") without a context that prints the month, prints no year, reckons a day wrongly, is no end of as_of, or (documented line) is reckoned or a window'),
    ('ASOF_NOTE_DAY_UNPROVEN', 'an inferred line whose day is carried by the free text of the note alone while the report prints that day as the controlling day of the quote (the nearest printed mention in the scope that no other day separates from the quote): give the structured as_of_basis item, which the checker verifies, or waive the rule with the reason that the printed day is not the day of the statement (waive_rules)'),
    ('ASOF_NOTE_DAY_ONLY', 'information (warning): an inferred line whose day is carried by the note alone and that the report does not print as a controlling day: the honest range basis, counted'),
    ('SUPERSEDE_NAME', 'a commander or officer line that supersedes another line of the same man carries a shorter form of that line\'s printed name (surname alone, initials, an abbreviation): carry the fuller printed name (waive_rules)'),
    ('DAY_STUB', 'a note sentence "as_of is D: D." (the basis of the day was cut out and a restatement left): state the printed basis in as_of_basis or leave the sentence out (waive_rules)'),
    ('PROCESS_WORDING', 'free text that says how the line was made or points into the evidence file ("never applied", "Not a unit of the plan", "kit window", "the scope no longer names", "the earlier as_of", "of this file", "the next line", "second OCR", a line id such as us-1c:0033): cite the source passage instead (waive_rules)'),
    ('SENTENCE_REPEATED', 'a stretch of twelve words or a clause of five words that stands twice in one free-text member (waive_rules)'),
    ('NOTE_COPIED', 'the arms note on a dress line or the dress note on an arms line (waive_rules)'),
    ('PROCESS_PRODUCT', 'free text (note, value strings, waiver reasons) that names the product or says what the product models ("the campaign window the Battle Theatre models", "the theatre", "the animation"): state what the source says (waive_rules)'),
    ('DAY_SUPPORT_FOREIGN', 'a documented line whose day of as_of is carried in the quote and anchors only by a day token of another month or year ("on the 4th of November" for 4 July): anchor the sentence that dates it or make the line inferred (waive_rules)'),
    ('DAY_ANCHOR_FAR', 'a documented line whose day of as_of is carried only by an anchor more than 10,000 characters from the quote in a plain-text volume: anchor the sentence near the quote or make the line inferred (waive_rules)'),
    ('PRINTED_NAMES', 'a value.weapons[].printed or value.items[].printed that names a proper noun or gives a number that neither the quote nor an anchor carries (OCR damage within two letters is read as the word; spelled ordinals read as their number; waive_rules)'),
    ('TIER_UNIT_NAME', 'a documented line of a unit that is not in the plan (unit_id null) whose quote and anchors carry none of the name tokens of unit_name: anchor the heading or make the line inferred (waive_rules)'),
    ('QUOTE_NAMES_UNIT_NUM', 'the note says the quoted passage does not name the unit, but the quote carries the regiment\'s number (digits, spelled or OCR-damaged) beside its state (the plan-name reader of QUOTE_NAMES_UNIT misses spelled and damaged ordinals): delete the sentence (waive_rules)'),
    ('BASIS_ADDENDA_PAGE', 'a casualties line of the Addenda compilation of the Confederate returns (OR27-2-R427, printed page 337 and after) with the basis casualty_return: the token of that table is corrected_return (casualty_return is Guild\'s return, pp. 329-335)'),
    ('NOTE_RETURN_FIGURE', 'a casualties line whose note says the return, report, table, inscription or history gives another total for the same quantity (within half to one and two thirds of its own) and that carries neither a conflict key nor a distinct_basis: carry the two as a conflict set (waive_rules)'),
    ('ROLL_ROW_AS_PRINTED', 'a roll-read line whose value note says the roll prints a rank that its rank column or group heading does not print (a ditto for another rank, another heading), or whose note names as the date of muster a text that is not the date of the row: say that the rank at the battle is read from the remarks (waive_rules)'),
    ('QUOTE_NAMES_UNIT_DESIG', 'the note says the quoted passage does not name the unit, but the quote or an anchor carries its designation: the number beside the state (digits, spelled or OCR-damaged), the number as a regiment (\'the Eleventh regiment\'), the commander in the form that names the command (\'Meredith\'s brigade\', \'Brig. Gen. Lysander Cutler\'), or a division with its corps: delete the sentence (waive_rules)'),
    ('NOTE_TRUNCATED', 'a note that is cut off: it names a page and stops ("(OR27-1-R013 p. The quote"), it ends without a closing mark, or a name is left at its initial ("). John P."): finish the sentence (waive_rules)'),
    ('NOTE_DAY1_ARRIVAL', 'a note that says the unit was not engaged or not on the field on 1 July, or that no loss of it can be of 1 July, on a line whose as_of begins on 1 July: begin as_of on 2 July, the first day the unit\'s reports give, or say why 1 July stands (waive_rules)'),
    ('SUPERSEDE_UNDERIVED', 'an inferred commander or officer line that supersedes a documented line of the same field, carries a name that its quote and anchors do not print in full, and does not name the superseded line in derived_from: the printed name of the table line would be in no active line\'s support (waive_rules)'),
    ('NOTE_FIGURE_OCR', 'a note that gives as the figure of a report, return or table the text layer\'s misreading of a digit that another line of the same text corrected on the scan (image_read), in a sentence that does not say it is the text layer\'s reading (waive_rules)'),
    ('PAGE_LINEID_FUSED', 'a free text that gives a page fused with the number of a line of the evidence file (\'p. 157-0063\'): cite the page and the report (waive_rules)'),
    ('NOTE_STATEMENT_POINTER', 'a free text that points to another line in the words of a citation and breaks the sentence: \'the the statement on ...\', \'the statement on <title cut at 60 characters>\', a pointer with no verb after it (\'the statement on OR27-1 p. 231 the battery in the evening\'): name the passage (waive_rules)'),
    ('NOTE_EDITOR_AS_AUTHOR', 'a note that gives a chapter or a sketch of Clark\'s North Carolina Troops to Clark, the editor (\'Clark\'s Fifty-second North Carolina chapter\', \'Clark says\'): name the chapter and the author printed in its heading (waive_rules)'),
    ('ADDENDA_PREFACE_UNCONDITIONAL', 'a note that says of the Addenda to the Confederate returns (OR27-2 p. 338) that the sum of the regimental losses does not tally with the brigade totals as a fact of every row: the preface says where it does not tally (Guild\'s statement against the commanders\' numbers) and that the grand total generally adopts the commanders\' figures (waive_rules)'),
    ('NOTE_TABLE_NO_DATE', 'a note that says that the organization table of the Army of Northern Virginia carries no date: its heading prints \'at the battle of Gettysburg, July 1-3\' (waive_rules)'),
    ('BADGE_ORDER_MONTH', 'a note that dates the corps badge order to April 1863: Hooker\'s circular is of 21 March 1863 and the volumes that quote the order print no month (waive_rules)'),
    ('SHARE_ALL_HEDGED', 'an item or a weapon with share all whose printed words carry the source\'s own hedge (generally, mostly, nearly all, for the most part, usually, chiefly, principally, largely): enter most (waive_rules)'),
    ('VALUE_FACT_OUTSIDE_QUOTE', 'a free text of the value that rests on \'the sentence that follows the quotation\', \'the sentences before\', \'the next sentence\': a fact that neither the quote nor an anchor carries; extend the quote, anchor the sentence or drop the clause (waive_rules)'),
    ('NOTE_NOT_PRINTED_PRINTED', 'a note that says that the quote does not print a name when every token of the name is in the quote (waive_rules)'),
    ('TOTAL_NOT_CARRIED', 'a note that says that the total the source prints is not entered because it does not agree with the parts: carry the printed total as a rival statement of the same quantity (a conflict set) and say that it differs (waive_rules)'),
    ('SUPERSEDE_DAY', 'a line supersedes a documented line and its as_of shares no day with the as_of of that line: the table\'s printed days and name would leave the active set; keep both lines (remove supersedes, keep derived_from): two commander lines of one order whose dated windows share no day are two moments, not rivals (waive_rules)'),
    ('RETURN_SPAN_NARROWED', 'a row of a table or return (a basis dated by its heading) whose note says that as_of or period begin on the unit\'s own first day instead of the printed span: the row carries the span the return prints and the unit\'s first day goes in the note only (waive_rules)'),
    ('LIST_DAY_WIDER', 'an officer line from a list of casualties that prints no day, whose as_of is wider than one day, while another line of the same unit, surname and event (a report, a roll, a history) dates the event to one day inside it: carry that day and name the passage in the note (waive_rules)'),
    ('NOTE_NO_ANCHOR_TIE', 'a note that says \'no anchor can tie him to it\': say what the anchors print (the heading, the signature, the surname) and why the quote alone leaves the line inferred (waive_rules)'),
    ('NOTE_ASOF_UNSET_STALE', 'a note that says that as_of stays or is empty while as_of is set, or \'the date is not set (as_of is the span the text supports)\' beside a one-day as_of: say how the day was set (waive_rules)'),
    ('NOTE_COLUMN_GLOSS', 'a note that glosses the column \'aggregate present\' as the men present who are not for duty (sick, in arrest): the table prints the heading only (waive_rules)'),
    ('MOMENT_NOT_PRINTED', 'a moment (morning, afternoon, evening, night ...) whose time of day the passage does not print within 4,000 characters before and 800 after the quote or in an anchor, or a note that puts such a word in quotation marks as the source\'s own: use earlier in the day / later in the day, or anchor the printed hour (waive_rules)'),
    ('NAME_GIVEN_OUTSIDE_DOC', 'a documented line (not a table row) whose value.name carries a given name that neither the quote nor an anchor prints: make the line inferred, with derived_from where it supersedes, or carry the name as printed (DEC-QC20-NAME; waive_rules)'),
    ('NOTE_PARTS_SUM', 'a note whose (N officers, M men) split does not add to the count it follows (waive_rules)'),
    ('VALUE_NOTE_OTHER_PASSAGE', 'a documented line whose value note or detail gives a fact of another report (\'in the report of ...\'): a documented line carries what its quote or anchors print (waive_rules)'),
    ('MUSICIAN_SCOPE_UNSTATED', 'a roster line of the musicians of the army headquarters (the one shared place \'the Army of the Potomac\') whose note does not say what body the passage concerns (\'Scope of the passage: ...\'; DEC-QC20-MUSPLACE; waive_rules)'),
    ('STRAY_ANCHOR_NAME', 'an anchor that prints the surname of the man with initials or a given name that conflict with the man\'s own: it is another man of the surname (waive_rules)'),
    ('NOTE_COPIED_FAR', 'a specific note word for word on lines of different fields that quote passages that are not the same and not within 3,000 characters of each other (waive_rules)'),
    ('VALUE_NAMES', 'a person or unit named in the value is in neither the quote nor a verified anchor (waive_rules)'),
    ('FIGURE_DISAGREE', 'a casualty or strength figure differs from another accepted line of the same unit and kind over overlapping dates, with no shared conflict key and no true distinct_basis (waive_rules)'),
    ('ENLISTED', 'men enlisted_only without a quote or table columns that say the officers are left out (waive_rules)'),
    ('HEDGE', 'a bound or approximation in the quote ("less than", "about", "over" ...) on a recorded figure without the hedge field, or a hedge field the quote does not support (waive_rules)'),
    ('SAME_PASSAGE_ASOF', 'lines that quote one passage of one text (same file, same offset, same field; any group, whatever source id each group gives the text) carry different sets of as_of days: one passage, one as_of (a waiver of ASOF_SIBLING or of this code covers it)'),
    ('NOTE_ASOF_STALE', 'a note, value note, waiver or distinct_basis says "as_of is D1 to D2 Month" (or "as_of is D Month") while the line\'s as_of is another span: a stale sentence from an earlier reading (history in "(was ...)" is not read)'),
    ('COMPUTED_BOUND', 'a tier documented line whose note or waiver says that a day or bound of as_of comes from another source or report, is the month edge, the last day the state can have been in force, or is read from the next sentence: such a bound is inferred, not documented (make the line inferred, or remove the bound)'),
    ('ENGAGED_YES_UNSUPPORTED', 'a roster line with value.engaged yes whose quote and anchors state no engagement: a table row that prints a unit and its commander makes the engagement not_stated (waive_rules)'),
    ('GIVEN_NAME_UNPRINTED', 'a commander or officer line whose value.name has a given name (not an initial) that neither the quote, an anchor nor the cited text prints beside the surname: keep the printed form (initials or the surname), an expansion goes on a line that quotes the passage that prints it (waive_rules)'),
    ('BREAKDOWN_SUM', 'a strength line of officers_and_men whose officers and enlisted men (both given) do not add to its figure (waive_rules)'),
    ('DUPLICATE_LINE', 'a later line of one unit, field, kit field, day, moment, source and offset that states the value an earlier line states: the figure is carried twice (waive_rules)'),
    ('ENGAGED_MISREAD', 'a roster line with value.engaged not_stated whose quote or anchor says that the unit was not engaged (took no part, not in action): not_stated is no rival of a line that states the engagement, so a line that states it must say no (waive_rules)'),
    ('QUALIFIED_FIGURE_BOUND', 'a strength line whose hedge is an upper bound ("less than", "not more than", "could not have been greater than") with low equal to high or high null, or a lower bound ("over", "upward of", "at least") with a high that is not null: a bound is one-sided and never carries an other end the quote does not give (upper: low 0, high the bound; lower: low the bound, high null); high null is for a lower bound only (waive_rules)'),
    ('DISTINCT_BASIS_VS_CONFLICT', 'a line that is an alternative of a conflict set and says in distinct_basis that its figure is not a rival value of a line that is in the same set, or that states the figure of another alternative of the set: the sentence is false (delete it and give the other line a place in the set; waive_rules)'),
    ('SAME_PASSAGE_TIER', 'lines of one unit that quote one passage (same text, offset and opening of the quote), carry the same as_of and basis and differ in tier: one passage, one tier (waive_rules)'),
    ('DETAIL_UNITS_IN_QUOTE', 'a roster line whose value.detail names two or more units (ordinals such as 41st, 54th) that neither the quote nor an anchor prints and does not say that the list is read from the table entries that follow the heading (waive_rules)'),
    ('RANK_PRINTED_FORM', 'a value.rank_printed that carries a name or a garbled word (an OCR misreading, a stray symbol) that the quote does not print as written: give the rank as printed (waive_rules)'),
    ('RANK_NOT_PRINTED', 'value.rank First or Second Lieutenant where neither rank_printed, the quote nor an anchor prints first or second beside Lieut. (waive_rules)'),
    ('DIGITS_WAIVER_NOT_SCANNED', 'waive_numbers on a quote of the text layer of a printed source (an Official Records volume, a state volume, a regimental history, Fox, SHSP ...; any quote mode) whose waiver does not say that the scan was read and for which digit-scan-record.json holds no record of the quote as it now stands: the figure may be a text-layer misreading (waive_rules)'),
    ('ROW_ARITHMETIC', 'a value whose printed total and components do not add: officers + enlisted of a kind, killed + wounded + missing (combined figures replacing the kinds they cover) against the total, a row against its aggregate or identity, the counts of the pieces against the gun total, serviceable + unserviceable horses against present; a figure was misread, or the print itself does not add (waive_numbers with the reason and a scan record, or waive_rules)'),
    ('GAP_TERMS_COVER_FIELD', 'a gap (result not_found) none of whose searched.terms names a word of its field (a gap for bayonets that searched rifle and musket words, a gap for flags that searched dress words): the lookup says nothing of the field (search for the field\'s words and state them)'),
    ('PROCESS_TRACE', 'a note, value note, detail, scope, distinct_basis or waiver that says how or when the line was made ("QC 10", "day re-read", "the engineer\'s reading", "(was 1863-07-01/1863-07-03)"): the free text can reach shipped data, say what the source states'),
    ('ENGAGED_NO_UNSUPPORTED', 'a roster line with value.engaged no whose quote and anchors say nothing of the unit being absent from the fight (a footnote marker is not the footnote: quote or anchor it; waive_rules)'),
    ('WAIVER', 'waive_rules names no rule or gives no reason (25+ characters), is stale (no finding of its code, or cites hour bounds the line does not have) or calls an hour the kit\'s declared limits'),
    ('ANCHOR', 'an anchor is malformed, not in the source at its offset, or not in the report of the line; or it does not support what it is used for: the surname without the initial or given name of the value, a person not tied to the unit, a calendar day without the year of the line around it'),
    ('AUDIT', 'a free-text member (note, basis_note, detail, terms, ...) has wording that the packer\'s copy audit rejects, because it says how the data was made: say what the source states, not who read it'),
])
ERRORS.update([
    ('DERIVED_BADGE_NO_ASOF', 'a derived badge line (field dress, kit_field badge, basis derived) without as_of: the badge lines of every group carry 1863-07-02, the day the unit came into the fight, as a declared choice (DEC-QC20-BADGE; waive_rules)'),
    ('RETURN_ROW_FIRST_DAY', 'a row of the Union return of casualties (as_of the printed span 1-4 July) or of the Confederate return (1-3 July) of a unit that was not on the field on 1 July, whose note does not say when the unit reached the field and that no loss of it is dated 1 July (DEC-QC19-HEADING, DEC-QC20-ROWDAY; waive_rules)'),
    ('FOOTNOTE_DAY_DOCUMENTED', 'a documented line whose note says that its date follows a footnote that neither the quote nor an anchor carries: a day read from another passage is inferred (DEC-QC20-FOOTNOTE; waive_rules)'),
])
ERRORS.update([
    ('BADGE_DAY_CHOICE', 'a derived badge line (field dress, kit_field badge, basis derived) whose note does not say that as_of is a declared choice of the day on which the derived state is stated, or whose as_of begins on another day than the first day of its units in the fight (1 July for the First and Eleventh Corps, 2 July for the others) (DEC-QC21-BADGE; waive_rules)'),
    ('CONFLICT_PERIOD_KEY', 'a casualties line of a conflict set whose key names the days of the battle whose as_of begins before 1 July 1863: a count of a longer period (Guild\'s 9 June to 1 August) is no rival value of the loss at Gettysburg: no key, a distinct_basis (DEC-QC21-PERIODKEY; waive_rules)'),
    ('DOC_YEAR_UNPRINTED', 'a documented line whose as_of names a year other than 1863 that neither the quote, an anchor, an as_of_basis item nor value.text_figure prints: the year read from another passage makes the line inferred, or the sentence that prints it is an anchor (DEC-QC19-TIER, DEC-QC21-TIER; waive_rules)'),
    ('DOC_RANK_OUTSIDE', 'a documented officer or commander line whose value.rank is not printed in the quote or an anchor (the OCR spellings of the rank are read): the rank read from the organization table or another passage makes the line inferred (DEC-QC19-TIER, DEC-QC21-TIER; waive_rules)'),
    ('DOC_DAY_SEPARATED', 'a documented line (not a table row, not the undated default window 1 to 3 July) whose quote prints no day of its as_of and whose only printing of it is an anchor or an as_of_basis item that a side-heading or dateline of another day (\'July 2.\', \'JULY 3RD\') separates from the quote in the source: the printed day of a documented line is the day of the quote\'s own section; anchor the sentence that dates the quote, give as_of the days that section prints, or make the line inferred (DEC-QC22-PRINTEDDAY; waive_rules)'),
    ('DERIVED_ON_ALTERNATIVE', 'a derived line (a sum, difference or count) that cites a line which is an alternative of a conflict set and whose note does not say that the figure rests on one alternative (the word alternative): name the alternative and the figure under the other (DEC-QC22-DERIVEDALT; waive_rules)'),
    ('DAY_FROM_MUSTER', 'a dress or arms line of inferred tier and one day whose as_of_basis prints the muster, the organization or the enlistment of the regiment as that day, and whose note does not say that it is a declared choice of the day from which the state is stated (DEC-QC22-MUSTERDAY; waive_rules)'),
    ('DOC_PLACE_UNANCHORED', 'a documented roster line of a list (basis other than a table) whose value.place names a brigade, division or battalion by a proper name that neither the quote nor an anchor prints: the heading that groups the rows is an anchor, or the line is inferred (DEC-QC22-LISTHEADING; waive_rules)'),
])
ERRORS.update([
    ('BADGE_BEFORE_CIRCULAR', 'a dress line of a corps or division badge of the system of Hooker\'s circular of 21 March 1863 (item_id badge_I_ to badge_XII_, or a badge line that prints trefoil, lozenge, crescent, Maltese cross or clover-leaf) whose as_of begins before that day: the badge cannot have been worn before the first order respecting corps badges (DEC-QC23-BADGE; waive_rules)'),
    ('DOC_BATTERY_UNNAMED', 'a documented line (not a table row) of one of the batteries of a regiment whose quote and anchors print neither the battery\'s letter nor its commander\'s name: the passage names the regiment or another battery, and the unit is read from another passage, which makes the line inferred (DEC-QC19-TIER, DEC-QC23-BATTERYNAME; waive_rules)'),
    ('MOMENT_SPAN_WIDE', 'a strength line whose quote gives a figure at one moment (at the commencement of the action, on going into the fight, when the battle commenced) while as_of spans more than one day: the state is of the day on which the unit went in (DEC-QC23-MOMENT; waive_rules)'),
    ('ONEDAY_REPORT_WIDE', 'an officer, commander or casualty-list line of a person event whose as_of spans more than one day while the held report of the man\'s regiment (matched on the clean title of the index) prints the regiment\'s only fight on one of those days and two words of fight or fewer for another: the line takes the day of the report at tier inferred with the passage named, or carries a waiver that says where the report prints a fight on the other day (DEC-QC22-ONEDAYREPORT, DEC-QC23-ONEDAYREGT; waive_rules)'),
    ('NOLOSS_DAY_IN_SPAN', 'a strength or casualties line of a regiment, or an officer line of a person event, whose as_of spans more than one day of 1 to 4 July while the held report of the regiment (matched on the clean title of the index) prints its fight on one day of the span and says of another day of it that the regiment had no loss, no casualties, was not actively engaged or that its movements were unimportant (\'no further casualties\' reads for every day after the fight): the figure or the man\'s loss is of the day of the fight, at tier inferred with the passage named, or the line carries a waiver that says where the report prints a loss on the other day (DEC-QC22-ONEDAYREPORT, DEC-QC23C-NOLOSSDAY; waive_rules)'),
])
ERRORS.update([
    ('NOTE_DAYTOKEN_MISREAD', 'a note, waiver or distinct_basis that cites, in quotation marks or after a verb of printing, a day token of the text layer of an Official Records volume that qc24/DAYTOKENS.json marks as misread (the scan prints another day: \'July 3\' for \'July 2\', \'the 3d\' for \'the 2d\') in a report that the line cites or holds, when the sentence does not say that the text layer misprints it: cite what the scan prints (DEC-QC24B-DAYTOKENS; waive_rules)'),
    ('SUPPORT_DAYTOKEN_MISREAD', 'a quote, anchor, as_of_basis text or context of an Official Records line that holds, at its place in the source, a day token that qc24/DAYTOKENS.json marks as misread: correct the quote with image_read, cut the anchor or the context short of the token, or carry the claim by another passage (DEC-QC24B-DAYTOKENS; waive_rules)'),
    ('FIGURE_TOKEN_MISREAD', 'a quote, anchor, as_of_basis text or context of an Official Records line that holds, at its place in the source, a figure token of the text layer that qc25/FIGURETOKENS.json marks misread-by-text-layer (the scan prints another figure), or a value that carries the layer\'s figure where the quote prints the scan\'s: correct the quote with image_read (ocr_corrected), cut the anchor or the basis text short of the figure, or carry the claim by another passage (DEC-QC25A-FIGURETOKENS; waive_rules)'),
    ('REPORT_RETURN_NO_KEY', 'a casualties line whose basis is not a return and whose note or value.note says that the return (the revised statement, the addenda) gives another total than the line states (the sum of its kinds, its combined figure or value.total), with no conflict key, no distinct_basis and no supersession: the report figure and the return figure of one unit are alternatives of one conflict set (alt A the return row, alt B the report), or distinct_basis says why they are not rivals (they agree on every kind they share and the return adds a kind the report does not count) (DEC-QC25C-RETURNKEY; waive_rules)'),
    ('TIER_SIBLING_QUOTE', 'an inferred commander line of an organization table whose value is printed by its quote and whose unit, source, offset, quote and days are those of a documented line of the same file (the roster line of the same row): the tier of a table row is the table\'s (DEC-QC25C-SIBLINGTIER; waive_rules)'),
    ('ASSUMED_COMMAND_UNPRINTED', 'a commander line that claims a day for value.change.event assumed_command (change.date), or is documented, while neither the quote nor an anchor prints the assuming of the command (devolved, assumed, took command, succeeded, relinquished, turned it over): "in command" and a signature print the man in command, not the day he took it; set the event to other or anchor the sentence that prints the assuming (DEC-QC25C-ASSUMED; waive_rules)'),
    ('NAME_TOKEN_MISREAD_HELD', 'a quote, anchor or as_of_basis text of a line of a volume of which a scan PDF is held that holds, at its place in the source, a word of a name that qc25/FIGURETOKENS-HELD.json marks as the text layer\'s misprint (the scan prints another word: Eandall for Randall, Coips for Corps): correct the quote with image_read (ocr_corrected, kind name), cut the anchor short of the word, or waive with the scan\'s word (DEC-QC25C-HELDVOLUMES)'),
    ('NOTE_FIGURE_MISREAD', 'a note, waiver or distinct_basis that cites, in quotation marks or after a verb of printing, a figure of the text layer of an Official Records volume that qc25/FIGURETOKENS.json marks misread (the scan prints another figure) in a report or on a page that the line cites, when the sentence does not say that the text layer misprints it: cite what the scan prints (DEC-QC25A-FIGURETOKENS; waive_rules)'),
    ('NOTE_REPORT_DATE_MISREAD', 'a note, waiver or distinct_basis that gives, as the date of a report it names (by its id) or of the report of its own quote, the day that the text layer prints in the dateline of that report (its first 420 characters) and that qc24/DAYTOKENS.json marks misread (\'31 August\' for the scan\'s \'21 August\'), whatever the verb or the quotation marks: cite what the scan prints (DEC-QC25B-REPORTDATE; waive_rules)'),
    ('NAME_TOKEN_MISREAD', 'a quote, anchor or as_of_basis text of an Official Records line that holds, at its place in the source, a word of a name that qc25/NAMETOKENS.json marks misread-by-text-layer (the scan prints another letter: Kice for Rice, Boiling for Bolling, the initial E for R) when no note of the line names the layer\'s word as the misprint: correct the quote with image_read (ocr_corrected, kind name), cut the anchor, or waive with the scan reading (DEC-QC25B-NAMETOKENS)'),
    ('NOTE_UNIT_ATTRIBUTION', 'a note that glosses the unit of the line with a brigade or a division ("(Second Brigade, Second Division, Cavalry Corps)") that disagrees with the place of the unit\'s own roster line: the table of the order of battle decides (DEC-QC25B-UNITATTR; waive_rules)'),
    ('NOTE_TIME_OF_DAY_UNPRINTED', 'a note that puts a time of day on a day outside quotation marks ("on the evening of 2 July") when the held text prints no such time word within 1,500 characters before and 800 after the quote or in an anchor and the sentence does not say that the time is a derivation (DEC-QC25B-TIMEOFDAY; waive_rules)'),
])
ERRORS.update([
    ('NULL_ASOF_DATED_NOTE', 'an evidence line without as_of whose note gives a full date (day, month and year) in its first 160 characters as the date of the report, the paper or the order it cites, and does not say that the line carries no day ("the passage prints no day", "the line carries no as_of", "not established"): date the line (as_of with the printed bound, as_of_basis) or say why it stays undated (DEC-QC26B-NULLASOF; waive_rules)'),
    ('TIER_COMMANDER_ANCHORED', 'an inferred commander line of an organization table whose note says that the unit\'s designation is printed "in the row just before the quote" while an anchor of the line holds the man\'s name beside the unit: the anchor is the row, so the line is documented like its roster row and the commanders of the same row (DEC-QC25C-SIBLINGTIER, DEC-QC26B-ANCHORROW; waive_rules)'),
    ('ADDENDA_FOOTNOTE_OWN_REPORT', 'a casualties line that is a footnote of the Addenda return ("According to regimental reports, the total loss was") and is documented, or whose note does not say that the footnote prints no day and does not name the regiment\'s own report that gives the days: the family is inferred and carries the days of the regiment\'s own report (DEC-QC23C-ADDENDAFOOTNOTE, DEC-QC26B-ADDENDAFOOTNOTE; waive_rules)'),
    ('ASOF_BEFORE_LEDGER_ARRIVAL', 'a line that is not a table or return row (any field: dress, arms, officer, commander, roster, flag or colour, strength, casualties ...) whose as_of begins on a day before the gate day of its unit in the arrival ledger (PDF B.2.4, history/arrivals.json: printed_clock, date_floor, children_min gates) and whose quote, anchors and as_of_basis do not print that first day: begin as_of on the day the unit reached the field, or waive the rule with the printed reason that the line is of the march or of a list that carries the span of the battle (DEC-QC27B-ARRIVALLEDGER; waive_rules)'),
    ('WEAPONS_COMPANIES_UNCARRIED', 'an arms line whose quote prints companies (company A, four of the companies, the other six companies) and whose value.weapons items carry no companies member: put the printed companies on the item they arm (DEC-QC27B-VALUES; waive_rules where the companies are not those of the arms stated)'),
    ('SUPERSEDE_CAVEAT_LOST', 'a line that supersedes another line of its group and whose notes carry none of the caveat that the superseded line states of the source\'s own figure (per the volume, the volume says elsewhere, present for duty at the last roll-call): the caveat travels with the figure (DEC-QC25C-VALUES, DEC-QC27B-CAVEAT; waive_rules)'),
    ('ANCHOR_AFTER_SIGNATURE', 'an anchor that stands across the signature of a report from the quote (the text between them holds a closing formula and a signature line): the sentence belongs to another report of the same record number and does not date the quote; anchor a sentence of the quote\'s own report (DEC-QC22-PRINTEDDAY, DEC-QC27B-ANCHORSIGNATURE; waive_rules)'),
    ('CROP_TOKEN_MISSING', 'an image_read line whose stored crop does not show the corrected token (the second engine, tesseract, reads the crop: every printed side of `changes` must be among its words and 0.5 of the words of printed_reading): the crop shows the row above or below the quote; re-crop to the located row of the line\'s own quote at 300 dpi (DEC-QC26A-CROPS; waive_rules)'),
    ('NOTE_LEAF_LOCATOR', 'a note, value note or detail that locates a passage by "leaf N" ("leaf 523 of the item"): a leaf number is printed in no book (the number was an entry of the volume\'s page index, 1 to 9 leaves from the leaf); cite the printed page; a sentence that names the held PDF or a scan is not read (DEC-QC26A-LEAFNOTES; waive_rules)'),
    ('SOURCE_BEYOND_VOLUME_END', 'a line whose quote or anchor lies beyond the end of the volume that its source id names (the work ends at the `range` of its volume in statevol_index.json, or 12,000 characters after its last running head): the archive item binds another work there (Bigelow, The Campaign of Chancellorsville, after New York at Gettysburg vol. 2); cite that work by its own source id (DEC-QC26A-BIGELOW; waive_rules)'),
    ('VALUE_DATUM_NOT_CARRIED', 'a casualties line whose quote prints a figure beside a kind word (killed, wounded, missing, captured, prisoners: "4 Missing", "Killed 16", "Killed and died of wounds, 3 officers and 50 men") while the value carries no figure at all for that kind (the kind is {} and no combined entry covers it): enter the figure, or say in a waiver why the quote\'s figure is another line\'s; a note that mentions the figure does not carry it (DEC-QC26A-KINDFIGURES; waive_rules)'),
    ('PAGE_RANGE_DETERMINABLE', 'an evidence line whose printed_page is the range string "a-b" of the page model of a state volume: the quote stands on one page, which the running head or the folio of the held scan prints (a quote that runs over a page break gives printed_page_end); give the integer, or waive the rule with the reason that no held scan shows the page (DEC-QC27C-RANGE; waive_rules)'),
    ('NOTE_FALSE_CORRECTION_CLAIM', 'a note that says the corrected quote was read from the scan where the line has no quote_mode ocr_corrected or image_row: the quote is the text layer as it stands; correct it (image_read where a name or a digit is corrected) or say what the layer prints and what the scan prints (DEC-FP1G-CORRECTION; waive_rules)'),
    ('LABEL_READ_ORDINAL', 'a return row of an Official Records source whose value.label_read reads an ordinal as 2nd, 3rd, 22nd where the page prints 2d, 3d, 22d: label_read is the label as the scan prints it (DEC-FP1G-LABELORD; advisory: a warning until the other groups are fixed)'),
    ('VALUE_PRINTED_LAYER_MISPRINT', "a weapon or piece whose value printed carries the text layer's letter for a digit (lO-pounder for 10-pounder): printed holds what the page prints (DEC-FP1G-PRINTED; advisory)"),
    ('DAMAGED_QUOTE_NOTE_SILENT', 'a line whose quote keeps text-layer damage (a backslash, caret, angle bracket, square or a digit inside a word) in exact mode where neither the note nor a value note says that the layer is damaged or what the scan prints (DEC-FP1G-DAMAGE; advisory)'),
    ('LABEL_READ_MULTI_ROW', 'a value.label_read that names two or more corps (the text layer runs the labels of several rows together): label_read is the label of the one row whose figures the line carries (DEC-FP1A-LABELROW; waive_rules)'),
    ('VALUE_NOTE_FRAGMENT', 'a value.note or value.detail that ends with a semicolon, comma or colon: an unfinished clause (DEC-FP1A-FRAGMENT; waive_rules)'),
    ('KILLED_ROW_SERVICE_AFTER', 'a killed or mortally wounded officer line whose note says that the dates of the row keep him in the service after 3 July 1863: the last date of the row is the day of his death (DEC-FP1A-KILLEDROW; waive_rules)'),
    ('SCAN_HELD_CLAIMED_UNHELD', 'a note, value note or waiver that says the scan of the volume is not held where a PDF of the line\'s source is held (qc25/HELD-INVENTORY.json): read the page and say what it prints (DEC-FP1A-SCANHELD; waive_rules; warning until the other lanes land)'),
    ('NOTE_LAYER_ORDER_FALSE', 'a note that says the text layer runs the words of the line out of order while the layer string it quotes and the scan reading it gives run word for word in the same order: the layer misprints letters (FP1, lane C)'),
    ('NOTE_LAYER_MISQUOTE', 'a note that states as printed what the text layer misprints and the scan contradicts, or an error of reading found by the FP1 second readers (table MISQUOTES of kit_evidence_fp1c.py: Lockwood July 3, Thomson 234, Dobke 33 miles, Creighton 365, Hawley 339, Schenck 3 p. m., Howard to Meade, Greene night of the 3d, swords on the evening, spring camp near Stafford)'),
    ('STRENGTH_CAVEAT_NOT_CARRIED', 'the strength line of the Total row of the Eleventh or Twelfth Army Corps of the consolidated return of 4 July (OR27-1-R008 p. 153) whose scope does not carry the footnote of the Artillery Brigade row that the total includes (Does not include Battery K, First Ohio Light Artillery / Battery M, First New York Light Artillery)'),
    ('SCAN_HELD_WAIVER_FALSE', 'a note or waiver that says that no scan of the volume is held where the volume of the source is in qc25/HELD-INVENTORY.json (advisory)'),
    ('TIME_OF_DAY_NOTE_VS_BASIS', 'a note that says evening where the as_of_basis text of the line prints afternoon and no quote, anchor or basis prints evening (advisory)'),
])
ERRORS.update([
    ('NOTE_LINE_POINTER', 'a free-text member (note, value.note, an item note, waive_numbers, a waiver reason) that points at another evidence line with "(next line)", "(previous line)", "(line above)", "(line below)" or "see its note": the shipped text is read without the file order (kit_evidence_fp1d.py)'),
    ('NOTE_REANCHORED', 'a note that says the line was re-anchored to the re-fetched text of the source (see the source line): an edit history that also points at a line of the file (DEC-QC23-EDITHISTORY; kit_evidence_fp1d.py)'),
    ('NOTE_TITLE_CUT', 'a note that cites a work by a title cut in the middle of a word or of the title ("a History of the 148th Pennsylvan p. 760"): the citation cannot be followed (kit_evidence_fp1d.py)'),
])
ERRORS.update([
    ('NOTE_OTHER_UNIT_SENTENCE', 'a note, waiver, anchor or basis text that cites, as the dating of a unit\'s state, a sentence that the source prints of another unit (Banes p. 15 "organized ... between the 14th of August and the 31st of September, 1861" is the 106th Pennsylvania\'s, cited for the 69th, 71st and 72d): cite the passage that names this unit, or declare the bound as a choice (DEC-FP1B-OTHERUNIT; waive_rules)'),
    ('NOTE_FOX_STATE_VOLUME', 'a note that calls Fox\'s Regimental Losses (FOX-1889) "the <State> volume" ("the Ohio volume (FOX-1889 p. 312-313)"): Fox is one national book; name it "Fox, Regimental Losses (FOX-1889 p. N)" with the page of the passage (DEC-FP1B-FOXLABEL; waive_rules)'),
    ('ANCHOR_LAYER_MISPRINT', 'an anchor that copies a known misprint of the text layer where the scan prints the word ("WILLAKD\'S" for WILLARD\'S): cut the anchor short of the damaged word or waive with the scan reading (DEC-FP1B-ANCHORMISPRINT; waive_rules)'),
    ('ORGTABLE_DIVISION_CLAUSE', 'an organization-table line of a Second Division unit whose note dates the arrival by Hays\'s report (R115, the Third Division), or of a Third Division unit by Harrow\'s (R099): the template clause of one division copied onto the other (DEC-FP1B-DIVCLAUSE; waive_rules)'),
    ('COMBINED_KINDS_UNPRINTED', 'a casualty value whose `combined` entry names killed/wounded/missing where the quote prints none of those words and the note does not say the kinds are not printed: carry the aggregate with no kinds, or say on what the kinds rest (DEC-FP1B-KINDS; advisory until promoted; waive_rules)'),
])
ERRORS.update([
    ('NOTE_MEADE_MISQUOTE', 'a note that quotes General Meade\'s report (OR27-1-R006, p. 116) in the text layer\'s misreading, "At 3 p. m. the Sixth Corps arrived, after a march of 33 miles": the scan prints 2 p. m. and 32 miles (kit_evidence_qc27a.MISQUOTES lists the scan-contradicted sentences a note may not quote)'),
    ('NOTE_PAGE_BEYOND_REPORT', 'a note that cites a report of the Official Records as "R### pp. A-B" where B is a page that holds only the running head and the title of the next report: the index ends a record there; qc27/REPORT-LAST-PAGES.json gives the last page that has text of the report (the citation of a page beyond the end of the report)'),
    ('NOTE_DPI_RECORD', 'a note or value note that names the resolution of a scan reading ("read at 400 dpi", "(300 dpi)") where no record of the line carries a reading at that dpi: image.dpi, image_read.dpi, the entry of digit-scan-record.json (lines: the dpi of its method; note_readings: dpi or dpis for the line); read the scan again at the stated dpi and record it, or say the dpi of the recorded reading'),
    ('CROP_TOKEN_ABSENT', 'an image_read line whose stored crop does not show a changed token of its reading: every printed side of `changes` must be among the words that one of two engines reads in the crop (tesseract, qc26/CROPTOKENS.json, and tesseract on the enlarged, thresholded crop, qc27/CROPTOKENS2.json); a token that neither reads is excused only by a waiver that says the crop was viewed at 300 dpi and what it shows'),
    ('NOTE_SPAN_ONE_DATE', 'the template sentence "The quoted passage and its anchors give no day; N July 1863 are the span the statement describes" with one date where as_of is a span: both ends of the span are named'),
    ('AS_OF_CONTEXT_AFTER', 'an as_of_basis item of an Official Records line whose context (the dateline that supplies the year) lies more than 400 characters after the text of the item: a dateline heads its report, so a later one is the dateline of another report of the same record'),
])
ERRORS.update([
    ('BADGE_COLOUR_BY_DIVISION', "a badge line of a battery (kit_field badge, unit id '-art-') whose value note says that the colour is the division's by the circular: a battery stands in the corps artillery brigade, in no division, so the circular of 21 March 1863 gives it no colour (kit_evidence_fp1e.py)"),
    ('BADGE_START_UNPLACED', 'a badge line of a battery whose as_of begins on 21 March 1863 while the held organization tables of OR-25-1 (31 January and 31 May 1863) do not list the battery in the same corps on both dates (fp1/fix/BADGE-BRACKET.json): the start is the day the held table first places it in the corps'),
    ('ROW_PAIR_SCOPE', "a casualties line read from a return row that is one row for two batteries together ('Batteries F and K') whose scope says 'battery': say 'consolidated Batteries F and K', as the strength lines of the pair do"),
    ('SAME_FIGURE_TWO_UNITS', 'two lines of different units with the same source, offset, field and value (one count for a consolidated command stored on both) of which this one says in neither scope nor note that the figure is one count for the two together and not additive (advisory)'),
    ('NOTE_PAGE_END_NO_FIELD', "a note that names the page of the end of the quote ('p. 234 for the end') on a line without printed_page_end"),
    ('OCR_CORRECTED_IS_LAYER', "quote_mode ocr_corrected, no image_read, and the quote is the text layer's own text at the offset: nothing was corrected (advisory)"),
    ('NOTE_HEADING_OF_PART', "a note that says a unit 'is named by the heading of its part of the report' (DEC-QC21-TIERSENTENCE: the sentence is false; advisory)"),
    ('DOC_HISTORY_YEAR_UNPRINTED', 'a documented regimental-history line whose as_of year is printed by neither the quote, an anchor nor the context of an as_of_basis item (DEC-QC21-TIER; advisory)'),
])
ERRORS.update([
    ('MEN_SPLIT_UNPRINTED', "a strength line of a statement basis (taken_into_action, estimate_in_report, muster_or_roll) whose value.men is officers_and_men while neither the quote, an anchor, value.text_figure nor a breakdown in the value (officers, enlisted) prints a split of officers and men ('Number engaged, 275', 'out of 382 engaged', 'numbered about three hundred and fifty'): the value is not_stated, or the sentence that prints the split is an anchor (DEC-QC24C-MENSPLIT; waive_rules)"),
    ('DOC_TABLE_DESIGNATION_UNANCHORED', 'a documented organization-table roster line whose value.designation (or, for a line whose unit_id is null, the top-level unit_name) names the unit with a proper name (a battalion, a nickname) that neither the quote nor an anchor prints and that neither value.detail nor the note says where it comes from: the heading that prints the name is an anchor of the row, a name read from another passage leaves the designation for value.detail with its source named, or the row is inferred (DEC-QC24C-TABLEHEADING; waive_rules)'),
    ('VALUE_NOTE_GLOSS', "a note inside the value of a line (value.note, value.items[].note, value.weapons[].note) that says what 'the kit' marks, holds or has (a statement about the product's own tables), or, of an arms, dress, ammunition or gun line, says that the catalog has no item for a thing described with a word that neither the quote, an anchor nor the printed words of the value print ('flintlock-converted' for 'altered smooth-bore muskets'): the note says what the source prints and what the catalog lacks (DEC-QC24C-VALUEGLOSS; waive_rules)"),
])
ERRORS.update([
    ('NOTE_LETTER_ADDRESSEE', 'a note of a line from the Adjutant-General\'s letters printed in Pennsylvania at Gettysburg that gives the Pennsylvania Board of Commissioners (or its Secretary, or the Pennsylvania Gettysburg commission) as the addressee when the letter is headed to another man, or that dates the letter in another month than its heading: name the addressee and the day the heading prints (DEC-QC21-LETTER; waive_rules)'),
    ('NOTE_LETTER_UNPRINTED', 'a note of such a line that gives the letter the day before the march, or the last return before the battle, or quotes "not of record" where the paragraph of the letter prints no such phrase: say what the paragraph prints (DEC-QC21-LETTER; waive_rules)'),
    ('NOTE_UNIT_ONLY_HEADING', 'a note of an inferred line that says that the unit is named only by the heading, or that no single passage holds both the man and the unit, while one passage (the quote or an anchor) holds both or an anchor that names the unit stands within 700 characters before the quote: say where the unit is named (DEC-QC21-TIERSENTENCE; waive_rules)'),
    ('NOTE_NEAREST_LABEL_OWN', 'a note of an image_row line that says that the quote is the nearest printed label (or the heading of the brigade) when the quote is the row\'s own label, the text layer\'s reading of value.label_read: say that it is the row\'s own label (DEC-QC21-ROWLABEL; waive_rules)'),
    ('NOTE_RETURN_COLUMNS', 'a note of a row of the Army of Northern Virginia abstract (OR27-2 pp. 291-292) that gives the field return of 20 July the column effective total present: say which return the row is of and which columns it prints (DEC-QC21-RETURNCOLS; waive_rules)'),
    ('NOTE_SCOPE_ARMY_WIDE', 'the note "Army-wide statement of Early about the whole army" on the shoe sentence of the Autobiographical Sketch: the sentence follows the inspection reports of Early\'s own division and names neither the division nor the army (DEC-QC21-EARLYSHOES; waive_rules)'),
    ('PRINTED_SUM_NOT_SAID', 'a line whose print does not add (the aggregate of a three-column return against present for duty, or a waived ROW_ARITHMETIC reason that says the print does not add) whose note does not state the mismatch and carry the printed figure (DEC-QC21-PRINTSUM; waive_rules)'),
    ('TOTAL_ROW_OTHER_BRIGADE', 'an image_row line whose label_read is the Total of a brigade and whose quote is the next brigade\'s heading (the text layer runs the label into it), with no anchor that names the brigade: anchor the heading above the row (waive_rules)'),
    ('SHOES_ITEM_NOT_FOOTWEAR', 'a dress line of kit field shoes with an item whose printed words name no footwear ("ragged" is clothing): keep it in the statement, carry only the footwear item (waive_rules)'),
    ('VALUE_NOTE_TRUNCATED', 'a free text of the value (note, detail, a weapon\'s or an item\'s note) of exactly the 300 characters the contract allows that ends without a full stop: cut at the cap (waive_rules)'),
    ('SHARE_BELOW_PRINTED_WORD', 'an item with share some or minority whose note or whose quote says "predominate" (a majority word): share most (waive_rules)'),
    ('STATEMENT_QUANTIFIER', 'a dress statement that says "many" where the quote says "a few" (waive_rules)'),
    ('NOTE_FIRST_NAMED_AFTER', 'a note that says that a day is first named after the quote when the passage names it before the quote (waive_rules)'),
])
ERRORS.update([
    ('CITATION_YEAR_MISMATCH', "a note that cites the line's source as 'Surname, YYYY' where the title of the source prints the same surname with another year (FP2 lane P: 'Warren, 1889' for the book printed 1890; waive_rules)"),
    ('SUPERSEDES_OTHER_FACT', 'a line that supersedes a line of another unit or field, or an officer or commander line that supersedes a line that states another event of the man: two printed facts stay two live lines (DEC-FP1A-SUPERSEDE; waive_rules)'),
    ('SPAN_SENTENCE_DAYS_PRINTED', "the template sentence 'N and M are the span the statement describes' on a line whose as_of_basis prints both ends of the span: the days come from the unit's own report (waive_rules)"),
    ('BASIS_KIND_NOT_NAMED', 'a strength line of the basis taken_into_action or present_for_duty whose quote says only that the men numbered or marched and names no kind of figure: such a statement is estimate_in_report (DEC-QC27B-BASISKIND; advisory)'),
])
ERRORS.update([
    ('NOTE_HUMPHREYS_MIDNIGHT', 'a note that gives Humphreys\' report (OR27-1-R158) as the source of "about midnight" or of the division reaching the field at midnight: R158 prints "bivouacking at 1 a. m. on July 2 about 1 mile from Gettysburg"; "about midnight" is Brewster\'s (R169), Carr\'s report (R160) has 1.30 a. m. (DEC-QC22-HUMPHREYS; waive_rules)'),
    ('NOTE_ORGTABLE_PAGE', 'a note that cites the organization table (OR27-1-R009 or OR27-2-R424) at a page that is none of the pages of the unit\'s own table lines of the group (a footnote of the table is not read): cite the page of the unit\'s row (DEC-QC22-TABLEPAGE; waive_rules)'),
    ('RETURN_ROW_FIRST_DAY_LATE', 'a return row (or a table line of the First Virginia Artillery\'s batteries) of a unit that was not on the field or not engaged on 1 July that RETURN_ROW_FIRST_DAY does not read (the artillery brigades of the Second, Third, Fifth, Sixth and Twelfth Corps, the Cavalry Reserve Brigade, the Second and Third Cavalry Divisions, Johnson\'s and Anderson\'s divisions and their artillery, the First Corps artillery, Stuart\'s brigades), whose note does not say when the unit reached the field and that no loss of it is dated 1 July (DEC-QC20-ROWDAY, DEC-QC22-ROWDAY2; waive_rules)'),
    ('BRIGADE_NAME_NOT_PRINTED', 'a documented organization-table roster line whose value names the brigade by a commander\'s name with the table\'s ordinal heading in brackets when that name is printed neither in the quote, an anchor nor the 3,000 characters of the table before the quote: the name read from another passage makes the line inferred (DEC-QC22-BRIGADENAME; waive_rules)'),
])
ERRORS.update([
    ('NOTE_BRIGADE_ARRIVAL', 'a note that gives a unit the arrival of another body: the night arrival of the head of the division (the First and Second Brigades) for a unit of Burling\'s Third Brigade (left at Emmitsburg on 1 July, joined at 9 a. m. on 2 July: OR27-1-R158 p. 531, R160 p. 543, R174 pp. 570-571), the arrival of Stuart\'s column for Jones\' brigade (left in Virginia, OR27-2-R565 p. 692), the arrival of the Third Division of the Second Corps for a unit of the Second (DEC-QC23-BRIGADEARRIVAL; waive_rules)'),
    ('NOTE_TEMPLATE_DAY', 'a note that says that a day "is stated here" and names no day before the sentence (DEC-QC23-TEMPLATEDAY; waive_rules)'),
    ('REVISED_STATEMENT_NO_KEY', 'a casualties line whose note or value note names the revised statement of the return and that carries no conflict key and no distinct_basis: the report figure and the revised return are two alternatives of one conflict set whatever the footnote says (DEC-QC22-REVISED, DEC-QC23-REVISEDKEY; waive_rules where the figure equals the revised statement or counts another quantity)'),
    ('NOTE_PAGE_OF_PASSAGE', 'a note that quotes a passage of the Official Records and cites it at a page other than the page(s) on which the held text prints the passage (the quotation is located in the volume, in the cited report where one is named): cite the page of the passage (DEC-QC23-PASSAGEPAGE; waive_rules)'),
    ('NOTE_SOURCE_NOT_HELD', 'a note that cites an Official Records volume that is neither held (series I volumes 25, 27, 29; series III volume 2) nor printed in the source within 3,000 characters of the quote: a locator that the source does not print is not carried (DEC-QC23-SOURCEHELD; waive_rules)'),
    ('NOTE_EDIT_HISTORY', 'a note that narrates an earlier version of the line (the earlier bounds, the earlier statement withdrawn): a note carries source reasoning only (DEC-QC23-EDITHISTORY; waive_rules)'),
])
ERRORS.update([
    ('NOTE_QUOTE_UNPRINTED', 'a phrase that a note puts in quotation marks (not the line\'s own quote, an anchor or a printed form of its value) that no held text the note can mean prints, after case, spacing, punctuation, hyphenation, OCR letters and an approximate reading of damaged words are set aside: the window of the quote, the reports the note cites, the sources of the group (DEC-QC24A-NOTECLAIMS; waive_rules)'),
    ('NOTE_PAGE_OF_CLAIM', 'a note that cites a report of the Official Records at a page ("R013 p. 176") beside a figure that the held text of that report prints on another page of it: cite the page on which the figure stands (DEC-QC24A-NOTECLAIMS; waive_rules)'),
    ('NOTE_DAYHOUR_UNPRINTED', 'a day ("the 2d", "July 3") or an hour ("9 a. m.") that a sentence of a note gives, after a verb of saying, as what a cited report prints, when the held text of that report prints no such day or hour (DEC-QC24A-NOTECLAIMS; waive_rules)'),
    ('NOTE_NAME_UNPRINTED', 'a place or a name that a note says the passage, the report or the page names or prints, when neither the quote, the anchors nor the window of the quote in the source prints it (DEC-QC24A-NOTECLAIMS; waive_rules)'),
    ('NOTE_DISTANCE_OF_CLAIM', 'a note that says how far a quoted passage stands from the quote of the line (\'about 5,300 characters before the quote\', \'two pages before\', \'the 6,000 characters before the quote name only 2 July\') when the source prints the words on the other side of the quote, or at another distance than the one said (a page is 1,500 to 4,500 characters), or prints other days in that window (DEC-QC24A-NOTECLAIMS; waive_rules)'),
])
ERRORS.update([
    ('FP1H_ORDINAL_LABEL_ND', 'value.label_read of an Official Records line that reads an ordinal as 2nd, 3rd, 22nd or 42nd: the volume prints 2d, 3d, 22d, 42d and label_read carries what the scan prints (FP1 lane H; warning while cs-anderson, cs-early and us-1c hold hits)'),
    ('FP1H_ROW_LABEL_CALLED_HEADING', 'a note that says "the quote is a heading and the row is read from the scan" where the quote is the row\'s own label (label_read): use the own-label sentence (FP1 lane H, DEC-QC21-ROWLABEL)'),
    ('FP1H_PLACE_NOT_PRINTED', 'an Official Records note that names Willoughby Run: no report of vol. 27 prints the name (FP1 lane H)'),
    ('FP1H_EARLY_WAIVER_ONLY_DAY', 'a waiver that says 11 June is the only day near Early\'s shoe or arms sentence: the page prints 10 June before it and 11 June after it (FP1 lane H)'),
    ('FP1H_NOTE_QUOTATION_INSIDE_REPORT', 'a note that calls Shepard\'s flag paragraph (R552 p. 647) a quotation inside another officer\'s report or quoted as written by the brigade\'s regimental commander: it is Shepard\'s own account (FP1 lane H)'),
    ('FP1H_ALEXANDER_PAGE_ADDS', 'a note on Alexander\'s table of the reorganized army that says the page adds that the figures are the returns of May 31: the sentence is the first of the next page, p. 369 (FP1 lane H; warning while cs-anderson and cs-early hold hits)'),
    ('FP1H_BENNING_ORDER', 'a note that says Benning\'s report puts the order to attack, which he received from Hood, at 2 or 3 p. m.: the report prints that Hood informed him that the division was about to attack (FP1 lane H)'),
    ('FP2U_SCOPE_NAMES_DAY', "a note, value note or waiver that gives 'the scope of this line names the day' as the basis of as_of: the scope is the lane's own wording, not a source; name the passage that dates the figure (FP3 lane U; warning while us-2c-2d3d:0155 holds a hit)"),
    ('FP2U_NOTE_LINE_ORDER', "a note, value note or waiver that points at the evidence file's own line order ('the line before in the file', 'the next line in the file'): meaningless in the shipped text; cite the source instead (FP3 lane U)"),
    ('FP2U_NAME_WAIVER_JOHN', "a NAME_TOKEN_MISREAD waiver that says the scan 'prints john' for the layer's 'fJohn': the scan of OR27-1 p. 260 prints '[John' with a capital J and an opening bracket (FP3 lane U)"),
    ('FP2U_MARKER_CALLED_MONUMENT', "a note or value note that calls the inscription of the 16th Maine's position marker 'the inscription of the monument on the Mummasburg road': the book prints it under 'Marker of Sixteenth Maine Regiment' and the inscription says the monument stands elsewhere (FP3 lane U)"),
    ('FP2U_FALSE_SENTENCE', 'a note, value note or waiver that holds a sentence that the second readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2u.py names each and what the source prints) (FP3 lane U)'),
    ('FP2S_EARLY_PAGE_SPAN', "a waiver or note that puts Early's 4 June to 11 June account at 'p. 236 to p. 238': the sentence of 4 June is on p. 237, p. 236 opens the chapter (FP2 lane S, DEC-FP2S-EARLYPAGES)"),
    ('FP2S_NOTE_GAP_LINE_POINTER', "a note, value note or waiver that sends the reader to 'the gap line': a pointer at another line reads as nothing in the shipped text; say what the searches found (FP2 lane S, DEC-FP1D-NOTEPOINTER)"),
    ('FP2S_COLONEL_RANK_WORD', "a note that says the table 'prints the colonel here' on a line whose value.rank is not Colonel (FP2 lane S)"),
    ('FP2S_TABLE_CLAUSE_OFF_TABLE', "a value.detail that opens with the organization-table clause 'Read from the table entries that follow the heading' on a line that is not an organization-table row (FP2 lane S)"),
    ('FP2S_SURNAME_NOT_IN_QUOTE', "a note that says 'The quote prints the surname' where no word of the quote is the surname of value.name (FP2 lane S; warning while us-2c-2d3d holds hits)"),
    ('FP2S_PAGE_NOT_GIVEN', "a note that says the text file gives no page ('the page is not given by the text file') where the running heads of the held text give it (FP2 lane S)"),
    ('FP2S_FIELD_RETURN_HEADING', "a note of a row of the field return of 20 July 1863 (OR27-2 p. 291) that says the heading is damaged in the text layer without saying that the scan prints 'FIELD RETURN FOR JULY 20.' (FP2 lane S)"),
    ('FP2S_EARLY_SPAN_10_JUNE', "a line that quotes one of Early's three sentences of the Culpeper stay with the span 4 to 11 June and no anchor on the division's report 'of the 10th of June' (FP2 lane S, DEC-FP1H-EARLYSPAN)"),
    ('FP2S_FALSE_SENTENCE', 'a note, value note or waiver that holds a sentence that the second readers of FP2 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2s.py names each and what the source prints) (FP2 lane S)'),
    ('FP2V_COMPANY_UNDECLARED', "an officer line whose value.company is empty and whose note names 'Company X' (X not printed by the quote or an anchor) without saying that the company stays out of value.company (FP3 lane V, DEC-QC27B-VALUES; warning while other groups hold hits)"),
    ('FP2V_NOTE_NEXT_LINE_POINTER', "a note, value note or waiver that points at a neighbouring line ('(next lines)', '(line below)'): say what the passage says (FP3 lane V, DEC-FP1D-NOTEPOINTER; warning while other groups hold hits)"),
    ('FP2V_SHARE_MAJORITY_NOT_PRINTED', "a dress or arms item with share majority or most where the quote prints no word of quantity: a share the source does not print is null (FP3 lane V, DEC-FP2R-SHARE; warning while other groups hold hits)"),
    ('FP2V_QUOTE_OTHER_ENTRY', "a casualty-list officer line whose quote lacks the man's own printed rank and carries the next officer's entry (FP3 lane V; warning while other groups hold hits)"),
    ('FP2V_NOTE_INTACT_DAMAGED_QUOTE', "a note that says 'the words quoted are intact' where the quote holds a character no word of the page has (< > | ^ ~ [ ] { }) (FP3 lane V)"),
    ('FP2V_FOX_TABLE_CAVEAT', "a casualties line from Fox's table of Harrow's brigade (FOX-S002) that does not carry the footnote 'Including the mortally wounded' of the wounded column (FP3 lane V, DEC-FP1C-CAVEAT)"),
    ('FP2V_FALSE_SENTENCE', 'a note, value note or waiver that holds a sentence that the second readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2v.py; FP3 lane V)'),
    ('FP2Z_DEDICATION_READ', "a note that says a sketch, notes or account was 'read at' or 'written for' the monument dedication: the volume prints the headings of the dedication and of the sketch, not the occasion of the text (FP3 lane Z, DEC-QC22-NOTEPRINT)"),
    ('FP2Z_EMPTY_QUOTED_WAIVER', "a waiver or note that holds empty quotation marks ('') where it should say what the source prints (FP3 lane Z)"),
    ('FP2Z_NOTE_QUOTE_PRINTS_KILLED', "a note that says the quote prints men 'killed' where no word of the quote is 'killed': a loss set against a wounding is read as killed and the line is inferred (FP3 lane Z, DEC-FP1B-KINDS)"),
    ('FP2Z_BADGE_ASOF_START', "a line of Toombs, New Jersey Troops in the Gettysburg Campaign whose as_of opens on 1 June 1863: the title page prints 'from June 5 to July 31, 1863' (FP3 lane Z)"),
    ('FP2Z_TOTAL_FAIRFIELD_CAVEAT', "a total row of the return of casualties (OR27-1-R013 pp. 185-186: Total Reserve Brigade, Total First Division, Total Cavalry Corps) that includes the 6th United States and does not carry its footnote '* Losses occurred at Fairfield, Pa.' in the note and in value.scope (FP3 lane Z, DEC-FP1C-CAVEAT)"),
    ('FP2Z_NAME_LETTER_QUOTE', "a commander line of an organization-table row whose quote keeps the layer's 'II.' for the initial H. of the name that value.name states, without the scan reading (FP3 lane Z, DEC-FP1A-NAMELETTER)"),
    ('FP2Z_PAGE_NULL_SCAN_HELD', "a line of a source whose scan is held under tmp/ (the table HELD_PAGE_SOURCES of tools/bt/kit_evidence_fp2z.py) with printed_page null: the running heads of the scan give the page (FP3 lane Z)"),
    ('FP2Z_FALSE_SENTENCE', 'a note, value note, value.exchange, value.place, value.detail or waiver that holds a sentence that the second readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2z.py names each and what the source prints) (FP3 lane Z)'),
    ('FP5P_ROW_LABEL_PRINTED', "a note that says the text layer lacks or loses THIS row's label (a specific claim, not 'most row labels') of a row of a return of casualties where the layer prints that label in the block of the quote, exactly or with the ordinal intact and the name damaged (FP5 probe F1, DEC-FP5P-F1)"),
    ('FP5P_NOT_HELD_VOLUME_HELD', "a sentence that says a scan, text or history 'is not held' and names a volume that is held under tmp/ (the table HELD_VOLUMES of tools/bt/kit_evidence_fp5p.py: Ford's Fifteenth Massachusetts, Clark's volumes 2 to 4, ...) (FP5 probe F2, DEC-FP5P-F2)"),
    ('FP5P_CITE_OUTSIDE_REPORT', "a citation 'OR27-n-Rnnn p. N' or 'pp. N-M' whose pages are not inside the report record (first and last printed page, both read from running heads) (FP5 probe F3, DEC-FP5P-F3)"),
    ('FP5P_SUM_FALSE', "an 'a + b + c = S' or 'S = a + b + c' of a check or a note whose sum is not S, or a sum of a check that names a column of the row (killed officers ...) and differs from that cell (FP5 probe F5, DEC-FP5P-F5)"),
    ('FP5P_REPORT_RANK', "a text that names the author of the line's own report by a rank that the record of the report does not print ('Colonel Young's letter' for Capt. J. J. Young) (FP5 probe F6, DEC-FP5P-F6)"),
    ('FP5P_BRIGADE_OF_OTHER_DIVISION', "an unquoted 'the First Brigade of the Second Division' where the unit ids of the line carry another division (FP5 probe F6, DEC-FP5P-F6)"),
    ('FP5P_QUOTE_HIDDEN_CLAUSE', "a quotation of 8 or more words of a note or waiver whose two halves stand in the line's own source within 120 characters of each other with 2 to 8 words between them and no digit, where the whole quotation stands nowhere in the window of the line: the note hides a clause without an ellipsis (FP5 probe F4, DEC-FP5P-F4)"),
    ('FP5P_QUOTE_OMITS_BRACKET', "a quotation of 4 or more words of a note or waiver that stands in the window of the line in the source only when the source's bracketed insertions are removed ('Captain [G. M.] Patterson' quoted as 'Captain Patterson') (FP5 probe F4, DEC-FP5P-F4)"),
    ('FP5P_QUOTE_EDITORIAL', "a quotation of 4 or more words of a note or waiver that holds the note's own comment in parentheses ('the OCR prints ...'): what stands inside quotation marks is the source's text alone (FP5 probe F4, DEC-FP5P-F4)"),
    ('FP5P_FALSE_SENTENCE', 'a note, value note, waiver or gap text that holds a sentence that the FP5 readers or the probe found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp5p.py names each and what the source prints) (FP5 probe lane)'),
    ('FP6P_TOTAL_LABEL_PRINTED', "a note that says the text layer lacks THIS row's label of a total row where the layer prints the label Total in the block of the brigade, its figures detached or dropped ('Total .'): say that the layer prints the label (FP6 probe G2, DEC-FP6P-G2; warning while lane E3 holds hits)"),
    ('FP6P_MOST_LABELS_PRINTED', "a text that says the OCR lacks most row labels on a page (OR27-2 pp. 346, 714, 716) where the layer prints most of them, damaged in places (FP6 probe G2, DEC-FP6P-G2; warning while lane E3 holds hits)"),
    ('FP6P_CORRECTION_UNNAMED', "an ocr_corrected quote without image_read that replaces a token of the layer (token diff of kit_evidence_digitread) where no text of the line names the layer's word or the scan's; any volume (the rule FP4C3_NAME_QUOTE_NO_IMAGE_READ covers OR27-1 only) (FP6 probe G3, DEC-FP6P-G3; warning while lanes E hold hits)"),
    ('FP6P_PRINTED_TOTAL_NOT_SUM', "a total row whose printed figure differs by 3 or more from the sum of the regiment rows of the same table (every regiment has its line, no Staff row in the block) where no text of the line says that the print does not add or carries the computed figure (DEC-QC21-PRINTSUM; FP6 probe G5, DEC-FP6P-G5)"),
    ('FP6P_ORDINAL_DAMAGED_SILENT', "an image_row quote that opens with a damaged ordinal ('(iOth', ']5th', \"I'lyth\") where label_read gives the ordinal of the row and no text of the line names the layer's token (FP6 probe G1, DEC-FP6P-G1; warning while lane E3 holds hits)"),
    ('FP6P_MISPRINT_TOKEN_SILENT', "a quote that keeps a layer misprint of the table MISPRINTS of tools/bt/kit_evidence_fp6p.py ('Gbaham' for Graham, 'HiU' for Hill, 'Lonffstreet' ...; each read against the scan) where no text of the line names that token (FP6 probe G1, DEC-FP6P-G1; warning while lanes E1 to E3 hold hits)"),
    ('FP6P_FALSE_SENTENCE', 'a note that holds a sentence that the FP6 probe found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp6p.py) (FP6 probe lane)'),
    ('FP7P_REPORT_UNIT_UNDESIGNATED', "a documented line of a battery, regiment or battalion on the text of a report or a history (not a table) where neither the quote, an anchor nor the row label read from the scan prints a designation of the unit (an ordinal with a state or an arm, 'Battery K', 'Report of ...', 'Smith's battery') and no distinctive word of its name: the unit is named by an officer's name or by a heading that no anchor carries (FP7 probe lane P, DEC-FP7P-UNITNAMED; warning while lane F1 holds hits)"),
    ('FP7P_ORGROW_MAN_ONLY', "a documented commander or officer line of a regiment, battery or company on the organization table whose quote and anchors hold no number, ordinal, state, arm or unit noun: the row names men and the unit is named by the heading of the entry, which no anchor carries (FP7 probe lane P, DEC-FP7P-UNITNAMED)"),
    ('FP7P_WAIVER_PLAN_NAME', "a waiver text that says what the plan calls the unit (\"the plan's short name 'X'\", the surname of its colonel) where the plan's record of the unit says otherwise (FP7 probe lane P, DEC-FP7P-WAIVERTEXT)"),
    ('FP7BA_LAYER_DASH_HYPHEN', "a note that says the held text (the text layer) prints a hyphen where the layer at the quote prints an em or en dash and no hyphen (27 notes of us-11c on the circular of 21 March 1863, OR-25-1 p. 152, cs-art-1c:0125 and us-6c:0166): say that the layer prints the same dash as the page (FP7b lane A, DEC-FP7BA-LAYERDASH; warning while a group of another lane holds a hit)"),
    ('FP7BA_ONLY_HEADING_FIRST_SENTENCE', "a note that says the unit or the man is named only by the heading of the report while an anchor is the first sentence of the report that names the regiment ('the part taken by this regiment (Twenty-ninth Ohio Volunteer Infantry)'): say which anchor names the unit and which the man (FP7b lane A, DEC-QC21-TIERSENTENCE; warning while a group of another lane holds a hit)"),
    ('FP7BA_FALSE_SENTENCE', "a note, value note or waiver that holds one of the sentences that the second readers of FP7b found false in the groups us-11c, army-hq, us-12c, us-1c and us-5c and that were rewritten (the table FALSE_SENTENCES of kit_evidence_fp7ba.py names each and what the source prints; FP7b lane A)"),
    ('FP7BC_CHECK_FIGURE_COUNT', "a check 'the N figures add to the printed aggregate' where N differs from the number of figures of value.row before the aggregate (FP7b lane C, us-2c-1d:0094)"),
    ('FP7BC_RANK_PRINTED_ORDINAL', "an officer line whose quote prints 'First Lieut.' or 'Second Lieut.' before the name of value.name where value.rank_printed drops the ordinal (FP7b lane C, us-art-corps:0265)"),
    ('FP7BC_FALSE_SENTENCE', 'a note that holds a sentence that the FP7b second readers found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp7bC.py) (FP7b lane C)'),
    ('FP7BR2_FALSE_SENTENCE', 'a note, value note or waiver that holds a sentence that FP7b residual lane R2 found false against the source and rewrote (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp7bR2.py): the unit said to be named only by the heading of a report whose body names it, the layer said to print hyphens where it prints em dashes (FP7b lane R2)'),
    ('FP8A_FALSE_SENTENCE', "a note, value note or waiver that holds a sentence that the FP8 second readers found false against the scan and that lane A rewrote (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp8a.py): the Black Hats of the Twenty-fourth Michigan given to 'the regiment' of another line, the Twelfth Corps footnote said to mark the command of the right wing as disputed (FP8 lane A)"),
    ('FP8A_LAYER_WORD_SILENT', "a quote that keeps a word or a mark that the text layer damaged ('diiring', 'ofl&cer', 'wbo', 'Tery', 'pecuhar', 'isoth', \"mai'ch\", 'colorhearer', '4i-inch', 'TOE', 'knap sacks', 'con trasted', 'Gradu ally', 'aiul', 'lorce'; the table LAYER_WORDS of tools/bt/kit_evidence_fp8a.py) where no text of the line names the word: say what the layer prints and what the scan prints, with the 300 dpi crop as a note reading (DEC-FP7F2-LAYERNOTES, DEC-FP7F3-LAYERTOKENS; FP8 lane A)"),
    ('FP8A_BRACKET_MISPRINT_SILENT', "a quote with an opening bracket that no closing bracket follows within 50 characters (the layer printed the closing bracket as j, J or a full stop) where no text of the line speaks of a bracket or names the segment (FP8 lane A; a warning until the lines of cs-cav:0235, cs-rodes:0209 and 0210 are fixed)"),
    ('FP8A_ENGAGED_UNSUPPORTED', "a documented line (not a table row) whose value.state is 'engaged' while neither the quote nor an anchor holds a word of an engagement: the state is read from another sentence of the report; anchor that sentence or set the state to 'present' (FP8 lane A)"),
    ('FP8B_STOCK_COLUMN_ORDER', 'a note that says the text layer misprints the order of the columns of a page (FP8 found the stock sentence of the cavalry table false for OR27-2 p. 291): say what the layer prints on the page (tools/bt/kit_evidence_fp8b.py)'),
    ('FP8B_ORGROW_END_COMMA', 'an exact quote of a row of the organization table OR27-2-R424 that ends on a comma while the note does not name it: the rows end on a full stop that the layer often prints as a comma; cut the quote before the mark or say what the page prints'),
    ('FP8B_ENGAGED_NOT_CARRIED', 'a guns line at tier documented whose value.state is engaged while neither the quote nor an anchor says that the guns fired or fought: anchor the sentence, set the state present or lower the tier (warning until us-art-corps:0278 is repaired)'),
    ('FP8C_FALSE_SENTENCE', 'a note, value note or waiver that holds a sentence that FP8 fix lane C found false against the source and rewrote (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp8c.py): a rank the report does not print, a page that is not the passage\'s, a waiver that says the page prints no day number where it prints one (FP8 lane C)'),
    ('FP8C_NEGATIVE_UNSOURCED', 'a sentence that says a unit was not on the field on 1 July and names no source for it (no report, address or page): the absence is a claim that a held text prints (FP8 lane C; warning until the cs-cav lines are rewritten)'),
    ('FP8C_COLUMN_ORDER_STOCK', 'the stock sentence that the OCR of the page misprints the order of its two columns, on a page whose layer reads its columns in the printed order (only p. 290 of OR27-2 misprints it; FP8 batch 009; the 43 false lines of cs-cav were rewritten by lane B)'),
    ('FP8C_WAIVER_QUOTE_UNPRINTED', 'a phrase that a waiver puts in quotation marks and that no held text near the quote prints (NOTE_QUOTE_UNPRINTED applied to waive_rules and waive_numbers; FP8 us-3c-1d:0295; warning until the groups of other lanes are read)'),
    ('FP8R3_LAYER_WORD_SILENT', "a quote that keeps a word or mark of the text layer that differs from the page ('Penn sylvania', 'Gettys burg', 'July Ist', 'Mcintosh', 'Mclntosh', 'Alexan der's', 'jr..') where no text of the line names it: say what the layer prints and what the scan prints, with the 300 dpi crop as a note reading (FP8 residual lane R3; tools/bt/kit_evidence_fp8r3.py)"),
    ('FP8R3_HYPHEN_SPACE_SILENT', "a quote with a space before a hyphen inside a word ('forty -second', 'latter -while') where no text of the line names the layer's spacing (DEC-FP8A-HYPHENSPACE; FP8 residual lane R3)"),
    ('FP8R3_GLYPH_SILENT', "a quote that keeps a bullet or a square of the text layer between words where no text of the line speaks of the mark (a speck of the page; FP8 residual lane R3)"),
    ('FP8R3_BRACKET_SPACE_SILENT', "a quote with a space before a closing bracket ('[C. B. ] Griffin') where no text of the line speaks of the closing bracket (the layer's spacing; FP8 residual lane R3)"),
    ('FP8R3_MARK_SPACING_SILENT', "a quote with a space before a comma or a doubled full stop ('Artillery , Lieut.', 'M.. Jones') where no text of the line speaks of the comma or the full stops (FP8 residual lane R3)"),
    ('FP8R3_DASH_FORM_SILENT', "a quote that writes a dash of the passage as a spaced hyphen ('July 16. - Moved') where no text of the line says that the quote's form is a normalisation (DEC-SCANAPPLY2-CFIX-2; FP8 residual lane R3)"),
    ('FP8R3_UNIT_BY_CAPTAIN_DOCUMENTED', "a line at tier documented whose quote names a battery or a section by its captain only ('Captain Marye's section') with no designation in the quote or an anchor: the battery is read from the organization table, so the line is inferred (FP8 residual lane R3; DEC-FP8R3-BATTERYTIER)"),
    ('FP9_SAME_WORDS_CLAIM', "a note that says another letter, report or passage 'gives the same figure in the same words' or 'gives the same words': two printings of one figure rarely use the same words (us-art-reserve-horse:0200 and 0201: numerals against a spelled number); say what each prints (FP9 fix lane)"),
    ('FP9_BASIS_TABLE_TOTAL', "a strength line at basis present_for_duty whose value is the sum of the two figures before it in a bare table row ('Cavalry 9,536 756 10,292') with no 'present for duty' in the quote or the note: in a table of two Present for Duty columns and an Effective Total column the sum stands in the last column, so the basis is effective_total (cs-cav:0190; FP9 fix lane)"),
    ('FP9_PLACE_OTHER_DATE', "a roster line dated outside 1863 whose value.place names a numbered brigade, division or corps from a source that is not an organization table, where the note does not say that the place is a grouping of another date (us-2c-2d3d:0327; FP9 fix lane)"),
    ('FP9_APOSTROPHE_SILENT', "a quote that keeps a lost or spaced apostrophe of the text layer ('HETH S DIVISION', 'M LAWS', 'Manly 's') where no text of the line names the apostrophe: say what the layer prints and what the page prints (FP9 fix lane)"),
    ('FP9_ORGROW_COLON_SILENT', "a quote of two names of one row of the organization table with a colon or a semicolon between them ('Col. Strong Vincent: Col. James C. Rice.') where no text of the line names the colon: the page prints a full stop after each name (us-5c:0014; FP9 fix lane)"),
    ('FP9_STRAY_QUOTEMARK_SILENT', "a quote that keeps a quotation mark or a double apostrophe of the text layer where the page prints a speck or nothing ('Nevin. \" Lieut. Col.', \"some were'' armed\") and no text of the line names the mark (us-6c:0094, army-hq:0044; FP9 fix lane)"),
    ('FP9_OCR_TOKEN_SILENT', "a quote that keeps a layer word that is no word of the page ('oi' for of, 'ot' for of, 'Ihe' for The, 'thts' for THIS, 'ist' for 1st) and no text of the line names it (us-5c:0269, us-1c:0724, us-2c-2d3d:0447; FP9 fix lane)"),
    ('FP9_HYPHEN_FOR_DOT_SILENT', "a quote with a hyphen and a space between a function word and a capital ('Ruth and- Funk') where no text of the line names the hyphen: the page prints a raised dot (us-1c:0587; FP9 fix lane)"),
    ('FP9_SHARE_FLAG_UNPRINTED', "a flag or instrument item whose share is 'all' while the quote prints no word of quantity: a share that the source does not print is null (DEC-FP2R-SHARE; us-1c:0756; FP9 fix lane)"),
    ('FP9_GENERIC_CORPS_DOCUMENTED', "a documented line (not a table row) whose quote says 'the corps' and neither the quote nor an anchor prints a corps designation: the corps is read from the report heading, so the line is inferred (DEC-QC19-TIER; us-2c-1d:0138; FP9 fix lane)"),
    ('FP9_TIER_REASON_SCAN', "the sentence 'the name is read from the scan and the line is inferred': a name read from the scan is carried by image_read or a note reading and is no reason for a tier (cs-rodes:0044; FP9 fix lane)"),
    ('FP9_LAYER_ONLY_PAGE_UNSTATED', "a line of the Official Records Series III vol. 2 or Series I vol. 29 part 2 (no page model) whose note names no page and whose line has no printed_page: the page is read from the running heads of the text layer or the scan and the note says so (army-hq:0190, 0211; FP9 fix lane)"),
    ('FP4C3_NOTE_OCR_MISPRINTS_UNNAMED', "the template sentence 'The OCR misprints part of the line' of a corrected quote, which names no token: say which word the text layer prints and what the scan prints (FP4 lane C3; warning while other groups hold hits)"),
    ('FP4C3_ROW_LABEL_LOST_FALSE', "a note that says the OCR lost the row label X of a row of the return of casualties where the text layer prints X after the heading, apart from its figures (FP4 lane C3)"),
    ('FP4C3_HEADING_NAMES_SILENT', "an image_row line whose quote is a heading with a name that the text layer misprints (table HEADING_MISPRINTS of tools/bt/kit_evidence_fp2c3.py) where the note names neither the layer's word nor the scan's (FP4 lane C3)"),
    ('FP4C3_UNIT_ONLY_HEADING_FALSE', "a note that says the unit is named only by the report heading while an anchor prints the regiment's designation (FP4 lane C3; warning while other groups hold hits)"),
    ('FP4C3_NOTE_EDIT_HISTORY', "a note that narrates an earlier version of the line ('The earlier note's ... was wrong'): a note carries source reasoning only (FP4 lane C3)"),
    ('FP4C3_PAGE_END_MISSING', "a quote that holds the running head of the next page without printed_page_end (DEC-QC27C-CROSSING; FP4 lane C3)"),
    ('FP4C3_NAME_QUOTE_NO_IMAGE_READ', "a corrected quote of the Official Records whose correction replaces a name word, a figure, an ordinal or a number word that the line states, without image_read of the scan at 300 dpi (DEC-FP1A-NAMELETTER; FP4 lane C3; warning while other groups hold hits)"),
    ('FP4C3_PAGE_NULL_HELD', "a line whose source has a scan held under tmp/ (qc25/HELD-INVENTORY.json) with printed_page null (DEC-FP3Z-PAGES; FP4 lane C3; warning while the page lanes have not landed)"),
    ('FP4C3_FALSE_SENTENCE', "a note, value note or waiver that holds a sentence that the second readers of FP4 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2c3.py; FP4 lane C3)"),
    ('FP5D1_CHECK_SUM_FALSE', "an addition written in a checks entry, a note or a value note that does not add up ('a+b+c = N', 'N = a+b+c', or 'a+b+c+d killed officers' against the cell of the line's value): write the sum that the page gives (FP5 lane D1; us-cav:0137)"),
    ('FP5D1_SCAN_NOT_HELD_VOLUME', "a text that says no scan is held of a volume whose author it names where the scan PDF of that volume is held (qc25/HELD-INVENTORY.json; FP5 lane D1; us-2c-2d3d:0230, Ford's History of the Fifteenth Massachusetts)"),
    ('FP5D1_FALSE_SENTENCE', "a note, value note or waiver that holds a sentence that the second readers of FP5 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2d1.py; FP5 lane D1)"),
    ('FP5D1_ROLE_BATTALION_UNPRINTED', "an organization-table line whose value.role calls the unit a battalion where the quote prints no 'battalion' (the table prints '(four companies)'): the gloss of the first name is 'commanding the regiment' (DEC-QC18-ROLE; FP5 lane D1; warning while other groups hold hits)"),
    ('FP5D1_OCR_CORRECTION_UNNAMED', "an ocr_corrected quote of the Official Records without image_read that replaces a word or a name of the text layer where no text of the line names a token of the correction: say what the layer prints and what the scan prints (DEC-FP1A-NAMELETTER; FP5 lane D1; warning while other groups hold hits)"),
    ('FP2Y_OCR_CORRECTED_GLITCH', "a line of quote_mode ocr_corrected without image_read whose quote still carries a glyph error of the layer (an initial followed by a comma and another initial, a rank word followed by a comma or semicolon): the scan prints full stops; correct the quote with an image_read (FP3 lane Y, DEC-FP3Y-OCRPUNCT)"),
    ('FP2Y_NOTE_KIT_RECKONS', "a note, value note or waiver that gives 'as the kit reckons it' as the basis of a day or span: the kit is no source (FP3 lane Y)"),
    ('FP2Y_BASIS_KIND_LEFT_CAMP', "a strength line of the basis taken_into_action (or the like) whose quote or scope says only that the unit left camp / set out with N men and names no kind of figure: estimate_in_report with a value.note (FP3 lane Y, DEC-QC27B-BASISKIND; warning while us-cav holds a hit)"),
    ('FP2Y_QUOTE_CARRIES_UNQUOTED', "a note that says the quote carries the sentence beginning 'X' where X is not in the quote (FP3 lane Y)"),
    ('FP2Y_FALSE_SENTENCE', 'a note, value note or waiver that holds a sentence that the third readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2y.py names each and what the source prints) (FP3 lane Y)'),
    ('FP3W_NAME_QUOTE_LAYER', "a note that says the text layer reads a word ('Hem-y', 'Greorge') that is a misprint of a name or rank word the line itself states (value.name, rank_printed), where the quote keeps the layer's word and carries no image_read: the scan's reading is entered with image_read, kind name (DEC-FP1A-NAMELETTER) (FP3 lane W)"),
    ('FP3W_SPLIT_DIGIT_TOKEN', "a quote of a text line that holds a figure that the layer splits ('1 8th', '15 9th') and carries no image_read: a digit that the layer misprints enters a line only through the scan reading (DEC-FP1C-DIGITS) (FP3 lane W)"),
    ('FP3W_FALSE_SENTENCE', 'a note, value note or waiver that holds a sentence that the second readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2w.py names each and what the source prints) (FP3 lane W)'),
    ('FP3W_SUPERSEDE_OTHER_EVENT', "a commander line that supersedes a line carrying another non-null change.event of the same man: the old line states another printed fact and stays live (DEC-FP1A-SUPERSEDE, DEC-FP2P-SUPERSEDE) (FP3 lane W)"),
    ('FP2Q_KEY_CAPTURED_OR_MISSING', "a note that glosses the double dagger of the 140th Pennsylvania roster as 'captured or missing': the key printed under each page prints only 'Captured at Gettysburg' (FP2 lane Q; waive_rules)"),
    ('FP2Q_NAME_PRINTED_AND_DENIED', "a note that says the quote does not print a name ('The quote does not print X; it is read from the report heading or the surrounding passage') and also that the text layer reads the name in the quote's row: the row prints the name, damaged by the layer; say what the layer prints and what the scan prints (FP2 lane Q; waive_rules)"),
    ('FP2Q_STALE_UNIT_SENTENCE', "a note that carries 'The unit was not engaged on 1 July (below).' before the same sentence in full, or that closes with 'No loss of this unit is dated 1 July: as_of starts on 2 July ...' on a line whose as_of is the single day (FP2 lane Q; waive_rules)"),
    ('FP2Q_SHARE_DENIED_BY_NOTE', "a weapon or dress item with a share word on a line whose note or value note says that the passage prints no share ('not the share', 'prints no share'): the share is null where the passage gives none (FP2 lane Q; waive_rules)"),
    ('FP3T_FALSE_SENTENCE', 'a note, value note or waiver that holds a sentence that the second readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2t.py names each and what the source prints) (FP3 lane T)'),
    ('FP3T_NEG_DAY_CLAIM', "a note that says that the report names no later / no other day (before the quote) where the held text of the same report prints another day of the battle before the quote (or anywhere, where the note speaks of the whole text); a note that names the report's opening scope sentence is not a hit; Official Records reports (us-1c:0028, 0113, 0349, 0350; FP3 lane T)"),
    ('FP3T_NO_DAY_BUT_PRINTED', "a note that says that the quote gives / prints no day where the quote prints an ordinal day of the battle ('the second and third days of the battle', us-1c:0107; FP3 lane T)"),
    ('FP3T_ENGAGED_FROM_ROLLS', "a strength line of Fox's Regimental Losses whose value note says that the engaged figure is 'a compilation from the rolls': the passage of the chapter of famous brigades does not say where the engaged figure comes from (us-1c:0150; FP3 lane T)"),
    ('FP3T_SCOPE_NAMES_DAY', "a note that gives 'the scope of this line names the day' as the reason of as_of: the scope is the line's own wording, not a printing; name the passage that fixes the day (us-1c:0361; FP3 lane T; advisory while lines of us-1c ids 0400 and above and of us-2c-2d3d hold it)"),
    ('FP3T_MARKER_NOT_MONUMENT', "a note on the 16th Maine's inscription '... CAPTURED 159 OUT OF 275 ENGAGED' that calls the stone 'the monument': Maine at Gettysburg p. 42 heads it 'MARKER OF SIXTEENTH MAINE REGIMENT' (us-1c:0398; FP3 lane T; advisory while us-1c:0410 holds it)"),
    ('FP3T_DATELINE_LAYER_13', "an as_of_basis context that stores the text layer's 'September 13, 1863' of the reports of Wister (OR27-1-R062) and Dwight (R065): the scans print 'September 12, 1863'; quote the year only (us-1c:0028, 0029, 0148, 0349, 0350, 0591 to 0593, 0670, 0671; FP3 lane T; advisory while the lines of lane U hold it)"),
])
ERRORS.update([
    ('FP2X2_FALSE_SENTENCE', "a note, value note, waiver or distinct_basis that holds a sentence that the second readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2x2.py: the Ingalls heading, the corps' movement day, the rations sentence on a clothing line, Eddy's Enfield, 'fell out later', the printed kinds, the page after the dress sentence, a layer reading put in the scan's mouth, the lead-in as the day, the night of the 2d to the 3d, the missing year; FP3 lane X2; waive_rules)"),
    ('FP2X2_MARCH_WAIVER_AFTER_BATTLE', "a waiver or note that says a diary entry 'is of the march into Pennsylvania' on a line whose as_of begins on 4 July 1863 or later: Fremantle's entries of 9 July are the drive from Hagerstown to Hancock after the battle (army-hq:0108 to 0110, 0149; FP3 lane X2; waive_rules)"),
    ('FP2X2_SHARE_MOST_UNPRINTED', 'a dress or arms item whose share is most, majority or minority where the quote prints no word of quantity and no count: a share the source does not print is null (army-hq:0102, us-3c-2d:0184; DEC-FP2R-SHARE, DEC-FP3X2-SHARE; warning while other groups hold a hit; waive_rules)'),
    ('FP2X2_NAME_INITIAL_FOR_FULL', "a commander or officer line whose value.name has a middle initial where the quote prints the whole name ('John R. Tappen' for 'John Rudolph Tappen'): a value follows what the quote prints (us-3c-2d:0083; DEC-QC25C-VALUES; waive_rules)"),
    ('FP2X2_POINT_VALUE_OPEN_NOTE', "a strength line with low equal to high whose note says the figure is 'or slightly more' or that no upper bound is printed: the range is open above, high null (us-3c-2d:0179; waive_rules)"),
])
ERRORS.update([
    ('FP4C1_PAGE_NULL_SCAN_HELD', 'a line of us-1c whose source is a volume held as a scan (the table HELD_SOURCES_C1 of tools/bt/kit_evidence_fp2c1.py) with printed_page null: read the folio or the running head of the scan (DEC-FP3Z-PAGES; FP4 lane C1)'),
    ('FP4C1_BRACKET_MISREAD_SILENT', "a quote that keeps the text layer's reading of the printed brackets of a given name ('[Clinton H.J Meneely', '[Robert C]') where no note or value note says that the layer prints it so and what the scan prints (DEC-QC24A-SCANNOTE; FP4 lane C1; warning while cs-cav and cs-rodes hold a hit)"),
    ('FP4C1_RANK_ABBR_LAYER_SILENT', "a quote that keeps the layer's 'Gten.' or 'Gren.' for the rank 'Gen.' of the order of battle where no note names the layer's word (DEC-FP1A-NAMELETTER; FP4 lane C1)"),
    ('FP4C1_DITTO_PRINTED_AS_RANK', "a roll row whose rank cell is a ditto (the quote gives 'do. [As. Sur.]') and whose note says that the roll prints him as that rank without saying that the cell is a ditto (FP4 lane C1)"),
    ('FP4C1_LABEL_OF_OTHER_ROW', "a row of the casualty return of Stone's brigade (OR27-1 p. 174) whose quote opens with the damaged label of the 143d Pennsylvania and whose notes do not say whose label it is (FP4 lane C1)"),
    ('FP4C1_SHARE_ALL_BAYONET_CHARGE', "a bayonet item with share 'all' on a quote that prints only a bayonet charge of a regiment: no share of the men who carried bayonets is printed (DEC-FP2R-SHARE; FP4 lane C1)"),
    ('FP4C1_FALSE_SENTENCE', 'a note, value note or waiver that holds a sentence that the second readers of FP4 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2c1.py names each) (FP4 lane C1)'),
])
WARNINGS = collections.OrderedDict([
    ('CONTEXT_DAYTOKEN_MISREAD', 'an as_of_basis context that quotes a dateline whose day the text layer misprints (qc24/DAYTOKENS.json marks it misread): the context is there for the month and the year of a bare day, the day of the dateline is not used; a context cannot be corrected with image_read, so the line carries the warning (DEC-QC24B-CONTEXTQUOTE)'),
    ('CONTEXT_FIGURE_MISREAD', 'an as_of_basis context that holds a figure of the text layer that qc25/FIGURETOKENS.json marks misread (a dateline whose day or year the layer misprints): the context is there for the month and the year of a bare day, the figure of the dateline is not used; a context cannot be corrected with image_read, so the line carries the warning (DEC-QC25A-FIGURETOKENS)'),
    ('OCR_CORRECTED', 'quote_mode ocr_corrected: the quote differs from the OCR text; a reviewer re-reads the page image'), ('OCR_DIGIT_CORRECTED', 'information: the quote corrects a digit, an ordinal, a name token or a spelled number of the text layer to the printed reading (image_read, scan record)'), ('HYPHEN', 'the quote matched only with line-end hyphenation ignored'),
    ('PAGE_END', 'the quote runs over a page break; give printed_page_end'), ('PAGE_RANGE', 'the page model of a state volume knows only a range of pages; the page given is the engineer\'s reading of the running heads'), ('PAGE_UNCHECKED', 'the page model of this source gives no page at this offset; the page is not checked'), ('REPORT_EDGE', 'the quote lies within 2,000 characters of the edge of the indexed report'),
    ('UNIT_FIELD', 'the field is unusual for this kind of unit'), ('LONG_QUOTE', 'the quote is long; the shortest passage that supports the claim is better'), ('NUMBERS_WAIVED', 'the number check was waived'),
    ('OFF_FIELD', 'the date is outside 26 June to 16 July 1863 (fine for background facts)'), ('KIT_NOW', 'information only (--diff): what the kit tables hold now for this unit and field'), ('NO_IDENTITY', 'an image_row strength line without an identity of the printed row: nothing but a reviewer checks the figures'),
    ('RULE_WAIVED', 'a content rule was waived with a stated reason (waive_rules); a reviewer reads the reason'),
    ('ASOF_REPORT_ARRIVAL_OWN', 'the same reading where the subject of the arrival sentence is the writer\'s own command (I, we, my, our, the battery, the brigade, the artillery ...): the line is that command only if the unit says so, which a rule cannot decide (a battery detailed away, a regiment of another brigade); the hits are listed (waive_rules)'),
    ('ASOF_SRC_DAY', 'a day of as_of that the note or the value scope cites is named by no day token of the same report (the quote, its anchors, the opening of the report, 20,000 characters either side); a note that says the passage gives no day does not claim it; the day is then the engineer\'s alone (waive_rules)'),
    ('ASOF_ENDPOINT', 'an end of a range as_of outside 1 to 4 July 1863 that no day token with its month names in the quote or in the report of the quote (the first or last day of a month is read as "in <month>" when the month is named); the bound was not read from the text (waive_rules)'),
    ('ASOF_SIGNATURE', 'a report_signature line whose as_of is not the one dateline (Month D, 1863) printed in the opening or at the close of the report: the day the report describes goes in the note (waive_rules)'),
    ('ASOF_SIBLING', 'lines of different units that quote one passage (same source, offset and field) carry different sets of as_of days: one passage, one as_of (waive_rules)'),
    ('ASOF_CORPS_DAY1', 'a line of a unit of the Second, Third, Fifth or Sixth Corps (not on the field on 1 July) whose as_of begins on 1 July, with no 1 July in the quote or an anchor and no 1 July with a word of arrival or march in the note (waive_rules)'),
    ('COMPONENT_CLASH', 'a one-day casualty line inside the period of another line of the unit, carried only by a FIGURE_DISAGREE waiver: the key rules cannot both hold (FIGURE_DISAGREE reads a rival, CONFLICT_MEMBER a component); listed for the owner\'s decision (waive_rules)'),
    ('WAIVER_TRUTH', 'an ASOF_REPORT_DAY waiver that says the day found "dates other matter" while that day stands in the same paragraph of the report as the quote: the waiver is not true'),
    ('AUDIT_QUOTE', 'a quoted or printed member (quote, printed name or label) has a word that the packer\'s copy audit rejects; a quotation cannot be altered, so the integration decides'),
    ('AUDIT_SKIPPED', 'the copy audit of the free text could not run (no node, or tools/bt/pack_theatre.mjs cannot be loaded): nothing was checked'),
])
ALLOWED_KEYS = {
    'evidence': {'type', 'id', 'unit_id', 'unit_name', 'parent_unit_id', 'field', 'kit_field', 'value', 'basis', 'basis_note', 'tier', 'as_of', 'source_id', 'part', 'report_id', 'printed_page', 'printed_page_end', 'offset', 'quote',
                 'quote_mode', 'image', 'image_read', 'checks', 'conflict', 'supersedes', 'derived_from', 'note', 'register_proposal', 'waive_numbers', 'example',
                 'anchor', 'hedge', 'distinct_basis', 'moment', 'waive_rules', 'as_of_basis'},
    'gap': {'type', 'id', 'unit_id', 'unit_ids', 'field', 'fields', 'kit_field', 'searched', 'result', 'note', 'register_proposal', 'example', 'scope'},
    'source': {'type', 'id', 'title', 'class', 'local_path', 'sha256', 'url', 'page_model', 'part', 'lead', 'note', 'example'},
}
REQUIRED_KEYS = {
    'evidence': {'type', 'id', 'unit_id', 'field', 'value', 'basis', 'tier', 'source_id', 'quote'},
    'gap': {'type', 'id', 'searched', 'result'},
    'source': {'type', 'id', 'title', 'class', 'local_path'},
}
DECLARABLE_CLASSES = ('official_records', 'state_or_commission_report', 'statistical_compilation', 'regimental_or_state_history', 'participant_account', 'period_or_later_history', 'period_newspaper', 'primary_manual', 'primary_report',
                      'wikipedia', 'forum', 'blog', 'auction', 'memory', 'unsourced_web_page')
LEAD_CLASSES = ('wikipedia', 'forum', 'blog', 'auction', 'memory', 'unsourced_web_page')


# ---------------------------------------------------------------------------------------------------------------------
# schema checking
def check_value(t, v, path, errs):
    kind = t[0]
    if kind == 'null':
        if v is None:
            return
        return check_value(t[1], v, path, errs)
    if kind == 'int':
        lo, hi = (t[1], t[2]) if len(t) > 1 else (0, 2000000)
        if isinstance(v, bool) or not isinstance(v, int):
            errs.append('%s: an integer is required' % path)
        elif v < lo or v > hi:
            errs.append('%s: %s is outside %s..%s' % (path, v, lo, hi))
    elif kind == 'num':
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v < t[1] or v > t[2]:
            errs.append('%s: a number between %s and %s is required' % (path, t[1], t[2]))
    elif kind == 'str':
        ml = t[1] if len(t) > 1 else 400
        if not isinstance(v, str) or not v.strip():
            errs.append('%s: a non-empty string is required' % path)
        elif len(v) > ml:
            errs.append('%s: longer than %d characters' % (path, ml))
    elif kind == 'bool':
        if not isinstance(v, bool):
            errs.append('%s: true or false is required' % path)
    elif kind == 'date':
        if not isinstance(v, str) or not DATE_RE.match(v):
            errs.append('%s: an ISO date (YYYY-MM-DD, optionally THH:MM, optionally a range a/b) is required' % path)
    elif kind == 'enum':
        if v not in t[1]:
            errs.append('%s: %r is not one of %s' % (path, v, ', '.join(map(str, t[1]))))
    elif kind == 'list':
        if not isinstance(v, list):
            errs.append('%s: a list is required' % path)
        elif not (t[2] <= len(v) <= t[3]):
            errs.append('%s: %d entries, %d to %d required' % (path, len(v), t[2], t[3]))
        else:
            for k, x in enumerate(v):
                check_value(t[1], x, '%s[%d]' % (path, k), errs)
    elif kind == 'map':
        if not isinstance(v, dict):
            errs.append('%s: an object is required' % path)
        else:
            for k, x in v.items():
                check_value(t[1], x, '%s.%s' % (path, k), errs)
    elif kind == 'obj':
        if not isinstance(v, dict):
            errs.append('%s: an object is required' % path)
            return
        for k in t[1]:
            if k not in v:
                errs.append('%s.%s: missing' % (path, k))
        for k, x in v.items():
            spec = t[1].get(k) or t[2].get(k)
            if spec is None:
                errs.append('%s.%s: not a key of this value (allowed: %s)' % (path, k, ', '.join(list(t[1]) + list(t[2]))))
            else:
                check_value(spec, x, '%s.%s' % (path, k), errs)


def value_numbers(field, v):
    """The integers of a value that the quote must contain (see NUMBER_PATHS); derived totals are exempt."""
    out = []
    for p in NUMBER_PATHS.get(field, []):
        cur = [v]
        for part in p.split('.'):
            nxt = []
            for c in cur:
                if part == '*' and isinstance(c, list):
                    nxt += c
                elif isinstance(c, dict) and part in c:
                    nxt.append(c[part])
            cur = nxt
        out += [x for x in cur if isinstance(x, int) and not isinstance(x, bool) and x > 0]
    if field == 'strength' and isinstance(v, dict) and isinstance(v.get('officers'), int) and isinstance(v.get('enlisted'), int):
        tot = v['officers'] + v['enlisted']
        out = [x for x in out if x != tot or x in (v['officers'], v['enlisted'])]
    if field == 'casualties' and isinstance(v, dict):
        if not casualty_kinds_stated(v) and isinstance(v.get('total'), int) and not isinstance(v['total'], bool) and v['total'] > 0:
            out.append(v['total'])                      # a statement that gives only the aggregate: the aggregate is the one figure the quote must state
        derived = {c['total'] for c in v.get('combined') or [] if isinstance(c, dict) and isinstance(c.get('officers'), int) and isinstance(c.get('enlisted'), int)
                   and c.get('total') == c['officers'] + c['enlisted'] and c['total'] not in (c['officers'], c['enlisted'])}
        out = [x for x in out if x not in derived]      # a figure that is the sum of a printed rank split (14 officers and 227 men = 241) is derived and exempt
    return sorted(set(out))


def casualty_kinds_stated(v):
    """True when a casualties value states at least one kind (killed, wounded or missing) with a figure."""
    return any(isinstance(v.get(k), dict) and any(x is not None for x in v[k].values()) for k in ('killed', 'wounded', 'missing'))


# ---------------------------------------------------------------------------------------------------------------------
# numbers in text (digits and spelled-out numbers)
_UNITS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
          'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
_TENS = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}


def numbers_in_text(t):
    nums = set()
    for m in re.finditer(r'\d{1,3}(?:,\d{3})+|\d+', t):
        nums.add(int(m.group().replace(',', '')))
    toks = []
    for m in re.finditer(r"[A-Za-z]+(?:-[A-Za-z]+)*", t.lower()):
        toks += m.group().split('-')
    i_, n = 0, len(toks)
    while i_ < n:
        w = toks[i_]
        if w in _UNITS or w in _TENS or w == 'hundred' or (w == 'a' and i_ + 1 < n and toks[i_ + 1] in ('hundred', 'thousand')):
            total, cur, j, seen = 0, 0, i_, False
            while j < n:
                w = toks[j]
                if w in _UNITS:
                    cur += _UNITS[w]
                elif w in _TENS:
                    cur += _TENS[w]
                elif w == 'a' and j + 1 < n and toks[j + 1] in ('hundred', 'thousand') and cur == 0:
                    cur = 1
                elif w == 'hundred':
                    cur = max(cur, 1) * 100
                elif w == 'thousand':
                    total += max(cur, 1) * 1000
                    cur = 0
                elif w == 'and' and seen and j + 1 < n and (toks[j + 1] in _UNITS or toks[j + 1] in _TENS):
                    pass
                else:
                    break
                seen = True
                nums.add(total + cur)
                if w in _UNITS or w in _TENS:
                    nums.add(_UNITS.get(w) or _TENS.get(w))
                j += 1
            i_ = max(j, i_ + 1)
        else:
            i_ += 1
    return nums


# ---------------------------------------------------------------------------------------------------------------------
# copy audit. The text of an evidence line can reach shipped data (the unit card's evidence panel reads kit/evidence_index.json), and the packer refuses a shipped file
# that says how it was made. The rules are the packer's own, read from tools/bt/pack_theatre.mjs (AUDIT_RE, AUDIT_CS_RE) so that they cannot drift from the shipping audit.
PACKER = os.path.join(ROOT, 'tools', 'bt', 'pack_theatre.mjs')
AUDIT_JS = ("const { AUDIT_RE, AUDIT_CS_RE } = await import(process.argv[1]); process.stdin.setEncoding('utf8'); let s = ''; for await (const d of process.stdin) s += d; "
            "const re = new RegExp(AUDIT_RE.source, 'i'), cs = new RegExp(AUDIT_CS_RE.source), out = []; "
            "JSON.parse(s).forEach((t, i) => { const m = re.exec(t) || cs.exec(t); if (m) out.push([i, (m[1] && m[0].length <= 4 ? m[1] : m[0]).trim()]); }); process.stdout.write(JSON.stringify(out));")
# members that hold a printed or quoted text (a source's own words, a printed name or label): a hit there is reported, not rejected
QUOTE_LIKE_KEYS = ('quote', 'printed', 'label_read', 'rank_printed', 'text_figure', 'name', 'unit_name', 'designation', 'place', 'title')
# members that hold identifiers, paths, dates and vocabulary words: not text
NOT_TEXT_KEYS = ('id', 'type', 'unit_id', 'unit_ids', 'parent_unit_id', 'supersedes', 'derived_from', 'source_id', 'report_id', 'sha256', 'local_path', 'url', 'register_proposal',
                 'quote_mode', 'basis', 'tier', 'field', 'fields', 'kit_field', 'as_of', 'result', 'class', 'part', 'example')


def audit_texts(obj, key=None, out=None, path=''):
    """[(member name, path, string)] of every string of a parsed line that is text (members that hold identifiers or vocabulary are skipped); path is like value.weapons[0].note."""
    out = [] if out is None else out
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k not in NOT_TEXT_KEYS:
                audit_texts(v, k, out, path + ('.' if path else '') + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            audit_texts(v, key, out, '%s[%d]' % (path, i))
    elif isinstance(obj, str) and obj.strip():
        out.append((key, path, obj))
    return out


def audit_strings(strings):
    """[(index, matched word)] of the strings that the packer's copy audit rejects; None when the audit could not run (no node, or the packer module cannot be loaded)."""
    if not strings:
        return []
    import shutil
    node = shutil.which('node')
    if not node or not os.path.exists(PACKER):
        return None
    try:
        p = subprocess.run([node, '--input-type=module', '-e', AUDIT_JS, 'file://' + PACKER.replace(os.sep, '/')], input=json.dumps(strings), capture_output=True, text=True, encoding='utf-8', timeout=120)
        if p.returncode != 0:
            return None
        return [(i, w) for i, w in json.loads(p.stdout)]
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


# ---------------------------------------------------------------------------------------------------------------------
# sources
FOLD = str.maketrans({'’': "'", '‘': "'", '`': "'", '´': "'", '“': '"', '”': '"', '—': '-', '–': '-', '−': '-'})


def norm(q):
    return ' '.join(q.translate(FOLD).split())


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


_REG = {}


def registry(reload=False):
    if reload or 'doc' not in _REG:
        p = os.path.join(EV, 'sources.json')
        if not os.path.exists(p):
            raise SystemExit('sources.json is missing: run python tools/bt/kit_evidence_plan.py')
        with open(p, encoding='utf-8') as f:
            _REG['doc'] = json.load(f)
    return _REG['doc']['sources']


class Source:
    """A citable text with its normalized view, offset map, page model and record (report or section) model."""

    def __init__(self, sid, rec):
        self.id, self.rec = sid, rec
        self.path = os.path.join(ROOT, rec['local_path'])
        self.kind = 'or27' if rec.get('index') == 'or27' else 'statevol' if str(rec.get('index') or '').startswith('statevol:') else 'plain'
        self.part = rec.get('part')
        self.leafmap = self.P = self.V = None
        self._load()
        self.f = self.ntext.translate(FOLD)
        self._raw = None

    def _load(self):
        if not os.path.exists(self.path):
            raise FileNotFoundError('source text missing: %s' % self.rec['local_path'])
        if self.kind == 'or27':
            import or27_find as F
            import kit_or27_leafmap as L
            self.P = F.get_part(self.part)
            self.ntext, self.nmap = self.P.ntext, self.P.nmap
            self.leafmap = L.load(self.part)
        elif self.kind == 'statevol':
            import statevol_find as SV
            try:
                self.V = SV.Vol(self.rec['index'].split(':', 1)[1], SV.index())
                self.ntext, self.nmap = self.V.ntext, self.V.nmap
                return
            except Exception:                                   # the volume is not under tmp/library/misc: fall back to a plain view
                self.V = None
                self.kind = 'plain'
        if self.kind == 'plain':
            os.makedirs(CACHE, exist_ok=True)
            key = os.path.join(CACHE, 'plain_%s_%s_v1.pkl' % (re.sub(r'[^A-Za-z0-9._-]', '_', self.id)[:60], (self.rec.get('sha256') or '')[:16]))
            got = None
            if os.path.exists(key):
                try:
                    with open(key, 'rb') as f:
                        got = pickle.load(f)
                except Exception:
                    got = None
            if got is None:
                from or27_lib import build_nview
                with open(self.path, encoding='utf-8', newline='') as f:
                    raw = f.read()
                nt, nm = build_nview(raw, None)
                got = (nt, list(nm))
                tmp = key + '.%d.tmp' % os.getpid()
                with open(tmp, 'wb') as f:
                    pickle.dump(got, f, protocol=4)
                os.replace(tmp, key)
            self.ntext, self.nmap = got

    @property
    def raw(self):
        if self._raw is None:
            with open(self.path, encoding='utf-8', newline='') as f:
                self._raw = f.read()
        return self._raw

    # -- locating ---------------------------------------------------------------------------------------------------
    def locate(self, quote, limit=40):
        """All places where the normalized quote occurs: [{start, end, via}] with ORIGINAL offsets. via: exact | hyphen."""
        q = norm(quote)
        out = []
        p = self.f.find(q)
        while p >= 0 and len(out) < limit:
            out.append({'start': int(self.nmap[p]), 'end': int(self.nmap[p + len(q) - 1]) + 1, 'via': 'exact', 'n': p})
            p = self.f.find(q, p + 1)
        if not out and ('-' in q):
            rx = re.compile(''.join('-?' if c == '-' else (r'\s+' if c == ' ' else re.escape(c)) for c in q))
            for m in rx.finditer(self.f):
                out.append({'start': int(self.nmap[m.start()]), 'end': int(self.nmap[m.end() - 1]) + 1, 'via': 'hyphen', 'n': m.start()})
                if len(out) >= limit:
                    break
        return out

    def locate_ci(self, quote):
        q = norm(quote)
        m = re.search(re.escape(q), self.f, re.I)
        return int(self.nmap[m.start()]) if m else None

    def fuzzy(self, quote, near, radius=4000, floor=0.88):
        """Best token-wise alignment of an OCR-corrected quote near an offset: {start, end, score} or None."""
        import difflib
        qt = norm(quote).split()
        if len(qt) < 3:
            return None
        k = bisect.bisect_left(self.nmap, max(0, near - radius))
        e = bisect.bisect_right(self.nmap, near + radius)
        win = self.f[k:e]
        toks = [(m.group(), k + m.start()) for m in re.finditer(r'\S+', win)]
        best = None
        for a in range(0, max(1, len(toks) - len(qt) + 1)):
            seg = toks[a:a + len(qt)]
            if len(seg) < len(qt):
                break
            sc = []
            for x, (y, _o) in zip(qt, seg):
                sc.append(1.0 if x == y else difflib.SequenceMatcher(None, x, y).ratio())
            mean = sum(sc) / len(sc)
            if mean >= floor and min(sc) >= 0.5 and (best is None or mean > best[0]):
                best = (mean, seg[0][1], seg[-1][1] + len(seg[-1][0]))
        if not best:
            return None
        return {'score': round(best[0], 3), 'start': int(self.nmap[best[1]]), 'end': int(self.nmap[min(best[2] - 1, len(self.nmap) - 1)]) + 1}

    # -- pages and records ------------------------------------------------------------------------------------------
    def page_at(self, off):
        """(page or None, lo, hi, note). The Official Records use the scan-leaf map; state volumes the running-head anchors."""
        if self.kind == 'or27' and self.leafmap:
            r = self.leafmap.at(off)
            if r and isinstance(r['page'], int):
                return r['page'], r['page'], r['page'], 'leaf %s' % r['leaf']
            return None, None, None, 'leaf %s has no printed page number (front matter or plate)' % (r['leaf'] if r else '?')
        if self.kind == 'statevol' and self.V:
            label, interp = self.V.pm.page_at(off)
            m = re.match(r'^(\d+)(?:~(\d+))?$', str(label or ''))
            if m:
                lo = int(m.group(1))
                hi = int(m.group(2)) if m.group(2) else lo
                return (None if interp and hi != lo else lo), lo, hi, 'running heads%s' % (' (interpolated)' if interp else '')
            return None, None, None, 'no page anchor'
        return None, None, None, 'no page model'

    def record_at(self, off):
        """(record id or None, start, end) of the report (Official Records) or section (state volumes) that contains the offset."""
        if self.kind == 'or27' and self.P:
            r = self.P.record_at(off)
            if r:
                return r['id'], r['start_offset'], r['end_offset']
            return None, None, None
        if self.kind == 'statevol' and self.V:
            sec = self.V.section_at(off)
            if sec:
                return sec['id'], sec['start'], sec['end']
        return None, None, None

    def window(self, off, before=0, after=400):
        return self.raw[max(0, off - before): off + after]


_SRC = {}


def get_source(sid, declared=None):
    if sid in _SRC:
        return _SRC[sid]
    reg = registry()
    rec = reg.get(sid) or (declared or {}).get(sid)
    if rec is None:
        raise KeyError(sid)
    _SRC[sid] = Source(sid, rec)
    return _SRC[sid]


def groups_doc():
    with open(os.path.join(EV, 'groups.json'), encoding='utf-8') as f:
        return json.load(f)


def unit_index():
    d = groups_doc()
    out = {}
    for g in d['groups']:
        for u in g['units']:
            out[u['unit_id']] = (g, u)
    return d, out


# ---------------------------------------------------------------------------------------------------------------------
# page images (Official Records scans)
def render_page(sid, page, dpi=130, outdir=None):
    reg = registry()
    rec = reg.get(sid)
    if not rec or rec.get('index') != 'or27':
        raise SystemExit('page images exist for the Official Records parts only (OR27-1, OR27-2, OR27-3)')
    pdf = os.path.join(ROOT, rec['pdf'])
    if not os.path.exists(pdf):
        raise SystemExit('scan PDF missing: %s (fetch: curl -sS -L -o %s https://archive.org/cors/%s/%s.pdf)' % (rec['pdf'], rec['pdf'], rec['archive_identifier'], rec['archive_identifier']))
    import kit_or27_leafmap as L
    leaf = L.load(rec['part']).leaf_of_page(int(page))
    if leaf is None:
        raise SystemExit('printed page %s is not in part %d' % (page, rec['part']))
    outdir = outdir or os.path.join(ROOT, 'tmp', 'kit-plan', 'img')
    os.makedirs(outdir, exist_ok=True)
    pre = os.path.join(outdir, 'or27p%d-p%04d-d%d' % (rec['part'], int(page), dpi))
    n = leaf + 1                                                  # PDF page = leaf + 1
    subprocess.run(['pdftoppm', '-f', str(n), '-l', str(n), '-r', str(dpi), '-png', '-singlefile', pdf, pre], check=True)
    return pre + '.png', leaf, n


# ---------------------------------------------------------------------------------------------------------------------
# examples (the same lines the PLAN prints; checked by the self-test)
def template(field):
    base = {'type': 'evidence', 'id': '<group>:0001', 'unit_id': '<unit id from groups.json>', 'field': field, 'tier': 'documented', 'source_id': 'OR27-1', 'part': 1, 'report_id': 'OR27-1-R0xx', 'printed_page': 0, 'offset': 0,
            'quote': '<the passage, copied from the source>', 'quote_mode': 'exact', 'as_of': '1863-07-01'}
    ex = {
        'roster': ({'designation': '19th Indiana', 'kind': 'regiment', 'place': 'First Brigade, First Division, First Army Corps', 'engaged': 'yes'}, 'organization_table'),
        'commander': ({'name': 'Samuel J. Williams', 'rank': 'Colonel', 'rank_printed': 'Col.', 'order': 1, 'role': 'commanding'}, 'organization_table'),
        'officer': ({'name': 'Albert M. Edwards', 'rank': 'Captain', 'role': 'field', 'event': None}, 'report_text'),
        'strength': ({'low': 252, 'high': 252, 'men': 'officers_and_men', 'officers': 17, 'enlisted': 235, 'scope': 'regiment'}, 'taken_into_action'),
        'casualties': ({'killed': {'officers': 2, 'enlisted': 25}, 'wounded': {'officers': 12, 'enlisted': 121}, 'missing': {'officers': 4, 'enlisted': 46}, 'total': 210, 'period': '1863-07-01/1863-07-03', 'row': [2, 25, 12, 121, 4, 46, 210], 'row_columns': ['killed_officers', 'killed_enlisted', 'wounded_officers', 'wounded_enlisted', 'missing_officers', 'missing_enlisted', 'aggregate']}, 'casualty_return'),
        'arms': ({'weapons': [{'printed': 'Springfield rifled muskets', 'weapon_id': 'm1861_springfield', 'share': 'all'}]}, 'report_text'),
        'guns': ({'pieces': [{'printed': 'six 12-pounders', 'count': 6, 'type_id': None, 'type_candidates': ['napoleon_12pdr_m1857', '12pdr_howitzer']}], 'total': 6, 'state': 'engaged', 'scope': 'battery'}, 'report_text'),
        'dress': ({'items': [{'printed': 'gray jackets', 'item_id': None, 'share': 'most'}]}, 'report_text'),
        'horses': ({'present': None, 'serviceable': 303, 'unserviceable': 191, 'lost': None}, 'report_text'),
        'ammunition': ({'rounds_expended': 700, 'by_type': {'shell': 200, 'canister': 100}}, 'report_text'),
        'detachment': ({'companies_absent': ['A', 'K'], 'companies_present': 8, 'strength_includes_detachment': False}, 'report_text'),
        # statements that give no kind by kind figures: the aggregate alone, and two kinds together
        'casualties-aggregate': ({'killed': {}, 'wounded': {}, 'missing': {}, 'total': 100, 'period': '1863-07-02', 'scope': 'regiment'}, 'report_statement'),
        'casualties-combined': ({'killed': {}, 'wounded': {}, 'missing': {}, 'total': None, 'period': '1863-07-02', 'scope': 'regiment', 'combined': [{'kinds': ['killed', 'wounded'], 'total': 37}]}, 'state_volume'),
    }
    if field not in ex:
        raise SystemExit('fields: ' + ', '.join(FIELDS) + ' (and casualties-aggregate, casualties-combined)')
    base['field'] = field.split('-')[0]
    base['value'], base['basis'] = ex[field]
    if field in ('arms', 'dress'):
        base['kit_field'] = 'weapon' if field == 'arms' else 'headgear'
    return base


# ---------------------------------------------------------------------------------------------------------------------
# commands
def _print_hit(src, m, ctx, label=None):
    page, lo, hi, note = src.page_at(m['start'])
    rid, rs, re_ = src.record_at(m['start'])
    pg = page if page is not None else ('%s-%s' % (lo, hi) if lo is not None else None)
    print('[%s] part=%s report_id=%s printed_page=%s offset=%d (%s)' % (src.id, src.part, rid, pg, m['start'], note))
    a = max(0, m['n'] - ctx) if 'n' in m else 0
    q = src.ntext[m['n']:m['n'] + (m['end'] - m['start'])] if 'n' in m else ''
    print('   ...%s<<%s>>%s...' % (src.ntext[a:m['n']] if 'n' in m else '', q, src.ntext[m['n'] + len(q): m['n'] + len(q) + ctx] if 'n' in m else ''))


def cmd_find(argv):
    import argparse
    ap = argparse.ArgumentParser(prog='find')
    ap.add_argument('source_id')
    ap.add_argument('pattern')
    ap.add_argument('-C', '--context', type=int, default=160)
    ap.add_argument('--max', type=int, default=20)
    ap.add_argument('--case', action='store_true')
    a = ap.parse_args(argv)
    src = get_source(a.source_id)
    rx = re.compile(a.pattern, 0 if a.case else re.I)
    n = 0
    for m in rx.finditer(src.f):
        if m.end() == m.start():
            continue
        mm = {'start': int(src.nmap[m.start()]), 'end': int(src.nmap[m.end() - 1]) + 1, 'n': m.start()}
        page, lo, hi, note = src.page_at(mm['start'])
        rid, _s, _e = src.record_at(mm['start'])
        pg = page if page is not None else ('%s-%s' % (lo, hi) if lo is not None else None)
        a0, b0 = max(0, m.start() - a.context), min(len(src.ntext), m.end() + a.context)
        print('[%s part=%s report_id=%s printed_page=%s offset=%d]' % (src.id, src.part, rid, pg, mm['start']))
        print('   ...%s<<%s>>%s...' % (src.ntext[a0:m.start()], src.ntext[m.start():m.end()], src.ntext[m.end():b0]))
        n += 1
        if n >= a.max:
            print('(max %d hits)' % a.max)
            break
    print('%d hit(s)' % n)
    return 0 if n else 2


def cmd_cite(argv):
    import argparse
    ap = argparse.ArgumentParser(prog='cite')
    ap.add_argument('source_id')
    ap.add_argument('quote')
    ap.add_argument('--offset', type=int, default=None)
    a = ap.parse_args(argv)
    src = get_source(a.source_id)
    hits = src.locate(a.quote)
    if not hits:
        ci = src.locate_ci(a.quote)
        print('NOT FOUND' + (' (a case-insensitive match exists at offset %d: copy the text exactly)' % ci if ci is not None else ' (copy the passage from the text exactly; OCR errors stay as they are, or use quote_mode ocr_corrected)'))
        return 2
    if a.offset is not None:
        hits = [h for h in hits if h['start'] == a.offset] or hits
    for h in hits[:10]:
        page, lo, hi, note = src.page_at(h['start'])
        pe, _l, _h, _n = src.page_at(max(h['start'], h['end'] - 1))
        rid, _s, _e = src.record_at(h['start'])
        out = {'source_id': src.id, 'part': src.part, 'report_id': rid, 'printed_page': page if page is not None else ('%d-%d' % (lo, hi) if lo is not None and hi != lo else lo), 'offset': h['start'], 'quote': norm(a.quote)}
        if pe is not None and page is not None and pe != page:
            out['printed_page_end'] = pe
        print(json.dumps(out, ensure_ascii=False), '' if h['via'] == 'exact' else '  (matched with line-end hyphenation ignored)', '' if page is not None else '  (%s)' % note)
    if len(hits) > 1:
        print('%d places match: pass --offset to choose; the offset of an evidence line must be the one you read' % len(hits))
    return 0


def cmd_image(argv):
    import argparse
    ap = argparse.ArgumentParser(prog='image')
    ap.add_argument('source_id')
    ap.add_argument('page', type=int)
    ap.add_argument('--dpi', type=int, default=130)
    ap.add_argument('--out', default=None)
    a = ap.parse_args(argv)
    path, leaf, n = render_page(a.source_id, a.page, a.dpi, a.out)
    print(path)
    print('printed page %d = leaf %d = page %d of the scan PDF; view it with the Read tool' % (a.page, leaf, n))
    return 0


def cmd_unit(argv):
    d, idx = unit_index()
    if not argv or argv[0] not in idx:
        import difflib
        if argv:
            near = difflib.get_close_matches(argv[0], list(idx), n=5, cutoff=0.5)
            print('no unit %r in groups.json%s' % (argv[0], ('; did you mean: ' + ', '.join(near)) if near else ''))
        print('unit ids are those of groups.json (e.g. us-1c-1d-meredith-19in, CS.ART.Pulaski_GA); %d units; `group <id>` lists a whole group' % len(idx))
        return 2
    g, u = idx[argv[0]]
    print('group %s: %s' % (g['id'], g['title']))
    print(json.dumps({k: v for k, v in u.items() if k not in ('fields', 'kit_fields')}, ensure_ascii=False, indent=1))
    print('required fields:', u.get('required'))
    for f, v in u['fields'].items():
        print('  %-11s %-6s %s' % (f, v[0], v[1][:150]))
    if u.get('kit_fields'):
        print('  kit fields:', ', '.join('%s=%s' % (k, x) for k, x in u['kit_fields'].items()))
    print('tables of the group:', json.dumps(g['reading_list']['tables']))
    print('reports of the group:', json.dumps(g['reading_list']['reports'])[:800])
    return 0


def cmd_group(argv):
    d = groups_doc()
    gid = argv[0] if argv else None
    g = next((x for x in d['groups'] if x['id'] == gid), None)
    if g is None:
        print('groups: ' + ', '.join(x['id'] for x in d['groups']))
        return 2
    print('GROUP %s (%s): %s' % (g['id'], g['army'], g['title']))
    if g.get('note'):
        print('NOTE: ' + g['note'])
    rd = g['reading_list']
    print('TABLES (read the scans: python -I tools/bt/kit_evidence_lib.py image <source> <page>):')
    for t in rd['tables']:
        print('   %s pp. %s  %s' % (t['report_id'], t['pages'], t['what']))
    print('REPORTS (%d to read = %dk chars, %d to search):' % (g['reading']['read_reports'], g['reading']['read_kchars'], g['reading']['search_reports']))
    for r in rd['reports']:
        print('   %-6s %s .. %s  %s' % (r.get('mode', 'read'), r['from'], r['to'], r['what']))
    print('VOLUMES: ' + ', '.join(rd['volumes']))
    print('UNITS (%d): unit_id | name | level | required | own reports | state sections | search terms' % len(g['units']))
    for u in g['units']:
        print('  %s | %s | %s | %s | %s | %s | %s' % (u['unit_id'], u['name'], u['level'] + ('' if u['in_roster'] else ' (kit record only)'), ','.join(u['required']), ','.join(x[-4:] for x in u['reports']['own']) or '-',
                                                       ','.join(u.get('state_sections') or []) or '-', '; '.join(u['search_terms'][:4])))
    return 0


def cmd_sources(argv):
    reg = registry()
    for sid, r in reg.items():
        print('%-30s %-28s page_model=%-8s %9d chars  %s' % (sid, r['class'], r['page_model'], r['chars'], r['title'][:70]))
    return 0


def main(argv):
    cmds = {'find': cmd_find, 'cite': cmd_cite, 'image': cmd_image, 'unit': cmd_unit, 'group': cmd_group, 'sources': cmd_sources}
    if not argv or argv[0] not in list(cmds) + ['template']:
        print(__doc__)
        return 2
    if argv[0] == 'template':
        print(json.dumps(template(argv[1] if len(argv) > 1 else ''), ensure_ascii=False))
        return 0
    return cmds[argv[0]](argv[1:])


if __name__ == '__main__':
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
    sys.exit(main(sys.argv[1:]))
ERRORS.update([
    ('WAIVER_SCAN_HELD', 'a note, value note or waiver that says the scan of the source is not held, where the volume of the line\'s source is held as a PDF under tmp/: the scan is read and the sentence is false (DEC-FP1F-RULES; waive_rules)'),
    ('QUOTE_MODE_NO_CORRECTION', 'quote_mode ocr_corrected (without image_read) on a line whose quote equals the text layer at the offset once spacing is collapsed: no token is corrected, so the mode and the image block label a correction that does not exist (DEC-FP1F-RULES; waive_rules)'),
    ('NOTE_BADGE_TEMPLATE_OFF_FIELD', 'the badge-line sentence "not a day any source gives for the badge" on a line whose kit_field is not badge (DEC-FP1F-RULES; waive_rules)'),
    ('DETAIL_COMPANIES_PRESENT', 'a roster line whose value.detail is "N companies present.": the organization table prints the company count in parentheses and never says present (DEC-QC26B-VALUES, DEC-FP1F-RULES; waive_rules)'),
    ('KIND_TOTAL_WITH_RANK', 'a casualties line whose quote prints "N enlisted men <kind>" while value.<kind> holds only a total: the printed rank is dropped (DEC-QC27B-VALUES, DEC-FP1F-RULES; waive_rules)'),
    ('AS_OF_CONTEXT_CIRCULAR', 'an as_of_basis item whose context is the date of a circular that the report answers ("of date August 1, 1863"), not the dateline of the report (DEC-QC27A-CONTEXT, DEC-FP1F-RULES; waive_rules)'),
])
ERRORS.update([
    ('NOTE_REPORT_TITLE_WRONG', 'a note, value note or waiver that names the cemetery volume\'s report as the "Revised Report of the Select Committee on the Soldiers\' National Cemetery" (army-hq:0101, 0118): the held book prints no Select Committee; its title is "Revised report made to the Legislature of Pennsylvania, relative to the Soldiers\' National Cemetery at Gettysburg" and the report of the exhuming is Samuel Weaver\'s (DEC-FP2R-REPORTNAME; waive_rules)'),
    ('NOTE_OR_PART_WRONG', 'a note that names OR vol. 25 part 1 for the held file OR-25-1: the file is the volume whose title block reads "PART II-CORRESPONDENCE, ETC." (us-5c:0251; DEC-FP2R-REPORTNAME; waive_rules)'),
    ('SIDEARM_LONG_ARM', 'a line of kit_field sidearm_sword whose value.weapons list a shoulder arm (carbine, musket, rifle): carry it on its own line of kit_field weapon with the same quote (us-cav:0269; DEC-FP2R-KITFIELD; waive_rules)'),
    ('ANCHOR_OTHER_BATTERY', 'an anchor sentence of a battery line that stands in the paragraphs of another battery of the report (the nearest paragraph that opens "Battery X," within 1,500 characters before it names a letter that is not the unit\'s): the sentence belongs to another battery (us-art-corps:0208, 0230, 0286; DEC-FP2R-ANCHOR; waive_rules)'),
    ('ASOF_END_CALENDAR', 'a note or waiver that gives "the last day of <month>" as the reason for the end of an as_of window: a calendar convenience, not a day the source prints (us-5c:0242 to 0244; DEC-FP2R-ASOFEND; waive_rules)'),
    ('NOTE_LINE_ID_POINTER', 'a note or value note that points at another evidence line by id ("0113 and 0166", "line 0275", "us-art-reserve-horse:0155"): a shipped note says what the passage says or nothing (us-6c:0114, us-art-reserve-horse:0243; DEC-FP1D-NOTEPOINTER, DEC-FP2R-POINTER; advisory while us-1c holds a hit)'),
    ('SHARE_NOT_PRINTED', 'a dress or arms item whose share is some, minority, few or rare where the quote prints no word of quantity: the share is the line\'s reading, not the source\'s, and a share the source does not print is null (army-hq:0105, 0106, 0108 to 0111, 0141, 0142, 0146; DEC-FP2R-SHARE; advisory while other groups hold hits)'),
    ('DOC_NOTE_SEQUENCE_DAY', 'a documented line whose note says that its day is read from the sequence of the report: a day read from the sequence is inferred (us-art-corps:0142, us-art-reserve-horse:0211, 0212; DEC-QC19-TIER, DEC-FP2R-SEQUENCE; waive_rules)'),
])
ERRORS.update([
    ('FP2AA_FALSE_SENTENCE', 'a note, value note, value statement or waiver that holds a sentence that the second readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2aa.py names each and what the source prints; FP3 fix lane AA)'),
    ('FP2AA_DESIGNATION_ORDINAL', 'a roster line whose value.designation is a unit name without its printed ordinal where value.detail prints the same name with an ordinal elsewhere (2d and 3d Richmond Howitzers): carry the printed ordinal (FP3 fix lane AA)'),
    ('FP2AA_ANDREWS_LIST_DAY', "a line of Andrews' report (OR27-2-R505, p. 544) from the casualty list, which prints no day, with one day as_of and no as_of_basis: the day is the report's one day of action; give the basis item and say so in the note (FP3 fix lane AA)"),
    ('FP2AA_FIGURE_DROPPED', "a strength line whose quote prints 'came out with N' in the sentence of its figure where the value carries no N: carry it in value.note (DEC-QC27B-VALUES; FP3 fix lane AA; warning while us-12c:0165 holds a hit)"),
    ('FP2AA_ROW_ORDINAL_UNDISCLOSED', "an image_row line whose quote begins with a regimental ordinal other than that of value.label_read and whose note names not both: the text layer's misread ordinal is said (DEC-QC21-ROWLABEL; FP3 fix lane AA; warning while other groups hold hits)"),
    ('FP2D3_NOTE_GENERIC_OCR', "a corrected quote (ocr_corrected) without image_read whose note is the bare template 'The OCR of this page is corrected from the scan.': name the text layer's word and the scan's for each corrected word of the quote, or give image_read (DEC-FP4C3-IMAGEREAD; FP5 fix lane D3, tools/bt/kit_evidence_fp2d3.py)"),
    ('FP2D3_ORG31_RANGE', "a note that cites the organization table of 31 July 1863 as 'OR27-3 (Correspondence, pp. 1058-N)' with N other than 1065: the table runs from p. 1058 to p. 1065, above the abstract of the return for July (FP5 fix lane D3)"),
    ('FP2D3_WAIVER_YOUNG_RANK', "a text of a line of the report OR27-2-R551 that calls its writer Colonel Young: the report is that of Capt. J. J. Young, quartermaster of the Twenty-sixth North Carolina (OR27-2 p. 645; FP5 fix lane D3)"),
    ('FP2D3_FALSE_SENTENCE', "a note, value note or waiver that holds a sentence that the second readers of FP5 found false or unsupported and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2d3.py names each and what the source prints; FP5 fix lane D3)"),
    ('FP2D3_TOTAL_LABEL_PRINTED', "an image_row line whose note says that the text layer lacks the row label where the layer prints the label Total followed by the figures of the row (the first six tokens after it hold at least two of them in order): say that the layer prints the label and why the quote is a heading (DEC-QC21-ROWLABEL; FP5 fix lane D3)"),
    ('FP2D3_HEADING_MISPRINT_SILENT', "an image_row line whose quote is the text layer's misprint of a heading of the table (the table HEADINGS of tools/bt/kit_evidence_fp2d3.py) and whose note does not give the layer's reading and what the scan prints (DEC-FP4C3-HEADINGS; FP5 fix lane D3)"),
    ('FP2E1_LAYER_WORD_SILENT', "a quote (not a corrected one) that keeps a word the text layer misprints (the table LAYER_WORDS of tools/bt/kit_evidence_fp2e1.py: CoL, Lysandbr, Heney, Cajit., jnen, imder, EUegood, Hazabd, Muelehberg, Amsbero, ...) while no note, value note or waiver of the line names the word: say what the layer prints and what the scan prints, with the 300 dpi crop as a note reading (DEC-FP4C1-NAMETOKENS, DEC-FP4C3-HEADINGS; FP6 fix lane E1)"),
    ('FP2E1_FALSE_SENTENCE', "a note, value note, waiver or value item that holds a sentence that the second readers of FP6 found false or unsupported and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2e1.py), or a template sentence on a line it does not fit ('this line dates the change from the report' where value.change.date is empty; 'as_of keeps the span of the battle' on a one-day as_of; the 69th Pennsylvania's 328 and 329 on the row of another regiment; FP6 fix lane E1)"),
    ('FP2E1_NOTE_READING_KEY', "a note that cites a note reading (note reading fp6e1-...) that digit-scan-record.json does not hold for this line (note_readings.<key>.lines; FP6 fix lane E1)"),
    ('FP2E1_HUNT_DAY_AFTER', "a line of Hunt's report (OR27-1-R028, p. 235) at tier documented whose only day is read from an anchor that stands after the quote and dates another event: the line is inferred, with the reason in the note (DEC-FP6E1-HUNTDAY; FP6 fix lane E1)"),
    ('FP2F1_FALSE_SENTENCE', "a note, value note or waiver that holds a sentence that the second readers of FP7 found false or unsupported and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2f1.py: the 'morning of the 2d' quotation that no report prints, the state volumes named as the source of a sum that rests on Hunt, the heading 'printed damaged' where only the layer is, the '10,200 characters later' waiver, Roath's 'reproduces'), or a derived line that names the state volumes while no derived_from line is a state-volume line (FP7 fix lane F1)"),
    ('FP2F1_ALT_LETTER', "a 'Carried against ... (alternative X)' clause of a conflict line that names the line's own letter, or a letter whose line carries another figure than the clause gives (FP7 fix lane F1)"),
    ('FP2F1_SIBLING_ROW_SILENT', "a quote (exact mode) that keeps a word of the text layer which another line of the same row (same source and offset) has read on the scan (its image_read change or its note 'the text layer prints \"X\"') while no text of the line names the word (DEC-QC24A-SCANNOTE; FP7 fix lane F1)"),
    ('FP2F1_MARK_AS_X_SILENT', "a quote that keeps the text layer's X for the footnote mark (a double dagger) of a heading ('Second Brigade.X Col. Pennock Huey.') while no text of the line says what the layer prints for the mark (FP7 fix lane F1)"),
    ('FP2F1_TIER_HEADING_ONLY', "a documented line of Lieutenant James's report (OR27-1-R186, Battery K, Fourth U. S. Artillery) whose quote and anchors do not print the designation of the battery, named by the heading of the report only: the line is inferred (DEC-QC19-TIER; FP7 fix lane F1)"),
    ('FP2C4_PAGE_NULL_SCAN_HELD', "a line of a source whose scan is held under tmp/ (the table HELD_PAGE_SOURCES of tools/bt/kit_evidence_fp2c4.py: the (group, source) pairs of army-hq, us-12c and us-cav) with printed_page null: the running head of the scanned page gives the page (DEC-FP3Z-PAGES; FP4 fix lane C4)"),
    ('FP2C4_QUOTE_GLITCH_NOTE_SILENT', "a quote in exact mode that keeps a word of the text layer's damage (a comma or caret inside a lower-case word, a capital inside a word, 'Avith', or a word of the table GLITCH_TOKENS of tools/bt/kit_evidence_fp2c4.py) where no note, value or waiver of the line names it (DEC-FP1G-DAMAGE; FP4 fix lane C4; warning while groups of other lanes hold hits)"),
    ('FP2C4_UNIT_ONLY_BY_HEADING', "a note that says the unit is 'named only by the report heading' on a line that carries an anchor and whose note does not say 'anchor': say which passage names the unit and which the man (DEC-QC21-TIERSENTENCE; FP4 fix lane C4; warning while groups of other lanes hold hits)"),
    ('FP2C4_NOTE_FULLNAME_TWICE', "a note that says twice that the full name is that of the organization table: say it once (FP4 fix lane C4)"),
    ('FP2C4_NAME_MISREAD_NOTE_SILENT', "a line with a NAME_TOKEN_MISREAD waiver that names the text layer's word where the note does not name it: the note says what the layer prints (DEC-FP1A-NAMELETTER; FP4 fix lane C4; warning while groups of other lanes hold hits)"),
    ('FP2C4_FALSE_SENTENCE', "a note, value note, waiver or distinct basis that holds a sentence that the second readers of FP4 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2c4.py names each and what the source prints; FP4 fix lane C4)"),
    ('FP2C4_LEGIBLE_HEADING_DAMAGED', "a note that calls the quote 'the nearest legible heading of the block' where the quote keeps the layer's damaged words of the heading (the table DAMAGED_HEADING_WORDS of tools/bt/kit_evidence_fp2c4.py; FP4 fix lane C4)"),
])
ERRORS.update([
    ('FP2C5_PAGE_NULL_SCAN_HELD', "a line of a source of the twelve groups of FP4 lane C5 whose scan is held under tmp/ (the table HELD_PAGE_SOURCES of tools/bt/kit_evidence_fp2c5.py) with printed_page null: the running heads of the scan give the page (FP4 lane C5)"),
    ('FP2C5_QUOTE_DAMAGED_WORD_SILENT', "an exact-mode quote that keeps a word the text layer damaged (the table DAMAGED_WORDS of tools/bt/kit_evidence_fp2c5.py: 'Ool.', 'Avith', 'se(;()nd' ...) where no note, value note or waiver names the word (FP4 lane C5)"),
    ('FP2C5_FALSE_SENTENCE', "a note, value note or waiver that holds a sentence that the second readers of FP4 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2c5.py names each and what the source prints; FP4 fix lane C5)"),
    ('FP2D2_FALSE_SENTENCE', "a note, value note, role or waiver that holds a sentence that the second readers of FP5 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2d2.py names each and what the source prints; FP5 fix lane D2)"),
    ('FP2D2_QUOTE_LAYER_WORD_SILENT', "an exact-mode quote that keeps a word the text layer damaged (the table LAYER_WORDS of tools/bt/kit_evidence_fp2d2.py: 'hrigade', 'oflBcer', 'inarches', 'tbe', 'Eichmond') where no note, value note or waiver names the word (FP5 fix lane D2)"),
    ('FP2D2_AGGREGATE_CELL_BLOT', "a row of the July 31 abstract (OR27-1 p. 152) that stores, in the column aggregate_present, a reading of the Second Army Corps cell 8,9?3 or of the Sixth Army Corps cell 15,51? (halftone blots on the held scan): the cell is an open gap with both candidates and the column stays empty (FP5 fix lane D2)"),
    ('FP2D2_ROSTER_ROW_DAY_UNNAMED', "an officer line of the roster of the 140th Pennsylvania with a wounded or captured event whose note does not name the roster passage of the company or of the field and staff that prints the man's day (FP5 fix lane D2)"),
    ('FP2E2_FALSE_SENTENCE', "a note, value note, check or waiver that holds a sentence that the second readers of FP6 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2e2.py names each and what the source prints; FP6 fix lane E2)"),
    ('FP2E2_QUOTE_LAYER_WORD_SILENT', "an exact-mode or image_row quote that keeps a word the text layer damaged in a heading or label (the table LAYER_WORDS of tools/bt/kit_evidence_fp2e2.py: 'Cforps', 'Mrst', 'McKrrn', 'Tldrd', 'Driytuh', '.jr.') where no note, value note, check or waiver names the word (FP6 fix lane E2)"),
    ('FP2C2_OCR_NO_IMAGE_READ', "an officer line of the list of casualties (OR27-1-R013) whose quote corrects the text layer (a rank word, a name letter, the regiment's ordinal) and carries no image_read: the row is read on the 300 dpi scan and the crop is kept (FP4 fix lane C2; warning while the lines of other lanes hold hits)"),
    ('FP2C2_PAGE_NULL_HELD', "a line of a source of the groups us-2c-2d3d and us-2c-1d whose scan is held under tmp/ (the table HELD_PAGE_SOURCES of tools/bt/kit_evidence_fp2c2.py) with printed_page null: the running heads of the scan give the page (FP4 fix lane C2)"),
    ('FP2C2_LAYER_LETTER_SILENT', "a quote that keeps a letter error of the text layer ('Begiment', 'witli', 'tlie', '1 had' or 'T now' for I) where no note, value note or waiver names the layer's word (FP4 fix lane C2; warning while the lines of other groups hold hits)"),
    ('FP2C2_FALSE_SENTENCE', 'a note, value note, value.detail or waiver that holds a sentence that the second readers of FP4 found false and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2c2.py names each and what the source prints; FP4 fix lane C2)'),
])
ERRORS.update([
    ('FP6E3_TOTAL_LABEL_IN_BLOCK', "an image_row line of a Total row whose note says that the text layer lacks the row label where the layer prints the label Total in the block of the brigade (between the heading that is the quote and the next heading, a battery or a battalion row): say that the layer prints the label and has the figures detached, scrambled or dropped (DEC-QC21-ROWLABEL; FP6 fix lane E3)"),
    ('FP6E3_CORPS_TOTAL_LABEL', "an image_row line of the Total row of a corps in the abstract of the strength whose note gives 'lacks most division labels' as the reason for the heading quote: the layer prints Total with the figures of the row in order, and the quote is the corps heading because Total alone is not unique on the page (FP6 fix lane E3)"),
    ('FP6E3_FALSE_SENTENCE', "a note, value note or waiver that holds a sentence that the second readers of FP6 found false or unsupported and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2e3.py names each and what the source prints; FP6 fix lane E3)"),
    ('FP6E3_RANK_PRINTED_LT', "a value.rank_printed in the form 'Lt. Col.' on a line of OR27-2 or OR27-3: the volumes print Lieut. Col. and Lieutenant-Colonel (DEC-QC22-RANKFORM; FP6 fix lane E3)"),
    ('FP6E3_PRINTED_NOT_IN_QUOTE', "a guns line of report_text whose value.pieces[].printed holds a word that neither the quote nor an anchor prints: the field is for the printed words, the gloss belongs to value.note (FP6 fix lane E3; warning while two lines of other groups hold a hit)"),
    ('FP6E3_MISPRINT_QUOTE_SILENT', "a quote that keeps a misprint of the text layer found against the scan (the table MISPRINTS of tools/bt/kit_evidence_fp2e3.py: behwiging, woimded, {Louisiana), ...) where the line carries no image_read and the note does not give the layer's reading (DEC-QC24A-SCANNOTE; FP6 fix lane E3)"),
    ('FP6E3_OFFSET_IN_WORD', "an image_row line whose offset is in the middle of a word of the text layer: the quote found there is the tail of the previous row's label (FP6 fix lane E3)"),
    ('FP7F3_NAME_QUOTE_NO_IMAGE_READ', "a corrected quote (ocr_corrected) of OR27-2 or OR27-3 without image_read whose correction replaces only tokens that image_read can carry (a figure, an ordinal, a spelled number, a name token or a rank, state or designation word of the line): read the scan at 300 dpi, keep the crop and the scan-record entry (DEC-OCR-NAME, DEC-FP2Q-NAMEQUOTE; FP7 fix lane F3; warning while lines of other groups hold a hit)"),
    ('FP7F3_LAYER_TOKEN_SILENT', "a quote that keeps a token of the text layer that the FP7 readers found misprinted against the scan (the table LAYER_TOKENS of tools/bt/kit_evidence_fp2f3.py: 'a.nd', 'B.aker', '.volved', '{Cavalry)', 'M>issie', 'Colmiel', ...) where no note, value note or waiver of the line names the layer's token, or where image_read.printed_reading (what the page prints) holds it (DEC-QC24A-SCANNOTE, DEC-FP5D3-GENERICNOTE; FP7 fix lane F3)"),
    ('FP7F3_FALSE_SENTENCE', "a note, value note or waiver that holds a sentence that the second readers of FP7 found false or unsupported and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2f3.py names each and what the source prints), or the sentence 'The quote is this row's own printed label' on an image_row quote that holds the figures of another row (FP7 fix lane F3)"),
    ('FP7BB_FALSE_SENTENCE', "a note, value note or waiver that holds a sentence that the FP7b second readers found false against the held text or the scan and that lane B rewrote (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp7bB.py: pp. 712-714 of the Stuart inclosures, the hyphen of 'batteryw-Has', the five regiment rows of OR27-3 p. 1015, the paragraph after Rodes' 2,500, 'his command' of cs-cav:0184)"),
    ('FP7BB_LAYER_DASH_CLAIM', "a note that says the held text of OR-25-1 has a hyphen after a word where it prints an em dash (U+2014), as the page does (27 lines of us-11c carried it; FP7b lane B; lane A rewrote them)"),
    ('FP7BB_ANCHOR_MISPRINT_SILENT', "an anchor that keeps a place or name misprint of the text layer found against the scan by the FP7b second readers ('Oettysburg', 'Kershaw^s', 'Barksdale^s', 'Geoigia', 'ARTILLERT', 'Hupp^s', 'Virerinia') where no text of the line names the token (DEC-FP1B-ANCHORMISPRINT, DEC-FP7BB-ANCHORS)"),
    ('FP7BB_ROW_LETTER_SILENT', "an image_row quote that holds a lone letter beside figures (the text layer's reading of a figure, 'Total M 356 317 731') where no text of the line names the letter: say what the layer prints and what the scan prints (FP7b lane B; warning until the lanes of us-1c, us-2c-1d, us-3c-2d and us-6c have fixed their 12 lines)"),
])
ERRORS.update([
    ('FP7F2_FALSE_SENTENCE', "a note, value note, value.detail or waiver that holds a sentence that the second readers of FP7 found false or unsupported and that was rewritten (the table FALSE_SENTENCES of tools/bt/kit_evidence_fp2f2.py names each and what the source prints; FP7 fix lane F2)"),
    ('FP7F2_NOTE_EDIT_HISTORY', "a note that narrates an earlier version of its own line ('(it was 2 July before this review)'): a note states source reasoning only, no edit history (DEC-QC23-EDITHISTORY; FP7 fix lane F2)"),
    ('FP7F2_ENGAGED_PRINTED', "a roster line whose value.engaged is 'not_stated' where its quote prints that the men went into the ranks or into the fight: the contract has yes, partly or no for a passage that says it (FP7 fix lane F2)"),
    ('FP7F2_QUOTE_MARK_SILENT', "an exact-mode quote that keeps a glyph that the text layer reads for a printed mark or letter ('t!ie', 'wa!l', two asterisks for an opening quotation mark) where no note names the token (FP7 fix lane F2; warning while a line of another group holds a hit)"),
    ('FP7F2_SAME_ROW_LAYER_SILENT', "a line whose quote keeps a token of the text layer that a line of the same row (same source and offset) corrects in its own ocr_corrected quote, where the note names neither the layer's token nor the scan's (FP7 fix lane F2)"),
])
