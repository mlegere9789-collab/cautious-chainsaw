"""Proposes register entries for the record-gap causes of the Q02, Q19 and Q23 triage (tools/bt/q02_triage.py, q19_triage.py, q23_triage.py) that no open entry covers by its own words.

    python3 -I tools/bt/propose_q2x_gaps.py

Output: GOVERNANCE/register/proposed/q02-q19-q23-triage/q2x-<family>.md, the shape of the other proposals (integrate with register_from_proposed.py then link_subreqs.py; check git status and pgrep first,
another agent may be integrating). One entry per family of causes (not per member): classes and member counts are copied from the gate records and their sidecars, nothing is stated that the
record does not hold. A search log is NOT written here: none was made, so each entry says `search log owed` (GATE-SPEC 1.4) and the gate keeps the items open. Rewrites its own files only."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import q2x_triage_lib as L
import q02_triage as A, q19_triage as B, q23_triage as C
from propose_q456_gaps import SEARCH_OWED

OUT = os.path.join(L.GOV, 'register', 'proposed', 'q02-q19-q23-triage')
MODS = {'Q02': A, 'Q19': B, 'Q23': C}

# family -> (title, category, causes {gate: [cause ids]}, why, closed-by, owner question, requirement ids, marking)
FAMILIES = [
    ('member-fields-missing', 'Provenance fields missing on members of visible data classes (source id, reasoning, procedural block, tier)', 'evidence missing (field not recorded)',
     {'Q02': ['documented-no-source-id', 'inferred-no-source-or-reasoning', 'procedural-no-block', 'no-tier']},
     'The member states a tier but not what the tier needs (a source id for documented, a source or reasoning for inferred, the procedural block for plausible-procedural), or states none. The repository holds the data but not the record that would fill the field; nothing is filled from memory.',
     'Per class: read the member\'s own record (builder inputs, ledgers) for the source or reasoning; where none exists, lower nothing silently: the member stays marked by this entry until a source, reasoning or block is written, or the owner decides the tier.',
     'Whether a member that cannot be sourced is kept at its tier or lowered (Law cl.6).', ['R03', 'R18'],
     'The tier mark of the member shows this id on its card.'),
    ('open-gaps-without-register-entry', 'Open gaps carried by data or units with no register entry of their own', 'open gap (data member marked open gap)',
     {'Q02': ['open-gap-no-register-entry'], 'Q23': ['open-gaps-no-usable-register-entry']},
     'A member is marked `open gap` (nothing known is drawn or stated) but no register entry names it, so the visible marker and the register do not match (Law cl.7: a concealed gap is a violation).',
     'One register entry per gap or per family of identical gaps, written from the unit or datum record (what the record lacks, what was searched), then linked from the member (`register` field) by its builder.',
     'None (the gap is owed as an entry, not a decision).', ['R03', 'R17'],
     'The gap marker of the member shows the entry id.'),
    ('extracts-and-spans', 'Documented members and ledger claims with no usable extract or span in the stored text', 'evidence missing (extract, span or page)',
     {'Q02': ['extract-missing', 'extract-not-found', 'extract-wrong-page', 'extract-too-long', 'number-not-in-span'], 'Q19': ['claim-no-span', 'ledger-claims-no-refindable-span']},
     'A documented member needs an extract of at most 14 words found again in the stored text at the cited report and page, and a ledger claim needs a span (a quote with a report or source). Where the extract is absent, too long, not on the cited page or lacks a number of the claim, the tier `documented` is not shown by the record.',
     'Read the stored text at the cited place, write the extract and page from it (the Official Records index gives the printed page); a number is never changed from memory; where the text is not on this machine the item stays NOT-RUN.',
     'Whether members whose extract cannot be found are lowered to inferred (Law cl.6).', ['R03'],
     'Members without an extract show tier inferred until the extract exists.'),
    ('lead-only-and-sourceless-documented', 'Documented members that rest on lead or weak sources alone, or on none', 'evidence missing (non-lead source)',
     {'Q02': ['source-none', 'source-lead-or-weak', 'lead-only-documented'], 'Q19': ['lead-only-documented']},
     'Nothing is "documented" without a non-lead source that supports exactly that claim (Law cl.4); these members name only encyclopedia, forum, blog, auction or weak sources, or no source at all.',
     'A primary or accepted secondary source per member (artillery batteries, cavalry formations, weapons, hospitals, fires): search the library texts first; until one is read the member keeps this entry and the weak flag.',
     'Whether such members are lowered to inferred meanwhile (Law cl.6).', ['R03'],
     'The weak-source flag and this id show on the card.'),
    ('inference-premises-and-procedural-blocks', 'Inferred and plausible-procedural members without premises, reasoning or procedural block', 'evidence missing (reasoning not recorded)',
     {'Q02': ['no-premise-claim-ids', 'no-reasoning', 'premise-not-documented-claim', 'no-procedural-block', 'no-register-id-for-gap', 'register-id-not-open']},
     'An inferred member needs reasoning and premise claim ids that resolve to documented claims; a plausible-procedural member needs generator, seed, distribution, documented context, substitute and an open register id. The classes (structures3d, events, strengths, artillery train, vegetation, audio) carry the tier without the block.',
     'The block is written from the builder that generates the member (its generator and seed are known to the builder); premise claim ids are taken from the ledger claims the builder used.',
     'None.', ['R03', 'R17'],
     'The tier mark shows plausible-procedural and the entry id.'),
    ('source-manifest-entries', 'Source ids with no Source Manifest entry, and manifest entries without date, rights or reliability tier', 'evidence missing (manifest records)',
     {'Q02': ['source-unresolved', 'source-ids-unresolved', 'manifest-fields-missing']},
     'A source id used by a datum resolves in no Source Manifest (free-text citations, URLs, report names, short keys), and the manifest entries that exist lack date_written, rights or reliability_tier.',
     'Each id is given an entry made from the source\'s own record (date written, rights, tier read from the work, never assigned from memory); ids that the acquisition ledgers hold already resolve.',
     'The reliability tier scale for sources (who assigns it).', ['R03'],
     'The source panel shows "manifest entry owed" for such ids.'),
    ('conflict-source-keys', 'Conflict values without source keys, and conflicts C-046 and C-047 with fewer than two selectable values', 'source conflict (record incomplete)',
     {'Q02': ['conflict-value-no-source-key'], 'Q19': ['conflict-defaults-incomplete', 'conflict-support-not-computable']},
     'The values of 44 conflicts name no source key (times such as 05:30, noon), so the support of each value cannot be computed, and C-046/C-047 have fewer than two selectable values. The default view of every conflict stays PENDING OWNER.',
     'Source keys from conflicts_structured.json\'s own dossiers; the two missing values from the conflict records of C-046 and C-047.',
     'The default view of each conflict (PENDING OWNER; unchanged).', ['R03', 'R22'],
     'Each selectable value shows its sources; the conflict shows "default pending owner".'),
    ('validity-and-state-schedules', 'Kit items without valid_from / valid_to and state changes without a state_schedule', 'evidence missing (validity dates and schedules)',
     {'Q02': ['kit-no-validity', 'state-change-no-schedule']},
     'A kit item needs the dates between which it is valid, a state change of a structure needs a state_schedule; the data carries neither for these members.',
     'Dates and schedules from the sourced window of each item (kit evidence; structures schedule), never from memory.',
     'None.', ['R03', 'R13'],
     'The member shows its validity window or "window not recorded".'),
    ('independence-and-second-source', 'Two or more sources with no recorded independence, and no named second source or flag', 'evidence missing (independence not recorded)',
     {'Q19': ['independence-not-recorded', 'no-second-source-register-entry', 'not-independent-no-flag', 'no-tier-no-flag']},
     'Q19 asks every visible datum for two independent sources or a flag with an open register entry naming where the second source would come from. The Source Manifest records no independence relation (independent_of / derived_from) for any of its entries, so independence is "not recorded", never assumed.',
     'Independence is recorded per source from the sources\' own records (what each one copies from); a datum that has one source keeps the single-source flag and an entry naming the second source to look for.',
     'None.', ['R03'],
     'The single-source flag is shown on the card with this id.'),
    ('register-marking', 'Non-documented register entries with no product marking', 'product marking missing in the register',
     {'Q23': ['register-entries-no-marking']},
     'Every non-documented register entry must say how the product marks it (Q23.7).',
     'Fill the Product marking field of each entry from its own tier and description.',
     'None.', ['R03', 'R17'],
     'The entry itself.'),
]


def entry(fid, title, cat, desc, why, closed, ownerq, reqs, marking, res):
    eid = 'q2x-' + fid
    return {'id': eid, 'title': title, 'rows': [('ID', eid), ('Requirement IDs', ', '.join(reqs)), ('Category', cat), ('Description', desc), ('Why literal 100% is not possible or blocked', why),
            ('Evidence searched', SEARCH_OWED + ' The gate records list the members: ' + res), ('Autonomous substitute applied', 'The members stay in their tier with the gate item open; nothing was filled in.'),
            ('Strongest evidence-based reconstruction', 'None beyond what each class\'s own builder records; see the gate records.'), ('Confidence tier', 'plausible-procedural'), ('Competing values', '-'), ('Product marking', marking),
            ('How it would be closed', closed), ('Owner decision requested', ownerq), ('Status', 'open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed')]}


def build():
    out = []
    for fid, title, cat, causes, why, closed, ownerq, reqs, marking in FAMILIES:
        per = {}
        runs = []
        for g, cs in causes.items():
            res = L.load(os.path.join(L.RES, g + '.json'))
            runs.append(res['run_id'])
            for it in res['items']:
                if it['result'] not in L.BAD:
                    continue
                for c, n in L.item_causes(MODS[g].RULES, it).items():
                    if c in cs and L.kind_of(MODS[g].CAUSES, c, it['id']) != 'owner':
                        k = (g, it['id'].split('/')[-1])
                        per[k] = per.get(k, 0) + (n or 0)
        if not per:
            continue
        tot = sum(per.values())
        lst = '; '.join('%s %s (%d)' % (g, cl, n) for (g, cl), n in sorted(per.items())[:80]) + (' (and %d more)' % (len(per) - 80) if len(per) > 80 else '')
        desc = '%d member(s) in %d gate item(s) of the records %s, by cause %s. Items (gate class, members): %s.' % (tot, len(per), ', '.join(runs), ', '.join(sorted({c for g, cs in causes.items() for c in cs})), lst)
        out.append(entry(fid, title, cat, desc, why, closed, ownerq, reqs, marking, 'gate_results/%s.json and their sidecars (run ids above).' % '.json, '.join(sorted(causes))))
    return out


def main(argv=None):
    es = build()
    os.makedirs(OUT, exist_ok=True)
    for fn in os.listdir(OUT):
        if fn.startswith('q2x-') and fn.endswith('.md'):
            os.remove(os.path.join(OUT, fn))
    for e in es:
        with open(os.path.join(OUT, e['id'] + '.md'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + ''.join('| %s | %s |\n' % (k, str(v).replace('|', '/')) for k, v in e['rows']))
    print('q2x proposals written:', len(es))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
