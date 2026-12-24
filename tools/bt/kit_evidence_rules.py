"""Content rules of the kit evidence checker (run by kit_evidence_check.py): the defect classes that three QC rounds kept finding by sampling are errors now.

    ASOF_NARROW      as_of (or an hour) is narrower than what the quote and note state: a point date for a stated span ("three days", "since we entered the Valley"),
                     an hour the text does not state, a range that does not cover a range the text names, an as_of that does not cover the period of the value
    ASOF_HOUR        an hour in as_of that neither the quote nor an anchor (nor the text around the quote) states: never waivable (Law clause 4)
    ASOF_WIDE        as_of is a range but the quote, an anchor or the 400 characters before / 300 after the quote name one day of it, or the value carries a single day (change.date, from, to,
                     a one-day period) that the text does not state, or the value scope names one day of the range (QC 10: 'on 1 July' beside a span)
    ASOF_REPORT_DAY  as_of is a range, the 400/300 characters around the quote name no day, but the 6,000 characters before the quote (inside the report), the opening of the report (heading and first
                     1,200 characters) or the line's own scope name exactly one day of the range: as_of is that day, or the waiver says why the quoted sentence still spans the battle
    ASOF_PERIOD      value.period is a single day but as_of is a range: the line dates itself to one day and must say so (as_of is that day); never waivable
    ASOF_ARRIVAL     (group rule) as_of begins before the day the unit's own lines (quote, anchor, note) give for its arrival on the field
    CONFLICT_COMPONENT / CONFLICT_AGREE  (group rules) a conflict alternative that is a component of another alternative's total (one day inside the return of the whole battle), or that agrees
                     with a sibling of its set (same unit, field, overlapping period, identical figures): neither is a rival value, and neither carries an alternative letter
    ASOF_POINT       a point as_of on a narrative statement whose quote and note do not name that day
    TIER_UNIT        tier documented for a unit that neither the quote nor a declared anchor names
    VALUE_NAMES      a person or unit named in the value is in neither the quote nor a declared anchor (an inferred line may name it in its note)
    FIGURE_DISAGREE  a casualty or strength figure differs from another accepted line of the same unit, kind and overlapping dates, with neither a shared conflict key nor distinct_basis
    ENLISTED         men "enlisted_only" without a quote (or table columns) that say the officers are left out
    HEDGE            a bound or approximation ("less than", "not more than", "about", "over", "upward of" ...) on a recorded figure without the hedge field
    Day re-read rules (QC sweep 4, promoted to errors in day QC 5; RULE_LEVEL is empty: every rule is an error, a line the rule is wrong about carries a waive_rules reason):
    ASOF_REPORT_ARRIVAL  (ERROR) the report of the quote gives one day of 1 to 4 July for the arrival of the unit of the line on the field (a sentence whose subject names the unit: arrived, reached, came,
                     entered the field) and as_of begins earlier
    ASOF_REPORT_ARRIVAL_OWN  (ERROR) the same, where the subject is the writer's own command (I, we, my, the battery, the brigade, the artillery): the line is that command only if the unit says so
    ASOF_SRC_DAY     (ERROR) a day of as_of that the note or scope cites is named by no day token of the same report (the quote, its anchors, its opening, 20,000 characters either side); a note that says the passage
                     gives no day does not claim it
    ASOF_ENDPOINT    (ERROR) a range end outside 1 to 4 July 1863 that no day token with its month names in the quote or the report (the first or last day of a month named by the month is read as 'in June')
    ASOF_SIGNATURE   (ERROR) a report_signature line whose as_of is not the one dateline (Month D, 1863) of the opening or close of the report
    ASOF_SIBLING     (ERROR, group) lines of different units that quote one passage (same source, offset, field) carry different sets of as_of days
    SAME_PASSAGE_ASOF (ERROR, group, QC 11) lines that quote one passage of one text (the same file and offset, whatever the group or the source id each group calls it by) for one field carry the same set of as_of days
                     (ASOF_SIBLING reads only one group and one source id: the Early shoe sentence stood 4 to 11 June in cs-early and 1 to 30 June in cs-johnson); a waiver of ASOF_SIBLING also covers it
    NOTE_ASOF_STALE  (ERROR, group, QC 11) a note, value note, waiver or distinct_basis says 'as_of is D1 to D2 Month' (or 'as_of is D Month') and the line's as_of is another span: a stale sentence left from an earlier
                     reading ('(was ...)' and 'as_of was' are history and are not read)
    COMPUTED_BOUND   (ERROR, group, QC 11) a tier documented line whose note or waiver says that a day or bound of as_of comes from another source or report, is the month edge, is the last day the state can have been
                     in force, or is read from the next sentence: a bound the quoted source does not give is inferred, not documented (make the line inferred, or remove the bound)
    ENGAGED_YES_UNSUPPORTED (ERROR, group, QC 11) a roster line with engaged 'yes' whose quote and anchors state no engagement (a table row that prints a unit and its commander says nothing of engagement: not_stated)
    GIVEN_NAME_UNPRINTED (ERROR, QC 11) a commander or officer line whose value.name carries a given name (not an initial) that neither the quote, an anchor nor the cited text prints beside the surname:
                     keep the printed form (initials, or the surname); an expansion belongs to a line of its own that quotes the passage that prints it
    Chk audit rules (ERROR, group): BREAKDOWN_SUM (a strength line whose officers and enlisted men do not add to its figure), DUPLICATE_LINE (two lines of one unit, field, day, source and offset that state one value:
                     the figure would be counted twice).  Advisory (a warning, listed until the lines are repaired): PROCESS_TRACE (a note or waiver that says how or when the line was made: 'QC 10', 'day re-read',
                     'the engineer's reading', '(was 1863-07-01/1863-07-03)'), ENGAGED_NO_UNSUPPORTED (engaged no where neither the quote nor an anchor says the unit was not engaged: a footnote marker is not the footnote).
    ASOF_CORPS_DAY1  (ERROR, group) a line of the Second, Third, Fifth or Sixth Corps whose as_of begins on 1 July with no 1 July in the quote and no stated reason of arrival in the note
    COMPONENT_CLASH  (ERROR, group) a one-day casualty line inside the period of another line of the unit, carried only by a FIGURE_DISAGREE waiver: FIGURE_DISAGREE (a rival, needs a key) and CONFLICT_MEMBER
                     (a component, takes none) cannot both be met
    WAIVER_TRUTH     (ERROR) an ASOF_REPORT_DAY waiver that says the day found 'dates other matter' while that day stands in the same paragraph of the report as the quote
    ASOF_NARROW no longer reads "two days before / after / ago / earlier" (the days between two events are not a span of the as_of)
    WAIVER / ANCHOR  malformed or stale waive_rules (a waiver with no finding to excuse, one that cites hour bounds the line does not have, one that calls an hour "the kit's declared limits"),
                     malformed hedge, distinct_basis or anchor, and an anchor that does not support what it is used for: a person's surname without his initial or given name (another man), a name
                     or a unit that is not tied to the person, a calendar day without the year of the line in the text around it (a day of 1862 is not a day of 1863), a designation matched
                     by a near word (Andrew for Andrews)

QC 13 rules (tools/bt/kit_evidence_qc13.py, hooked in kit_evidence_check.py): CLAIM_TOKENS_IN_SUPPORT (a name, rank, company letter, designation, number, date or quoted phrase that a free-text member of the value asserts
                     is in neither the quote nor a declared anchor), QUOTE_NAMES_UNIT (a table row, list, footnote or heading quote that carries no name token of the unit has no row-label anchor),
                     ASOF_DAY_IN_SUPPORT (a day of as_of or of change.date stands in neither the quote nor an anchor: the line is tier inferred and its note names the basis), GAP_SCOPE_DECLARED and GAP_SEARCH_ALL_SOURCES (gap lines).

Optional members of an evidence line that these rules read:
    anchor          [{"text": <12-600 characters of the same source and report, as the source prints them>, "offset": <character offset>}]  a heading or caption that names what the quote leaves out
    hedge           {"word": "less than", "bound": "upper" | "lower" | "approx"}  the bound word of the quote and what it does to the figure
    distinct_basis  words (20+) saying how this figure differs from the figure it disagrees with. Checked for casualties: the scope must differ or the periods must differ after both are cut to the
                    unit's engagement window (the days its own lines name; the printed 1-4 July of a return is not a window). A different set of kinds never excuses a shared kind with another figure:
                    kinds are read from the value and from the quote ("killed, wounded, and missing"), and such lines are one quantity with two figures: give both one conflict key
    waive_rules     {"<RULE CODE>": "<reason, 25+ characters>"}  the line is correct as it stands; the reason is read by a reviewer (reported as the warning RULE_WAIVED)
"""
import collections, datetime, difflib, functools, itertools, json, re

RULE_CODES = ('ASOF_NARROW', 'ASOF_WIDE', 'ASOF_POINT', 'TIER_UNIT', 'VALUE_NAMES', 'FIGURE_DISAGREE', 'ENLISTED', 'HEDGE', 'CONFLICT_MEMBER', 'ASOF_ARRIVAL', 'ASOF_REPORT_DAY',
              'ASOF_SRC_DAY', 'ASOF_ENDPOINT', 'ASOF_SIGNATURE', 'ASOF_REPORT_ARRIVAL', 'ASOF_REPORT_ARRIVAL_OWN', 'ASOF_SIBLING', 'ASOF_CORPS_DAY1', 'COMPONENT_CLASH',
              'SAME_PASSAGE_ASOF', 'NOTE_ASOF_STALE', 'COMPUTED_BOUND', 'ENGAGED_YES_UNSUPPORTED', 'GIVEN_NAME_UNPRINTED',
              'BREAKDOWN_SUM', 'DUPLICATE_LINE', 'PROCESS_TRACE', 'ENGAGED_NO_UNSUPPORTED', 'ENGAGED_MISREAD', 'QUALIFIED_FIGURE_BOUND', 'DISTINCT_BASIS_VS_CONFLICT', 'SAME_PASSAGE_TIER', 'DETAIL_UNITS_IN_QUOTE', 'RANK_PRINTED_FORM', 'RANK_NOT_PRINTED', 'DIGITS_WAIVER_NOT_SCANNED', 'ROW_ARITHMETIC', 'GAP_TERMS_COVER_FIELD', 'CLAIM_TOKENS_IN_SUPPORT', 'QUOTE_NAMES_UNIT', 'ASOF_DAY_IN_SUPPORT', 'GAP_SCOPE_DECLARED', 'GAP_SEARCH_ALL_SOURCES',
              'NAME_SHAPE', 'NAME_GIVEN_PRINTED', 'ROLE_AIDE_PRINTED', 'TEXT_FRAGMENT', 'DAY_SENTENCE_FALSE', 'GAP_NOTE_PROCESS',
              'SUPERSEDE_NAME', 'DAY_STUB', 'PROCESS_WORDING', 'SENTENCE_REPEATED', 'NOTE_COPIED', 'NOTE_COPIED_FAR',
              'ASOF_NOTE_DAY_UNPROVEN', 'ASOF_NOTE_DAY_ONLY',
              'PROCESS_PRODUCT', 'DAY_SUPPORT_FOREIGN', 'DAY_ANCHOR_FAR', 'PRINTED_NAMES', 'TIER_UNIT_NAME',
              'QUOTE_NAMES_UNIT_NUM', 'BASIS_ADDENDA_PAGE', 'NOTE_RETURN_FIGURE', 'ROLL_ROW_AS_PRINTED',
              'QUOTE_NAMES_UNIT_DESIG', 'NOTE_TRUNCATED', 'NOTE_DAY1_ARRIVAL', 'SUPERSEDE_UNDERIVED', 'NOTE_FIGURE_OCR',
              'PAGE_LINEID_FUSED', 'NOTE_STATEMENT_POINTER', 'NOTE_EDITOR_AS_AUTHOR', 'ADDENDA_PREFACE_UNCONDITIONAL', 'NOTE_TABLE_NO_DATE', 'BADGE_ORDER_MONTH', 'SHARE_ALL_HEDGED', 'VALUE_FACT_OUTSIDE_QUOTE', 'NOTE_NOT_PRINTED_PRINTED', 'TOTAL_NOT_CARRIED',
              'SUPERSEDE_DAY', 'RETURN_SPAN_NARROWED', 'LIST_DAY_WIDER',
              'NOTE_NO_ANCHOR_TIE', 'NOTE_ASOF_UNSET_STALE', 'NOTE_COLUMN_GLOSS', 'MOMENT_NOT_PRINTED', 'NAME_GIVEN_OUTSIDE_DOC', 'NOTE_PARTS_SUM', 'VALUE_NOTE_OTHER_PASSAGE', 'MUSICIAN_SCOPE_UNSTATED', 'STRAY_ANCHOR_NAME')
GROUP_CODES = ('CONFLICT_MEMBER', 'ASOF_ARRIVAL', 'ASOF_SIBLING', 'ASOF_CORPS_DAY1', 'COMPONENT_CLASH', 'SAME_PASSAGE_ASOF', 'NOTE_ASOF_STALE', 'COMPUTED_BOUND', 'ENGAGED_YES_UNSUPPORTED',
               'BREAKDOWN_SUM', 'DUPLICATE_LINE', 'PROCESS_TRACE', 'ENGAGED_NO_UNSUPPORTED', 'ENGAGED_MISREAD', 'DISTINCT_BASIS_VS_CONFLICT', 'SAME_PASSAGE_TIER', 'DETAIL_UNITS_IN_QUOTE', 'RANK_PRINTED_FORM', 'RANK_NOT_PRINTED', 'DIGITS_WAIVER_NOT_SCANNED', 'ROW_ARITHMETIC', 'NOTE_COPIED_FAR', 'SUPERSEDE_UNDERIVED', 'NOTE_FIGURE_OCR', 'SUPERSEDE_DAY', 'LIST_DAY_WIDER', 'CONFLICT_PERIOD_KEY')        # judged over the lines of a group, not of one line; a waiver of these cannot be stale-checked line by line
RULE_CODES = RULE_CODES + ('DERIVED_BADGE_NO_ASOF', 'RETURN_ROW_FIRST_DAY', 'FOOTNOTE_DAY_DOCUMENTED')          # QC 20, part B (kit_evidence_qc20b.py)
RULE_CODES = RULE_CODES + ('NOTE_LETTER_ADDRESSEE', 'NOTE_LETTER_UNPRINTED', 'NOTE_UNIT_ONLY_HEADING', 'NOTE_NEAREST_LABEL_OWN', 'NOTE_RETURN_COLUMNS', 'NOTE_SCOPE_ARMY_WIDE', 'PRINTED_SUM_NOT_SAID',
                           'TOTAL_ROW_OTHER_BRIGADE', 'SHOES_ITEM_NOT_FOOTWEAR', 'VALUE_NOTE_TRUNCATED', 'SHARE_BELOW_PRINTED_WORD', 'STATEMENT_QUANTIFIER', 'NOTE_FIRST_NAMED_AFTER')          # QC 21, part A (kit_evidence_qc21a.py)
RULE_CODES = RULE_CODES + ('NOTE_HUMPHREYS_MIDNIGHT', 'NOTE_ORGTABLE_PAGE', 'RETURN_ROW_FIRST_DAY_LATE', 'BRIGADE_NAME_NOT_PRINTED')          # QC 22, part A (kit_evidence_qc22a.py)
RULE_CODES = RULE_CODES + ('FP2C2_OCR_NO_IMAGE_READ', 'FP2C2_PAGE_NULL_HELD', 'FP2C2_LAYER_LETTER_SILENT', 'FP2C2_FALSE_SENTENCE')          # FP4 fix lane C2 (kit_evidence_fp2c2.py)
GROUP_CODES = GROUP_CODES + ('NOTE_ORGTABLE_PAGE',)          # judged over the lines of a group (its waivers cannot be stale-checked line by line)
RULE_CODES = RULE_CODES + ('BADGE_DAY_CHOICE', 'CONFLICT_PERIOD_KEY', 'DOC_YEAR_UNPRINTED', 'DOC_RANK_OUTSIDE')          # QC 21, part B (kit_evidence_qc21b.py)
RULE_CODES = RULE_CODES + ('DOC_DAY_SEPARATED', 'DERIVED_ON_ALTERNATIVE', 'DAY_FROM_MUSTER', 'DOC_PLACE_UNANCHORED')          # QC 22, part B (kit_evidence_qc22b.py)
RULE_CODES = RULE_CODES + ('BADGE_BEFORE_CIRCULAR', 'DOC_BATTERY_UNNAMED', 'MOMENT_SPAN_WIDE', 'ONEDAY_REPORT_WIDE')          # QC 23, part B (kit_evidence_qc23b.py)
RULE_CODES = RULE_CODES + ('NOLOSS_DAY_IN_SPAN',)          # QC 23, part C (kit_evidence_qc23c.py)
RULE_CODES = RULE_CODES + ('NOTE_DAYTOKEN_MISREAD', 'SUPPORT_DAYTOKEN_MISREAD', 'CONTEXT_DAYTOKEN_MISREAD')          # QC 24, part B (kit_evidence_qc24b.py)
RULE_CODES = RULE_CODES + ('FIGURE_TOKEN_MISREAD', 'NOTE_FIGURE_MISREAD', 'CONTEXT_FIGURE_MISREAD')          # QC 25, lane D (kit_evidence_qc25a.py)
RULE_CODES = RULE_CODES + ('NOTE_REPORT_DATE_MISREAD', 'NAME_TOKEN_MISREAD', 'NOTE_UNIT_ATTRIBUTION', 'NOTE_TIME_OF_DAY_UNPRINTED')          # QC 25, part A (kit_evidence_qc25b.py)
RULE_CODES = RULE_CODES + ('CROP_TOKEN_MISSING', 'NOTE_LEAF_LOCATOR', 'SOURCE_BEYOND_VOLUME_END', 'VALUE_DATUM_NOT_CARRIED')          # QC 26, part A (kit_evidence_qc26a.py)
RULE_CODES = RULE_CODES + ('NOTE_MEADE_MISQUOTE', 'NOTE_PAGE_BEYOND_REPORT', 'NOTE_DPI_RECORD', 'CROP_TOKEN_ABSENT', 'NOTE_SPAN_ONE_DATE', 'AS_OF_CONTEXT_AFTER')          # QC 27, part A (kit_evidence_qc27a.py)
RULE_CODES = RULE_CODES + ('BADGE_COLOUR_BY_DIVISION', 'BADGE_START_UNPLACED', 'ROW_PAIR_SCOPE', 'SAME_FIGURE_TWO_UNITS', 'NOTE_PAGE_END_NO_FIELD', 'OCR_CORRECTED_IS_LAYER', 'NOTE_HEADING_OF_PART', 'DOC_HISTORY_YEAR_UNPRINTED')          # FP1 fix lane E (kit_evidence_fp1e.py)
RULE_CODES = RULE_CODES + ('PAGE_RANGE_DETERMINABLE',)          # QC 27, part C (kit_evidence_qc27c.py)
RULE_CODES = RULE_CODES + ('NOTE_REPORT_TITLE_WRONG', 'NOTE_OR_PART_WRONG', 'SIDEARM_LONG_ARM', 'ANCHOR_OTHER_BATTERY', 'ASOF_END_CALENDAR', 'NOTE_LINE_ID_POINTER', 'DOC_NOTE_SEQUENCE_DAY', 'SHARE_NOT_PRINTED')          # FP2 fix lane R (kit_evidence_fp2r.py)
RULE_CODES = RULE_CODES + ('NOTE_FALSE_CORRECTION_CLAIM', 'LABEL_READ_ORDINAL', 'VALUE_PRINTED_LAYER_MISPRINT', 'DAMAGED_QUOTE_NOTE_SILENT')          # FP1, lane G (kit_evidence_fp1g.py)
RULE_CODES = RULE_CODES + ('LABEL_READ_MULTI_ROW', 'VALUE_NOTE_FRAGMENT', 'KILLED_ROW_SERVICE_AFTER', 'SCAN_HELD_CLAIMED_UNHELD')          # FP1, lane A (kit_evidence_fp1a.py)
RULE_CODES = RULE_CODES + ('FP1H_ORDINAL_LABEL_ND', 'FP1H_ROW_LABEL_CALLED_HEADING', 'FP1H_PLACE_NOT_PRINTED', 'FP1H_EARLY_WAIVER_ONLY_DAY', 'FP1H_NOTE_QUOTATION_INSIDE_REPORT', 'FP1H_ALEXANDER_PAGE_ADDS', 'FP1H_BENNING_ORDER')          # FP1 fix lane H (kit_evidence_fp1h.py)
RULE_CODES = RULE_CODES + ('FP2U_SCOPE_NAMES_DAY', 'FP2U_NOTE_LINE_ORDER', 'FP2U_NAME_WAIVER_JOHN', 'FP2U_MARKER_CALLED_MONUMENT', 'FP2U_FALSE_SENTENCE')          # FP3 fix lane U (kit_evidence_fp2u.py)
RULE_CODES = RULE_CODES + ('FP4C1_PAGE_NULL_SCAN_HELD', 'FP4C1_BRACKET_MISREAD_SILENT', 'FP4C1_RANK_ABBR_LAYER_SILENT', 'FP4C1_DITTO_PRINTED_AS_RANK', 'FP4C1_LABEL_OF_OTHER_ROW', 'FP4C1_SHARE_ALL_BAYONET_CHARGE', 'FP4C1_FALSE_SENTENCE')          # FP4 fix lane C1 (kit_evidence_fp2c1.py)
RULE_CODES = RULE_CODES + ('FP2AA_FALSE_SENTENCE', 'FP2AA_DESIGNATION_ORDINAL', 'FP2AA_ANDREWS_LIST_DAY', 'FP2AA_FIGURE_DROPPED', 'FP2AA_ROW_ORDINAL_UNDISCLOSED')          # FP3 fix lane AA (kit_evidence_fp2aa.py)
RULE_CODES = RULE_CODES + ('FP2D3_NOTE_GENERIC_OCR', 'FP2D3_ORG31_RANGE', 'FP2D3_WAIVER_YOUNG_RANK', 'FP2D3_FALSE_SENTENCE', 'FP2D3_TOTAL_LABEL_PRINTED', 'FP2D3_HEADING_MISPRINT_SILENT')          # FP5 fix lane D3 (kit_evidence_fp2d3.py)
RULE_CODES = RULE_CODES + ('FP2E1_LAYER_WORD_SILENT', 'FP2E1_FALSE_SENTENCE', 'FP2E1_NOTE_READING_KEY', 'FP2E1_HUNT_DAY_AFTER')          # FP6 fix lane E1 (kit_evidence_fp2e1.py)
RULE_CODES = RULE_CODES + ('FP2F1_FALSE_SENTENCE', 'FP2F1_ALT_LETTER', 'FP2F1_SIBLING_ROW_SILENT', 'FP2F1_MARK_AS_X_SILENT', 'FP2F1_TIER_HEADING_ONLY')          # FP7 fix lane F1 (kit_evidence_fp2f1.py)
RULE_CODES = RULE_CODES + ('FP2C4_PAGE_NULL_SCAN_HELD', 'FP2C4_QUOTE_GLITCH_NOTE_SILENT', 'FP2C4_UNIT_ONLY_BY_HEADING', 'FP2C4_NOTE_FULLNAME_TWICE', 'FP2C4_NAME_MISREAD_NOTE_SILENT', 'FP2C4_FALSE_SENTENCE', 'FP2C4_LEGIBLE_HEADING_DAMAGED')          # FP4 fix lane C4 (kit_evidence_fp2c4.py)
RULE_CODES = RULE_CODES + ('FP2S_EARLY_PAGE_SPAN', 'FP2S_NOTE_GAP_LINE_POINTER', 'FP2S_COLONEL_RANK_WORD', 'FP2S_TABLE_CLAUSE_OFF_TABLE', 'FP2S_SURNAME_NOT_IN_QUOTE', 'FP2S_PAGE_NOT_GIVEN', 'FP2S_FIELD_RETURN_HEADING', 'FP2S_EARLY_SPAN_10_JUNE', 'FP2S_FALSE_SENTENCE')          # FP2 fix lane S (kit_evidence_fp2s.py)
RULE_CODES = RULE_CODES + ('FP2V_COMPANY_UNDECLARED', 'FP2V_NOTE_NEXT_LINE_POINTER', 'FP2V_SHARE_MAJORITY_NOT_PRINTED', 'FP2V_QUOTE_OTHER_ENTRY', 'FP2V_NOTE_INTACT_DAMAGED_QUOTE', 'FP2V_FOX_TABLE_CAVEAT', 'FP2V_FALSE_SENTENCE')          # FP3 fix lane V (kit_evidence_fp2v.py)
RULE_CODES = RULE_CODES + ('FP2Z_DEDICATION_READ', 'FP2Z_EMPTY_QUOTED_WAIVER', 'FP2Z_NOTE_QUOTE_PRINTS_KILLED', 'FP2Z_BADGE_ASOF_START', 'FP2Z_TOTAL_FAIRFIELD_CAVEAT', 'FP2Z_NAME_LETTER_QUOTE', 'FP2Z_PAGE_NULL_SCAN_HELD', 'FP2Z_FALSE_SENTENCE')          # FP3 fix lane Z (kit_evidence_fp2z.py)
RULE_CODES = RULE_CODES + ('FP5P_ROW_LABEL_PRINTED', 'FP5P_NOT_HELD_VOLUME_HELD', 'FP5P_CITE_OUTSIDE_REPORT', 'FP5P_SUM_FALSE', 'FP5P_REPORT_RANK', 'FP5P_BRIGADE_OF_OTHER_DIVISION', 'FP5P_QUOTE_HIDDEN_CLAUSE', 'FP5P_QUOTE_OMITS_BRACKET', 'FP5P_QUOTE_EDITORIAL', 'FP5P_FALSE_SENTENCE')          # FP5 probe lane (kit_evidence_fp5p.py)
RULE_CODES = RULE_CODES + ('FP6P_TOTAL_LABEL_PRINTED', 'FP6P_MOST_LABELS_PRINTED', 'FP6P_CORRECTION_UNNAMED', 'FP6P_PRINTED_TOTAL_NOT_SUM', 'FP6P_ORDINAL_DAMAGED_SILENT', 'FP6P_MISPRINT_TOKEN_SILENT', 'FP6P_FALSE_SENTENCE')          # FP6 probe lane (kit_evidence_fp6p.py)
RULE_CODES = RULE_CODES + ('FP7P_REPORT_UNIT_UNDESIGNATED', 'FP7P_ORGROW_MAN_ONLY', 'FP7P_WAIVER_PLAN_NAME')          # FP7 probe lane P (kit_evidence_fp7p.py)
RULE_CODES = RULE_CODES + ('FP7BA_LAYER_DASH_HYPHEN', 'FP7BA_ONLY_HEADING_FIRST_SENTENCE', 'FP7BA_FALSE_SENTENCE')          # FP7b fix lane A (kit_evidence_fp7ba.py)
RULE_CODES = RULE_CODES + ('FP7BC_CHECK_FIGURE_COUNT', 'FP7BC_RANK_PRINTED_ORDINAL', 'FP7BC_FALSE_SENTENCE')          # FP7b fix lane C (kit_evidence_fp7bC.py)
RULE_CODES = RULE_CODES + ('FP7BR2_FALSE_SENTENCE',)          # FP7b residual lane R2 (kit_evidence_fp7bR2.py)
RULE_CODES = RULE_CODES + ('FP8A_FALSE_SENTENCE', 'FP8A_LAYER_WORD_SILENT', 'FP8A_BRACKET_MISPRINT_SILENT', 'FP8A_ENGAGED_UNSUPPORTED')          # FP8 fix lane A (kit_evidence_fp8a.py)
RULE_CODES = RULE_CODES + ('FP8B_STOCK_COLUMN_ORDER', 'FP8B_ORGROW_END_COMMA', 'FP8B_ENGAGED_NOT_CARRIED')          # FP8 fix lane B (kit_evidence_fp8b.py)
RULE_CODES = RULE_CODES + ('FP8C_FALSE_SENTENCE', 'FP8C_NEGATIVE_UNSOURCED', 'FP8C_COLUMN_ORDER_STOCK', 'FP8C_WAIVER_QUOTE_UNPRINTED')          # FP8 fix lane C (kit_evidence_fp8c.py)
RULE_CODES = RULE_CODES + ('FP8R3_LAYER_WORD_SILENT', 'FP8R3_HYPHEN_SPACE_SILENT', 'FP8R3_GLYPH_SILENT', 'FP8R3_BRACKET_SPACE_SILENT', 'FP8R3_MARK_SPACING_SILENT', 'FP8R3_DASH_FORM_SILENT', 'FP8R3_UNIT_BY_CAPTAIN_DOCUMENTED')          # FP8 residual lane R3 (kit_evidence_fp8r3.py)
RULE_CODES = RULE_CODES + ('FP9_SAME_WORDS_CLAIM', 'FP9_BASIS_TABLE_TOTAL', 'FP9_PLACE_OTHER_DATE', 'FP9_APOSTROPHE_SILENT', 'FP9_ORGROW_COLON_SILENT', 'FP9_STRAY_QUOTEMARK_SILENT', 'FP9_OCR_TOKEN_SILENT', 'FP9_HYPHEN_FOR_DOT_SILENT', 'FP9_SHARE_FLAG_UNPRINTED', 'FP9_GENERIC_CORPS_DOCUMENTED', 'FP9_TIER_REASON_SCAN', 'FP9_LAYER_ONLY_PAGE_UNSTATED')          # FP9 fix lane (kit_evidence_fp9.py)
RULE_CODES = RULE_CODES + ('FP2Y_OCR_CORRECTED_GLITCH', 'FP2Y_NOTE_KIT_RECKONS', 'FP2Y_BASIS_KIND_LEFT_CAMP', 'FP2Y_QUOTE_CARRIES_UNQUOTED', 'FP2Y_FALSE_SENTENCE')          # FP3 fix lane Y (kit_evidence_fp2y.py)
RULE_CODES = RULE_CODES + ('FP2C5_PAGE_NULL_SCAN_HELD', 'FP2C5_QUOTE_DAMAGED_WORD_SILENT', 'FP2C5_FALSE_SENTENCE')          # FP4 fix lane C5 (kit_evidence_fp2c5.py)
RULE_CODES = RULE_CODES + ('FP2D2_FALSE_SENTENCE', 'FP2D2_QUOTE_LAYER_WORD_SILENT', 'FP2D2_AGGREGATE_CELL_BLOT', 'FP2D2_ROSTER_ROW_DAY_UNNAMED')          # FP5 fix lane D2 (kit_evidence_fp2d2.py)
RULE_CODES = RULE_CODES + ('FP2E2_FALSE_SENTENCE', 'FP2E2_QUOTE_LAYER_WORD_SILENT')          # FP6 fix lane E2 (kit_evidence_fp2e2.py)
RULE_CODES = RULE_CODES + ('FP2X2_FALSE_SENTENCE', 'FP2X2_MARCH_WAIVER_AFTER_BATTLE', 'FP2X2_SHARE_MOST_UNPRINTED', 'FP2X2_NAME_INITIAL_FOR_FULL', 'FP2X2_POINT_VALUE_OPEN_NOTE')          # FP3 fix lane X2 (kit_evidence_fp2x2.py)
RULE_CODES = RULE_CODES + ('FP3W_NAME_QUOTE_LAYER', 'FP3W_SPLIT_DIGIT_TOKEN', 'FP3W_FALSE_SENTENCE', 'FP3W_SUPERSEDE_OTHER_EVENT')          # FP3 fix lane W (kit_evidence_fp2w.py)
RULE_CODES = RULE_CODES + ('FP2Q_KEY_CAPTURED_OR_MISSING', 'FP2Q_NAME_PRINTED_AND_DENIED', 'FP2Q_STALE_UNIT_SENTENCE', 'FP2Q_SHARE_DENIED_BY_NOTE')          # FP2 fix lane Q (kit_evidence_fp2q.py)
RULE_CODES = RULE_CODES + ('FP3T_FALSE_SENTENCE', 'FP3T_NEG_DAY_CLAIM', 'FP3T_NO_DAY_BUT_PRINTED', 'FP3T_ENGAGED_FROM_ROLLS', 'FP3T_SCOPE_NAMES_DAY', 'FP3T_MARKER_NOT_MONUMENT', 'FP3T_DATELINE_LAYER_13')          # FP3 fix lane T (kit_evidence_fp2t.py)
RULE_CODES = RULE_CODES + ('NOTE_OTHER_UNIT_SENTENCE', 'NOTE_FOX_STATE_VOLUME', 'ANCHOR_LAYER_MISPRINT', 'ORGTABLE_DIVISION_CLAUSE', 'COMBINED_KINDS_UNPRINTED')          # FP1 fix lane B (kit_evidence_fp1b.py)
RULE_CODES = RULE_CODES + ('NOTE_LINE_POINTER', 'NOTE_REANCHORED', 'NOTE_TITLE_CUT')          # FP1 fix lane D (kit_evidence_fp1d.py)
RULE_CODES = RULE_CODES + ('WAIVER_SCAN_HELD', 'QUOTE_MODE_NO_CORRECTION', 'NOTE_BADGE_TEMPLATE_OFF_FIELD', 'DETAIL_COMPANIES_PRESENT', 'KIND_TOTAL_WITH_RANK', 'AS_OF_CONTEXT_CIRCULAR')          # FP1 fix lane F (kit_evidence_fp1f.py)
RULE_CODES = RULE_CODES + ('NOTE_LAYER_ORDER_FALSE', 'NOTE_LAYER_MISQUOTE', 'STRENGTH_CAVEAT_NOT_CARRIED', 'SCAN_HELD_WAIVER_FALSE', 'TIME_OF_DAY_NOTE_VS_BASIS')          # FP1 fix lane C (kit_evidence_fp1c.py)
RULE_CODES = RULE_CODES + ('CITATION_YEAR_MISMATCH', 'SUPERSEDES_OTHER_FACT', 'SPAN_SENTENCE_DAYS_PRINTED', 'BASIS_KIND_NOT_NAMED')          # FP2 fix lane P (kit_evidence_fp2p.py)
RULE_CODES = RULE_CODES + ('MEN_SPLIT_UNPRINTED', 'DOC_TABLE_DESIGNATION_UNANCHORED', 'VALUE_NOTE_GLOSS')          # QC 24, part C (kit_evidence_qc24c.py)
RULE_CODES = RULE_CODES + ('NOTE_BRIGADE_ARRIVAL', 'NOTE_TEMPLATE_DAY', 'REVISED_STATEMENT_NO_KEY', 'NOTE_PAGE_OF_PASSAGE', 'NOTE_SOURCE_NOT_HELD', 'NOTE_EDIT_HISTORY')          # QC 23, part A (kit_evidence_qc23a.py)
RULE_CODES = RULE_CODES + ('NOTE_QUOTE_UNPRINTED', 'NOTE_PAGE_OF_CLAIM', 'NOTE_DAYHOUR_UNPRINTED', 'NOTE_NAME_UNPRINTED', 'NOTE_DISTANCE_OF_CLAIM')          # QC 24, part A (kit_evidence_qc24a.py, kit_evidence_noteclaims.py)
RULE_CODES = RULE_CODES + ('REPORT_RETURN_NO_KEY', 'TIER_SIBLING_QUOTE', 'ASSUMED_COMMAND_UNPRINTED', 'NAME_TOKEN_MISREAD_HELD')          # QC 25, part B (kit_evidence_qc25c.py)
RULE_CODES = RULE_CODES + ('NULL_ASOF_DATED_NOTE', 'TIER_COMMANDER_ANCHORED', 'ADDENDA_FOOTNOTE_OWN_REPORT')          # QC 26, part B (kit_evidence_qc26b.py)
RULE_CODES = RULE_CODES + ('ASOF_BEFORE_LEDGER_ARRIVAL', 'WEAPONS_COMPANIES_UNCARRIED', 'SUPERSEDE_CAVEAT_LOST', 'ANCHOR_AFTER_SIGNATURE')          # QC 27, part B (kit_evidence_qc27b.py)
GROUP_CODES = GROUP_CODES + ('DERIVED_ON_ALTERNATIVE',)          # judged over the lines of a group (QC 22, part B)
# Day-read rules (QC sweep 4, day re-read): the level at which each new rule reports under --strict. An 'error' rejects the line; a 'warning' is listed (code of the rule) and the line is kept.
# A rule stands at 'error' only when it fires on no line of the 26 groups, or only on true defects that were fixed; the others list their hits as warnings (QC-SWEEP-4-LOG.md, '## Day-read rules').
# Day QC 5 (DAY-REREAD-us-2c-2d3d.md, '## Harmonise and warnings'): every hit was read against its source, the true defects were fixed and the false positives carry a waive_rules reason, so all eight stand at 'error'.
RULE_CODES = RULE_CODES + ('FP4C3_NOTE_OCR_MISPRINTS_UNNAMED', 'FP4C3_ROW_LABEL_LOST_FALSE', 'FP4C3_HEADING_NAMES_SILENT', 'FP4C3_UNIT_ONLY_HEADING_FALSE', 'FP4C3_NOTE_EDIT_HISTORY', 'FP4C3_PAGE_END_MISSING', 'FP4C3_NAME_QUOTE_NO_IMAGE_READ', 'FP4C3_PAGE_NULL_HELD', 'FP4C3_FALSE_SENTENCE')          # FP4 fix lane C3 (kit_evidence_fp2c3.py)
RULE_CODES = RULE_CODES + ('FP5D1_CHECK_SUM_FALSE', 'FP5D1_SCAN_NOT_HELD_VOLUME', 'FP5D1_FALSE_SENTENCE', 'FP5D1_ROLE_BATTALION_UNPRINTED', 'FP5D1_OCR_CORRECTION_UNNAMED')          # FP5 fix lane D1 (kit_evidence_fp2d1.py)
RULE_CODES = RULE_CODES + ('FP6E3_TOTAL_LABEL_IN_BLOCK', 'FP6E3_CORPS_TOTAL_LABEL', 'FP6E3_FALSE_SENTENCE', 'FP6E3_RANK_PRINTED_LT', 'FP6E3_PRINTED_NOT_IN_QUOTE', 'FP6E3_MISPRINT_QUOTE_SILENT', 'FP6E3_OFFSET_IN_WORD')          # FP6 fix lane E3 (kit_evidence_fp2e3.py)
RULE_CODES = RULE_CODES + ('FP7F2_FALSE_SENTENCE', 'FP7F2_NOTE_EDIT_HISTORY', 'FP7F2_ENGAGED_PRINTED', 'FP7F2_SAME_ROW_LAYER_SILENT', 'FP7F2_QUOTE_MARK_SILENT')          # FP7 fix lane F2 (kit_evidence_fp2f2.py)
RULE_CODES = RULE_CODES + ('FP7F3_NAME_QUOTE_NO_IMAGE_READ', 'FP7F3_LAYER_TOKEN_SILENT', 'FP7F3_FALSE_SENTENCE')          # FP7 fix lane F3 (kit_evidence_fp2f3.py)
RULE_CODES = RULE_CODES + ('FP7BB_FALSE_SENTENCE', 'FP7BB_LAYER_DASH_CLAIM', 'FP7BB_ANCHOR_MISPRINT_SILENT', 'FP7BB_ROW_LETTER_SILENT')          # FP7b fix lane B (kit_evidence_fp7bB.py)
RULE_LEVEL = {}     # every day-read rule stands at 'error' (day QC 5: the 26 groups hold no unwaived hit); a code listed here as 'warning' would only list its hits


ADVISORY = ('GAP_SEARCH_ALL_SOURCES', 'ASOF_NOTE_DAY_ONLY')     # QUOTE_NAMES_UNIT_DESIG (QC 18) stands at error: the 26 groups hold no unwaived hit (every line that carried the sentence was read against its source); rules whose hits are listed as warnings (ASOF_NOTE_DAY_ONLY counts the inferred lines whose day rests on the note because the report prints no controlling mention of it; ASOF_NOTE_DAY_UNPROVEN, the error, asks for the item where it does). CLAIM_TOKENS_IN_SUPPORT and QUOTE_NAMES_UNIT stand at error (their hits were read against the held text and repaired). ASOF_DAY_IN_SUPPORT stands at error since QC 15 (the structured as_of_basis proves the days that the quote and the anchors do not carry; the 35 lines that stood in the way are repaired); GAP_SEARCH_ALL_SOURCES until every gap passage has a recorded disposition

ADVISORY = ADVISORY + ('CONTEXT_DAYTOKEN_MISREAD', 'CONTEXT_FIGURE_MISREAD')     # QC 24 part B: a dateline context cannot be corrected, only quoted for its month and year (DEC-QC24B-CONTEXTQUOTE)
# FP7 lane R (DEC-FP7R-PROMOTE): FP6P_MISPRINT_TOKEN_SILENT, FP7P_REPORT_UNIT_UNDESIGNATED, FP6E3_PRINTED_NOT_IN_QUOTE, FP7F2_SAME_ROW_LAYER_SILENT, FP7F2_QUOTE_MARK_SILENT, FP2F1_SIBLING_ROW_SILENT and
# FP7F3_NAME_QUOTE_NO_IMAGE_READ are promoted to error: the 26 groups hold no hit of them (fp7/fix/APPLIED-R.md). The warnings that stay are by design (ASOF_NOTE_DAY_ONLY, GAP_SEARCH_ALL_SOURCES, CONTEXT_DAYTOKEN_MISREAD, CONTEXT_FIGURE_MISREAD).
# FP2 lane R: SCAN_HELD_CLAIMED_UNHELD (FP1 lane A), VALUE_PRINTED_LAYER_MISPRINT (lane G), FP1H_EARLY_WAIVER_ONLY_DAY (lane H), SCAN_HELD_WAIVER_FALSE and TIME_OF_DAY_NOTE_VS_BASIS (lane C) are promoted to error: the 26 groups hold no hit of them (fp2/fix/APPLIED-R.md, DEC-FP2R-PROMOTE)


# FP8 residual lane R3 (DEC-FP8R3-PROMOTE): FP8A_BRACKET_MISPRINT_SILENT, FP8B_ENGAGED_NOT_CARRIED, FP8C_NEGATIVE_UNSOURCED and FP8C_WAIVER_QUOTE_UNPRINTED are promoted to error: the 26 groups hold no hit of them (fp8/fix/APPLIED-R3.md). The warnings that stay are by design (ASOF_NOTE_DAY_ONLY, GAP_SEARCH_ALL_SOURCES, CONTEXT_DAYTOKEN_MISREAD, CONTEXT_FIGURE_MISREAD).

def level(code):
    return 'warning' if code in ADVISORY else RULE_LEVEL.get(code, 'error')
SHAPE_CODES = ('WAIVER', 'ANCHOR')
HARD_CODES = ('ASOF_HOUR', 'ANCHOR', 'ASOF_PERIOD')          # findings that a waiver cannot excuse: an hour the text does not give is invented; a wrong anchor is repaired or removed
# bases whose date is printed in the heading of the table, not in the quoted row
TABLE_BASES = {'organization_table', 'casualty_return', 'corrected_return', 'abstract_return', 'ordnance_return', 'return', 'footnote', 'muster_or_roll', 'present_for_duty', 'effective_total',
               'aggregate_present', 'aggregate_present_and_absent', 'derived'}
MIN_REASON = 25
MIN_DISTINCT = 20
MOMENT_WORDS = ('morning', 'forenoon', 'noon', 'afternoon', 'evening', 'night', 'dusk', 'dawn', 'daybreak', 'earlier in the day', 'later in the day')
MOMENT_RE = re.compile(r'(?<![a-z])(?:' + '|'.join(MOMENT_WORDS) + r')(?![a-z])', re.I)

_UN = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
       'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
_TN = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
_ORD_UN = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14,
           'fifteenth': 15, 'sixteenth': 16, 'seventeenth': 17, 'eighteenth': 18, 'nineteenth': 19}
_ORD_TN = {'twentieth': 20, 'thirtieth': 30, 'fortieth': 40, 'fiftieth': 50, 'sixtieth': 60, 'seventieth': 70, 'eightieth': 80, 'ninetieth': 90}
_ORD_H = {'hundredth': 100}


# ------------------------------------------------------------------------------------------------------------------------------
# text normalisation
def ordinals_to_digits(t):
    """'Fifty-seventh Pennsylvania' -> '57 Pennsylvania' (spelled ordinals up to the hundreds), on lower-case text with hyphens already spaced."""
    toks = t.split(' ')
    out, i = [], 0
    while i < len(toks):
        w = toks[i]
        if w in _ORD_UN or w in _ORD_TN or w in _ORD_H or w in _UN or w in _TN or w == 'hundred':
            j, total, cur, last_ord, seen = i, 0, 0, False, False
            end = None
            val = None
            while j < len(toks):
                x = toks[j]
                if x in _UN:
                    cur += _UN[x]
                elif x in _TN:
                    cur += _TN[x]
                elif x in _ORD_UN:
                    cur += _ORD_UN[x]; last_ord = True
                elif x in _ORD_TN:
                    cur += _ORD_TN[x]; last_ord = True
                elif x == 'hundred':
                    cur = max(cur, 1) * 100
                elif x == 'hundredth':
                    cur = max(cur, 1) * 100; last_ord = True
                elif x == 'and' and seen and j + 1 < len(toks) and (toks[j + 1] in _UN or toks[j + 1] in _TN or toks[j + 1] in _ORD_UN or toks[j + 1] in _ORD_TN):
                    j += 1
                    continue
                else:
                    break
                seen = True
                if last_ord:
                    end, val = j, total + cur
                    break
                j += 1
            if end is not None:
                out.append(str(val))
                i = end + 1
                continue
        out.append(w)
        i += 1
    return ' '.join(out)


_ROMAN = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9, 'x': 10, 'xi': 11, 'xii': 12}


def nt(text):
    """Normal form for name matching: lower case, no punctuation or possessives, hyphens as spaces, ordinals as bare digits, roman corps numbers as digits."""
    t = (text or '').lower().replace('\u2019', "'").replace('\u2018', "'")
    t = re.sub(r"'s\b|'", '', t)
    t = re.sub(r'[-\u2013\u2014/]', ' ', t)
    t = re.sub(r'[^a-z0-9 ]', ' ', t)
    t = ' '.join(t.split())
    t = ordinals_to_digits(t)
    t = re.sub(r'\b(\d+)(?:st|nd|rd|th|d)\b', r'\1', t)
    t = re.sub(r'\b(i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii)\b(?= (?:army )?corps)', lambda m: str(_ROMAN[m.group(1)]), t)
    return t


STATE_ALTS = {
    'pennsylvania': ('pa', 'penn', 'penna'), 'new york': ('ny', 'n y', 'new york'), 'massachusetts': ('mass', 'ma'), 'new jersey': ('nj', 'n j'), 'new hampshire': ('nh', 'n h', 'new hamp'),
    'maine': ('me',), 'vermont': ('vt',), 'connecticut': ('conn', 'ct'), 'rhode island': ('ri', 'r i'), 'michigan': ('mich',), 'wisconsin': ('wis',), 'minnesota': ('minn',), 'indiana': ('ind',),
    'ohio': ('o',), 'illinois': ('ill',), 'maryland': ('md',), 'delaware': ('del',), 'virginia': ('va',), 'north carolina': ('n c', 'nc', 'north carolina'), 'south carolina': ('s c', 'sc'),
    'georgia': ('ga',), 'alabama': ('ala',), 'mississippi': ('miss',), 'louisiana': ('la',), 'texas': ('tex',), 'florida': ('fla',), 'tennessee': ('tenn',), 'arkansas': ('ark',),
    'kentucky': ('ky',), 'missouri': ('mo',), 'west virginia': ('w va',), 'united states': ('us', 'u s', 'regular', 'regulars'),
}
FILLER = r'(?: (?:regiment|reg|infantry|volunteers?|vols?|vet|veteran|reserves?|cavalry|artillery|battalion|militia|battery|state|national guard|zouaves?|infty|inf|rifles?|sharpshooters?)){0,3}'


def _word_re(phrase):
    return r'(?<![a-z0-9])' + re.escape(phrase) + r'(?![a-z0-9])'


def unit_patterns(entry):
    """Regexes (on nt() text) that name the unit: its search terms with the abbreviations of the state, the designation of a division or corps, the surname of a brigade."""
    if not entry:
        return []
    pats = []
    terms = list(entry.get('search_terms') or [])
    for t in terms:
        n = nt(t)
        if not n:
            continue
        m = re.match(r'^(\d+)(?: (.*))?$', n)
        if m and m.group(2):
            rest = m.group(2)
            alts = [rest] + list(STATE_ALTS.get(rest, ()))
            first = rest.split(' ')[0]
            pats.append(r'(?<![a-z0-9])%s%s (?:%s)(?![a-z0-9])' % (m.group(1), FILLER, '|'.join(re.escape(a) for a in alts)))
            if rest in ('infantry', 'cavalry', 'battery', 'artillery') or first in ('us', 'regular'):
                pats.append(_word_re(n))
        else:
            pats.append(_word_re(n))
    name = nt(entry.get('name') or '') + ' ' + nt(entry.get('name_printed') or '')
    m = re.search(r'\b(\d+) (?:army )?corps\b', name)
    if m:
        pats.append(r'(?<![a-z0-9])%s (?:army )?corps(?![a-z0-9])' % m.group(1))
    m = re.search(r'\b(\d+) div(?:ision)?\b', name)
    if m:
        pats.append(r'(?<![a-z0-9])%s div(?:ision)?(?![a-z0-9])' % m.group(1))
    if entry.get('level') in ('brigade', 'division', 'corps', 'army', 'artillery_brigade', 'artillery_battalion', 'artillery_group', 'battery') or not pats:
        for w in nt(entry.get('name') or '').split(' '):
            if len(w) >= 4 and not w.isdigit() and w not in ('div', 'corps', 'brigade', 'division', 'battery', 'army', 'artillery', 'cavalry', 'infantry', 'reserve', 'battalion', 'horse', 'first', 'second', 'third'):
                pats.append(_word_re(w))
    return pats


def names_unit(entry, text):
    pats = unit_patterns(entry)
    if not pats:
        return True                          # nothing to match (a unit the plan lacks): the rule cannot judge
    n = nt(text)
    return any(re.search(p, n) for p in pats)


SUFFIX = {'jr', 'sr', 'ii', 'iii', 'iv', 'esq'}


def surname(name):
    toks = [t for t in nt(name).split(' ') if t and t not in SUFFIX]
    return toks[-1] if toks else ''


def has_word(text_n, w):
    """w in the normalised text, exactly or within OCR distance (one or two letters wrong)."""
    if not w:
        return True
    toks = set(text_n.split(' '))
    if w in toks:
        return True
    if len(w) < 5:
        return False
    for t in toks:
        if abs(len(t) - len(w)) <= 2 and difflib.SequenceMatcher(None, t, w).ratio() >= 0.8:
            return True
    # a name run together or split by the print: 'de trobriand' vs 'detrobriand'
    return w in text_n.replace(' ', '')


DESIG_STOP = {'the', 'of', 'and', 'regiment', 'infantry', 'volunteers', 'volunteer', 'vols', 'battalion', 'brigade', 'division', 'corps', 'army', 'battery', 'artillery', 'cavalry', 'company', 'reserves',
              'reserve', 'headquarters', 'staff', 'light', 'horse', 'a', 'in', 'at', 'with', 'first'}


def designation_named(designation, text):
    """The distinctive words and numbers of a printed designation are all in the text."""
    designation = re.sub(r'\([^)]*\)', ' ', designation).split(',')[0]          # the unit's own designation: not the places that follow it, not an alternative name in brackets
    d = [t for t in nt(designation).split(' ') if t and t not in DESIG_STOP]
    n = nt(text)
    return all(has_word(n, t) or (t.isdigit() and re.search(r'(?<![0-9])%s(?![0-9])' % t, n)) for t in d)


# ------------------------------------------------------------------------------------------------------------------------------
# dates
_MON = {'january': 1, 'jan': 1, 'february': 2, 'feb': 2, 'march': 3, 'mar': 3, 'april': 4, 'apr': 4, 'may': 5, 'june': 6, 'jun': 6, 'july': 7, 'jul': 7, 'august': 8, 'aug': 8,
        'september': 9, 'sept': 9, 'sep': 9, 'october': 10, 'oct': 10, 'november': 11, 'nov': 11, 'december': 12, 'dec': 12}
_MONRE = '(?:' + '|'.join(sorted(_MON, key=len, reverse=True)) + ')'
_ORD = r'(?:st|nd|rd|th|d)'
_NOT_DATE_NEXT = r'(?!\s+(?i:division|brigade|corps|regiment|regt|battery|battalion|army|infantry|cavalry|artillery|regulars|sharpshooters|zouaves|excelsior|volunteers|reserves|vols?|pa|ny|massachusetts|new|pennsylvania|georgia|alabama|texas|virginia|ohio|maine|vermont|indiana|michigan|wisconsin|illinois|north|south|carolina|florida|mississippi|louisiana|tennessee|arkansas|kentucky|maryland|delaware|connecticut|jersey|york|hampshire|island|minnesota|missouri|iowa|u\.?\s?s|mass|penn|conn|mich|wis|minn|ind|ill|ala|miss|tenn|ark|fla|tex|ga|va|nc|sc|n\.\s?[cyjh])\b|\s+[A-Z][A-Za-z]{0,3}\.)'


_DAYWORD = {'first': 1, 'second': 2, 'third': 3}
_DAY_WORD = re.compile(r"\b(first|second|third)\s+day\b(?!\s*(?:'?s\s+march|of\s+(?:the\s+)?(?:march|week|month|campaign)|out\b|after\b|before\b))", re.I)


def _seq(s):
    """('1, 2 and 3') -> ([1, 2, 3], is_range) ; 'to' or a dash between two numbers makes the days between them part of it."""
    nums = [(int(x), c) for x, c in re.findall(r'(\d{1,2})(?!\d)' + _ORD + r'?(\s*(?:,|and|&|to|-|\u2013|\u2014)\s*)?', s)]
    days, rng = [], False
    for k, (d, c) in enumerate(nums):
        days.append(d)
        if k + 1 < len(nums) and c and re.search(r'to|-|\u2013|\u2014', c):
            lo, hi = d, nums[k + 1][0]
            if hi > lo:
                days += list(range(lo, hi + 1))
                rng = True
    return sorted(set(days)), len(set(days)) > 1


@functools.lru_cache(maxsize=4096)
def _dm_cached(text):
    return _day_mentions(text)


def day_mentions(text):
    return _dm_cached(text or '')


def _day_mentions(text):
    """Days the text names, digits or spelled ordinals ("the sixteenth of January"); a number followed by a clock word ("6 P. M.") is not a day."""
    p1, m1 = _day_mentions_raw(text)
    base = ' '.join(re.sub(r'[^a-z0-9 ]', ' ', text.lower().replace('-', ' ')).split())
    sp = ordinals_to_digits(base)
    if sp != base:
        p2, m2 = _day_mentions_raw(sp)
        return p1 | p2, m1 + [x for x in m2 if x not in m1]
    return p1, m1


def _day_mentions_raw(text):
    """(points, multis): points = {(month or None, day)} the text names; multis = [(month or None, [days])] for a mention of two or more days together ('July 1, 2 and 3', 'the 1st to the 3d')."""
    pts, multis = set(), []

    def add(m, days, multi):
        for d in days:
            if 1 <= d <= 31:
                pts.add((m, d))
        if multi:
            multis.append((m, [d for d in days if 1 <= d <= 31]))
    for m in re.finditer(r'18\d\d-(\d\d)-(\d\d)(?:T\d\d:\d\d)?(?:/18\d\d-(\d\d)-(\d\d))?', text):
        a = (int(m.group(1)), int(m.group(2)))
        pts.add(a)
        if m.group(3):
            b = (int(m.group(3)), int(m.group(4)))
            pts.add(b)
            if a != b:
                multis.append((a[0], [a[1], b[1]]) if a[0] == b[0] else (None, [a[1], b[1]]))
    seq = r'((?:\d{1,2}(?!\d)(?!\s*(?:[ap]\.?\s?m\b|o\'?\s?clock))(?!\s+(?:officers?|men\b|enlisted|horses|guns|pieces|muskets|rifles|rounds|miles|killed|wounded|missing|prisoners|rations|companies|regiments|per\b|days\b))' + _ORD + r'?(?:\s*(?:,|and|&|to|-|\u2013|\u2014)\s*(?:the\s+)?)?)+)'
    for m in re.finditer(r'\b(' + _MONRE + r')\b\.?\s*(?:the\s+)?' + seq, text, re.I):
        days, multi = _seq(m.group(2))
        add(_MON[m.group(1).lower()], days, multi)
    for m in re.finditer(r'\b' + seq + r'\s*(?:day\s+)?(?:of\s+)?(' + _MONRE + r')\b', text, re.I):
        days, multi = _seq(m.group(1))
        add(_MON[m.group(2).lower()], days, multi)
    for m in re.finditer(r'\b(?:the|on|of)\s+((?:\d{1,2}(?!\d)' + _ORD + r'\b(?:\s*(?:,|and|&|to|-|\u2013|\u2014)\s*(?:the\s+)?)?)+)' + _NOT_DATE_NEXT, text):
        days, multi = _seq(m.group(1))
        add(None, days, multi)
    for m in _DAY_WORD.finditer(text):                              # "the engagement of the first day", "the fight on the second day": the 1st, 2d, 3d of the battle
        add(None, [_DAYWORD[m.group(1).lower()]], False)
    return pts, multis


SPAN_PHRASES = re.compile(
    r"\b(?:(?:two|three|four|five|six|seven|eight|nine|ten|\d+) days|the (?:whole|entire) (?:battle|campaign|time|engagement|action|period)|during the (?:battle|engagement|fight|action|campaign|march|three|whole|entire|siege|week)"
    r"|throughout|since (?:we|the|leaving|crossing|entering|our|June|July|May)|from the day|all (?:day|night|the day|the time)|day and night|every day|nearly every day|for (?:several|many|some|a few|the last|the past) days"
    r"|(?:entire|whole) campaign|within the last few days|the last few days|during the last|through the (?:battle|campaign|three)|the three days|the two days)\b", re.I)
OFFSET_AFTER = re.compile(r"\s*,?\s*(?:before|ago|earlier|previous(?:ly)?|prior|after|later|hence)\b", re.I)


def span_phrase(text):
    """The first span phrase of the text that is a span of the statement: "two days" in "rejoined his regiment but two days before" (day-QC 4) counts the days between two events, it is not a span of the as_of."""
    for m in SPAN_PHRASES.finditer(text or ''):
        if re.match(r'(?:two|three|four|five|six|seven|eight|nine|ten|\d+) days$', m.group(0), re.I) and OFFSET_AFTER.match(text, m.end()):
            continue
        return m
    return None


CLOCK = re.compile(r"\b\d{1,2}(?::\d{2})?\s*(?:o'?\s?clock|a\.?\s?m\b|p\.?\s?m\b|m\b\.?)|\bnoon\b|\bmidnight\b|\b\d{3,4}\s*hours?\b|\b\d{1,2}\.\d{2}\s*(?:a|p)\.?\s?m", re.I)


def parse_asof(s):
    """(date lo, date hi, has_hour) or None."""
    if not isinstance(s, str):
        return None
    try:
        parts = s.split('/')
        ds = [datetime.date(int(p[0:4]), int(p[5:7]), int(p[8:10])) for p in parts]
        return ds[0], ds[-1], any('T' in p for p in parts)
    except Exception:
        return None


def _month_candidates(m, d, lo, hi):
    out = []
    for mm in ([m] if m else sorted({lo.month, hi.month})):
        try:
            out.append(datetime.date(1863, mm, d))
        except ValueError:
            pass
    return out


def dated_texts(o, anchor_text=''):
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    note = ' '.join(x for x in (o.get('note'), o.get('basis_note')) if isinstance(x, str))
    return q, note, anchor_text or ''


def _value_period(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    per = parse_asof(v.get('period')) if isinstance(v.get('period'), str) else None
    out = []
    if per:
        out.append(('period', per[0], per[1]))
    fr = parse_asof(v.get('from')) if isinstance(v.get('from'), str) else None
    to = parse_asof(v.get('to')) if isinstance(v.get('to'), str) else None
    if fr and to:
        out.append(('from..to', fr[0], to[1]))
    return out


def _single_days(o):
    """[(label, date)] of the single days the value itself carries: change.date, from, to, a one-day period."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    out = []
    ch = v.get('change') if isinstance(v.get('change'), dict) else {}
    for lab, s in (('change.date', ch.get('date')), ('from', v.get('from')), ('to', v.get('to')), ('period', v.get('period'))):
        a = parse_asof(s) if isinstance(s, str) else None
        if a and a[0] == a[1]:
            out.append((lab, a[0]))
    return out


def widen_findings(o, lo, hi, q, anc, ctx):
    """ASOF_WIDE: a range as_of over a day the text states (quote, anchor, 400 characters before and 300 after the quote) or over a single day of the value that the text does not state."""
    before = (ctx or {}).get('before') or ''
    after = (ctx or {}).get('after') or ''
    around = ' '.join((before, q, anc, after))
    pts, multis = day_mentions(around)
    if SPAN_PHRASES.search(q):
        return []
    out = []
    named = set()                                           # the days of the range that the text names, month-aware
    for m, d in pts:
        for c in _month_candidates(m, d, lo, hi):
            if lo <= c <= hi:
                named.add(c)
    multi_days = [ds for _m, ds in multis if len(set(ds)) > 1]
    if len(named) == 1 and not multi_days:
        d = next(iter(named))
        out.append(('ASOF_WIDE', 'as_of is the range %s but the text around the quote (400 characters before, 300 after) names only %s: as_of is that day, or quote the sentence that makes it a span' % (o['as_of'][:21], d.isoformat())))
    elif not named:
        for lab, d in _single_days(o):
            if lo <= d <= hi and lo != hi:
                out.append(('ASOF_WIDE', 'value %s is the single day %s but as_of is the range %s and neither the quote nor the text around it states that day (null the date, or quote the sentence)' % (lab, d.isoformat(), o['as_of'][:21])))
                break
    return out


SCOPE_SPAN = re.compile(r"\b(?:to|through|until|from|after|before|since)\b", re.I)


def scope_day_findings(o, lo, hi):
    """ASOF_WIDE (QC 10): the line's own value.scope names exactly one day of the as_of range as the day of the figure ("Second Division on 1 July", "regiment, 8 a.m. on 2 July") while as_of is the wider range.
    A scope that gives a span (to, through, until, from, after, before, since), two days, or a day outside the range is not read. 16 strength lines of the first two QC rounds had the contradiction."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    sc = v.get('scope')
    if not isinstance(sc, str) or SCOPE_SPAN.search(sc) or SPAN_PHRASES.search(sc):
        return []
    pts, multis = day_mentions(sc)
    if any(len(set(ds)) > 1 for _m, ds in multis):
        return []
    named = set()
    for m, d in pts:
        for c in _month_candidates(m, d, lo, hi):
            if lo <= c <= hi:
                named.add(c)
    if len(named) == 1:
        d = next(iter(named))
        return [('ASOF_WIDE', 'the value scope %r names only %s but as_of is the range %s: as_of is that day, or the scope drops the day (a figure of the whole battle)' % (sc[:80], d.isoformat(), o['as_of'][:21]))]
    return []


PROBE_BACK = 6000      # characters before the quote that the day probe reads (QC 7: the day stood 1,100 to 4,000 characters back, outside the 3,000 and 400 character windows)
PROBE_MAX_RANGE = 3    # days between the ends of a range for which the probe asks 'which day' (1 to 4 July is 3)
PROBE_HEAD = 1200      # characters of the opening of the report (heading and first paragraph)


def probe_days(o, lo, hi, ctx):
    """The days of the range lo..hi named by the 6,000 characters before the quote, the opening of the report and the line's own scope: {date: where}."""
    ctx = ctx or {}
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    parts = (('the %d characters before the quote' % PROBE_BACK, ctx.get('back') or ''), ('the opening of the report', ctx.get('head') or ''), ('the scope', v.get('scope') if isinstance(v.get('scope'), str) else ''))
    named, multi = {}, False
    for where, text in parts:
        if not text:
            continue
        pts, multis = day_mentions(text)
        if any(len(set(ds)) > 1 for _m, ds in multis):
            multi = True
        for m, d in pts:
            for c in _month_candidates(m, d, lo, hi):
                if lo <= c <= hi:
                    named.setdefault(c, where)
    return named, multi


def probe_findings(o, lo, hi, q, anc, ctx):
    """ASOF_REPORT_DAY: the day the near window misses but the report states within 6,000 characters before the quote, in its opening or in the line's scope."""
    if lo == hi or (hi - lo).days > PROBE_MAX_RANGE or SPAN_PHRASES.search(q):
        return []                                       # a month-long range (a period of dress or arms) is not a question of which day
    before = (ctx or {}).get('before') or ''
    after = (ctx or {}).get('after') or ''
    near, near_multi = day_mentions(' '.join((before, q, anc, after)))
    if any(any(lo <= c <= hi for c in _month_candidates(m, d, lo, hi)) for m, d in near) or near_multi:
        return []                                       # the near window names a day: ASOF_WIDE judges it
    named, multi = probe_days(o, lo, hi, ctx)
    if len(named) == 1 and not multi:
        d, where = next(iter(named.items()))
        return [('ASOF_REPORT_DAY', 'as_of is the range %s and the only day of it that %s name is %s: as_of is that day, or say in waive_rules why the quoted sentence spans the battle' % (o['as_of'][:21], where, d.isoformat()))]
    return []


def period_day_findings(o, lo, hi):
    """ASOF_PERIOD: value.period is one day while as_of is a range. The line states a day: as_of is that day (never waivable)."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    per = parse_asof(v.get('period')) if isinstance(v.get('period'), str) else None
    if per and per[0] == per[1] and lo != hi:
        return [('ASOF_PERIOD', 'value.period is the single day %s but as_of is the range %s: as_of is that day (a figure of one day is not dated to the whole battle)' % (per[0].isoformat(), o['as_of'][:21]))]
    return []


def asof_findings(o, anchor_text, ctx=None):
    out = []
    a = parse_asof(o.get('as_of'))
    if not a:
        return out
    lo, hi, has_hour = a
    q, note, anc = dated_texts(o, anchor_text)
    stated = ' '.join((q, note, anc))
    point = '/' not in (o.get('as_of') or '')
    if has_hour:
        around = ' '.join((q, anc, (ctx or {}).get('before') or '', (ctx or {}).get('after') or ''))
        if not CLOCK.search(around):
            out.append(('ASOF_HOUR', 'as_of %s names an hour that neither the quote, an anchor nor the text around the quote states: an hour the source does not give is invented (use the date alone)' % o['as_of']))
    pts, multis = day_mentions(stated)
    quoted = q + ' ' + anc
    if point:
        sp = span_phrase(stated if o.get('basis') not in TABLE_BASES else quoted)
        pts_q, multis = day_mentions(quoted)
        named_here = any((m is None or m == lo.month) and day == lo.day for m, day in pts_q)      # a span phrase beside the stated day ("during the action of July 1") does not widen the statement
        if sp and not named_here:
            out.append(('ASOF_NARROW', 'as_of is the single day %s but the text says "%s": a span (give the range the text supports)' % (o['as_of'][:10], sp.group(0))))
        elif any(len(set(ds)) > 1 for _m, ds in multis):
            out.append(('ASOF_NARROW', 'as_of is the single day %s but the text names several days together (%s)' % (o['as_of'][:10], '; '.join('%s' % (ds,) for _m, ds in multis))))
    else:
        for m, ds in day_mentions(quoted)[1]:
            if len(set(ds)) < 2:
                continue
            ok = True
            for d in (min(ds), max(ds)):
                cands = _month_candidates(m, d, lo, hi)
                if cands and not any(lo <= c <= hi for c in cands):
                    ok = False
            if not ok:
                out.append(('ASOF_NARROW', 'as_of %s does not cover the days the text names together (%s)' % (o['as_of'][:21], ds)))
                break
    for what, p_lo, p_hi in _value_period(o):
        if lo > p_lo or hi < p_hi:
            out.append(('ASOF_NARROW', 'as_of %s does not cover value %s %s/%s: as_of is narrower than the period of the value' % (o['as_of'], what, p_lo, p_hi)))
    out += period_day_findings(o, lo, hi)
    if not point and o.get('quote_mode') != 'image_row' and o.get('basis') not in TABLE_BASES:
        out += widen_findings(o, lo, hi, q, anc, ctx)
        out += scope_day_findings(o, lo, hi)
        out += probe_findings(o, lo, hi, q, anc, ctx)
    if point and not o.get('quote_mode') == 'image_row' and (o.get('basis') not in TABLE_BASES):
        d = lo
        if not any((m is None or m == d.month) and day == d.day for m, day in pts):
            out.append(('ASOF_POINT', 'as_of is the single day %s but neither the quote nor the note names that day (a statement without a date takes the range it supports)' % o['as_of'][:10]))
    # day re-read rules: the day of as_of is read in the source of the same report, not in the note
    out += src_day_findings(o, lo, hi, q, anc, ctx)
    out += endpoint_findings(o, lo, hi, q, anc, ctx)
    out += signature_findings(o, lo, hi, ctx)
    out += waiver_truth_findings(o, lo, hi, ctx)
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# day re-read rules (QC sweep 4): the days of as_of are read against the source text of the same report, not against the engineer's note
BATTLE_DAYS = (datetime.date(1863, 7, 1), datetime.date(1863, 7, 4))
REPORT_WINDOW = 20000      # characters of the report before and after the quote in which a day of the note must be found (the whole report when it is shorter)


def _days_in_range(pts, lo, hi):
    """{date}: the days of lo..hi that the day tokens name (month-aware; a token without a month takes the month of either end of the range)."""
    out = set()
    for m, d in pts:
        for c in _month_candidates(m, d, lo, hi):
            if lo <= c <= hi:
                out.add(c)
    return out


def _own_text(o):
    """The words of the line that the engineer wrote: note, basis_note, the scope and the note of the value."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    return ' '.join(x for x in (o.get('note'), o.get('basis_note'), v.get('scope'), v.get('note')) if isinstance(x, str))


def _source_text(q, anc, ctx):
    return ' '.join((q, anc, (ctx or {}).get('head') or '', (ctx or {}).get('rpt') or ''))


ENTRY_HEAD = re.compile(r'(?m)^\s*(\d{1,2})(?:st|nd|rd|th|d)?\s*\.\s*[\u2014\u2013-]')       # a diary or itinerary entry: "23d. - Obtained 503 new arms"
NOTE_NO_DAY = re.compile(r"\b(?:does not|do not|did not|doesn'?t|never)\s+(?:state|give|name|date|say)\b[^.;]{0,40}\b(?:day|date)\b|\bno (?:day|date)\b|\b(?:states|gives|names|dates|says) no (?:one )?(?:day|date)\b"
                         r"|\bundated\b|\b(?:day|date) is not (?:given|named|stated)\b|\bnames but no day\b|\bbut no day\b|\bwithout (?:a|any) (?:day|date)\b", re.I)


def source_days(q, anc, ctx):
    """Day tokens (month or None, day) of the source text around the quote: the quote, its anchors, the opening of the report and the report within REPORT_WINDOW characters, with the day heads of a diary."""
    text = _source_text(q, anc, ctx)
    pts = set(day_mentions(text)[0])
    for m in ENTRY_HEAD.finditer(text):
        pts.add((None, int(m.group(1))))
    return pts


def _month_named(text, month):
    name = max((k for k, v in _MON.items() if v == month), key=len)
    return re.search(r'(?<![a-z])' + name + r'(?![a-z])', text, re.I) is not None


def src_day_findings(o, lo, hi, q, anc, ctx):
    """ASOF_SRC_DAY: a day of as_of that the note (or scope) cites must be found in the source text of the same report (the quote, an anchor, the opening of the report, or the report within 20,000
    characters of the quote), not only in the engineer's note or in another report's heading. The note may say that the day is inferred; the source must still name it."""
    if not (ctx or {}).get('rpt') or o.get('basis') in TABLE_BASES:
        return []
    own = _own_text(o)
    if NOTE_NO_DAY.search(own):
        return []                                           # the note itself says that the passage gives no day: it does not claim that the source names it
    cited = _days_in_range(day_mentions(own)[0], lo, hi)
    if not cited:
        return []
    found = _days_in_range(source_days(q, anc, ctx), lo, hi)
    if cited & found:
        return []
    return [('ASOF_SRC_DAY', 'the note or scope cites %s of as_of %s but no day token of it stands in the report of the quote (the quote, its anchors, the opening of the report, %d characters either side): the day is stated by the note alone' % (', '.join(sorted(d.isoformat() for d in cited)), o['as_of'][:21], REPORT_WINDOW))]


def endpoint_findings(o, lo, hi, q, anc, ctx):
    """ASOF_ENDPOINT: an end of a range as_of outside 1 to 4 July 1863 (a march, a dress period, a month) that no day token of the quote or the report names: the bound was not read from the text.
    A bound inside the battle is the battle's own day and is judged by the other as_of rules."""
    if not (ctx or {}).get('rpt') or lo == hi or o.get('basis') in TABLE_BASES:
        return []
    pts = source_days(q, anc, ctx)
    text = _source_text(q, anc, ctx)
    out = []
    for e in sorted({lo, hi}):
        if BATTLE_DAYS[0] <= e <= BATTLE_DAYS[1]:
            continue
        month_edge = e.day == 1 or (e + datetime.timedelta(days=1)).month != e.month         # the first or last day of a month: the bound of "in June", supported by the month named
        if month_edge and _month_named(text, e.month):
            continue
        if not any(m == e.month and d == e.day for m, d in pts):
            out.append(('ASOF_ENDPOINT', 'the as_of bound %s of the range %s is named by no day token (with its month) of the quote or of the report of the quote' % (e.isoformat(), o['as_of'][:21])))
    return out[:1]


DATELINE = re.compile(r'\b(' + _MONRE + r')\.?\s+(\d{1,2})(?:st|nd|rd|th|d)?\s*,?\s*(?:A\.\s?D\.\s*)?(1863)\b', re.I)


def signature_findings(o, lo, hi, ctx):
    """ASOF_SIGNATURE: a line on the basis report_signature takes the date of the report: the one dateline (Month D, 1863) that the opening or the close of the report prints. A report with no
    legible dateline, or with two datelines, is not judged."""
    if o.get('basis') != 'report_signature' or not (ctx or {}).get('rpt'):
        return []
    days = set()
    for text in ((ctx or {}).get('head') or '', (ctx or {}).get('tail') or ''):
        for m in DATELINE.finditer(text):
            try:
                days.add(datetime.date(int(m.group(3)), _MON[m.group(1).lower()], int(m.group(2))))
            except ValueError:
                pass
    if len(days) != 1:
        return []
    d = next(iter(days))
    if lo == hi == d:
        return []
    return [('ASOF_SIGNATURE', 'the line is the signature of a report dated %s (the dateline of the report) but as_of is %s: as_of is the date of the report (the day the report describes goes in the note)' % (d.isoformat(), o['as_of'][:21]))]


_ARRIVE_RPT = re.compile(r"\b(?:arriv(?:ed|ing)|reach(?:ed|ing)|came|entered|entering|got)\b(?:\s+(?:near|at|on|upon|to|in|into|within))?\s+(?:the\s+)?(?:battle[- ]?field|battle[- ]?ground|field|ground|Gettysburg)\b(?!\s+of\s+(?!battle\b|action\b))", re.I)
_OWN_SUBJECT = re.compile(r"\b(?:I|we|my|our)\b[^.;:]{0,100}$|\b(?:the|this)\s+(?:battery|brigade|division|regiment|artillery|command|corps|column|battalion|squadron|train|section)\b[^.;:]{0,60}$", re.I)


def report_arrival_findings(o, entry, lo, ctx):
    """The report of the quote states one day of 1 to 4 July for an arrival on the field (a sentence with an arrival word - arrived, reached, came, entered, got - directly followed by the field, the
    battle-field or Gettysburg, and exactly one day in the sentence) and as_of begins earlier. Two readings, by whom the sentence is about:
    ASOF_REPORT_ARRIVAL      (error) the subject of the sentence names the unit of the line (its search terms): the report says the unit arrived on that day
    ASOF_REPORT_ARRIVAL_OWN  (ERROR) the subject is the writer's own command (I, we, my, our, the battery, the brigade, the artillery ...): it is the unit of the line only if the line is that command, which
                             a rule cannot decide (a battery detailed away from the brigade, a regiment of another brigade); the hits are listed
    A report with two arrival days of one reading is not judged. The group rule ASOF_ARRIVAL reads the unit's own lines (day QC 4: Martin R221 'The artillery entered the field between 4 and 5 p. m. on the 2d
    instant' under 1 to 3 July)."""
    if o.get('field') not in ARRIVAL_FIELDS or o.get('basis') in TABLE_BASES or not (ctx or {}).get('rpt'):
        return []
    rpt = ctx['rpt']
    named, own = {}, {}
    for m in _ARRIVE_RPT.finditer(rpt):
        after = rpt[m.start():m.end() + 110]
        end = re.search(r'\.\s+(?=[A-Z])', after[m.end() - m.start():])         # the day of the sentence of the arrival word, not of the next
        pts, multis = day_mentions(after[:m.end() - m.start() + end.start()] if end else after)
        dd = {d for mo, d in pts if mo in (None, 7) and 1 <= d <= 4}
        if len(dd) != 1 or multis:
            continue
        pre = rpt[max(0, m.start() - 160):m.start()]
        cut = max(pre.rfind('. '), pre.rfind('; '), pre.rfind(': '))
        subj = pre[cut + 2:] if cut >= 0 else pre
        day = datetime.date(1863, 7, next(iter(dd)))
        said = ' '.join((subj + m.group(0)).split())[-80:]
        if entry is not None and names_unit(entry, subj):
            named.setdefault(day, said)
        elif _OWN_SUBJECT.search(subj):
            own.setdefault(day, said)
    for code, days in (('ASOF_REPORT_ARRIVAL', named), ('ASOF_REPORT_ARRIVAL_OWN', own)):
        if len(days) == 1:
            d = next(iter(days))
            if lo < d:
                return [(code, 'as_of %s begins before %s, the day the report of the quote gives for the arrival on the field ("...%s"): as_of begins on the day of arrival' % (o['as_of'][:21], d.isoformat(), days[d]))]
        if len(days) > 1:
            return []
    return []


OTHER_MATTER = re.compile(r"\bother (?:matter|material|business|events?|subjects?)\b", re.I)


def waiver_truth_findings(o, lo, hi, ctx):
    """WAIVER_TRUTH (day QC 4): an ASOF_REPORT_DAY waiver that says the day the probe found 'dates other matter' is untrue when that day stands in the same paragraph of the report as the quote
    (the paragraph before the quote is `para_before`); the waiver is repaired (as_of is that day) or says what is true."""
    r = (o.get('waive_rules') or {}).get('ASOF_REPORT_DAY') if isinstance(o.get('waive_rules'), dict) else None
    if not isinstance(r, str) or not OTHER_MATTER.search(r):
        return []
    pb = (ctx or {}).get('para_before')
    if not pb:
        return []
    named = _days_in_range(day_mentions(pb)[0], lo, hi)
    if len(named) == 1:
        return [('WAIVER_TRUTH', 'waive_rules.ASOF_REPORT_DAY says the day found dates other matter, but %s stands in the same paragraph as the quote (the %d characters of the paragraph before it): the waiver is not true' % (next(iter(named)).isoformat(), len(pb)))]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# names
NOT_NAME = {'report', 'by', 'to', 'from', 'with', 'under', 'staff', 'regiment', 'brigade', 'division', 'corps', 'battery', 'infantry', 'cavalry', 'artillery', 'headquarters', 'near', 'at', 'camp', 'dated', 'signed', 'respectfully', 'servant', 'obedient', 'your', 'very'}
RANKS = {'col', 'colonel', 'lieut', 'lt', 'lieutenant', 'maj', 'major', 'capt', 'captain', 'brig', 'brigadier', 'gen', 'general', 'cmdg', 'comdg', 'commanding', 'adjt', 'sergt', 'sergeant', 'surg', 'surgeon', 'the', 'and', 'of'}


def has_word_strict(text_n, w):
    """w is a word of the normalised text, or (a long name only) within OCR distance: 'Andrew' is not 'Andrews'."""
    if not w:
        return True
    toks = text_n.split(' ')
    if w in toks:
        return True
    if len(w) >= 8:
        for t in set(toks):
            if abs(len(t) - len(w)) <= 1 and difflib.SequenceMatcher(None, t, w).ratio() >= 0.9:
                return True
        return w in text_n.replace(' ', '')
    return False


def designation_named_strict(designation, text):
    designation = re.sub(r'\([^)]*\)', ' ', designation).split(',')[0]
    d = [t for t in nt(designation).split(' ') if t and t not in DESIG_STOP]
    n = nt(text)
    return all(has_word_strict(n, t) or (t.isdigit() and re.search(r'(?<![0-9])%s(?![0-9])' % t, n)) for t in d)


def given_tokens(name):
    toks = [t for t in nt(name).split(' ') if t and t not in SUFFIX]
    return toks[:-1]


def _given_match(g, tok):
    if g == tok:
        return True
    if tok in RANKS:
        return False
    return (len(g) == 1 and tok.startswith(g)) or (len(tok) == 1 and g.startswith(tok))


def person_in_anchor(name, text):
    """None: the surname is not in the anchor. 'full': it stands with the initial or given name of the value (the name words right before it, rank words stop the reading). 'other': name words
    stand before the surname but none agrees with the value (another man). 'bare': the surname with no name word before it. 'surname': the value has no given name, so only the surname can be read."""
    s = surname(name)
    if not s:
        return None
    toks = nt(text).split(' ')
    idxs = [i for i, t in enumerate(toks) if t == s or (len(s) >= 8 and len(t) >= 7 and difflib.SequenceMatcher(None, t, s).ratio() >= 0.9)]
    if not idxs:
        return None
    g = given_tokens(name)
    if not g:
        return 'surname'
    seen_other = False
    for i in idxs:
        win = []
        for tok in reversed(toks[max(0, i - 3):i]):
            if tok in RANKS or tok in NOT_NAME:
                break
            win.append(tok)
        if any(_given_match(x, tok) for x in g for tok in win):
            return 'full'
        seen_other = seen_other or bool(win)
    return 'other' if seen_other else 'bare'


_MD = re.compile(r'\b' + _MONRE + r'\.?\s+\d{1,2}', re.I)


def _anchor_list(anchor_text, anchors):
    if anchors is not None:
        return [a for a in anchors if isinstance(a, dict) and isinstance(a.get('text'), str)]
    return [{'text': anchor_text, 'ctx': anchor_text}] if anchor_text else []


def anchor_year_findings(o, anchors):
    """A calendar day in an anchor needs the year of the line in the text around it (a July 1st with no 1863 near it can be July 1862)."""
    a = parse_asof(o.get('as_of'))
    if not a:
        return []
    yr = str(a[0].year)
    out = []
    for an in anchors:
        if not _MD.search(an['text']):
            continue
        ctx = an.get('ctx') or an['text']
        other = re.search(_MONRE + r'\.?\s+\d{1,2}(?:st|nd|rd|th|d)?,?\s+(18\d\d)', ctx, re.I)
        if yr not in ctx or (other and other.group(1) != yr):
            out.append(('ANCHOR', 'the anchor %r names a day but the text around it does not show the year %s%s: a day of another year is not a day of this one' % (an['text'][:60], yr, '' if not other else ' (it shows %s)' % other.group(1))))
    return out


def names_findings(o, entry, anchor_text, anchors=None):
    out = []
    q, note, anc = dated_texts(o, anchor_text)
    A = _anchor_list(anchor_text, anchors)
    tier = o.get('tier')
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    text = q
    if o.get('quote_mode') == 'image_row' and isinstance(v.get('label_read'), str):
        text += ' ' + v['label_read']           # the printed label as read on the scan page: the quote of an image_row line is the OCR of that label
    unit_q = names_unit(entry, text) if entry is not None else True
    unit_a = [a for a in A if entry is not None and names_unit(entry, a['text'])]
    if tier == 'documented' and entry is not None and not unit_q and not unit_a:
        out.append(('TIER_UNIT', 'tier documented, but neither the quote nor an anchor names the unit (%s): quote the passage that names it, add an anchor (the heading), or make the line inferred' % (entry.get('name') or entry.get('name_printed'))))
    f = o.get('field')
    note_text = note if tier == 'inferred' else ''
    if f in ('commander', 'officer') and isinstance(v.get('name'), str):
        s = surname(v['name'])
        name_q = bool(s) and has_word(nt(text), s)
        name_note = bool(s) and not name_q and has_word(nt(note_text), s)
        kinds = [(a, person_in_anchor(v['name'], a['text'])) for a in A]
        name_from_anchor = bool(s) and not name_q and not name_note
        unit_from_anchor = tier == 'documented' and not unit_q
        for a, k in kinds:
            if k == 'other' or (k == 'bare' and (name_from_anchor or unit_from_anchor)):
                out.append(('ANCHOR', 'the anchor %r has the surname of %r but not his given name or initials (%s): the anchor needs the full name or the initials with the surname' % (a['text'][:60], v['name'], 'another man of that name?' if k == 'other' else 'a surname alone ties nothing to the person')))
        person_a = [a for a, k in kinds if k == 'full' or k == 'surname']
        if s and not name_q and not name_note and not person_a:
            out.append(('VALUE_NAMES', 'the name %r of the value is not in the quote or an anchor' % v['name']))
        used = (name_from_anchor and person_a) or (unit_from_anchor and unit_a)          # anchors that carry the name or the unit of this line
        if used and entry is not None:
            linked = [a for a in person_a if names_unit(entry, a['text'])]
            if not linked:
                out.append(('ANCHOR', 'no anchor ties the person to the unit: one anchor must hold both the name %r (with initial or given name) and the unit (%s)' % (v['name'], entry.get('name') or entry.get('name_printed'))))
    if f == 'roster' and isinstance(v.get('designation'), str) and v['designation'].strip():
        d = v['designation']
        if not (designation_named(d, text) or any(designation_named_strict(d, a['text']) for a in A) or (note_text and designation_named(d, note_text))):
            out.append(('VALUE_NAMES', 'the designation %r of the value is not in the quote or an anchor' % d))
    out += anchor_year_findings(o, A)
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# enlisted_only
ENLISTED_RE = re.compile(r"enlisted|exclusive of|excluding|not including|exclusively|besides|in addition|not counting|apart from|rank and file|non-?commissioned|privates|"
                         r"(?:and|with|plus|also)\s+(?:\w+\s+){0,3}of[fi]{1,2}i?c[eo]rs?|of[fi]{1,2}i?c[eo]rs?\s+(?:not|are not|were not)|without (?:the )?of[fi]{1,2}i?c[eo]rs?|(?:the )?of[fi]{1,2}i?c[eo]rs? (?:and|being|are)", re.I)    # the OCR often prints ofiicers


def enlisted_findings(o, anchor_text):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') != 'strength' or v.get('men') != 'enlisted_only':
        return []
    cols = [str(c).lower() for c in (v.get('row_columns') or [])]
    if any('officer' in c for c in cols) and any(('men' in c or 'enlisted' in c) and 'officer' not in c for c in cols):
        return []                                            # the table prints the officers in a column of their own
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if ENLISTED_RE.search(q + ' ' + (anchor_text or '')):
        return []
    return [('ENLISTED', 'men is enlisted_only but the quote does not say the officers are left out (use men not_stated, or quote the sentence or column that excludes them)')]


# ------------------------------------------------------------------------------------------------------------------------------
# hedges
UPPER = ('less than', 'fewer than', 'not more than', 'no more than', 'not exceeding', 'under', 'scarcely', 'not over', 'could not have been greater than', 'not greater than', 'no greater than', 'at most', 'not above')
LOWER = ('over', 'upward of', 'upwards of', 'more than', 'at least', 'not less than', 'exceeding', 'did not fall short of', 'not fall short of', 'in excess of', 'exceeded')
APPROX = ('about', 'nearly', 'almost', 'approximately', 'around')
BOUND_WORDS = UPPER + LOWER + APPROX
BOUND_KIND = {w: 'upper' for w in UPPER}
BOUND_KIND.update({w: 'lower' for w in LOWER})
BOUND_KIND.update({w: 'approx' for w in APPROX})
_HEDGE_RE = re.compile(r'(?<![a-z])(' + '|'.join(sorted((re.escape(w).replace('\\ ', r'\s+') for w in BOUND_WORDS), key=len, reverse=True)) + r')(?![a-z])\s*(?:the\s+|a\s+)?(?:total\s+of\s+)?', re.I)
_NUMW = set(_UN) | set(_TN) | {'hundred', 'thousand', 'and', 'a'}


def _next_number(s):
    toks = re.findall(r"[A-Za-z]+|\d[\d,]*", s[:80])
    run = []
    for t in toks:
        tl = t.lower()
        if t[0].isdigit() or tl in _NUMW:
            run.append(t)
        else:
            break
        if len(run) >= 6:
            break
    while run and run[-1].lower() in ('and', 'a'):
        run.pop()
    if not run:
        return None
    import kit_evidence_lib as K
    joined = re.sub(r'(\d),\s+(\d{3})(?!\d)', r'\1,\2', ' '.join(run))          # QC 22: the text layer prints '11, 653' for 11,653: one number, not 11 and 653
    nums = K.numbers_in_text(joined)
    return max(nums) if nums else None


def hedge_in_text(q, wanted):
    """[(word, number)] of the bound words of the text that stand directly before a number of `wanted`."""
    out = []
    for m in _HEDGE_RE.finditer(q):
        n = _next_number(q[m.end():])
        if n is not None and n in wanted:
            out.append((re.sub(r'\s+', ' ', m.group(1).lower()), n))
    return out


def hedge_findings(o, anchor_text):
    import kit_evidence_lib as K
    f, v = o.get('field'), o.get('value')
    if f not in K.NUMBER_PATHS or not isinstance(v, dict):
        return []
    q = (o.get('quote') if isinstance(o.get('quote'), str) else '') + ' ' + (anchor_text or '')
    wanted = set(K.value_numbers(f, v))
    if f == 'strength':
        wanted |= {x for x in (v.get('low'), v.get('high')) if isinstance(x, int) and x > 0}
    found = hedge_in_text(q, wanted) if o.get('quote_mode') != 'image_row' else []
    h = o.get('hedge')
    out = []
    if found and not isinstance(h, dict):
        w, n = found[0]
        out.append(('HEDGE', 'the quote says "%s %s" and the line has no hedge field ({"word": "%s", "bound": "%s"})' % (w, n, w, BOUND_KIND[w])))
    elif isinstance(h, dict):
        w = str(h.get('word', '')).lower()
        if w not in BOUND_WORDS:
            out.append(('HEDGE', 'hedge.word %r is one of %s' % (h.get('word'), ', '.join(BOUND_WORDS))))
        elif not re.search(r'(?<![a-z])' + re.escape(w).replace('\\ ', r'\s+') + r'(?![a-z])', q, re.I):
            out.append(('HEDGE', 'hedge.word %r is not in the quote' % h.get('word')))
        elif BOUND_KIND[w] != h.get('bound'):
            out.append(('HEDGE', 'hedge.bound for "%s" is %s, not %r' % (w, BOUND_KIND[w], h.get('bound'))))
        elif found and found[0][0] != w:
            out.append(('HEDGE', 'the quote says "%s %s" before the figure but hedge.word is %r (the word that qualifies the figure is the hedge)' % (found[0][0], found[0][1], h.get('word'))))
    if f == 'strength':
        lo, hi = v.get('low'), v.get('high')
        kind = h.get('bound') if isinstance(h, dict) else None
        if kind == 'upper' and (hi is None or lo == hi):
            out.append(('QUALIFIED_FIGURE_BOUND', 'hedge says the figure is an upper bound ("%s") but low and high are both %s: a bound is one-sided, give low 0 (no lower end is stated) and high the bound; an other end that the quote does not give is an invented bound' % (h.get('word'), lo)))
        elif kind == 'lower' and hi is not None:
            out.append(('QUALIFIED_FIGURE_BOUND', 'hedge says the figure is a lower bound ("%s") but high is %s: a bound is one-sided, give high null (no upper end is stated) and low the bound; an other end that the quote does not give is an invented bound' % (h.get('word'), hi)))
        elif hi is None and kind != 'lower':
            out.append(('QUALIFIED_FIGURE_BOUND', 'high null (no upper end) belongs only to a lower bound: the line carries a hedge with bound lower ("over", "upward of", "at least") or it states both ends'))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
_NAME_STOP = {'jr', 'sr', 'ii', 'iii'}
_NAME_IDX = {}


def _fz(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _surname_contexts(ntext, sur):
    key = (id(ntext), sur)
    got = _NAME_IDX.get(key)
    if got is None:
        got = []
        for m in re.finditer(re.escape(sur[:max(3, len(sur) - 2)]), ntext, re.I):
            w = re.match(r"[A-Za-z'\-]+", ntext[m.start():m.start() + len(sur) + 3])
            if w and _fz(w.group(0), sur) >= 0.8:
                got.append(ntext[max(0, m.start() - 45):m.start()])
        _NAME_IDX[key] = got
    return got


def given_name_findings(o, anchor_text, ctx):
    """GIVEN_NAME_UNPRINTED: for a commander or officer line, every given name of value.name (a word of two letters or more before the surname) must be printed by the quote, an anchor, or the cited text within
    four words before the surname (OCR spellings count: a word 75 per cent alike). ctx['ntext'] is the normalized cited text."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') not in ('commander', 'officer') or not isinstance(v.get('name'), str) or not isinstance(ctx, dict) or not isinstance(ctx.get('ntext'), str):
        return []
    toks = [t for t in re.findall(r"[A-Za-z][A-Za-z'\.\-]*", v['name']) if t.lower().rstrip('.') not in _NAME_STOP]
    if len(toks) < 2:
        return []
    sur = toks[-1].rstrip('.')
    here = re.findall(r"[A-Za-z]+", (o.get('quote') or '') + ' ' + (anchor_text or ''))
    ctxs = None
    out = []
    for g in toks[:-1]:
        g = g.rstrip('.')
        if len(g) < 2:
            continue
        if any(_fz(w, g) >= 0.75 for w in here):
            continue
        if ctxs is None:
            ctxs = _surname_contexts(ctx['ntext'], sur)
        if any(_fz(w, g) >= 0.75 for pre in ctxs for w in re.findall(r"[A-Za-z]+", pre)[-4:]):
            continue
        out.append(g)
    if out:
        return [('GIVEN_NAME_UNPRINTED', 'the given name %s of %r is printed by neither the quote, an anchor nor the cited text beside the surname: keep the printed form (initials or the surname) and quote the passage that prints the full name on a line of its own' % (', '.join(out), v['name']))]
    return []


def line_findings(o, entry, anchor_text='', anchors=None, ctx=None):
    """[(code, message)] of the content rules for one evidence line that has a quote, before waivers. anchors: [{"text", "ctx"}] (ctx: the source text around the anchor); ctx: {"before", "after"} the
    source text 400 characters before and 300 after the quote (inside the report)."""
    if not isinstance(o.get('quote'), str) or o.get('tier') not in ('documented', 'inferred') or o.get('basis') == 'derived':
        return []
    out = []
    out += asof_findings(o, anchor_text, ctx)
    a = parse_asof(o.get('as_of'))
    if a:
        out += report_arrival_findings(o, entry, a[0], ctx)
    out += names_findings(o, entry, anchor_text, anchors)
    out += given_name_findings(o, anchor_text, ctx)
    out += enlisted_findings(o, anchor_text)
    out += hedge_findings(o, anchor_text)
    return out


def shape_errors(o):
    """Errors of the form of hedge, anchor and distinct_basis (waive_rules is judged by resolve)."""
    out = []
    if 'hedge' in o:
        h = o['hedge']
        if not (isinstance(h, dict) and set(h) == {'word', 'bound'} and isinstance(h['word'], str) and h['bound'] in ('upper', 'lower', 'approx')):
            out.append(('HEDGE', 'hedge is {"word": "<bound word of the quote>", "bound": "upper" | "lower" | "approx"}'))
    if 'anchor' in o:
        a = o['anchor']
        if not (isinstance(a, list) and a and len(a) <= 4 and all(isinstance(x, dict) and set(x) <= {'text', 'offset', 'note'} and {'text', 'offset'} <= set(x) and isinstance(x['text'], str) and 12 <= len(x['text']) <= 600
                                                                   and isinstance(x['offset'], int) and not isinstance(x['offset'], bool) and x['offset'] >= 0 for x in a)):
            out.append(('ANCHOR', 'anchor is a list of 1 to 4 {"text": 12-600 characters of the source, "offset": character offset}'))
    if 'moment' in o:
        m = o['moment']
        if not (isinstance(m, str) and 4 <= len(m.strip()) <= 80 and MOMENT_RE.search(m)):
            out.append(('FIGURE_DISAGREE', 'moment is a time of day (%s), 4-80 characters' % ', '.join(MOMENT_WORDS)))
        if isinstance(o.get('as_of'), str) and '/' in o['as_of']:
            out.append(('FIGURE_DISAGREE', 'moment is a time of one day: as_of is a single day, not the range %s' % o['as_of'][:21]))
        if not (isinstance(o.get('distinct_basis'), str) and len(o['distinct_basis'].strip()) >= MIN_DISTINCT):
            out.append(('FIGURE_DISAGREE', 'a line with a moment declares in distinct_basis (%d+ characters) how it differs from the same unit at another moment of the day' % MIN_DISTINCT))
    if 'distinct_basis' in o and not (isinstance(o['distinct_basis'], str) and len(o['distinct_basis'].strip()) >= MIN_DISTINCT):
        out.append(('FIGURE_DISAGREE', 'distinct_basis is a sentence (%d+ characters) saying how the figure differs in kind or period' % MIN_DISTINCT))
    return out


def waivers(o):
    """({code: reason} of valid waivers, [(code, message)] of malformed ones)."""
    w = o.get('waive_rules')
    if w is None:
        return {}, []
    if not isinstance(w, dict) or not w:
        return {}, [('WAIVER', 'waive_rules is {"<RULE CODE>": "<reason>"}')]
    good, bad = {}, []
    for k, r in w.items():
        if k not in RULE_CODES:
            bad.append(('WAIVER', 'waive_rules: %r is not a rule code (%s)' % (k, ', '.join(RULE_CODES))))
        elif not (isinstance(r, str) and len(r.strip()) >= MIN_REASON):
            bad.append(('WAIVER', 'waive_rules.%s needs a reason of at least %d characters (why the line is correct as it stands)' % (k, MIN_REASON)))
        else:
            good[k] = r.strip()
    return good, bad


DECLARED_RE = re.compile(r"declared limits?|kit'?s declared|the kit'?s (?:own )?limits", re.I)
HOURS_RE = re.compile(r"\bhour (?:bounds?|limits?)\b|\b\d{1,2}:\d{2}\b", re.I)


NO_DAY_RE = re.compile(r"\b(?:gives|names|states|dates) no (?:one )?day\b|\bno day (?:is )?(?:given|named|stated)\b|\bday (?:is )?not (?:given|named|stated)\b|\bdoes not (?:give|name|state) (?:a|the|any) day\b", re.I)


def waiver_reason_errors(o):
    """QC 8: a waiver reason of ASOF_REPORT_DAY is read against the line. Every month and day it names must be a month and a day of the as_of range (the old template named July for June
    ranges), and a reason that says the sentence gives no day is contradicted by a day of the range in the line's own scope, value note or change detail."""
    r = (o.get('waive_rules') or {}).get('ASOF_REPORT_DAY') if isinstance(o.get('waive_rules'), dict) else None
    a = parse_asof(o.get('as_of'))
    if not (isinstance(r, str) and a):
        return []
    lo, hi, _h = a
    errs = []
    pts, multis = day_mentions(r)
    months = {lo.month, hi.month}
    for m, d in sorted(pts, key=lambda x: (x[0] or 0, x[1])):
        if m is not None and m not in months:
            errs.append(('WAIVER', 'waive_rules.ASOF_REPORT_DAY names %d/%d (month/day) but as_of is %s: the reason names the wrong month (regenerate it from the range)' % (m, d, o['as_of'][:21])))
        elif m is not None and not (lo <= datetime.date(1863, m, d) <= hi if 1 <= d <= 31 and _valid_day(m, d) else False):
            errs.append(('WAIVER', 'waive_rules.ASOF_REPORT_DAY names day %d of month %d which is outside the as_of range %s' % (d, m, o['as_of'][:21])))
    if NO_DAY_RE.search(r):
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        ch = v.get('change') if isinstance(v.get('change'), dict) else {}
        own = ' '.join(x for x in (v.get('scope'), v.get('note'), ch.get('detail')) if isinstance(x, str))
        opts, _m = day_mentions(own)
        days = sorted({c.isoformat() for m, d in opts for c in _month_candidates(m, d, lo, hi) if lo <= c <= hi})
        if days:
            errs.append(('WAIVER', 'waive_rules.ASOF_REPORT_DAY says the sentence gives no day, but the line\'s own scope or note names %s: narrow as_of to it or reword the reason' % ', '.join(days)))
    return errs


def _valid_day(m, d):
    try:
        datetime.date(1863, m, d)
        return True
    except ValueError:
        return False


def resolve(o, findings):
    """(errors, waived codes): a finding whose code has a valid waiver is not an error; a malformed waiver is; so is a stale one (no finding of its code), one that cites hour bounds the line does not have,
    and one that calls an hour "the kit's declared limits" (an hour the source does not give is invented). ASOF_HOUR and ANCHOR findings have no waiver."""
    good, bad = waivers(o)
    errs = list(bad) + waiver_reason_errors(o)
    waived = set()
    present = {c for c, _m in findings}
    for c, m in findings:
        if c in good:
            waived.add(c)
        else:
            errs.append((c, m))
    has_hour = 'T' in str(o.get('as_of') or '')
    for k, r in good.items():
        if DECLARED_RE.search(r):
            errs.append(('WAIVER', 'waive_rules.%s: an hour the source does not give is invented: "the kit\'s declared limits" is not a reason (use the date alone)' % k))
        elif HOURS_RE.search(r) and not has_hour:
            errs.append(('WAIVER', 'waive_rules.%s cites hour bounds but as_of has no hour: a stale waiver (delete it)' % k))
        elif k != 'FIGURE_DISAGREE' and k not in GROUP_CODES and k not in present:
            errs.append(('WAIVER', 'waive_rules.%s: the line has no %s finding, so there is nothing to waive (a stale waiver: delete it)' % (k, k)))
    return errs, sorted(waived)


# ------------------------------------------------------------------------------------------------------------------------------
# figures of different lines
_KINDS = ('killed', 'wounded', 'missing')
_MEN_GROUP = {'officers_only': 'O', 'enlisted_only': 'E', 'rank_and_file': 'E', 'officers_and_men': 'T', 'aggregate': 'T', 'not_stated': 'T'}
_STRENGTH_KIND = {'taken_into_action': 'action', 'estimate_in_report': 'action', 'present_for_duty': 'pfd', 'effective_total': 'eff', 'aggregate_present': 'agg',
                  'aggregate_present_and_absent': 'aggabs', 'muster_or_roll': 'roll'}


def _kind_total(d):
    if not isinstance(d, dict):
        return None
    if d.get('total') is not None:
        return d['total']
    if d.get('officers') is not None or d.get('enlisted') is not None:
        return (d.get('officers') or 0) + (d.get('enlisted') or 0)
    return None


_QK = {'killed': 'killed', 'wounded': 'wounded', 'missing': 'missing', 'captured': 'missing', 'prisoners': 'missing'}


def quote_kinds(q):
    """The kinds of loss the quote names ("killed, wounded, and missing"; captured and prisoners count as missing)."""
    return {_QK[w] for w in re.findall(r'\b(killed|wounded|missing|captured|prisoners)\b', (q or '').lower())}


def cas_facts(v, qk=None):
    scope = v.get('scope') or ''
    kinds = {k: _kind_total(v.get(k)) for k in _KINDS}
    kinds = {k: t for k, t in kinds.items() if t is not None}
    facts = {}
    for r in range(1, len(kinds) + 1):
        for combo in itertools.combinations(sorted(kinds), r):
            facts[(scope, frozenset(combo))] = sum(kinds[k] for k in combo)
    for c in v.get('combined') or []:
        if isinstance(c, dict) and isinstance(c.get('total'), int):
            facts[(scope, frozenset(c.get('kinds') or ()))] = c['total']
    if v.get('total') is not None and not (v.get('combined') and not kinds):
        if not kinds:
            facts[(scope, frozenset(qk or _KINDS))] = v['total']              # an aggregate counts the kinds the text names, all three when it names none
        elif len(kinds) == len(_KINDS):
            facts[(scope, frozenset(_KINDS))] = v['total']
    return facts


def _dates(o, use_period):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    a = parse_asof(v.get('period')) if use_period and isinstance(v.get('period'), str) else None
    a = a or parse_asof(o.get('as_of'))
    return (a[0], a[1]) if a else None


def _overlap(x, y):
    return x is not None and y is not None and x[0] <= y[1] and y[0] <= x[1]


def _hedged_compatible(o1, o2, a, b):
    """a and b are the figures; True when a hedge on either line makes the two figures consistent."""
    for o, x, y in ((o1, a, b), (o2, b, a)):
        h = o.get('hedge')
        if isinstance(h, dict):
            if h.get('bound') == 'upper' and y <= x:
                return True
            if h.get('bound') == 'lower' and y >= x:
                return True
            if h.get('bound') == 'approx' and x and abs(x - y) <= 0.15 * max(x, y):
                return True
    return False


def _sig(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') == 'casualties':
        per = v.get('period') if isinstance(v.get('period'), str) else o.get('as_of')
        kinds = tuple(k for k in _KINDS if _kind_total(v.get(k)) is not None)
        return (per, v.get('scope') or '', kinds, tuple(sorted(tuple(c.get('kinds') or ()) for c in v.get('combined') or [] if isinstance(c, dict))))
    return (o.get('as_of'), v.get('scope') or '', _MEN_GROUP.get(v.get('men')), _STRENGTH_KIND.get(o.get('basis')))


def _differ(o1, o2):
    f = o1['field']
    v1, v2 = o1['value'], o2['value']
    if f == 'casualties':
        if not _overlap(_dates(o1, True), _dates(o2, True)):
            return None
        f1, f2 = cas_facts(v1, quote_kinds(o1.get('quote')) if o1.get('quote_mode') != 'image_row' else None), cas_facts(v2, quote_kinds(o2.get('quote')) if o2.get('quote_mode') != 'image_row' else None)
        for k in f1:
            if k in f2 and f1[k] != f2[k] and not _hedged_compatible(o1, o2, f1[k], f2[k]):
                return 'casualties %s: %s against %s' % (sorted(k[1]), f1[k], f2[k])
        return None
    if f == 'strength':
        if _STRENGTH_KIND.get(o1.get('basis')) != _STRENGTH_KIND.get(o2.get('basis')) or _MEN_GROUP.get(v1.get('men')) != _MEN_GROUP.get(v2.get('men')):
            return None
        if (v1.get('scope') or '') != (v2.get('scope') or '') or not _overlap(_dates(o1, False), _dates(o2, False)):
            return None
        if (v1['low'], v1['high']) == (v2['low'], v2['high']):
            return None
        if (v1['high'] is not None and v2['high'] is not None and _hedged_compatible(o1, o2, v1['high'], v2['high'])) or _hedged_compatible(o1, o2, v1['low'], v2['low']):
            return None
        return 'strength %s-%s against %s-%s' % (v1['low'], v1['high'], v2['low'], v2['high'])
    return None


_BATTLE = (datetime.date(1863, 7, 1), datetime.date(1863, 7, 4))


def unit_windows(lines):
    """{unit_id: (first day, last day)}: the days of 1-4 July 1863 that the unit's own lines name as single days (not a return, whose printed period is its heading)."""
    days = {}
    for _lid, o in lines:
        u = o.get('unit_id')
        if not u or o.get('basis') in TABLE_BASES:
            continue
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        ch = v.get('change') if isinstance(v.get('change'), dict) else {}
        for s in (o.get('as_of'), v.get('period'), ch.get('date')):
            a = parse_asof(s) if isinstance(s, str) else None
            if a and a[0] == a[1] and _BATTLE[0] <= a[0] <= _BATTLE[1]:
                days.setdefault(u, set()).add(a[0])
    return {u: (min(d), max(d)) for u, d in days.items()}


def _effective_period(o, win):
    a = _dates(o, True)
    if not a:
        return None
    if win:
        lo, hi = max(a[0], win[0]), min(a[1], win[1])
        if lo <= hi:
            return (lo, hi)
    return a


def _cas_distinct(o1, o2, win):
    """Two casualty figures that differ are rival values unless their scope differs or their periods differ once both are cut to the unit's engagement window."""
    s1, s2 = [((o.get('value') or {}).get('scope') or '').strip().lower() for o in (o1, o2)]
    return s1 != s2 or _effective_period(o1, win) != _effective_period(o2, win)


def _moment(o):
    m = o.get('moment')
    return ' '.join(m.lower().split()) if isinstance(m, str) and m.strip() else None


def moment_in_conflict_set(lines):
    """{id: message}: a conflict set (one key) whose lines carry different moments of the day. Figures of different moments are not rival values of one quantity: they are an order in time and carry no conflict key."""
    sets = {}
    for lid, o in lines:
        c = o.get('conflict')
        if isinstance(c, dict) and isinstance(c.get('key'), str):
            sets.setdefault(c['key'], []).append((lid, o))
    out = {}
    for key, ms in sets.items():
        if len({_moment(o) for _l, o in ms if _moment(o)}) > 1:
            for lid, _o in ms:
                out[lid] = 'the conflict set %r holds lines with different moments of the day (%s): figures of different moments are not rival alternatives, give them no conflict key and a declared moment each' % (key, '; '.join(sorted({_moment(o) for _l, o in ms if _moment(o)})))
    return out


def disagreements(lines, in_set):
    """{id: message}: the later line of every pair of accepted casualty or strength lines of one unit whose figures differ over overlapping dates, unless both are in one conflict set
    (the same key), the pair differs in period, scope or kind and one line says so in distinct_basis, or the later line waives FIGURE_DISAGREE with a reason."""
    by = {}
    for lid, o in lines:
        if o.get('field') in ('casualties', 'strength') and o.get('unit_id') and isinstance(o.get('value'), dict) and o.get('basis') != 'derived':
            by.setdefault((o['unit_id'], o['field']), []).append((lid, o))
    out = {}
    wins = unit_windows(lines)
    for _k, ms in by.items():
        for j in range(1, len(ms)):
            lid2, o2 = ms[j]
            good, _bad = waivers(o2)
            if 'FIGURE_DISAGREE' in good:
                continue
            for i in range(j):
                lid1, o1 = ms[i]
                try:
                    why = _differ(o1, o2)
                except (KeyError, TypeError):
                    why = None
                if not why:
                    continue
                c1, c2 = o1.get('conflict'), o2.get('conflict')
                if isinstance(c1, dict) and isinstance(c2, dict) and c1.get('key') == c2.get('key'):
                    continue
                m1, m2 = _moment(o1), _moment(o2)
                if m1 and m2 and m1 != m2:                          # one unit at two declared moments of a day: an order in time, not rival figures
                    continue
                decl = [o for o in (o1, o2) if isinstance(o.get('distinct_basis'), str) and len(o['distinct_basis'].strip()) >= MIN_DISTINCT]
                if decl:
                    if o1['field'] == 'casualties':
                        if _cas_distinct(o1, o2, wins.get(o1['unit_id'])):
                            continue
                        out[lid2] = 'distinct_basis is declared against %s but the two lines count one scope over one period (%s) and a different set of kinds does not make a shared kind a different quantity: they are one quantity with two figures, give both the same conflict key' % (lid1, why)
                        break
                    if _sig(o1) != _sig(o2):
                        continue
                    out[lid2] = 'distinct_basis is declared against %s but the two lines have the same period, scope and kinds (%s): they are one quantity with two figures, give both the same conflict key' % (lid1, why)
                    break
                out[lid2] = 'differs from the accepted line %s (%s) and shares no conflict key: set conflict {"key", "alt"} on both (no default is picked), or declare distinct_basis if the period, scope or kind differs' % (lid1, why)
                break
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# group rules: conflict membership and arrival
def _figs(o):
    """The figures a line states, comparable across lines of one unit and field (None when the line is not a casualty or strength figure)."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') == 'casualties':
        return ('c', tuple(sorted((k[0], tuple(sorted(k[1])), n) for k, n in cas_facts(v).items())))
    if o.get('field') == 'strength' and 'low' in v and 'high' in v:
        return ('s', v.get('low'), v.get('high'), _MEN_GROUP.get(v.get('men')), _STRENGTH_KIND.get(o.get('basis')), v.get('scope') or '')
    return None


def conflict_membership(lines):
    """{id: message}: an alternative of a conflict set that (a) is a component of another alternative's total: its period is one day, inside the longer period of another member of the set (one day's
    fight against the return of the whole battle) and every figure of the line is within that total, or (b) agrees with a sibling of its set (same unit, field, overlapping period, identical figures)
    when every member of the set states the same figures, so no rival value is left. Neither is an alternative of a source conflict."""
    sets = {}
    for lid, o in lines:
        c = o.get('conflict')
        if isinstance(c, dict) and isinstance(c.get('key'), str) and o.get('type') == 'evidence' and isinstance(o.get('value'), dict) and o.get('unit_id'):
            sets.setdefault(c['key'], []).append((lid, o))
    out = {}
    for key, ms in sets.items():
        for lid, o in ms:
            d1 = _dates(o, True)
            for lid2, o2 in ms:
                if lid2 == lid or o2.get('field') != o.get('field') or o2.get('unit_id') != o.get('unit_id'):
                    continue
                d2 = _dates(o2, True)
                if o.get('field') == 'casualties' and d1 and d2 and d1[0] == d1[1] and d1 != d2 and d2[0] <= d1[0] <= d2[1]:
                    a, b = cas_facts(o['value']), cas_facts(o2['value'])
                    sh = [k for k in a if k in b]
                    rival = False                           # another member that dates a different figure to the same day makes this line a rival of it, not a component of a total
                    for lid3, o3 in ms:
                        if lid3 != lid and o3.get('field') == o.get('field') and _dates(o3, True) == d1:
                            c3 = cas_facts(o3['value'])
                            rival = rival or any(k in c3 and a[k] != c3[k] for k in a)
                    twin = any(lid3 != lid and o3.get('field') == o.get('field') and _figs(o3) == _figs(o) for lid3, o3 in ms)         # an identical figure of a sibling: a corroboration, judged by the agreement rule
                    if sh and not rival and not twin and all(a[k] <= b[k] for k in sh) and any(a[k] < b[k] for k in sh):
                        out[lid] = 'component of a total: the one day %s lies inside the period %s..%s of %s in the same conflict set %r and every figure is within that total; one day of a fight is a component of the return, not an alternative (take the key off this line, and off the rest of the set if no rival is left)' % (d1[0], d2[0], d2[1], lid2, key)
                        break
        figs = {_figs(o) for _l, o in ms}
        if len(ms) > 1 and None not in figs and len(figs) == 1 and all(_overlap(_dates(o, True), _dates(ms[0][1], True)) for _l, o in ms):
            for lid, _o in ms:
                out.setdefault(lid, 'agrees with every other member of its conflict set %r (same unit, field, overlapping period, identical figures): a corroboration is not an alternative, no rival value is left (take the key off every member)' % key)
    return out


_ARRIVE = re.compile(r"\b(?:arriv(?:ed|ing)|reach(?:ed|ing)|came|come|got)\b[^.;]{0,30}?\b(?:on|upon|to|at|in|into)\s+(?:the\s+)?(?:field|ground|Gettysburg)\b", re.I)


def unit_arrivals(lines):
    """{unit_id: date}: the day the unit's own evidence lines (quote, anchor texts, note) give for the unit's arrival on the field: a sentence with an arrival word and exactly one day of 1-4 July."""
    out = {}
    for _lid, o in lines:
        u = o.get('unit_id')
        if not u or o.get('type') != 'evidence':
            continue
        texts = [o.get('quote')] + [a.get('text') for a in (o.get('anchor') or []) if isinstance(a, dict)] + [o.get('note')]
        for t in texts:
            if not isinstance(t, str):
                continue
            for m in _ARRIVE.finditer(t):
                pts, multis = day_mentions(t[m.start():m.end() + 100])
                days = {d for mo, d in pts if mo in (None, 7) and 1 <= d <= 4}
                if len(days) == 1 and not multis:
                    day = datetime.date(1863, 7, next(iter(days)))
                    out[u] = min(out.get(u, day), day)
    return out


ARRIVAL_FIELDS = ('strength', 'casualties', 'guns', 'horses', 'detachment')


def arrival_findings(lines):
    """{id: message}: (not for the rows of a return or table, whose as_of is the period the document prints) an as_of that begins before the day the unit's own lines give for its arrival (the line states the unit on the field before it was there)."""
    arr = unit_arrivals(lines)
    out = {}
    for lid, o in lines:
        a = parse_asof(o.get('as_of'))
        u = o.get('unit_id')
        if a and u in arr and o.get('field') in ARRIVAL_FIELDS and o.get('basis') not in TABLE_BASES and a[0] < arr[u]:
            out[lid] = 'as_of %s begins before %s, the day the unit\'s own lines give for its arrival on the field: as_of begins on the day of arrival' % (o['as_of'][:21], arr[u].isoformat())
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# day re-read rules of the group (QC sweep 4)
def sibling_findings(lines):
    """{id: message}: ASOF_SIBLING: lines of different units that quote the same passage (one source, one offset) for the same field carry one set of as_of days: the passage says one thing of the day
    (QC sweep 4: the same sentence read as 1 to 3 July for one regiment and as 2 July for its neighbours). Each unit's set of as_of values is compared with the commonest set; the lines of a unit whose
    set differs are named (a tie names them all). Table rows are dated by their heading and are not compared."""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for lid, o in lines:
        if o.get('type') == 'evidence' and isinstance(o.get('source_id'), str) and isinstance(o.get('offset'), int) and o.get('unit_id') and isinstance(o.get('as_of'), str) \
                and o.get('basis') not in TABLE_BASES and o.get('quote_mode') != 'image_row':
            by[(o['source_id'], o['offset'], o.get('field'), o.get('kit_field'))][o['unit_id']].append((lid, o))
    out = {}
    for _k, units in by.items():
        if len(units) < 2:
            continue
        sets = {u: frozenset(o['as_of'] for _l, o in ms) for u, ms in units.items()}
        cnt = collections.Counter(sets.values())
        if len(cnt) < 2:
            continue
        top = cnt.most_common(1)[0]
        ref = top[0] if list(cnt.values()).count(top[1]) == 1 else None
        shown = ', '.join('%s as_of %s' % (ms[0][0], ' + '.join(sorted(a[:21] for a in sets[u]))) for u, ms in list(units.items())[:4])
        for u, ms in units.items():
            if ref is None or sets[u] != ref:
                for lid, _o in ms:
                    out[lid] = 'quotes the same passage (one source, one offset, one field) as lines of other units that carry other as_of days (%s): one passage, one as_of (or say in waive_rules why this unit\'s share of the sentence is another day)' % shown
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# QC 11: same passage across groups; stale as_of sentences; computed bounds on documented lines; engaged yes without a statement
def _src_key(o, paths):
    p = paths.get((o.get('source_id')))
    return p


def same_passage_findings(lines, paths, others):
    """{id: message}: SAME_PASSAGE_ASOF. lines: [(id, obj)] of the group under check; paths: {source_id: local_path} of this group; others: [(group, id, obj, local_path)] of the lines of the other groups
    (superseded lines left out). Lines whose quote starts at one offset of one text (the local path, not the source id each group gives it) for one field and kit field carry one set of as_of days per unit;
    the lines of the units whose set is not the commonest one are named (a tie names them all). Table rows are dated by their heading and are not compared."""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for lid, o in lines:
        if o.get('type') == 'evidence' and isinstance(o.get('offset'), int) and o.get('unit_id') and isinstance(o.get('as_of'), str) and o.get('basis') not in TABLE_BASES and o.get('quote_mode') != 'image_row':
            p = _src_key(o, paths)
            if p:
                by[(p, o['offset'], o.get('field'), o.get('kit_field'))][o['unit_id']].append((lid, o, True))
    for g, lid, o, p in others:
        if isinstance(o.get('offset'), int) and o.get('unit_id') and isinstance(o.get('as_of'), str) and o.get('basis') not in TABLE_BASES and o.get('quote_mode') != 'image_row' and p:
            k = (p, o['offset'], o.get('field'), o.get('kit_field'))
            if k in by:
                by[k][o['unit_id']].append((lid, o, False))
    out = {}
    for _k, units in by.items():
        if len(units) < 2:
            continue
        sets = {u: frozenset(o['as_of'] for _l, o, _x in ms) for u, ms in units.items()}
        cnt = collections.Counter(sets.values())
        if len(cnt) < 2:
            continue
        top = cnt.most_common(1)[0]
        ref = top[0] if list(cnt.values()).count(top[1]) == 1 else None
        shown = ', '.join('%s as_of %s' % (ms[0][0], ' + '.join(sorted(a[:21] for a in sets[u]))) for u, ms in list(units.items())[:4])
        for u, ms in units.items():
            if ref is None or sets[u] != ref:
                for lid, _o, local in ms:
                    if local:
                        out[lid] = 'quotes the same passage (one text, one offset, one field; any group) as lines of other units that carry other as_of days (%s): one passage, one as_of (or say in waive_rules why this unit\'s share of the sentence is another day)' % shown
    return out


_MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December')
_MONTH_NO = {m: i for i, m in enumerate(_MONTHS, 1)}
_M_RE = '|'.join(_MONTHS)
_STALE_RE = re.compile(r"\bas_of(?: and (?:the )?period)? (?:is|are|stays|stay|remains) (?:the (?:span|range|window)(?: of the battle)?,? |the battle at Gettysburg,? |that itinerary,? |the day,? )?"
                       r"(\d{1,2})(?: (%s))?(?: ?(?:to|-|\u2013) ?(\d{1,2}) (%s))?(?: (\d{4}))?" % (_M_RE, _M_RE))


def _stale_texts(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    out = [('note', o.get('note')), ('value.note', v.get('note')), ('distinct_basis', o.get('distinct_basis'))]
    w = o.get('waive_rules') if isinstance(o.get('waive_rules'), dict) else {}
    out += [('waive_rules.%s' % k, r) for k, r in w.items()]
    return [(n, t) for n, t in out if isinstance(t, str)]


def note_stale_findings(lines):
    """{id: message}: NOTE_ASOF_STALE: a sentence of the note, value note, waiver or distinct_basis that says 'as_of is 1 to 3 July 1863' (or 'as_of is 3 July') while the line's as_of is another span.
    A later sentence that corrects it ('as_of is 2 to 3 July (was 1 to 3 July)') is no excuse for the stale one: the stale sentence goes. Dates are compared as days (the year defaults to the as_of's)."""
    out = {}
    for lid, o in lines:
        a = parse_asof(o.get('as_of')) if isinstance(o.get('as_of'), str) else None
        if not a or o.get('type') != 'evidence':
            continue
        lo, hi = a[0], a[1]
        for nm, t in _stale_texts(o):
            for m in _STALE_RE.finditer(t):
                d1, m1, d2, m2, y = m.groups()
                year = int(y) if y else lo.year
                try:
                    if d2 is None:
                        if m1 is None:
                            continue
                        x = y_ = datetime.date(year, _MONTH_NO[m1], int(d1))
                    else:
                        mm2 = _MONTH_NO[m2]
                        mm1 = _MONTH_NO[m1] if m1 else mm2
                        x, y_ = datetime.date(year, mm1, int(d1)), datetime.date(year, mm2, int(d2))
                except ValueError:
                    continue
                if (x, y_) != (lo.date() if hasattr(lo, 'date') else lo, hi.date() if hasattr(hi, 'date') else hi):
                    out[lid] = 'the %s says %r but as_of is %s: a stale sentence (delete it, or say what the line holds now)' % (nm, m.group(0), o['as_of'][:21])
                    break
            if lid in out:
                break
    return out


_COMPUTED_RE = re.compile(r"(?:come|comes|came|taken|read|computed|counted|derived|calculated)[^.;]{0,40}\bfrom (?:other|another) (?:sources?|reports?|passages?)\b|\bmonth edge\b|\bedge of (?:the )?month\b|"
                          r"\b(?:last|first) day it can have been\b|\bread from the next sentence\b|\bcomputed from (?:other|another)\b|\ba different source\b|"
                          r"\bthe day (?:[A-Z][\w.']*'s |New York at Gettysburg )[\w' ]{0,20}(?:report )?(?:gives|puts|prints)\b|\bthe day the note takes from\b|\bcomputed from that sequence\b|"
                          r"\bday after that entry\b|\bnot a printed token\b|"
                          r"\bcomputed (?:from|as)\b|\bis counted from\b|\bbeyond the [\d,]+ characters\b|\bis read as \d|\bis the reading of '|\bonly by sequence\b|\bfarther than the rule reads\b", re.I)


def computed_bound_findings(lines):
    """{id: message}: COMPUTED_BOUND: a documented line (not a table row, not derived) whose note or waiver says that a day or bound of its as_of comes from another source or report, is the month edge, is the last
    day the state can have been in force or is read from the next sentence. The source of the quote does not give the bound: the line is inferred (or the bound goes). A bound counted inside the quoted report
    ('yesterday', the weekday, the day after the entry) is not read."""
    out = {}
    for lid, o in lines:
        if o.get('type') != 'evidence' or o.get('tier') != 'documented' or o.get('basis') in TABLE_BASES or o.get('basis') == 'derived':
            continue
        for nm, t in _stale_texts(o):
            if nm.startswith('distinct_basis'):
                continue
            m = _COMPUTED_RE.search(t)
            if m:
                out[lid] = 'tier documented, but the %s says a bound of as_of is not the quoted source\'s (%r): a bound another source or a month edge gives is inferred (make the line inferred, or remove the bound)' % (nm, m.group(0)[:60])
                break
    return out


_ENGAGE_RE = re.compile(r"\bengag|\bin action\b|\bfought\b|\bfighting\b|\bkilled\b|\bwounded\b|casualt|\blosses?\b|\blost\b|\battack|\bcharge|\brepuls|\bskirmish|\bassault|\bunder fire\b|\bcannonad|"
                        r"\bdefen[cs]e|\bcaptured\b|\bprisoners?\b", re.I)      # QC 12: battle, position, held, support, fire, shot, acted, severely and 'picket' (which matched the surname Pickett) say nothing of a fight


def engaged_findings(lines):
    """{id: message}: ENGAGED_YES_UNSUPPORTED: a roster line whose value.engaged is 'yes' while neither its quote nor its anchors state that the unit fought (engaged, in action, killed, wounded, a loss, a charge, a position
    held ...). An organization table prints a unit and its commander (and marks 'Not engaged' only for the exceptions): engaged is not_stated there, never yes by absence."""
    out = {}
    for lid, o in lines:
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if o.get('type') != 'evidence' or o.get('field') != 'roster' or v.get('engaged') != 'yes':
            continue
        text = (o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        if not _ENGAGE_RE.search(text):
            out[lid] = 'value.engaged is yes but neither the quote nor an anchor states that the unit fought: the table row prints the unit and its commander only (engaged not_stated, or quote the passage that shows it engaged)'
    return out



# ------------------------------------------------------------------------------------------------------------------------------
# chk audit: figures that do not add, duplicated lines, process language in the free text, engaged no without a statement
def breakdown_findings(lines):
    """{id: message}: BREAKDOWN_SUM: a strength line of officers_and_men whose value gives both officers and enlisted men: the two must add to the figure (low and high)."""
    out = {}
    for lid, o in lines:
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if o.get('type') != 'evidence' or o.get('field') != 'strength' or v.get('men') != 'officers_and_men':
            continue
        of, en, lo, hi = v.get('officers'), v.get('enlisted'), v.get('low'), v.get('high')
        if all(isinstance(x, int) and not isinstance(x, bool) for x in (of, en, lo, hi)) and not lo <= of + en <= hi:
            out[lid] = 'the officers (%d) and the enlisted men (%d) add to %d, not to the figure %s: one of the three was misread' % (of, en, of + en, lo if lo == hi else '%d to %d' % (lo, hi))
    return out


_DUP_DROP = {'note', 'text_figure', 'scope', 'label_read', 'row', 'detail', 'rank_printed', 'caliber_in'}


def _dup_value(x):
    if isinstance(x, dict):
        return {k: _dup_value(y) for k, y in x.items() if k not in _DUP_DROP}
    if isinstance(x, list):
        return [_dup_value(y) for y in x]
    return x


def duplicate_findings(lines):
    """{id: message}: DUPLICATE_LINE: a later line of one unit, field, kit field, day, moment, source and offset that states the value an earlier line states (the notes and the printed form may differ): the figure
    is carried twice, so a count of lines (or a sum over them) is wrong. Supersede or delete one of them; a second reading of another passage has another offset."""
    first, out = {}, {}
    for lid, o in lines:
        if o.get('type') != 'evidence' or not o.get('unit_id') or not isinstance(o.get('offset'), int):
            continue
        key = (o['unit_id'], o.get('field'), o.get('kit_field'), o.get('as_of'), o.get('moment'), o.get('source_id'), o.get('offset'), o.get('part'), json.dumps(_dup_value(o.get('value')), sort_keys=True, ensure_ascii=False))
        if key in first:
            out[lid] = 'the same value of %s %s on %s from the same source and offset as %s: the line is a duplicate (supersede or delete one)' % (o['unit_id'], o.get('field'), o.get('as_of'), first[key])
        else:
            first[key] = lid
    return out


_TRACE_RE = re.compile(r"\bQC[ -]?\d+\b|\bday re-?read\b|\bre-?read(?:ing)?\b|(?-i:\bthe engineer(?:'s|\s+(?:read|reads|took|takes|chose|sets?|has))\b)|\bthe old note\b|\bthe first reading\b|\bas_of was\b|\bwas (?:the span|the single day)\b|\bday-read(?: QC)?\b|\bon re-?reading\b|\bthe earlier line (?:gave|said|had|was|read|recorded|stated)\b|\bearlier recorded\b|\bearlier (?:reading|value|version)\b|\bwas earlier\b"
                       r"|\((?:was|were|had been)\b[^)]{0,80}?(?:\d{4}-\d\d-\d\d|\d{1,2}(?:st|nd|rd|th|d)? ?(?:to|-|\u2013) ?\d{1,2}|\bJuly\b|\bJune\b|single day|the span)[^)]{0,80}\)", re.I)


def process_trace_findings(lines):
    """{id: message}: PROCESS_TRACE (advisory): a note, value note, detail, scope, distinct_basis or waiver that says how or when the line was made ('(was 1863-07-01/1863-07-03; QC 10)', 'day re-read', 'the
    engineer's reading'). The free text of a line can reach shipped data (the unit card reads kit/evidence_index.json) and the packer's copy audit does not know these words: say what the source states."""
    out = {}
    for lid, o in lines:
        for nm, t in _stale_texts(o) + [(n, v) for n, v in (('value.detail', (o.get('value') or {}).get('detail') if isinstance(o.get('value'), dict) else None), ('value.scope', (o.get('value') or {}).get('scope') if isinstance(o.get('value'), dict) else None), ('basis_note', o.get('basis_note'))) if isinstance(v, str)]:
            m = _TRACE_RE.search(t)
            if m:
                out[lid] = 'the %s says how or when the line was made (%r): say what the source states; the history of an earlier reading does not belong in the data' % (nm, m.group(0)[:40])
                break
    return out


_NOT_ENGAGED_RE = re.compile(r"not engaged|no part|not in (?:the )?(?:battle|action|fight)|(?:was|were) not|did not|remained|guard(?:ing)?|left|detached|absent|westminster|at (?:york|hanover|harrisburg|washington|baltimore)|no (?:first )?brigade|trains?\b|provost|\bnot\b", re.I)


def engaged_no_findings(lines):
    """{id: message}: ENGAGED_NO_UNSUPPORTED (advisory): a roster line with value.engaged no whose quote and anchors say nothing of the unit being absent from the fight (not engaged, guarding the trains, left at ...): a footnote
    marker beside the name is not the footnote; quote the footnote, or anchor it (the mirror of ENGAGED_YES_UNSUPPORTED)."""
    out = {}
    for lid, o in lines:
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if o.get('type') != 'evidence' or o.get('field') != 'roster' or v.get('engaged') != 'no':
            continue
        text = (o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        if not _NOT_ENGAGED_RE.search(text):
            out[lid] = 'value.engaged is no but neither the quote nor an anchor says the unit was absent from the fight: the line prints the unit (and a footnote marker); quote or anchor the footnote that says it was not engaged'
    return out



_NOT_ENGAGED_STATED = re.compile(r"\bnot engaged\b|\btook no part\b|\bno part in\b|\bnot in action\b|\b(?:was|were) not (?:in|at) the (?:battle|fight|engagement|action)\b|\bnot (?:in|at) the (?:battle|engagement)\b", re.I)


def engaged_misread_findings(lines):
    """{id: message}: ENGAGED_MISREAD: a roster line with value.engaged not_stated whose quote or anchor says that the unit was not engaged (took no part, not in action). A line that states no engagement is no rival
    of one that does (the conflict check reads not_stated as saying nothing), so a line that does state it must not hide behind not_stated: the value is no."""
    out = {}
    for lid, o in lines:
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if o.get('type') != 'evidence' or o.get('field') != 'roster' or v.get('engaged') != 'not_stated':
            continue
        text = (o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        m = _NOT_ENGAGED_STATED.search(text)
        if m:
            out[lid] = 'value.engaged is not_stated but the quote or an anchor says %r: the line states the engagement (no), and a line that states it is a rival of a line that says yes' % m.group(0)
    return out


STALE_CHECKED = ('CONFLICT_MEMBER', 'ASOF_ARRIVAL', 'ASOF_SIBLING', 'ASOF_CORPS_DAY1', 'COMPONENT_CLASH', 'SAME_PASSAGE_ASOF', 'NOTE_ASOF_STALE', 'COMPUTED_BOUND', 'ENGAGED_YES_UNSUPPORTED',
                 'BREAKDOWN_SUM', 'DUPLICATE_LINE', 'PROCESS_TRACE', 'ENGAGED_NO_UNSUPPORTED', 'ENGAGED_MISREAD', 'DISTINCT_BASIS_VS_CONFLICT', 'SAME_PASSAGE_TIER', 'DETAIL_UNITS_IN_QUOTE', 'RANK_PRINTED_FORM', 'RANK_NOT_PRINTED', 'DIGITS_WAIVER_NOT_SCANNED', 'ROW_ARITHMETIC', 'SUPERSEDE_UNDERIVED', 'NOTE_FIGURE_OCR', 'SUPERSEDE_DAY', 'LIST_DAY_WIDER')


def stale_group_waivers(lines, fired):
    """{id: message}: WAIVER for a waive_rules entry of a group rule (STALE_CHECKED) whose rule has no finding on the line. resolve() reports a stale waiver of a line rule; the group rules are judged over a whole group, so
    their waivers were never read: a waiver left after the line changed (a corps rule waiver on a commander line, which the rule never reads) excused nothing and said something untrue. fired: {code: set of ids}, the lines each
    group rule found before its waiver was read. A waiver of ASOF_SIBLING also covers SAME_PASSAGE_ASOF (one reason for both readings of one sentence) and the other way round."""
    out = {}
    for lid, o in lines:
        good, _bad = waivers(o)
        for k in good:
            if k not in STALE_CHECKED:
                continue
            alias = {'ASOF_SIBLING': 'SAME_PASSAGE_ASOF', 'SAME_PASSAGE_ASOF': 'ASOF_SIBLING'}.get(k)
            if lid not in fired.get(k, ()) and not (alias and lid in fired.get(alias, ())):
                out[lid] = 'waive_rules.%s: the line has no %s finding, so there is nothing to waive (a stale waiver of a group rule: delete it)' % (k, k)
                break
    return out


CORPS_NOT_ON_1_JULY = ('us-2c', 'us-3c', 'us-5c', 'us-6c')
CORPS_NAME = {'us-2c': 'Second', 'us-3c': 'Third', 'us-5c': 'Fifth', 'us-6c': 'Sixth'}
_ARRIVAL_WORD = re.compile(r"\b(?:arriv|reach|came|marched|march(?:ing)?\b|bivouac|encamp|halted|joined|moved up|crossed|en route|position)", re.I)


def _corps_of(uid):
    for c in CORPS_NOT_ON_1_JULY:
        if uid == c or uid.startswith(c + '-'):
            return c
    return None


def corps_day1_findings(lines):
    """{id: message}: ASOF_CORPS_DAY1: a line of a unit of the Second, Third, Fifth or Sixth Corps (not on the field on 1 July, PDF B.2.4) whose as_of begins on 1 July (not a table row, which is dated by
    its heading). It is read as dated when the quote or an anchor names 1 July, or when the line's own note or scope names 1 July together with a word of arrival or march (the reason is stated). A
    waiver says why the line stands (the corps part that was on the field, a detachment, a headquarters)."""
    out = {}
    for lid, o in lines:
        u = o.get('unit_id')
        a = parse_asof(o.get('as_of'))
        if not u or not a or o.get('type') != 'evidence' or o.get('basis') in TABLE_BASES or o.get('field') not in ARRIVAL_FIELDS or not _corps_of(u):
            continue
        if a[0] != datetime.date(1863, 7, 1):
            continue
        texts = [o.get('quote')] + [x.get('text') for x in (o.get('anchor') or []) if isinstance(x, dict)]
        if any(isinstance(t, str) and any((m in (None, 7)) and d == 1 for m, d in day_mentions(t)[0]) for t in texts):
            continue
        own = _own_text(o)
        if any((m in (None, 7)) and d == 1 for m, d in day_mentions(own)[0]) and _ARRIVAL_WORD.search(own):
            continue
        out[lid] = 'as_of begins on 1 July but the unit belongs to the %s Corps, which was not on the field on 1 July (arrival ledger, PDF B.2.4): as_of begins on the day the unit reached the field, or the note says why the line starts on 1 July' % CORPS_NAME[_corps_of(u)]
    return out


def component_clash(lines):
    """{id: message}: COMPONENT_CLASH: a casualty line of one day inside the period of another line of the unit (the return of the whole battle) with figures all within the total, carried only by a
    FIGURE_DISAGREE waiver. The key rules cannot hold both: FIGURE_DISAGREE reads it as a rival of the return (so it needs a key), CONFLICT_MEMBER reads it as a component of the return (so it takes none).
    The line is listed so that the owner decides how the checker reads it."""
    out = {}
    cas = [(lid, o) for lid, o in lines if o.get('field') == 'casualties' and o.get('unit_id') and isinstance(o.get('value'), dict) and o.get('basis') != 'derived']
    for lid, o in cas:
        good, _bad = waivers(o)
        if 'FIGURE_DISAGREE' not in good:
            continue
        d1 = _dates(o, True)
        if not d1 or d1[0] != d1[1]:
            continue
        a = cas_facts(o['value'], quote_kinds(o.get('quote')) if o.get('quote_mode') != 'image_row' else None)
        for lid2, o2 in cas:
            if lid2 == lid or o2['unit_id'] != o['unit_id']:
                continue
            d2 = _dates(o2, True)
            if not d2 or d2 == d1 or not (d2[0] <= d1[0] <= d2[1]):
                continue
            b = cas_facts(o2['value'], quote_kinds(o2.get('quote')) if o2.get('quote_mode') != 'image_row' else None)
            sh = [k for k in a if k in b]
            if sh and any(a[k] != b[k] for k in sh):
                out[lid] = 'one day %s inside the period %s..%s of %s (%s): FIGURE_DISAGREE reads the pair as rivals (a key) and CONFLICT_MEMBER reads it as a component of a total (no key); the line is carried by a FIGURE_DISAGREE waiver' % (d1[0], d2[0], d2[1], lid2, 'figures within the total' if all(a[k] <= b[k] for k in sh) else 'a figure above the total')
                break
    return out
