"""Classifies every non-passing item of the gate record Q19 (claim ledger) by sub-gate and cause and writes the Q19 section of horde/Q02-Q19-Q23-TRIAGE.md.

    python3 -I tools/bt/q19_triage.py [--snapshot-before | --check]

Deterministic, no clock; see q2x_triage_lib.py. A cause that no rule matches is `unclassified` (the test wants zero)."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import q2x_triage_lib as L

C = collections.OrderedDict
CAUSES = C([
    ('class-without-claim-ids', dict(kind='product', meaning='A visible data class names no claim id on any member (Q19.1 census).', action='the Section P claim ledger (claim_ledger.json) is the builder that gives every visible datum its claim ids; owed as one feature (cause section-p-ledger-missing)')),
    ('no-claim-id', dict(kind='product', meaning='A member cites no claim of the ledger.', action='claim ids come from the Section P ledger build (see section-p-ledger-missing); they are derived from the ledgers\' own ids where a member already cites a ledger source, never invented')),
    ('claim-no-span', dict(kind='product', meaning='A ledger claim has no span (no quote with a report or source id).', action='daypositions: fixed (the troop-map sheet id `report` is read as the source id, the printed label is the quote); others: quote owed from the stored text')),
    ('independence-not-recorded', dict(kind='record', meaning='Two or more sources, but the Source Manifest records no independence relation for them (independent_of / derived_from).', action='a recorded relation per source pair is owed from the sources\' own records; none is assumed')),
    ('no-second-source-register-entry', dict(kind='record', meaning='No open register entry names where the second source would come from.', action='register entry owed (proposal q02-q19-q23-gaps; one per class family)')),
    ('not-independent-no-flag', dict(kind='record', meaning='Documented on sources not shown independent and with no shown flag.', action='second source or flag with register entry owed')),
    ('no-tier-no-flag', dict(kind='record', kind_by_class={r'data\.audio_': 'owner'}, meaning='A member states no tier and carries no flag.', action='audio classes: DEC-001..005 owner decision (requests/q02-q19-q23-audio-labelling-owner-decision.md); others: tier owed from the record')),
    ('tier-flag-not-shown', dict(kind='product', meaning='The tier flag of a member is not shown in the product for its class.', action='mark code for the class owed (see Q23.3)')),
    ('lead-only-documented', dict(kind='record', meaning='A documented member rests on lead or weak sources alone.', action='non-lead source owed or the tier to be lowered by owner decision')),
    ('lead-not-flagged-weak', dict(kind='product', meaning='Lead-only support is not flagged weak.', action='weak_source flag derivable from the source classification: builder owed per class')),
    ('conflict-defaults-incomplete', dict(kind='record', meaning='Conflicts C-046, C-047 lack two selectable values.', action='values owed from the conflict records; the default view stays PENDING OWNER')),
    ('conflict-support-not-computable', dict(kind='record', meaning='A conflicting value names no source key or the independence of its sources is not recorded.', action='source keys owed from conflicts_structured.json')),
    ('ledger-claims-no-refindable-span', dict(kind='record', meaning='Claims of the Section P ledger (claim_ledger.json) whose quote is not recorded, whose source id is in no registry, or whose quote is not found again in the stored text, so no span can be re-found (P.4: a claim without a span fails; the ledger keeps and counts them, never drops them).', action='owed from the workstreams that own the claims, per origin and reason in the ledger meta (`no_span` by origin and `no_span_by_reason`) and in requests/q19-claim-ledger-remaining-no-span.md: timeline sub-claims with no citation (quote and source from the timeline shards), conflict supports whose source ids are in no registry (registry or manifest entries) and whose quotes are not re-found verbatim (re-read of the stored text), kit evidence and position claims that record no quote; register entry proposed (q2x-extracts-and-spans); nothing is lowered or excused')),
    ('section-p-ledger-missing', dict(kind='product', meaning='The claim ledger of Section P over every datum class (claim_ledger.json) does not exist.', action='builder owed (tools/bt, with --check): claims, claim_support and conflicts as tables with character-offset spans from the existing ledgers')),
])
RULES = [
    ('Q19.1', r'name no claim id', 'class-without-claim-ids'),
    ('Q19.2', r'no claim id', 'no-claim-id'),
    ('Q19.2', r'no span in a stored source', 'claim-no-span'),
    ('Q19.3', r'no pair is shown independent', 'independence-not-recorded'),
    ('Q19.4', r'no open register entry names where the second source', 'no-second-source-register-entry'),
    ('Q19.4', r'not shown independent and no fl|independent source\(s\) and no flag', 'not-independent-no-flag'),
    ('Q19.4', r'^no tier and no flag', 'no-tier-no-flag'),
    ('Q19.4', r'documented on lead or weak sources alone', 'lead-only-documented'),
    ('Q19.4', r'not shown in the product|no code of the product shows it|no mark code', 'tier-flag-not-shown'),
    ('Q19.5', r'documented on lead or weak sources alone', 'lead-only-documented'),
    ('Q19.5', r'lead-only support not flagged weak', 'lead-not-flagged-weak'),
    ('Q19.6', r'lack their delegated default|fewer than two selectable', 'conflict-defaults-incomplete'),
    ('Q19.6', r'not computable|names no source key|not recorded in any Source Manifest', 'conflict-support-not-computable'),
    ('Q19.7', r'input missing: the claim ledger of Section P', 'section-p-ledger-missing'),
    ('Q19.7', r'have no re-findable span', 'ledger-claims-no-refindable-span'),
    ('Q19.7', r'have no span', 'claim-no-span'),
]

if __name__ == '__main__':
    sys.exit(L.main('Q19', 'Q19: claim ledger', RULES, CAUSES, sys.argv[1:], None, __doc__))
