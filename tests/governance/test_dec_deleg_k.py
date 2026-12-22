"""Checks on DEC-DELEG-K (2026-12-04): the delegated decisions are recorded, the floors and the Q01.3 / Q05 gates are not lowered, the crossed-sabers badge is dropped, the per-date gun table is
in step, and R1h is a train of its own that leaves R1c..R1g on SHELL.json.
Run: python3 -I tests/governance/test_dec_deleg_k.py"""
import json, os, re, subprocess, sys, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
def txt(*p): return open(os.path.join(*p), encoding='utf-8').read()
def run(*a): return subprocess.run([sys.executable, '-I', *a], capture_output=True, text=True, cwd=ROOT)

class Recorded(unittest.TestCase):
    def test_blocks_present_and_marked(self):
        log = txt(G, 'decision_log.md'); dd = txt(G, 'decisions', 'DELEGATED-DECISIONS-2026-11-11.md')
        self.assertIn('## DEC-DELEG-K (2026-12-04)', log)
        blk = log.split('## DEC-DELEG-K (2026-12-04)')[1]
        self.assertIn('there are no owner decisions. you have your orders and you are on auto.', blk)
        for k in ('K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7'):
            self.assertRegex(blk, r'### %s\. ' % k)
            self.assertRegex(blk.split('### %s. ' % k)[1].split('###')[0], 'DELEGATED DECISION')
        self.assertIn('## DEC-DELEG-K (2026-12-04)', dd)
        self.assertNotRegex(blk, r'\bDECIDED\b')
    def test_requests_resolved(self):
        for f in ('q04-floor-holds-owner-decision', 'bt-q03-structures-schedule-and-existence', 'bt-q03-kit-validity-and-vehicles', 'bt-q03-turntable-audit-and-ground',
                  'bt-q14-kit-weapons-table', 'bt-q14-targets-and-per-date-guns'):
            self.assertIn('RESOLVED BY DELEGATION', txt(G, 'horde', 'requests', f + '.md'), f)
        self.assertIn('RESOLVED BY DELEGATION', txt(G, 'conflicts', 'FLOOR-HOLDS.md'))
    def test_state_lists_only_physical_owner_items(self):
        st = txt(G, 'horde', 'STATE.md')
        self.assertNotIn('## Open owner items', st)
        self.assertIn('physically only the owner can do', st.lower())

class Gates(unittest.TestCase):
    def test_q04_floors_unchanged(self):
        R = {r['id']: r for r in json.load(open(os.path.join(BT, 'history', 'arrivals.json'), encoding='utf-8'))['rows']}
        for k, v in {'cs-1c-hood': '1863-07-02T05:30', 'cs-1c-mclaws': '1863-07-02T08:00', 'us-2c-2d': '1863-07-02T06:00', 'cs-cav-hampton': '1863-07-02T19:32'}.items():
            self.assertEqual(R[k]['gate']['earliest'], v, k)
    def test_q013_amendment_adopted_strict(self):
        spec = txt(G, 'gate_results', 'GATE-SPEC.md')
        self.assertNotIn('PROPOSED AMENDMENT', spec)
        self.assertIn('DEC-DELEG-K', spec)
        self.assertNotRegex(txt(ROOT, 'tools', 'bt', 'gates', 'q01_oob.py'), r'PROPOSED AMENDMENT')
        self.assertIn('every other', spec)               # the strict rule's "FAILS every other" shape is still the text
    def test_q05_gate_keeps_the_column_far_end_rule(self):
        src = txt(ROOT, 'tools', 'bt', 'gates', 'q05_speed.py')            # column far end: sqrt(v^2 + (omega r)^2): the gate is not changed to fit the product
        self.assertIn('sqrt(v^2 + (omega r)^2)', src)
        self.assertIn('EG-0980', txt(G, 'decision_log.md').split('## DEC-DELEG-K (2026-12-04)')[1])

class Kit(unittest.TestCase):
    def test_crossed_sabers_dropped_from_every_allowed_list(self):
        K = json.load(open(os.path.join(BT, 'kit', 'kit_specs.json'), encoding='utf-8'))
        def walk(o, path=''):
            if isinstance(o, dict):
                if o.get('item') == 'badge_CAV_crossed_sabers':
                    yield path
                for k, v in o.items(): yield from walk(v, path + '/' + k)
            elif isinstance(o, list):
                for i, v in enumerate(o): yield from walk(v, path + '[%d]' % i)
        hits = [p for p in walk(K) if not p.startswith('/items')]
        self.assertEqual(hits, [], 'the unsourced crossed-sabers badge is still allowed somewhere: %s' % hits[:3])
    def test_kit_tables_in_step(self):
        r = run(os.path.join(ROOT, 'tools', 'bt', 'build_kit_data.py'), '--check'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

class Guns(unittest.TestCase):
    def test_table_in_step_and_complete(self):
        r = run(os.path.join(ROOT, 'tools', 'bt', 'build_guns_by_date.py'), '--check'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        d = json.load(open(os.path.join(BT, 'kit', 'guns_by_date.json'), encoding='utf-8'))['batteries']
        req = ('cs-2c-early-jones cs-2c-res-art-1vaartbn cs-2c-res-art-nelson cs-2c-rodes-carter cs-3c-heth-garnett cs-3c-res-art-pegram us-11c-art-13ny us-11c-art-1nyi us-12c-art-pae us-1c-art-1nyl '
               'us-1c-art-4usb us-2c-art-1rib us-3c-art-4usk us-art-reserve-mcgilvery-pac us-art-reserve-mcgilvery-paf us-11c-art-1ohk us-11c-art-4usg us-1c-art-2me').split()
        self.assertEqual([b for b in req if b not in d], [])
        for b in ('us-11c-art-1ohk', 'us-11c-art-4usg', 'us-1c-art-2me'):
            self.assertIsNone(d[b]['default'], b + ': a conflict battery has no default'); self.assertTrue(d[b]['selectable_lines'])
        for b, row in d.items():                          # every line is a copy of a documented line: it carries evidence ids and a citation
            for ln in row['lines']: self.assertTrue(ln['evidence_ids'], b)

class Train(unittest.TestCase):
    def test_r1h_registered_and_derived(self):
        T = json.load(open(os.path.join(ROOT, 'tools', 't0', 'trains.json'), encoding='utf-8'))
        self.assertEqual(T['train_order'][-2:], ['R1g', 'R1h'])
        r = run(os.path.join(ROOT, 'tools', 't0', 'r1h_sync.py'), '--check'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(ROOT, 'tools', 't0', 'patches', 'SHELL.json')))
        # frozen trains read SHELL.json, R1h reads SHELL@R1h.json
        sys.path.insert(0, os.path.join(ROOT, 'tools', 't0'))
        from t0build import patches
        for t, want in (('R1c', 'SHELL.json'), ('R1g', 'SHELL.json'), ('R1h', 'SHELL@R1h.json')):
            f = patches.load_groups(os.path.join(ROOT, 'tools', 't0', 'patches'), T, t)['SHELL']['files']
            self.assertEqual([os.path.basename(x) for x in f], [want], t)

if __name__ == '__main__':
    unittest.main(verbosity=1)
