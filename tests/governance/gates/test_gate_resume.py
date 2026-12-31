"""tools/horde/gate_resume.py: the resumable driver of the chunked gates Q05 and Q04 (the container restarts every ~10 minutes).

    python3 -m unittest discover -s tests/governance/gates -p 'test_gate_resume.py' -v

What is proved here (no node child, no gate is run): finished chunks are skipped on relaunch; a torn or foreign chunk file is redone; the lock refuses a live second copy and
takes over a stale one (dead pid, other boot); the merged dump handed to the gate is the one q456_chunks.merge gives; a changed tree is a different cache folder.
What is NOT proved here: that the node scan per chunk or the unmodified gate gives the same verdict (see the driver's report)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'horde'))
import gate_resume as G  # noqa: E402
from q456_chunks import merge  # noqa: E402


def fake_dump(i, n, scenarios=('delegated', 'a', 'b', 'c')):
    mine = [s for k, s in enumerate(scenarios) if k % n == i]
    return {'scenarios': list(scenarios), 'behaviours': {'u1': {'h%d' % i: {'scanned_in': mine[0] if mine else None}}}, 'inputs_read': ['f%d' % i],
            'scans': [{'scenario': s, 'scanned_units': 1} for s in mine],
            'scenario_set': {'complete': False, 'chunk': {'i': i, 'n': n, 'complete_if_all': True}}}


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def test_atomic_write_and_load_chunk(self):
        p = os.path.join(self.d, 'c.json')
        G.atomic_write_json(p, fake_dump(1, 3))
        self.assertFalse(os.path.exists(p + '.part'))
        self.assertIsNotNone(G.load_chunk(p, 1, 3))
        self.assertIsNone(G.load_chunk(p, 0, 3), 'a chunk of another index is not reused')
        self.assertIsNone(G.load_chunk(p, 1, 4), 'a chunk of another n is not reused')
        with open(p, 'w') as f:
            f.write('{"scenario_set": {"chu')                  # torn write
        self.assertIsNone(G.load_chunk(p, 1, 3))
        self.assertIsNone(G.load_chunk(os.path.join(self.d, 'absent.json'), 0, 3))

    def test_lock(self):
        lk = os.path.join(self.d, 'x.lock')
        self.assertTrue(G.acquire(lk))
        self.assertFalse(G.acquire(lk), 'a live holder (this process, same boot) refuses a second copy')
        with open(lk, 'w') as f:
            json.dump({'pid': os.getpid(), 'boot': 'another-boot'}, f)
        self.assertTrue(G.acquire(lk), 'a lock of an earlier boot is stale')
        with open(lk, 'w') as f:
            json.dump({'pid': 2 ** 22 + 12345, 'boot': G.boot_id()}, f)
        self.assertTrue(G.acquire(lk), 'a lock of a dead pid is stale')
        with open(lk, 'w') as f:
            f.write('not json')
        self.assertTrue(G.acquire(lk), 'an unreadable lock is stale')

    def test_pid_of_another_program_is_not_ours(self):
        p = subprocess.Popen(['sleep', '5'])
        try:
            self.assertFalse(G.pid_alive(p.pid), 'a live pid whose command line is not the driver')
        finally:
            p.kill()
            p.wait()

    def test_main_skips_finished_chunks_and_merges(self):
        n = 3
        calls = []
        ran = []
        real_run = subprocess.run

        def fake_sub(cmd, **kw):
            if cmd and cmd[0] == sys.executable and '--dump' in cmd:
                ran.append(cmd)
                return subprocess.CompletedProcess(cmd, 0)
            return real_run(cmd, **kw)

        argv = ['q05', '--chunks', str(n), '--cache', self.d, '--out', os.path.join(self.d, 'out')]
        with mock.patch.object(G.subprocess, 'run', fake_sub):
            # launch 1: chunk 0 done, chunk 1 killed

            def flaky(env, mjs, i, n_, out, heap, timeout, ckpt=None):
                calls.append(i)
                if len(calls) == 2:
                    raise RuntimeError('killed')
                d = fake_dump(i, n_)
                G.atomic_write_json(out, d)
                return d
            with mock.patch.object(G, 'run_chunk', flaky):
                self.assertEqual(G.main(argv), 4)
            self.assertEqual(calls, [0, 1])
            self.assertFalse(ran, 'the gate is not run on a partial set')
            self.assertFalse(os.path.exists(os.path.join(self.d, 'q05.lock')), 'the lock is released on failure')
            # launch 2 (relaunch): chunk 0 is reused, 1 and 2 are run
            calls.clear()

            def healthy(env, mjs, i, n_, out, heap, timeout, ckpt=None):
                calls.append(i)
                d = fake_dump(i, n_)
                G.atomic_write_json(out, d)
                return d
            with mock.patch.object(G, 'run_chunk', healthy):
                self.assertEqual(G.main(argv), 0)
            self.assertEqual(calls, [1, 2])
            self.assertEqual(len(ran), 1)
            self.assertIn('q05_speed.py', ran[0][1])
            mpath = ran[0][ran[0].index('--dump') + 1]
            with open(mpath) as f:
                merged = json.load(f)
            ref = merge([fake_dump(i, n) for i in range(n)])
            self.assertEqual(merged, ref, 'what the gate is fed is what q456_chunks.merge gives')
            # launch 3: everything finished is reused, no node child at all
            calls.clear()
            with mock.patch.object(G, 'run_chunk', side_effect=AssertionError('a finished chunk was run again')):
                self.assertEqual(G.main(argv), 0)
            self.assertEqual(calls, [])
            self.assertEqual(len(ran), 1, 'a finished gate is not judged again by a watchdog relaunch')

    def test_running_copy_refuses(self):
        argv = ['q04', '--chunks', '2', '--cache', self.d]
        os.makedirs(self.d, exist_ok=True)
        self.assertTrue(G.acquire(os.path.join(self.d, 'q04.lock')))
        with mock.patch.object(G, 'run_chunk', side_effect=AssertionError('must not run')):
            self.assertEqual(G.main(argv), 0)

    def test_tree_key_changes_with_tree(self):
        k1 = G.tree_key()
        with mock.patch.object(G, '_git', side_effect=lambda *a: 'different'):
            self.assertNotEqual(k1, G.tree_key())

    def test_run_chunk_sets_the_checkpoint_folder_for_the_node_scan_and_no_ckpt_clears_it(self):
        seen = []

        def fake_run_node(env, script, args, timeout=0):
            seen.append(os.environ.get('BT_GATES_CKPT_DIR'))
            out = args[args.index('--out') + 1]
            with open(out, 'w') as f:
                json.dump(fake_dump(0, 2), f)
            return 0, '', ''
        import pq_common
        with mock.patch.object(pq_common, 'run_node', fake_run_node), mock.patch.dict(os.environ, {}, clear=False):
            ck = os.path.join(self.d, 'scan-ckpt')
            G.run_chunk(None, 'q05_speed.mjs', 0, 2, os.path.join(self.d, 'c0.json'), 2500, 60, ck)
            G.run_chunk(None, 'q05_speed.mjs', 0, 2, os.path.join(self.d, 'c1.json'), 2500, 60, None)
        self.assertEqual(seen, [ck, None])
        self.assertTrue(os.path.isdir(ck))


if __name__ == '__main__':
    unittest.main()
