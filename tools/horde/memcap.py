#!/usr/bin/env python3
"""Run a command with a memory cap and a measured peak: the whole process tree's resident set is polled every second; the peak and the time are printed at the end, and the tree is stopped (SIGTERM, then SIGKILL) if it passes the cap, so that the
container's own limit never kills it silently (the dense Q04 and Q05 gates were SIGKILLed at 6 to 7 GB).
    python3 tools/horde/memcap.py [--cap-mb 9000] [--label NAME] [--log FILE] -- command args...
Exit code: the command's, or 137 when the cap stopped it. Only processes this tool started are ever stopped."""
import os, sys, time, subprocess, signal, json
def tree_rss_kb(root):
    kids = {}
    for pid in filter(str.isdigit, os.listdir('/proc')):
        try:
            with open(f'/proc/{pid}/stat') as f: s = f.read()
            ppid = int(s[s.rindex(')') + 2:].split()[1]); kids.setdefault(ppid, []).append(int(pid))
        except Exception: pass
    seen, st, tot = set(), [root], 0
    while st:
        p = st.pop()
        if p in seen: continue
        seen.add(p); st.extend(kids.get(p, []))
        try:
            with open(f'/proc/{p}/status') as f:
                for l in f:
                    if l.startswith('VmRSS:'): tot += int(l.split()[1]); break
        except Exception: pass
    return tot, seen
a = sys.argv[1:]; cap, label, log = 9000, 'job', None
while a and a[0] != '--':
    k = a.pop(0)
    if k == '--cap-mb': cap = int(a.pop(0))
    elif k == '--label': label = a.pop(0)
    elif k == '--log': log = a.pop(0)
if a and a[0] == '--': a.pop(0)
if not a: sys.exit('no command')
t0 = time.time(); p = subprocess.Popen(a, preexec_fn=os.setsid); peak = 0; stopped = False; series = []
while p.poll() is None:
    kb, pids = tree_rss_kb(p.pid); peak = max(peak, kb)
    if int(time.time() - t0) % 30 == 0 and (not series or series[-1][0] != int(time.time() - t0)): series.append((int(time.time() - t0), kb // 1024))
    if kb // 1024 > cap and not stopped:
        stopped = True; print(f'[memcap] {label}: {kb // 1024} MB passed the cap of {cap} MB: stopping the tree', file=sys.stderr)
        try: os.killpg(p.pid, signal.SIGTERM)
        except Exception: pass
        time.sleep(5)
        try: os.killpg(p.pid, signal.SIGKILL)
        except Exception: pass
    time.sleep(1)
rc = 137 if stopped else p.returncode
rec = {'label': label, 'cmd': a, 'exit': rc, 'seconds': round(time.time() - t0, 1), 'peak_mb': peak // 1024, 'cap_mb': cap, 'stopped_by_cap': stopped, 'rss_mb_every_30s': series}
print('[memcap] ' + json.dumps({k: v for k, v in rec.items() if k != 'rss_mb_every_30s'}), file=sys.stderr)
if log: open(log, 'a').write(json.dumps(rec) + '\n')
sys.exit(rc)
