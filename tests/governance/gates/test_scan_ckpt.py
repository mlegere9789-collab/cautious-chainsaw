"""The opt-in checkpoint inside the node scans of Q05 (driveScans in q456_lib.mjs) and Q04 (the loop in q04_arrival.mjs), DEC-GATE-RESUME-2.

    python3 -m unittest discover -s tests/governance/gates -p 'test_scan_ckpt.py' -v

Real node children on the real product, on a SMALL subset: 3 units of the army headquarters group, coarse grid, scenarios delegated, pdf, earliest, latest, range (4 real scans, 1 skipped), heap 2500 MB.
For each of Q05 and Q04 the final dumps of
  (a) no checkpoint (BT_GATES_CKPT_DIR unset: the default code path),
  (b) a checkpoint written and the run finished in one go,
  (c) a run SIGKILLed right after its 2nd checkpoint write (what a VM restart does) and relaunched with the same arguments (it must say it resumed, and must scan fewer scenarios than (a)),
must be identical after the timing fields (`ms`, the only clock in the dump) are removed. Negative controls: a checkpoint of another run (other arguments, or a foreign `key` stored in a file
placed under this run's name, with a poisoned record) is not loaded and the dump equals (a); a torn `.part` file and a garbage checkpoint are ignored.
What is NOT proved here: equivalence on the full S* scan (that takes hours); a kill inside a write (the rename is atomic, the unit test of that is the foreign/garbage file case)."""
import glob
import json
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
GATES = os.path.join(ROOT, 'tools', 'bt', 'gates')
UNITS = 'us-aop-hq-oneida-cav,us-aop-hq-signal,us-aop-hq-pacav-price'
ONLY = 'delegated,pdf,earliest,latest,range'


def node(script, out, ckdir=None, kill_after=None, units=UNITS, extra=()):
    e = dict(os.environ)
    for k in ('NODE_USE_ENV_PROXY', 'HTTPS_PROXY', 'HTTP_PROXY', 'https_proxy', 'http_proxy'):
        e.pop(k, None)
    e['BT_GATES_NO_NETWORK'] = '1'
    e['NODE_OPTIONS'] = '--max-old-space-size=2500'
    for k in ('BT_GATES_CKPT_DIR', 'BT_GATES_CKPT_SECS', 'BT_GATES_CKPT_TEST_KILL_AFTER'):
        e.pop(k, None)
    if ckdir:
        e['BT_GATES_CKPT_DIR'] = ckdir
        e['BT_GATES_CKPT_SECS'] = '0'
    if kill_after:
        e['BT_GATES_CKPT_TEST_KILL_AFTER'] = str(kill_after)
    p = subprocess.run(['node', os.path.join(GATES, script), '--out', out, '--scenarios', 'S*', '--grid', 'coarse', '--only', ONLY, '--units', units, *extra],
                       capture_output=True, text=True, timeout=600, cwd=ROOT, env=e)
    return p.returncode, p.stderr


def normal(path):
    """The dump with the clock removed (`ms` in scans), as the exact JSON text, so that key order and number text count."""
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    for s in d['scans']:
        s.pop('ms', None)
    return json.dumps(d)


class Base:
    SCRIPT = None

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='scan-ckpt-')
        rc, err = node(cls.SCRIPT, os.path.join(cls.tmp, 'a.json'))
        assert rc == 0, err[-1500:]
        cls.a = normal(os.path.join(cls.tmp, 'a.json'))
        cls.n_scans_a = len(json.loads(cls.a)['scans'])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @staticmethod
    def load(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)

    def fresh(self, name):
        d = os.path.join(self.tmp, name)
        shutil.rmtree(d, ignore_errors=True)
        return d

    def test_a_default_path_writes_no_checkpoint_and_the_dump_has_every_scan(self):
        a = json.loads(self.a)
        self.assertEqual([s['scenario'] for s in a['scans']], ONLY.split(','))
        self.assertGreaterEqual(sum(1 for s in a['scans'] if s['scanned_units']), 3, 'the subset must hold several real scans or the kill test proves nothing')

    def test_b_checkpointed_in_one_go_equals_uncheckpointed(self):
        ck = self.fresh('ck-b')
        rc, err = node(self.SCRIPT, os.path.join(self.tmp, 'b.json'), ckdir=ck)
        self.assertEqual(rc, 0, err[-1500:])
        self.assertEqual(len(glob.glob(os.path.join(ck, 'ckpt-*.json'))), 1)
        self.assertFalse(glob.glob(os.path.join(ck, '*.part')), 'no half-written file is left')
        self.assertEqual(normal(os.path.join(self.tmp, 'b.json')), self.a)

    def test_c_killed_mid_way_and_resumed_equals_uncheckpointed(self):
        ck = self.fresh('ck-c')
        out = os.path.join(self.tmp, 'c.json')
        if os.path.exists(out):
            os.unlink(out)
        rc, err = node(self.SCRIPT, out, ckdir=ck, kill_after=2)
        self.assertEqual(rc, -9, 'the first run must have been SIGKILLed after its 2nd checkpoint: rc=%s %s' % (rc, err[-500:]))
        self.assertFalse(os.path.exists(out), 'a killed run writes no dump')
        f = glob.glob(os.path.join(ck, 'ckpt-*.json'))
        self.assertEqual(len(f), 1)
        with open(f[0]) as fh:
            mid = json.load(fh)
        self.assertEqual(mid['si'], 1)
        self.assertLess(len(mid['scans']), self.n_scans_a, 'the checkpoint is from the middle of the scan')
        rc, err = node(self.SCRIPT, out, ckdir=ck)
        self.assertEqual(rc, 0, err[-1500:])
        self.assertIn('resuming after scenario index 1', err)
        self.assertEqual(normal(out), self.a)

    def test_d_finished_checkpoint_relaunched_gives_the_same_dump_again(self):
        ck = self.fresh('ck-d')
        node(self.SCRIPT, os.path.join(self.tmp, 'd1.json'), ckdir=ck)
        rc, err = node(self.SCRIPT, os.path.join(self.tmp, 'd2.json'), ckdir=ck)
        self.assertEqual(rc, 0, err[-1500:])
        self.assertIn('resuming', err)
        self.assertEqual(normal(os.path.join(self.tmp, 'd2.json')), self.a)

    def test_e_negative_control_a_foreign_checkpoint_is_rejected(self):
        ck = self.fresh('ck-e')
        # a checkpoint of ANOTHER run (one unit only), then moved under the file name this run will look for, with a poisoned record
        rc, err = node(self.SCRIPT, os.path.join(self.tmp, 'e0.json'), ckdir=ck, units='us-aop-hq-signal')
        self.assertEqual(rc, 0, err[-800:])
        foreign = glob.glob(os.path.join(ck, 'ckpt-*.json'))[0]
        rc, err = node(self.SCRIPT, os.path.join(self.tmp, 'e1.json'), ckdir=ck)          # this run's own checkpoint: learn its file name
        self.assertEqual(rc, 0, err[-800:])
        names = [p for p in glob.glob(os.path.join(ck, 'ckpt-*.json')) if p != foreign]
        self.assertEqual(len(names), 1, 'another run has another checkpoint file name')
        mine = names[0]
        with open(foreign) as fh:
            d = json.load(fh)
        self.assertNotEqual(d['key'], self.load(mine)['key'])
        d['records'] = {'poison-unit': {'x': {'poison': True}}}
        with open(mine, 'w') as fh:
            json.dump(d, fh)                                                                 # foreign key under this run's name
        rc, err = node(self.SCRIPT, os.path.join(self.tmp, 'e2.json'), ckdir=ck)
        self.assertEqual(rc, 0, err[-800:])
        self.assertIn('is not for this run: ignored', err)
        self.assertNotIn('poison', json.dumps(self.load(os.path.join(self.tmp, 'e2.json'))))
        self.assertEqual(normal(os.path.join(self.tmp, 'e2.json')), self.a)

    def test_f_garbage_and_torn_files_are_ignored(self):
        ck = self.fresh('ck-f')
        rc, err = node(self.SCRIPT, os.path.join(self.tmp, 'f0.json'), ckdir=ck)
        mine = glob.glob(os.path.join(ck, 'ckpt-*.json'))[0]
        with open(mine, 'w') as fh:
            fh.write('{"schema": "bt-scan-ckpt/1", "key": "x", "scans": [')              # a truncated file
        with open(mine + '.part', 'w') as fh:
            fh.write('torn')
        rc, err = node(self.SCRIPT, os.path.join(self.tmp, 'f1.json'), ckdir=ck)
        self.assertEqual(rc, 0, err[-800:])
        self.assertEqual(normal(os.path.join(self.tmp, 'f1.json')), self.a)


class Q05(Base, unittest.TestCase):
    SCRIPT = 'q05_speed.mjs'


class Q04(Base, unittest.TestCase):
    SCRIPT = 'q04_arrival.mjs'


if __name__ == '__main__':
    unittest.main()
