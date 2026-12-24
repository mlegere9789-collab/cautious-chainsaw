"""FP8 draw: a uniform random sample of N lines of the WHOLE final dataset (every line, whatever its read history), for new readers who see no earlier verdict:
the confirmed defect rate of this sample is the residual quality of what ships. Seed fixed. Batches of up to 68."""
import json, subprocess, os, random, sys
sys.path.insert(0, 'tools/bt')
import fp3_risk as R
SNAP = subprocess.check_output(['git', 'rev-parse', 'HEAD']).decode().strip()
K = R.KIT; OUT = K + os.environ.get('FP8_DIR', 'fp8') + '/'; os.makedirs(OUT + 'batches', exist_ok=True)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
now = R.lines_at(SNAP)
ids = sorted(i for i in now if now[i].get('type') == 'evidence' or True)
sample = random.Random(int(os.environ.get('FP8_SEED', '20270201'))).sample(ids, N)
order = lambda i: (str(now[i].get('source_id')), now[i].get('offset') or 0, i)
items = [('smp', i) for i in sorted(sample, key=order)]
json.dump({'snapshot': SNAP, 'population': len(now), 'sample': len(sample)}, open(OUT + 'seed.json', 'w'), indent=1)
n = 0
for j in range(0, len(items), 68):
    json.dump([{'sample': s, 'id': i, 'line': now[i]} for s, i in items[j:j + 68]], open(OUT + f'batches/b{n:03d}.json', 'w'), indent=0); n += 1
print(len(now), 'sample', len(sample), 'batches', n)
