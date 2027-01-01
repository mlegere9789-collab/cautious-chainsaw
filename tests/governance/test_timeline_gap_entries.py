"""The 26 register entries EG-TL-<row> filed for the open-gap timeline rows that the product's card could not link (Q23.8 review R2 of 08f1c051).
The product (app/src/data.mjs `loadTimeline`) gives a row `register: EG-TL-<row id>` only when the register index holds that id, so every row whose gap is open
(seed tier or the tier of its row-level correction record) needs that entry, open, with a file, a marking, an owner-decision line, a dated search log, and leads that are
really in the texts. A lead never changes the tier of a row: the timeline files are not read for a tier change here, only compared with the correction records.
Run: python3 -I tests/governance/test_timeline_gap_entries.py"""
import glob, json, os, re, subprocess, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
J = lambda p: json.load(open(os.path.join(G, p), encoding='utf-8'))
REVIEW_LIST = 'T1-018 T1-138 T1-206 T1-207 T1-208 T2-018 T2-022 T2-024 T2-027 T2-031 T2-033 T2-048 T2-053 T2-058 T2-060 T2-064 T2-068 T2-069 T2-072 T2-073 T2-113 T2-121 T2-133 T2-148 T2-176 T2-178'.split()
def _library_holds_the_leads():
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
    import register_timeline_gaps as W
    return all(os.path.isfile(os.path.join(ROOT, l['path'])) for R in W.ROWS.values() for l in R['leads'])


LIBRARY = _library_holds_the_leads()       # DEC-TEST-RED-1: every lead text must be on this machine, not merely a library folder (a partial copy of the gitignored library made these two tests fail on a missing file)       # the held texts (gitignored): the two tests that re-find a quotation need them
PLACEHOLDER = {'', '-', 'none', 'n/a', 'not stated by the shard proposal'}


def open_gap_rows():
    seed = {}
    for l in open(os.path.join(G, 'timeline_seed.jsonl'), encoding='utf-8'):
        r = json.loads(l); seed[r['id']] = r
    corr = {}
    for f in sorted(glob.glob(os.path.join(G, 'timeline_corrections', 'tl-*.jsonl'))):
        for l in open(f, encoding='utf-8'):
            r = json.loads(l); corr[r['id']] = r
    return {i: ((corr.get(i, {}).get('corrected_claim') or {}).get('tier') or seed[i]['tier']) for i in seed}


class TimelineGapEntries(unittest.TestCase):
    def test_every_open_gap_row_has_the_entry_the_card_links(self):
        idx = {e['id']: e for e in J('register_index.json')}
        bad = []
        for row, tier in open_gap_rows().items():
            if tier != 'open gap':
                continue
            e = idx.get('EG-TL-' + row)
            if not e or e['status'] != 'open' or not os.path.isfile(os.path.join(G, 'register', 'EG-TL-%s.md' % row)):
                bad.append(row)
        self.assertEqual(bad, [], 'open-gap rows with no open EG-TL entry and file: %s' % bad)

    def test_the_26_entries_are_complete_and_marked(self):
        idx = {e['id']: e for e in J('register_index.json')}
        for row in REVIEW_LIST:
            e = idx['EG-TL-' + row]
            for k in ('title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'marking', 'owner_q', 'status'):
                v = e.get(k)
                self.assertTrue(v and str(v).strip().lower() not in PLACEHOLDER, '%s %s' % (row, k))
            self.assertEqual(e['status'], 'open')
            self.assertIn(e['tier'], ('inferred', 'plausible-procedural'), row)          # never documented: the row is a gap
            self.assertEqual(e['rows'], [row])
            self.assertIn('Search made 2026-12-20', e['searched'], row)
            self.assertIn('Result of the filing:', e['searched'], row)
            self.assertIn('Open the evidence-gap entry', e['marking'], row)             # the button the card shows
            with open(os.path.join(G, 'register', 'EG-TL-%s.md' % row), encoding='utf-8') as fh:
                md = fh.read()
            self.assertIn('| Status | open |', md)
            self.assertEqual(len([l for l in md.splitlines() if l.startswith('| ')]) - 1, 17, row)   # the 17 fields of the seed layout (header row excluded)

    def test_every_entry_has_a_dated_search_log_in_the_format_of_gate_spec_1_4(self):
        for row in REVIEW_LIST:
            rows = json.load(open(os.path.join(G, 'register', 'search_logs', 'EG-TL-%s.json' % row), encoding='utf-8'))
            self.assertTrue(rows, row)
            for r in rows:
                self.assertTrue(r['source_id'] and r['locator'] and r['date_searched'] == '2026-12-20', row)
                self.assertIn(r['result'], ('found', 'negative', 'unreachable'), row)
                self.assertTrue(r['note'], row)

    @unittest.skipUnless(LIBRARY, 'the held texts of the leads are not all on this machine (tmp/library is gitignored)')
    def test_every_lead_quotation_is_in_its_text(self):
        import register_timeline_gaps as W
        n = 0
        for row, R in W.ROWS.items():
            for l in R['leads']:
                W.lead_check(l)            # raises SystemExit when the quotation is not in the file
                n += 1
        self.assertGreaterEqual(n, 30)

    @unittest.skipUnless(LIBRARY, 'the held texts of the leads are not all on this machine (tmp/library is gitignored)')
    def test_the_writer_is_idempotent_and_leaves_every_other_entry_alone(self):
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'register_timeline_gaps.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # the writer replaces only entries whose id is EG-TL-<one of the 26 rows>
        import register_timeline_gaps_data as D
        self.assertEqual(sorted(D.ROW_ORDER), sorted(REVIEW_LIST))

    def test_a_lead_does_not_change_a_row(self):
        # the verification lane owns the tier: the correction records of the 26 rows still say open gap
        tiers = open_gap_rows()
        for row in REVIEW_LIST:
            self.assertEqual(tiers[row], 'open gap', row)


if __name__ == '__main__':
    unittest.main(verbosity=2)
