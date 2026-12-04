"""Classifies every non-passing item of the gate record Q23 (marking check) by sub-gate and cause and writes the Q23 section of horde/Q02-Q19-Q23-TRIAGE.md.

    python3 -I tools/bt/q23_triage.py [--snapshot-before | --check]

Deterministic, no clock; see q2x_triage_lib.py. A cause that no rule matches is `unclassified` (the test wants zero)."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import q2x_triage_lib as L

AUDIO = r'data\.audio_'
C = collections.OrderedDict
CAUSES = C([
    ('epilogue-module-missing', dict(kind='product', meaning='The product has no module for the epilogue class (Lincoln, the crowd and the platform, November 19).', action='feature owed (one feature per session); the epilogue content needs sources first (register entries)')),
    ('tier-unread-in-data', dict(kind='record', kind_by_class={AUDIO: 'owner', r'data\.site_|data\.casualty_': 'owner', r'env\.ephemeris|structures\.state_schedule|env\.weather|kit\.kit_specs': 'owner'},
        meaning='A non-documented member carries no tier the product reads (none stated, or a statement such as "contested", "computed", "weak").',
        action='audio: DEC-001..005 owner decision (requests/q02-q19-q23-audio-labelling-owner-decision.md); free-text statements: owner decision on which tier they stand for (requests/q02-q19-q23-tier-statements-owner-decision.md)')),
    ('render-flag-disagrees-with-tier', dict(kind='product', meaning='render_flag of an inferred member is 0, the tier says 1.', action='daypositions digest: fixed (render_flag derived from tier in app/tools/build-daypositions.mjs, --check); ledger.positions (positions_E, 139 rows): owed, the jsonl is hash-linked to claim-dispositions.json and placement-claims.json, so it needs one rebuild of those, not a patch')),
    ('figure-choices-declare-no-mark', dict(kind='product', meaning='Figure choices that are not documented declare no mark.', action='mark declaration owed in figures3d choices')),
    ('no-mark-code-for-class', dict(kind='product', meaning='No code that draws or prints a tier mark for the class was found in the interface files.', action='mark code owed (clips, guns); one feature per class')),
    ('works-overlay-alike', dict(kind='product', meaning='Documented and inferred works are drawn alike apart from colour.', action='distinct outline pattern or glyph owed in the works overlay')),
    ('frames-not-run', dict(kind='product', meaning='The marks drawn in frames (default overlay state, and at night) were not looked at: this runner has no browser.', action='run with a browser through tools/horde/bench.sh when one is available; no verdict is guessed')),
    ('audio-manifest-no-modern-mark', dict(kind='owner', meaning='Entries of the audio asset manifest do not carry the "modern reconstruction" or "modern recording" mark.', action='DEC-001..005: requests/q02-q19-q23-audio-labelling-owner-decision.md; not changed by Claude')),
    ('no-mark-for-individual-soldiers', dict(kind='product', meaning='The overlay draws one mark per unit, none for an individual soldier.', action='feature owed (register: tier overlay glyph on every individual)')),
    ('register-entries-no-marking', dict(kind='record', meaning='Non-documented register entries have no marking (and unindexed entry files).', action='marking to be filled per entry from the entry\'s own tier; proposal q02-q19-q23-gaps')),
    ('open-gaps-no-usable-register-entry', dict(kind='record', meaning='Open gaps with no usable register entry.', action='register entry owed (proposal q02-q19-q23-gaps)')),
    ('open-gap-units-no-map-marker', dict(kind='product', meaning='Open-gap units are not drawn on the map, so they have no map marker (the Units list shows their glyph).', action='map marker owed for units with no position (overlay)')),
])
RULES = [
    ('Q23.1', r'no epilogue module|product has no module', 'epilogue-module-missing'),
    ('Q23.2', r'no tier the product reads', 'tier-unread-in-data'),
    ('Q23.2', r'render_flag \d+ disagrees', 'render-flag-disagrees-with-tier'),
    ('Q23.3', r'figure choices that are not documented', 'figure-choices-declare-no-mark'),
    ('Q23.3', r'no code that draws or prints a tier mark', 'no-mark-code-for-class'),
    ('Q23.3', r'drawn alike apart from colour', 'works-overlay-alike'),
    ('Q23.3', r'works overlay', 'works-overlay-alike'),
    ('Q23.3', r'were not looked at|has no browser', 'frames-not-run'),
    ('Q23.4', r'modern reconstruction', 'audio-manifest-no-modern-mark'),
    ('Q23.5', r'draws one mark per unit|no mark is drawn for an individual soldier', 'no-mark-for-individual-soldiers'),
    ('Q23.6', r'needs frames at night', 'frames-not-run'),
    ('Q23.7', r'have no marking', 'register-entries-no-marking'),
    ('Q23.8', r'open gaps have no usable register entry', 'open-gaps-no-usable-register-entry'),
    ('Q23.8', r'open-gap units are not drawn|no map marker', 'open-gap-units-no-map-marker'),
]

if __name__ == '__main__':
    sys.exit(L.main('Q23', 'Q23: marking check', RULES, CAUSES, sys.argv[1:], None, __doc__))
