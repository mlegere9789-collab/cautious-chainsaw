"""Classifies every non-passing item of the gate record Q02 (provenance completeness) by sub-gate and cause and writes the Q02 section of horde/Q02-Q19-Q23-TRIAGE.md.

    python3 -I tools/bt/q02_triage.py [--snapshot-before | --check]

Deterministic, no clock; see q2x_triage_lib.py. A cause that no rule matches is `unclassified` (the test wants zero)."""
import collections, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import q2x_triage_lib as L

AUDIO = r'data\.audio_'
C = collections.OrderedDict
CAUSES = C([
    ('census-file-in-no-class', dict(kind='product', meaning='A data file the page loads (app/data/timeline-overlay.json) is in no datum class of the registry (Q02.1).',
        action='owed: a class of tools/bt/gates/datum_classes.json for the overlay (its members carry tiers, so an exemption would be void); the file is built by tools/bt/build_timeline_overlay.mjs --check from the register and the timeline corrections')),
    ('no-tier', dict(kind='record', kind_by_class={AUDIO: 'owner', r'data\.site_|data\.casualty_': 'owner'}, meaning='A member states no tier at all.',
        action='audio classes: whether and how a recording or a call carries a tier (and the "modern recording" mark) is the audio-labelling decision DEC-001..005: requests/q02-q19-q23-audio-labelling-owner-decision.md; others: register entry owed')),
    ('tier-statement-unread', dict(kind='owner', meaning='The tier statement of a member ("contested", "computed (not measured)", "estimates", "weak") names none of the four tiers the product reads.',
        action='which of the four tiers such a statement stands for is an owner decision (nothing mapped): requests/q02-q19-q23-tier-statements-owner-decision.md')),
    ('documented-no-source-id', dict(kind='record', meaning='A member is marked documented and names no source id.', action='register entry owed (proposal q02-q19-q23-gaps); daypositions: fixed (report id read as the source id)')),
    ('inferred-no-source-or-reasoning', dict(kind='record', meaning='An inferred member names neither a source id nor reasoning.', action='register entry owed (reasoning is written from the record, never invented)')),
    ('procedural-no-block', dict(kind='record', meaning='A plausible-procedural member has neither a source id nor the procedural block (generator, seed, distribution, documented context, substitute).', action='register entry owed')),
    ('open-gap-no-register-entry', dict(kind='record', meaning='An open gap with no register entry (a gap is a register entry and a visible marker, never a datum).', action='register entry owed (proposal q02-q19-q23-gaps, integrate with register_from_proposed.py)')),
    ('extract-missing', dict(kind='record', meaning='A documented member has no source extract.', action='extract owed from the stored source text; none is written from memory')),
    ('source-unresolved', dict(kind='product', meaning='A source id of a documented member is in no Source Manifest (Q02.3 names it unresolved).', action='ids that the acquisition ledgers hold resolve now (datum_scan.Manifests reads acquired*.json); the rest: manifest entry owed with its record')),
    ('source-none', dict(kind='record', meaning='A documented member has no source at all that is neither lead nor weak.', action='source search owed; register entry')),
    ('source-lead-or-weak', dict(kind='record', meaning='Every source of a documented member is a lead (encyclopedia, forum, blog) or weak.', action='a non-lead source is owed; until then the member may not be documented: register entry, tier owner decision where it must be lowered')),
    ('source-text-not-on-machine', dict(kind='record', meaning='The extract cannot be found again because the source text is not on this machine (NOT-RUN, never a pass). For the Bachelder troop-map labels (445 day-position claims) the source is a map image with no text layer; the labels were read by eye from the scan.',
        action='verification of a printed label against the scan is a visual check, not a text match: the check owed is a recorded second reading of the label crops (terrain/troopmaps/crops_state), not a program')),
    ('extract-not-found', dict(kind='record', meaning='The extract is not found in the stored text at the cited place (source text stored, extract absent).', action='extract or citation to be re-read from the stored text; nothing is rewritten from memory')),
    ('extract-wrong-page', dict(kind='product', meaning='The extract is in the cited report but not on the printed page the member cites.', action='page citation derivable from the Official Records index (printed page of the extract): corrections owed per member in the timeline corrections; a builder with --check is owed')),
    ('extract-too-long', dict(kind='product', meaning='An extract is longer than the 14-word limit.', action='extract to be shortened to a quoted span of at most 14 words from the stored text (timeline_corrections)')),
    ('number-not-in-span', dict(kind='record', meaning='A number of the claim does not stand in its span.', action='claim or span to be re-read from the stored text; no number is changed from memory')),
    ('no-premise-claim-ids', dict(kind='record', meaning='An inferred member\'s reasoning names no documented claim of the ledger.', action='premise claim ids owed from the ledgers')),
    ('no-reasoning', dict(kind='record', meaning='An inferred member has no reasoning.', action='reasoning owed (from the record, not invented)')),
    ('premise-not-documented-claim', dict(kind='record', meaning='A premise claim id does not resolve to a documented claim of the ledgers.', action='the premise to be re-pointed to a documented claim or the member lowered by owner decision')),
    ('no-procedural-block', dict(kind='record', meaning='A plausible-procedural member has no complete procedural block.', action='block owed')),
    ('no-register-id-for-gap', dict(kind='record', meaning='A plausible-procedural member has no register id for its gap.', action='register entry owed')),
    ('register-id-not-open', dict(kind='record', meaning='The register id of a plausible-procedural member is not an open entry.', action='register entry to be reopened or created')),
    ('manifest-fields-missing', dict(kind='record', meaning='A Source Manifest entry lacks date_written, rights or reliability_tier.', action='fields owed from each source\'s own record; a reliability tier is never assigned from memory')),
    ('source-ids-unresolved', dict(kind='record', meaning='Source ids used by a class are in no Source Manifest (free-text citations, URLs, report names).', action='ids found in the acquisition ledgers resolve now; the others need manifest entries made from the source record')),
    ('conflict-value-no-source-key', dict(kind='record', meaning='A conflict value names no source key, has fewer than two values or no recorded alternatives.', action='source keys owed from the conflict records (conflicts_structured.json)')),
    ('lead-only-documented', dict(kind='record', meaning='A member is marked documented and every source is a lead or weak.', action='non-lead source owed or the tier to be lowered by owner decision')),
    ('lead-not-flagged-weak', dict(kind='product', meaning='A member rests on a lead source alone and is not flagged weak.', action='weak_source flag derivable from the source classification: builder owed per class (timeline, structures3d, kit items, objects)')),
    ('kit-no-validity', dict(kind='record', meaning='A kit item has no valid_from and valid_to.', action='dates owed from the kit evidence (kit/evidence is outside this task)')),
    ('state-change-no-schedule', dict(kind='record', meaning='A state change has no state_schedule.', action='schedule owed (structures3d state changes)')),
])
RULES = [
    ('Q02.1', r'in no datum class', 'census-file-in-no-class'),
    ('Q02.2', r'^no tier$', 'no-tier'),
    ('Q02.2', r'names no tier the product reads', 'tier-statement-unread'),
    ('Q02.2', r'documented with no source id', 'documented-no-source-id'),
    ('Q02.2', r'inferred with neither', 'inferred-no-source-or-reasoning'),
    ('Q02.2', r'plausible-procedural with neither', 'procedural-no-block'),
    ('Q02.2', r'open gap with no register entry', 'open-gap-no-register-entry'),
    ('Q02.3', r'=unresolved', 'source-unresolved'),
    ('Q02.3', r'no source extract', 'extract-missing'),
    ('Q02.3', r'sources: none', 'source-none'),
    ('Q02.3', r'=(lead|weak)', 'source-lead-or-weak'),
    ('Q02.3', r'is in \S+ but not on printed page', 'extract-wrong-page'),
    ('Q02.3', r'source text is not on this machine', 'source-text-not-on-machine'),
    ('Q02.3', r'extract is not found in the stored text', 'extract-not-found'),
    ('Q02.3', r'extract is \d+ words', 'extract-too-long'),
    ('Q02.3', r'number\(s\)', 'number-not-in-span'),
    ('Q02.4', r'no premise claim ids', 'no-premise-claim-ids'),
    ('Q02.4', r'^no reasoning', 'no-reasoning'),
    ('Q02.4', r'not documented claims', 'premise-not-documented-claim'),
    ('Q02.5', r'no procedural block', 'no-procedural-block'),
    ('Q02.5', r'no register id for the gap', 'no-register-id-for-gap'),
    ('Q02.5', r'not an open entry', 'register-id-not-open'),
    ('Q02.6', r'lacks? (date_written|rights|reliability_tier)', 'manifest-fields-missing'),
    ('Q02.6', r'in no Source Manifest|source id in no manifest', 'source-ids-unresolved'),
    ('Q02.7', r'no source key|fewer than two|no recorded alternatives', 'conflict-value-no-source-key'),
    ('Q02.8', r'every source is a lead or weak', 'lead-only-documented'),
    ('Q02.8', r'lead source alone and is not flagged weak', 'lead-not-flagged-weak'),
    ('Q02.9', r'without valid_from', 'kit-no-validity'),
    ('Q02.9', r'state change without a state_schedule', 'state-change-no-schedule'),
]


def extra():
    """Q02.6: how many of the unresolved source ids the acquisition ledgers hold (those resolve once datum_scan reads them)."""
    ids = set()
    def walk(o):
        if isinstance(o, dict):
            for k in ('id', 'source_id'):
                if isinstance(o.get(k), str):
                    ids.add(o[k])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for f in sorted(glob.glob(os.path.join(L.GOV, 'library', 'acquired*.json'))):
        walk(L.load(f))
    tot = hit = 0
    per = []
    for f in sorted(glob.glob(os.path.join(L.RES, 'evidence', 'Q02', 'Q026-unresolved-*.jsonl'))):
        rows = [json.loads(x) for x in open(f, encoding='utf-8') if x.strip()]
        h = sum(1 for r in rows if r['source'] in ids)
        tot += len(rows); hit += h
        per.append((os.path.basename(f)[len('Q026-unresolved-'):-6], len(rows), h))
    md = ['### Q02.6: unresolved source ids held by the acquisition ledgers (sidecar classes only: those with more than 20 unresolved ids)', '',
          'Total unresolved ids in the sidecars: %d; of them in `library/acquired*.json`: %d (resolve once `Manifests` reads the ledgers, `lib/datum_scan.py`); not in any ledger: %d (a manifest entry made from the source\'s own record is owed).' % (tot, hit, tot - hit), '',
          '| class | unresolved ids | in an acquisition ledger |', '|---|---|---|'] + ['| %s | %d | %d |' % p for p in per]
    return ({'unresolved_ids': tot, 'in_ledgers': hit}, '\n'.join(md))


if __name__ == '__main__':
    sys.exit(L.main('Q02', 'Q02: provenance completeness', RULES, CAUSES, sys.argv[1:], extra, __doc__))
