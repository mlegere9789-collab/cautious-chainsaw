#!/usr/bin/env python3
"""Round 12 night model: the frame mean of gate Q10's open camera as a linear function of the analytic light state of the minute
(exposure, the shadow lift, the night tint, the moon's altitude: all read in node from src/environment.mjs, no frame drawn), fitted on the minutes
measured at full resolution (the tables of round 11 and round 12), with the leave-one-out error as its bound.
  python3 night-model.py fit   <features.json> <out-model.json> <table.jsonl>...      fit, print the bound
  python3 night-model.py list  <features.json> <model.json> calib <step> <skip-ranks> <table.jsonl>...   comma list of d:h:m-free absolute minutes: a stratified sample of the minutes not measured
  python3 night-model.py list  <features.json> <model.json> dark <predicted-mean-limit> <table.jsonl>...   the minutes not measured with a predicted mean under the limit (use 99 for all), darkest first
  python3 night-model.py report <features.json> <model.json> <table.jsonl>...   the whole 4,917: measured where measured, estimated elsewhere, with the bound
"""
import json, sys
import numpy as np
COLS = ['ex', 'sh', 'night', 'moonAlt', 'logLux', 'sunAlt']      # round 12: a ridge regression on these six and their 21 products (the quadratic form); the leave-one-out error is the bound (model.json)
LAM = 1e-3
import math
def load_features(p): return {r['t']: r for r in json.load(open(p))}
def load_tables(paths, F=None):
    meas = {}
    for f in paths:
        for l in open(f):
            l = l.strip()
            if l:
                try: r = json.loads(l)
                except Exception: continue
                if F is not None and (r['t'] not in F or abs(r['ex'] - F[r['t']]['ex']) > 0.003): continue      # a row measured on a tree with another exposure (the dawn floor of an earlier snapshot) is not a measurement of this tree
                meas[r['t']] = r
    return meas
def feat(f):
    g = dict(f); g['logLux'] = math.log10(max(f['nightLux'], 1e-4)); b = [g[c] for c in COLS]
    return [1] + b + [b[i] * b[j] for i in range(len(b)) for j in range(i, len(b))]
def design(F, ts): return np.array([feat(F[t]) for t in ts])
def ridge(A, y): return np.linalg.solve(A.T @ A + LAM * np.eye(A.shape[1]), A.T @ y)
def fit(F, meas):
    T = sorted(t for t in meas if t in F); A = design(F, T); y = np.array([meas[t]['mean'] for t in T])
    coef = ridge(A, y); loo = []
    for i in range(len(T)):
        m = np.ones(len(T), bool); m[i] = False
        c = ridge(A[m], y[m]); loo.append(y[i] - A[i] @ c)
    loo = np.array(loo); res = y - A @ coef; dark = y < 36
    return {'cols': COLS, 'form': 'quadratic ridge', 'lam': LAM, 'loo_std_dark': float(loo[dark].std()), 'loo_max_dark': float(abs(loo[dark]).max()), 'n_dark': int(dark.sum()), 'coef': coef.tolist(), 'n': len(T), 'resid_std': float(res.std()), 'resid_max': float(abs(res).max()), 'loo_std': float(loo.std()), 'loo_max': float(abs(loo).max()), 'measured_min': float(y.min()), 'measured_max': float(y.max())}
def predict(F, M, ts): return design(F, ts) @ np.array(M['coef'])
if __name__ == '__main__':
    cmd = sys.argv[1]; F = load_features(sys.argv[2])
    if cmd == 'fit':
        M = fit(F, load_tables(sys.argv[4:], F)); json.dump(M, open(sys.argv[3], 'w'), indent=1); print(json.dumps(M))
    elif cmd == 'list':
        M = json.load(open(sys.argv[3])); mode = sys.argv[4]; meas = load_tables(sys.argv[7:] if mode == 'calib' else sys.argv[6:], F)
        ts = sorted(F); pr = dict(zip(ts, predict(F, M, ts))); rest = sorted((t for t in ts if t not in meas), key=lambda t: pr[t])
        if mode == 'calib':
            step, skip = int(sys.argv[5]), int(sys.argv[6]); pick = rest[skip::step]; print(','.join(map(str, pick)))
        else:
            lim = float(sys.argv[5]); pick = [t for t in rest if pr[t] < lim]; print(','.join(map(str, pick)))
    elif cmd == 'report':
        M = json.load(open(sys.argv[3])); meas = load_tables(sys.argv[4:], F); ts = sorted(F); pr = dict(zip(ts, predict(F, M, ts)))
        mm = [meas[t]['mean'] for t in ts if t in meas]; est = [pr[t] for t in ts if t not in meas]
        print(json.dumps({'minutes': len(ts), 'measured': len(mm), 'estimated': len(est), 'measured_min': min(mm), 'estimated_min': min(est) if est else None, 'loo_max': M['loo_max'], 'loo_std': M['loo_std']}))
