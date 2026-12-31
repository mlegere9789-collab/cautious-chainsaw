#!/usr/bin/env python3
"""Resumable driver for the long chunked gates Q05 (q05_speed) and dense Q04 (q04_arrival).

Why: the container restarts about every 10 minutes and kills every process, so one node child per chunk of a 4-chunk scan (12-20 h in all) never ends.
What: this driver runs the SAME node chunk scan the gate runs itself (`node q0N_*.mjs --out F --scenarios S* --grid dense --chunk i/n`, started with
oobgates_common.run_node so heap and proxy handling are the gate's own), but as n small chunks. Every finished chunk dump is written atomically
(`.part` file, fsync, os.replace) to a cache folder keyed by (gate, tree key, n); a relaunch skips the finished chunks. When all n are present they
are merged with q456_chunks.merge (the gate's own merge) and the merged dump is handed to the UNMODIFIED gate runner (`q0N_*.py --dump MERGED --out DIR`).

Nothing of the gate is changed: no threshold, no scan logic, no merge logic. The only new thing is WHEN the chunk children run and WHERE their dumps live.

Tree key: sha256 of HEAD^{tree}, `git diff HEAD` and the names of untracked files (outside tmp/); a changed tree starts a fresh cache folder, so a chunk made
on other code is never reused. Contents of untracked files are not hashed (only their names): commit or remove them before a run you want to trust.

Usage:
  python3 tools/horde/gate_resume.py q05 --chunks N [--out DIR] [--heap-mb 2500] [--cache DIR] [--chunk-timeout-min 30]
  python3 tools/horde/gate_resume.py q04 --chunks N ...
  --no-ckpt      do not set BT_GATES_CKPT_DIR (default: set to <cache folder>/scan-ckpt, so a chunk killed by a VM restart resumes inside its scan; the node side keys every checkpoint by inputs, args and chunk)
  --status       print the progress and exit (no lock, no work)
Idempotent relaunch (safe while a copy runs: the lock refuses the second one with exit 0 'already running'):
  cd /home/user/wt-resume && python3 tools/horde/gate_resume.py q05 --chunks N && python3 tools/horde/gate_resume.py q04 --chunks N
Exit codes: 0 done (gate verdict printed, its own exit code in the output) or already running; 1 gate FAIL; 2 gate INCOMPLETE; 3 runner error; 4 not finished (killed/timeout).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
GATES = os.path.join(ROOT, 'tools', 'bt', 'gates')
sys.path.insert(0, GATES)
sys.path.insert(0, os.path.join(GATES, 'lib'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))

GATE_FILES = {'q05': ('q05_speed.mjs', 'q05_speed.py'), 'q04': ('q04_arrival.mjs', 'q04_arrival.py')}
EXTRA = ['--scenarios', 'S*', '--grid', 'dense']          # exactly what q05_speed.py / q04_arrival.py pass to layer_dump for their default (dense, S*) run


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def _git(*args):
    return subprocess.run(['git', '-C', ROOT, *args], capture_output=True, text=True).stdout


def tree_key():
    h = hashlib.sha256()
    h.update(_git('rev-parse', 'HEAD^{tree}').encode())
    h.update(_git('diff', 'HEAD').encode())
    h.update('\n'.join(sorted(l for l in _git('ls-files', '--others', '--exclude-standard').splitlines() if not l.startswith('tmp/'))).encode())
    return h.hexdigest()[:16]


def boot_id():
    try:
        with open('/proc/sys/kernel/random/boot_id') as f:
            return f.read().strip()
    except OSError:
        return ''


def pid_alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        with open('/proc/%d/cmdline' % pid, 'rb') as f:
            return b'gate_resume' in f.read()          # a recycled pid of another program is not our run
    except OSError:
        return False


def acquire(lock):
    """True when we hold the lock; False when a live copy of this driver holds it. A lock of a dead pid or of another boot is stale and is taken over."""
    mine = json.dumps({'pid': os.getpid(), 'boot': boot_id(), 'since': time.time()})
    for _ in range(3):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, mine.encode())
            os.close(fd)
            return True
        except FileExistsError:
            try:
                with open(lock) as f:
                    cur = json.load(f)
            except (OSError, ValueError):
                cur = {}
            if cur.get('boot') == boot_id() and cur.get('pid') and pid_alive(cur['pid']):
                return False
            try:
                os.unlink(lock)                      # stale
            except FileNotFoundError:
                pass
    return False


def atomic_write_json(path, obj):
    part = path + '.part'
    with open(part, 'w', encoding='utf-8') as f:
        json.dump(obj, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(part, path)
    d = os.open(os.path.dirname(path), os.O_RDONLY)
    try:
        os.fsync(d)
    finally:
        os.close(d)


def load_chunk(path, i, n):
    """The chunk dump when the file is complete, parseable and is chunk i of n; else None (it is then redone)."""
    try:
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        c = d['scenario_set']['chunk']
        return d if (c['i'], c['n']) == (i, n) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def run_chunk(env, mjs, i, n, out, heap_mb, timeout_s, ckpt_dir=None):
    from pq_common import run_node
    part = out + '.node.tmp'
    if os.path.exists(part):
        os.unlink(part)
    os.environ.setdefault('BT_GATES_NODE_HEAP_MB', str(heap_mb))
    if ckpt_dir:                                       # opt-in checkpoint inside the node scan (DEC-GATE-RESUME-2): a relaunched chunk resumes after its last finished scenario
        os.makedirs(ckpt_dir, exist_ok=True)
        os.environ['BT_GATES_CKPT_DIR'] = ckpt_dir
    else:
        os.environ.pop('BT_GATES_CKPT_DIR', None)
    rc, so, se = run_node(env, os.path.join(GATES, mjs), ['--out', part] + EXTRA + ['--chunk', '%d/%d' % (i, n)], timeout=timeout_s)
    if rc != 0:
        raise RuntimeError('%s chunk %d/%d exited %d: %s' % (mjs, i, n, rc, (se or so)[-800:]))
    with open(part, encoding='utf-8') as f:
        d = json.load(f)                               # parse check before it is published
    os.replace(part, out)
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('gate', choices=sorted(GATE_FILES))
    ap.add_argument('--chunks', type=int, required=True, help='n of --chunk i/n (scenarios with index %% n == i per chunk)')
    ap.add_argument('--out', default=None, help='folder for Qnn.json (default: GOVERNANCE/gate_results, as the gate)')
    ap.add_argument('--cache', default=os.path.join(ROOT, 'tmp', 'gate-resume'))
    ap.add_argument('--heap-mb', type=int, default=2500)
    ap.add_argument('--chunk-timeout-min', type=float, default=30)
    ap.add_argument('--no-ckpt', action='store_true', help='do not set BT_GATES_CKPT_DIR: a killed chunk starts again from its first scenario (the behaviour before DEC-GATE-RESUME-2)')
    ap.add_argument('--status', action='store_true')
    a = ap.parse_args(argv)
    n = a.chunks
    mjs, py = GATE_FILES[a.gate]
    key = tree_key()
    cdir = os.path.join(a.cache, '%s-n%d-%s' % (a.gate, n, key))
    os.makedirs(cdir, exist_ok=True)
    chunk_path = lambda i: os.path.join(cdir, 'chunk-%04d-of-%04d.json' % (i, n))
    done = [i for i in range(n) if load_chunk(chunk_path(i), i, n)]
    if a.status:
        log('%s n=%d key=%s: %d/%d chunks finished in %s; merged=%s' % (a.gate, n, key, len(done), n, cdir, os.path.exists(os.path.join(cdir, 'merged.json'))))
        return 0
    ge = os.path.join(cdir, 'gate-exit.json')
    try:
        with open(ge) as f:
            g = json.load(f)
        log('%s already finished on this tree key (gate exit %s); delete %s to judge again' % (a.gate, g['exit'], ge))
        return g['exit']
    except (OSError, ValueError, KeyError):
        pass
    lock = os.path.join(a.cache, '%s.lock' % a.gate)
    os.makedirs(a.cache, exist_ok=True)
    if not acquire(lock):
        log('already running (lock %s held by a live driver)' % lock)
        return 0
    try:
        from oobgates_common import ChildFailed  # noqa: F401
        from pq_common import Env
        from q456_chunks import merge
        env = Env(root=None, out=a.out)
        t0 = time.time()
        dumps = {}
        for i in range(n):
            d = load_chunk(chunk_path(i), i, n)
            if d is not None:
                dumps[i] = d
                continue
            t = time.time()
            dumps[i] = run_chunk(env, mjs, i, n, chunk_path(i), a.heap_mb, int(a.chunk_timeout_min * 60), None if a.no_ckpt else os.path.join(cdir, 'scan-ckpt'))
            log('%s chunk %d/%d done in %.0f s (%d finished)' % (a.gate, i, n, time.time() - t, len(dumps)))
        log('all %d chunks present (%d reused); merging' % (n, len(done)))
        merged = merge([dumps[i] for i in range(n)])
        mpath = os.path.join(cdir, 'merged.json')
        atomic_write_json(mpath, merged)
        del dumps, merged
        cmd = [sys.executable, os.path.join(GATES, py), '--dump', mpath] + EXTRA + (['--out', a.out] if a.out else [])
        log('gate:', ' '.join(cmd))
        rc = subprocess.run(cmd, cwd=ROOT).returncode
        atomic_write_json(os.path.join(cdir, 'gate-exit.json'), {'gate': a.gate, 'exit': rc, 'at': time.time(), 'key': key, 'chunks': n})
        return rc
    except Exception as e:                 # noqa: BLE001 - a killed/timed-out chunk leaves the finished ones for the next launch
        log('NOT FINISHED: %s' % e)
        return 4
    finally:
        try:
            os.unlink(lock)
        except OSError:
            pass


if __name__ == '__main__':
    sys.exit(main())
