"""Markdown report writer for tools/audio/audio_audit.py. Every number in the tables comes from the result JSON; the prose around them is fixed text that states what the
numbers do and do not show. Nothing here measures anything."""
from __future__ import annotations
import datetime, json
from pathlib import Path

def f(v, nd=1, none='n/a'):
    if v is None:
        return none
    if isinstance(v, float) and v <= -199:
        return '-inf'
    return f'{v:.{nd}f}'

def short(p, n=44):
    b = p.split('/')[-1]
    return b if len(b) <= n else b[:n - 1] + '~'

def codes(r):
    c = []
    for v in r.get('verdicts', []):
        if v[1] not in c:
            c.append(v[1])
    return ', '.join(c) if c else ''

def tbl(headers, rows):
    out = ['| ' + ' | '.join(headers) + ' |', '|' + '|'.join(['---'] * len(headers)) + '|']
    for r in rows:
        out.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    return '\n'.join(out)

def by_name(rows):
    return {r['name']: r for r in rows or [] if 'name' in r}

def st(r):
    return r['status'] if r else 'n/a'

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
def sec_recordings(res):
    rows = res.get('recordings', [])
    A = []
    B = []
    for i, r in enumerate(rows, 1):
        m, p = r['measure'], r['probe']
        A.append([i, short(r['file']), r.get('ledgerId') or 'n/a', p['codec'], p['sample_rate'], p['channels'], f(p['duration_s'], 2), f(m['lufs']), f(m['lra']), f(m['true_peak_dbtp']), f(m['peak_dbfs']),
                  f"{m['samples_at_or_over_0.999']} / {m['clip_runs_ge3']} / {m['samples_over_1.0']}", r['status'], codes(r)])
        t = m['band_share_pct']
        sm = {'y': 'sha ok'} if r['sha256_matches_ledger'] else ({'y': 'SHA DIFFERS'} if r['sha256_matches_ledger'] is False else {'y': 'no ledger sha'})
        B.append([i, short(r['file'], 30), f(m['lead_s'], 2), f(m['trail_s'], 2), f"{m['dc_max_abs']:.4f}", f(m['active_rms_dbfs']), f(m['crest_db']),
                  f"{t['lt250']:.0f} / {t['250-1k']:.0f} / {t['1k-4k']:.0f} / {t['4k-10k']:.0f} / {t['gt10k']:.0f}", f((m.get('spectrum') or {}).get('centroid_hz'), 0), f(m['edges']['last_re_peak_db']),
                  r['licence'] or 'n/a', 'yes' if r.get('shippable') else ('no' if r.get('shippable') is False else 'n/a'), sm['y']])
    sp = res.get('recordings_spread', {})
    S = [[g, v['n'], f(v['min']), f(v['max']), f(v['range_lu']), f(v['median']), f(v['stdev'])] for g, v in sorted(sp.items())]
    a = res.get('recordings_spread_all', {}).get('all')
    if a:
        S.append(['ALL 42', a['n'], f(a['min']), f(a['max']), f(a['range_lu']), f(a['median']), f(a['stdev'])])
    return ('### 6.1 Recordings: format, loudness, clipping\n\n' + tbl(['#', 'file', 'ledger id', 'codec', 'Hz', 'ch', 's', 'LUFS (I)', 'LRA', 'true peak dBTP', 'sample peak dBFS', 'samples >= 0.999 / flat runs / over 1.0', 'status', 'flags'], A)
            + '\n\nLUFS is blank where the file is under 400 ms or under the -70 LUFS gate. Flat runs are 3 or more identical full-scale samples (true digital clipping); lossy decoders turn a clipped master into overshoot, which the third count shows.'
            + '\n\n### 6.2 Recordings: silence, DC, spectrum, provenance\n\n' + tbl(['#', 'file', 'lead s', 'trail s', 'DC (abs)', 'active RMS dBFS', 'crest dB', '% energy <250 / 250-1k / 1-4k / 4-10k / >10k Hz', 'centroid Hz', 'last sample re peak dB', 'licence', 'shippable', 'sha256 vs ledger'], B)
            + '\n\n### 6.3 Recordings: loudness spread (integrated LUFS) by folder\n\n' + tbl(['group', 'n', 'min', 'max', 'range LU', 'median', 'stdev'], S)
            + '\n\nThe spread is the set as it stands. Nothing normalises these files to a common loudness (the slicer in `loader.mjs` normalises each slice to peak 1.0, which is not loudness).')

def sec_dry(res):
    rows = [r for r in res.get('dry', []) if not r.get('none')]
    by = {}
    for r in rows:
        by.setdefault(r['soundId'], []).append(r)
    R = []
    for sid, lst in by.items():
        m0 = lst[0]['measure']
        rms = [x['measure']['active_rms_dbfs'] for x in lst]
        cl = [c for x in lst for c in [v[1] for v in x['verdicts']]]
        uniq = []
        for c in cl:
            if c not in uniq:
                uniq.append(c)
        stt = 'FAIL' if any(x['status'] == 'FAIL' for x in lst) else ('WARN' if any(x['status'] == 'WARN' for x in lst) else 'PASS')
        t = m0['band_share_pct']
        R.append([sid, len(lst), 'loop' if lst[0]['loop'] else '', f(max(x['measure']['duration_s'] for x in lst), 2), f(max(x['measure']['peak_dbfs'] for x in lst)), f"{min(rms):.1f} to {max(rms):.1f}", f(max(rms) - min(rms)),
                  f(max(x['measure']['lead_s'] for x in lst), 2), f(max(x['measure']['trail_s'] for x in lst), 2), f"{max(x['measure']['dc_max_abs'] for x in lst):.4f}",
                  f"{t['lt250']:.0f} / {t['250-1k']:.0f} / {t['1k-4k']:.0f} / {t['4k-10k']:.0f} / {t['gt10k']:.0f}", f((m0.get('spectrum') or {}).get('centroid_hz'), 0), stt, ', '.join(uniq)])
    none = [r for r in res.get('dry', []) if r.get('none')]
    txt = '### 7.1 Procedural bank: every sound id, all variants, dry (before the plan gain, filters and output chain)\n\n' + tbl(['sound id', 'variants', 'loop', 'longest s', 'peak dBFS', 'active RMS dBFS (min to max over variants)', 'variant spread dB', 'max lead s', 'max trail s', 'max DC', '% energy <250 / 250-1k / 1-4k / 4-10k / >10k', 'centroid Hz (variant 0)', 'status', 'flags'], R)
    txt += '\n\nSpectrum columns are for variant 0 of each id; every variant is in the JSON. Dry buffers are normalised to peak 1.0 by design (the planner sets the level from the source level at 1 m), so their true peak is not judged here.'
    if none:
        txt += '\n\nBuffers the bank returned nothing for: ' + ', '.join(f"`{r['name']}` ({r['note']})" for r in none) + '.'
    big = {k: v for k, v in (res.get('dry_variant_spread') or {}).items() if v['range_db'] > 6}
    txt += '\n\nSound ids whose variants differ by more than 6 dB in active RMS: ' + (', '.join(f'`{k}` ({v["range_db"]:.1f} dB)' for k, v in big.items()) if big else 'none') + '.'
    return txt

def sec_scenes(res, before):
    rows = res.get('scenes', [])
    bb = by_name((before or {}).get('scenes', []))
    R = []
    for r in rows:
        m = r['measure']
        b = bb.get(r['name'])
        bm = b['measure'] if b else None
        R.append([r['name'], f(m['duration_s'], 1), f(m['peak_dbfs']), (f(bm['peak_dbfs']) if bm else 'n/a'), f(m['true_peak_dbtp']), f(m['lufs']), f(m['rms_dbfs']), m['samples_over_1.0'], (bm['samples_over_1.0'] if bm else 'n/a'), f"{m['dc_max_abs']:.4f}", st(b), r['status'], codes(r)])
    out = '### 5.1 Engine scenes through the shipped Web Audio graph (headless Chromium, OfflineAudioContext, 48 kHz stereo float)\n\n' + tbl(['scene', 's', 'peak dBFS (after)', 'peak dBFS (before the fixes)', 'true peak dBTP', 'LUFS', 'RMS dBFS', 'samples over 1.0 (after)', 'over 1.0 (before)', 'DC', 'status before', 'status after', 'flags after'], R)
    out += '\n\nBeds (`ambience-*`, `thunder-*`) are analysed from 8 s on, past the 1 s fade-in of the bed gain; LUFS is blank for them because they sit under the -70 LUFS gate. "Before the fixes" is the same audit run on the source at the audited commit with this session\'s changes removed. Scenes are measured at the engine output, that is at host master 1.0; the host mixer\'s default master of 0.8 (squared taper 0.64) lowers everything by 3.9 dB after this point.'
    # delay table
    D = []
    for r in rows:
        d = r.get('delay')
        if r['meta'].get('kind') == 'probe' and d and not r['meta'].get('hrtf'):
            D.append([r['name'], d['distance_m'], d['tempF'], f(d['c_ms'], 2), f(d['expected_s'], 4), f(d['measured_s'], 4), f(d['latency_ms'], 2), 'ok' if d['ok'] else 'FAIL'])
    fits = [(k, v) for k, v in (res.get('scene_checks') or {}).items() if k.startswith('probe-fit')]
    out += '\n\n### 5.2 Sound delay = distance / speed of sound (a 2 ms pulse replaces the shot, so the arrival is measurable)\n\n' + tbl(['probe', 'distance m', 'deg F', 'c(T) m/s', 'distance / c s', 'measured arrival s', 'offset ms', 'verdict'], D)
    out += '\n\n' + tbl(['fit', 'points', 'c from the slope m/s', 'c of the model m/s', 'slope error', 'constant latency (intercept) ms', 'verdict'], [[k.replace('probe-fit-', ''), v['n'], f(v['c_from_slope_ms'], 2), f(v['c_model_ms'], 2), f"{v['slope_rel_error']*100:.4f} %", f(v['latency_intercept_ms'], 2), 'ok' if v['slope_ok'] else 'FAIL'] for k, v in fits])
    # shot delay vs own attack
    S = []
    for r in rows:
        d = r.get('delay')
        if d and r['meta'].get('kind') == 'scene' and 'measured_onset_s' in d:
            S.append([r['name'], d['distance_m'], f(d['expected_s'], 4), f(d['attack_offset_s'], 4), f(d['measured_onset_s'], 4), f(d['error_ms'], 1), 'ok' if d['ok'] else 'WARN'])
    out += '\n\nSynthesized shots, onset of the rendered sound against distance / c plus the shot\'s own attack offset (its first 5 percent of peak against its marked main moment):\n\n' + tbl(['scene', 'distance m', 'distance / c s', 'own attack offset s', 'measured onset s', 'error ms (after the attack offset and the constant latency)', 'verdict'], S)
    # fall-off
    chk = res.get('scene_checks') or {}
    F = []
    for k in ('musket-single', 'napoleon-single', 'volley-300men'):
        v = chk.get(k)
        if v:
            F.append([k, ', '.join(str(x) for x in v['distances_m']), ', '.join(f(x) for x in v['peak_dbfs']), ', '.join(f(x) for x in v['active_rms_dbfs']), ', '.join(f(x) for x in v['measured_peak_drop_db']),
                      ', '.join('n/a' if x is None else f(x) for x in v['plan_drop_db']), ', '.join(f(x) for x in v['spreading_only_drop_db']), 'yes' if v['peak_monotonic_decreasing'] and v['rms_monotonic_decreasing'] else 'NO'])
    out += '\n\n### 5.3 Level fall-off with distance\n\n' + tbl(['series', 'distances m', 'peak dBFS', 'active RMS dBFS', 'measured peak drop between steps dB', 'planner drop (SPL) dB', 'spherical spreading alone dB', 'monotonic'], F)
    out += '\n\nThe planner\'s SPL is the physics (spreading, air absorption, ground effect); the measured peak is what leaves the engine after the limiter and the ceiling. Where the two drops differ, the output chain is compressing the loud scenes (finding F6).'
    # beds
    Bd = []
    for r in rows:
        if r['meta'].get('kind') == 'bed':
            m = r['measure']
            on = ', '.join(f"{b['bed']} {b['levelDb']:.0f} dB SPL" for b in r['meta']['beds'] if b['on']) or 'none'
            seams = r.get('seams') or {}
            sm = '; '.join(f"{k}: " + (', '.join(f"{x['d2_ratio']:.2f}" for x in v) if v else 'n/a') for k, v in seams.items()) or 'n/a'
            Bd.append([r['name'], on, f(r['meta'].get('ambientFloorDb'), 0), f(m['rms_dbfs']), f(m['peak_dbfs']), f(m['rms_dbfs'] + 96.3), sm])
    out += '\n\n### 5.4 Ambience beds, day and night (steady state, 8 s on)\n\n' + tbl(['scene', 'beds on (level the engine sets)', 'ambient floor dB SPL', 'RMS dBFS', 'peak dBFS', 'RMS above the 16-bit quantisation noise (-96.3 dBFS) dB', 'seam click ratio at each loop join (limit 1.0)'], Bd)
    return out

def sec_hrtf(res):
    h = res.get('hrtf_stability')
    if not h:
        return ''
    R = [[x['distanceM'], x['equalPowerPeak'], ', '.join(str(p) for p in x['hrtfPeaks'])] for x in h]
    return ('### 5.5 HRTF panner in an offline render: not reproducible\n\n' + tbl(['distance m', 'peak (linear) with the equal-power panner (stable)', 'peak (linear) over six renders with HRTF voices'], R)
            + '\n\nSame scene, same plan, same code; Chromium\'s offline HRTF path returns silence, a few percent, or full level from one render to the next. Every scene above is therefore rendered with the equal-power panner (`hrtfVoices: 0`); the HRTF voices (the near, loud tier of the live product) cannot be measured this way. See finding F9.')

def sec_site(res):
    rows = res.get('site', [])
    R = []
    for r in rows:
        m = r['measure']
        R.append([r['name'], f(m['duration_s'], 1), f(m['peak_dbfs']), f(m['true_peak_dbtp']), f(m['rms_dbfs']), f(m['lufs']), f"{m['samples_at_or_over_0.999']} / {m['samples_over_1.0']}", f"{m['dc_max_abs']:.4f}", f(r.get('energy_below_100hz_pct'), 0), r['status'], codes(r)])
    return ('### 8.1 Main site: the product\'s own audio code (immersive.html and the map bundle), seeded random generator\n\n' + tbl(['asset', 's', 'peak dBFS', 'true peak dBTP', 'RMS dBFS', 'LUFS', 'samples >= 0.999 / over 1.0', 'DC', '% of energy below 100 Hz', 'status', 'flags'], R)
            + '\n\nThe immersive page has no limiter, no fade and no ceiling (deliberately deferred, see the Tranche 0 note in `tools/t0/patches/PG-core.json`); the numbers above are what that design produces. `site-immersive-drone-only-default` is the 55 Hz drone alone; the cannon and crackle rows are measured over the sound\'s own window with the drone underneath.')

# --------------------------------------------------------------------------------------------------------------------------------------------------------------
def findings(res, before):
    sc = by_name(res.get('scenes', []))
    bsc = by_name((before or {}).get('scenes', []))
    out = []
    def pk(n, d):
        r = d.get(n)
        return None if not r else r['measure']['peak_dbfs']
    def ov(n, d):
        r = d.get(n)
        return None if not r else r['measure']['samples_over_1.0']
    # F1
    names = ['napoleon-single-500m', 'volley-300men-100m', 'near-musket-10m', 'near-napoleon-30m', 'near-battery-12guns-30m', 'near-volley-1000men-30m']
    rows = [[n, f(pk(n, bsc)), ov(n, bsc), f(pk(n, sc)), ov(n, sc)] for n in names if n in sc]
    out.append(('F1', 'FAIL', 'FIXED', 'The master chain overloads: loud scenes leave the engine above full scale',
                'The graph ends `trim (+22 dB) -> DynamicsCompressor (threshold -10 dB, knee 6, ratio 12) -> destination`. A DynamicsCompressor is not a limiter: ratio 12, automatic make-up gain, no ceiling. Measured at the engine output (host master 1.0):\n\n'
                + tbl(['scene', 'peak dBFS before', 'samples over 1.0 before', 'peak dBFS after', 'samples over 1.0 after'], rows)
                + '\n\nA single Napoleon at 500 m already exceeded full scale. The device or the OS clamps those samples: flat-topped distortion on close batteries. The host mixer\'s master sits after this stage with a default of 0.8 (squared taper, 3.9 dB down), so at the defaults ' + (', '.join(f'`{n}`' for n in names if n in bsc and n in sc and pk(n, bsc) - 3.94 > 0) or 'none of these') + ' would still have been over full scale; the master slider goes to 1.0, where all of the rows above were.',
                'In `webaudio.mjs` a `WaveShaper` ceiling after the compressor (identity below 0.56, tanh knee to a ceiling of 0.841 = -1.5 dBFS), no oversampling (2x and 4x add 2.7 and 4 ms of delay and, in Chromium, silenced a quiet pulse). New node test `output ceiling curve` and a Python test that renders three of these scenes in Chromium and asserts every sample is at or under 0.8414.'))
    # F2 loop dips
    D = []
    bd = by_name((before or {}).get('dry', []))
    ad = by_name(res.get('dry', []))
    unflagged = []
    for n, b in bd.items():
        dp = (b.get('measure') or {}).get('loop_dip') if not b.get('none') else None
        if not dp:
            continue
        a = ad.get(n)
        if any(v[1] == 'LOOP-DIP' for v in b.get('verdicts', [])):
            D.append([n, f(dp['dip_db']), f(dp['at_s'], 2), f(((a or {}).get('measure', {}).get('loop_dip') or {}).get('dip_db')), 'PASS' if a and not any(v[1] == 'LOOP-DIP' for v in a['verdicts']) else 'WARN'])
        else:
            unflagged.append(n)
    out.append(('F2', 'WARN', 'FIXED', 'Every noise loop breathes: a 3 to 6 dB level dip once per loop',
                'The loops are joined with `makeLoop`, a linear cross-fade. Two uncorrelated noises cross-faded linearly lose 3 dB in the middle of the fade, so each of the loops dipped about 0.2 s after its start, every 10 to 14 s. Level dip inside the first 0.6 s (100 ms RMS against the median), dB:\n\n'
                + tbl(['loop (buffers flagged before)', 'dip dB before', 'at s', 'dip dB after', 'verdict after'], D) + '\n\nLoops with a deep window in their first 0.6 s that is not their quietest window (' + ', '.join(f'`{n}`' for n in unflagged) + ') are not flagged: their own gust and beat modulation moves the level by as much, and the audit cannot separate the two there. The seam itself had no click in any loop (second-difference ratio at the join under 1.0 for all of them).',
                'In `dsp.mjs` `makeLoop` cross-fades with equal power (sine and cosine gains), for every loop that uses it. New node test `makeLoop cross-fades with equal power`.'))
    # F3 hooves/feet
    def dcmax(d, pref):
        v = [x['measure']['dc_max_abs'] for x in d.values() if x['name'].startswith(pref) and 'measure' in x]
        return max(v) if v else None
    def endmax(d, pref):
        v = [x['measure']['edges']['last_re_peak_db'] for x in d.values() if x['name'].startswith(pref) and 'measure' in x]
        return max(v) if v else None
    R = [[p, f"{dcmax(bd, p):.4f}" if dcmax(bd, p) is not None else 'n/a', f(endmax(bd, p)), f"{dcmax(ad, p):.4f}" if dcmax(ad, p) is not None else 'n/a', f(endmax(ad, p))] for p in ('move.hooves', 'move.feet', 'amb.wind')]
    out.append(('F3', 'FAIL', 'FIXED', 'Hoof and marching-feet textures carry a DC offset and are cut off at the end; the wind loop carries a small DC offset',
                'Worst variant of each. DC is the mean sample value (full scale = 1.0); "end" is the last sample against the buffer peak (anything above -40 dB is a click when the voice stops):\n\n' + tbl(['sound', 'DC before', 'end re peak dB before', 'DC after', 'end re peak dB after'], R),
                'In `synth-voice.mjs` (20 Hz high-pass and a 60 ms fade-out on `hoofTexture` and `marchingFeet`) and `synth-ambient.mjs` (`removeMean` on the wind bed); helpers `dcBlock` and `removeMean` in `dsp.mjs`.'))
    # F4 birds
    b, a = bd.get('amb.birds#0'), ad.get('amb.birds#0')
    out.append(('F4', 'WARN', 'FIXED', 'The birdsong loop had a systematic gap at every repeat',
                f"Phrases were only started in the first `seconds - 2` s of the 14 s buffer, so the last 2 s were always empty and the loop repeated a lull of at least 2 s. Silence at the end of the loop before: {f((b or {}).get('measure', {}).get('trail_s'), 2)} s; after: {f((a or {}).get('measure', {}).get('trail_s'), 2)} s. The 1.5 s of silence at the start that remains is inside the range of the gaps between phrases within the buffer (the audit compares the join with the longest internal gap).",
                'In `synth-ambient.mjs` phrases start anywhere in the loop and wrap round its end.'))
    # F5 folded bed DC
    def dcr(d, n):
        r = d.get(n)
        return None if not r else max(abs(x) for x in r['measure']['dc_per_channel'])
    dcn = ['volley-300men-100m', 'volley-300men-500m', 'near-volley-1000men-30m', 'cannonade-150guns-1500m']
    out.append(('F5', 'WARN', 'FIXED', 'The statistical bed of folded shots carried a DC offset',
                'The 2 s white-noise loop behind `scheduleFoldedBed` had a mean of about 0.2 percent of full scale; the bed gain turned that into an offset on one channel of the output whenever voices were folded into the bed (volleys of a few hundred men and up). Largest channel mean (full scale = 1.0), before and after:\n\n'
                + tbl(['scene', 'voices folded', 'DC before', 'DC after'], [[n, sc[n]['meta'].get('folded', 0), f"{dcr(bsc, n):.4f}", f"{dcr(sc, n):.4f}"] for n in dcn if n in sc and n in bsc])
                + '\n\nThe scene with no folded voices (`cannonade-150guns-1500m`) is unchanged; what remains is the shots themselves (finding F13).',
                'In `webaudio.mjs` the mean of the noise buffer is removed.'))
    return out

def build_head(res, before):
    now = '2026-12-24'
    sc = by_name(res.get('scenes', []))
    c = res['counts']
    th = res['thresholds']
    fa = res['facts']
    L = []
    L.append(f'# Audio audit, {now}\n')
    L.append('Objective measurement of every audio asset of the product (the Battle Theatre and the main site). It stands in for a listening review that no script can do by ear; section 11 says what it cannot settle. Produced by `tools/audio/audio_audit.py` (test: `tools/audio/test_audio_audit.py`), data in `docs/release/AUDIO-AUDIT-2026-12-24.json`. Nothing here was deployed; the fixes are in source and take effect in the next build the owner publishes.\n')
    L.append(f"Audited commit `{res.get('repo_head')}` plus the fixes of this session. Rendering browser: `{(res.get('render') or {}).get('userAgent')}`. Offline renders: 48 kHz, stereo, 32-bit float.\n")
    L.append('## 1. Result\n')
    cnt = [[k, v['assets'], v['PASS'], v['WARN'], v['FAIL']] for k, v in c.items() if isinstance(v, dict)]
    L.append(tbl(['group', 'assets measured', 'PASS', 'WARN', 'FAIL'], cnt))
    L.append(f"\nA further {c.get('dry_buffers_without_output', 0)} bank buffer produced no audio (`signal.bugle`: no transcribed bugle notation exists, so the bank returns nothing by design, gap AUD-G02; recorded, not hidden).\n")
    L.append('Counts are after the fixes of this session. The "before" columns in section 5 are the same audit on the audited source without them: before the fixes the scene group had ' + str(sum(1 for r in (before or {}).get('scenes', []) if r['status'] == 'FAIL')) + ' FAIL and ' + str(sum(1 for r in (before or {}).get('scenes', []) if r['status'] == 'WARN')) + ' WARN of ' + str(len((before or {}).get('scenes', []))) + ' scenes, and the procedural bank ' + str(sum(1 for r in (before or {}).get('dry', []) if not r.get('none') and r['status'] == 'FAIL')) + ' FAIL and ' + str(sum(1 for r in (before or {}).get('dry', []) if not r.get('none') and r['status'] == 'WARN')) + ' WARN of ' + str(sum(1 for r in (before or {}).get('dry', []) if not r.get('none'))) + ' buffers.\n')
    L.append('WARN is a measured deviation from the thresholds in section 2 that a person should look at; FAIL is a defect. Recordings are third-party files and cannot be repaired in the repository, so their FAIL and WARN are reported, not fixed.\n')
    L.append('## 2. Method and thresholds\n')
    L.append('Every recording is decoded with `ffmpeg` to float samples at its own rate and channel count, loudness is read from `ffmpeg -af ebur128=peak=true` (integrated LUFS, loudness range, true peak), the rest is computed in numpy on the decoded samples. Procedural audio is rendered offline in headless Chromium (`tools/audio/render_scenes.mjs`, `tools/audio/harness.mjs`) through the shipped modules `src/audio3d/*`: `createAudio3D` with an `OfflineAudioContext`, events pumped once per battle second as the page does, listener at 1.6 m, atmosphere from the documented Jacobs readings (87 F on 3 July 14:00 for the gunfire scenes, 81 F on 2 July for day, 76 F for night; `environment/weather_timeline.json`, secondary source). The main site\'s `immersive.html` functions and the map bundle\'s cannon button are extracted from the files in `legacy/dist` and `baseline/dist` (identical: ' + str(fa.get('legacy_equals_baseline_bundle')) + ') and run with a seeded random generator.\n')
    L.append('Thresholds (chosen by this audit; the plan gives none except that delay equals distance over speed of sound "within tolerance"):\n')
    L.append(tbl(['check', 'threshold', 'level'], [
        ['clipping', f"{th['clip_run_fail']} or more consecutive identical full-scale samples, or at least {th['clip_fraction_fail']*100:.1f} percent of samples at or above 0.999", 'FAIL'],
        ['over full scale', 'any sample with |x| above 1.0 in a rendered output; in a decoded lossy recording', 'FAIL; WARN'],
        ['true peak', f"above {th['true_peak_warn_dbtp']:.0f} dBTP (EBU R128 / ITU-R BS.1770 ceiling); not judged for dry source buffers", 'WARN'],
        ['DC offset', f"mean above {th['dc_warn']} of full scale (warn) or {th['dc_fail']} (fail), or above 25 percent of RMS", 'WARN; FAIL'],
        ['one-shot end', f"last sample above {th['edge_end_warn_db']:.0f} dB re peak (warn) or {th['edge_end_fail_db']:.0f} dB (fail): the sound is cut off", 'WARN; FAIL'],
        ['one-shot silence', f"leading above {th['lead_silence_warn_s']} s or trailing above {th['trail_silence_warn_s']} s (at -60 dB re peak)", 'WARN'],
        ['loop seam', f"second difference at the join above the 99.9th percentile elsewhere (ratio above {th['seam_d2_ratio_fail']}); level step above {th['seam_level_jump_warn_db']} dB in both 20 ms and 400 ms windows; silence across the join longer than the longest gap inside the loop + 0.1 s; level dip above {th['loop_dip_warn_db']} dB in the first 0.6 s", 'FAIL; WARN; WARN; WARN'],
        ['delay (pulse probe)', f"arrival at distance / c(T) plus a constant latency of {th['probe_latency_min_s']*1000:.0f} to {th['probe_latency_max_s']*1000:.0f} ms; slope of arrival time against distance equals 1 / c within {th['probe_slope_tol']*100:.1f} percent", 'FAIL'],
        ['delay (synthesized shot)', f"onset within {th['shot_delay_warn_s']*1000:.0f} ms of distance / c plus the shot's own attack offset", 'WARN'],
    ]))
    L.append('\nLeading and trailing silence use a threshold of 60 dB under the file\'s own peak. Third-octave levels are a Welch estimate (Hann, 16384 points) in dBFS, a full-scale sine reads 0 dB; they are in the JSON for every asset, the tables show the share of energy in five groups.\n')
    L.append('## 3. What is audited, and what ships\n')
    L.append(f"* Recordings: {fa.get('recordings_found')} files under `docs/battle-theatre/audio/pilot*/` (ledgered Freesound previews, Wikimedia Commons public-domain US Army calls, one Internet Archive Taps). `sources.json` marks 40 of 42 `shippable`.")
    L.append(f"* None of them is loaded by any page: `loadRecordings()` has no caller outside `loader.mjs` (callers found: {len(fa.get('loadRecordings_callers_outside_loader') or [])}), the staged Battle Theatre build holds {('(not present in this checkout)' if fa.get('audio_files_in_staging_dist') is None else str(len(fa['audio_files_in_staging_dist'])) + ' audio files')} and `legacy/dist` holds {('none' if not fa.get('audio_files_in_legacy_dist') else len(fa['audio_files_in_legacy_dist']))}. The shipped Battle Theatre sound is entirely procedural; the recordings are ledgered stand-ins used for the spectral comparison in `audio3d.test.mjs` and for a future opt-in load.")
    L.append('* Battle Theatre procedural audio: 40 sound ids in `catalog.mjs`, all variants (156 buffers; the bugle returns none), plus the scenes of section 5. The staged copy `deliver/bt-staging/dist` is older than `docs/battle-theatre/app/src` (its `audio3d` files differ), so none of this session\'s fixes is in a staged build yet.')
    L.append('* Main site: `immersive.html` (55 Hz drone, `cannonBoom`, `musketCrackle`) and the cannon button of the map (`jk` in the bundle). No other page of `legacy/dist` creates an `AudioContext` or loads an audio file (searched).\n')
    L.append('## 4. Findings\n')
    return '\n'.join(L), findings(res, before)

def render_findings(items, res, before):
    out = []
    for fid, lvl, state, title, evid, fix in items:
        out.append(f'### {fid} [{lvl}] {title}\n\nStatus: **{state}**.\n\n{evid}\n\n{"Fix: " + fix if fix else ""}\n')
    return '\n'.join(out)


def reported(res, before):
    """Findings that are reported, not fixed (owner decisions, third-party files, platform limits)."""
    sc = by_name(res.get('scenes', []))
    site = by_name(res.get('site', []))
    chk = res.get('scene_checks') or {}
    out = []
    # F6 calibration / ambience
    amb = [(n, sc[n]) for n in ('ambience-day', 'ambience-day-windy', 'ambience-dawn', 'ambience-night', 'ambience-rain') if n in sc]
    R = [[n, f(r['measure']['rms_dbfs']), f(r['measure']['peak_dbfs'])] for n, r in amb]
    nap = chk.get('napoleon-single', {})
    out.append(('F6', 'WARN', 'REPORTED (owner/hearing decision)', 'The calibration puts the ambient beds at the edge of audibility and the guns into the limiter',
                'Full scale is mapped to 140 dB SPL with +22 dB of trim (`FULL_SCALE_DB_SPL`, `trimDb`), that is 0 dBFS = 118 dB SPL at the listener. Physically right levels then give:\n\n' + tbl(['bed scene', 'steady RMS dBFS', 'peak dBFS'], R)
                + '\n\nA bed at -83 to -90 dBFS RMS sits 60 dB or more under the loudest gunfire and, once the user sets the volume so that a volley is comfortable, below the noise of a quiet room. The documented ambient sound that requirement R06 and gate Q13 keep in the empty woods exists in the signal but is very probably not heard. The opposite end: the planner puts a Napoleon at 500 m at ' + ('n/a' if not nap else f(nap['plan_level_db_spl'][0])) + ' dB SPL, which is ' + ('n/a' if not nap else f(nap['plan_level_db_spl'][0] - 118)) + ' dB above full scale before the limiter; the limiter and the ceiling then flatten the drop with distance (measured peak drop 500 m to 2 km ' + ('n/a' if not nap else f(nap['measured_peak_drop_db'][0])) + ' dB against ' + ('n/a' if not nap else f(nap['plan_drop_db'][0])) + ' dB planned). Ordering with distance stays monotonic (checked), the magnitude of the fall-off does not for close, loud guns.',
                'Not changed: raising the beds or lowering the guns is a mix decision (it departs from the physical level scale the planner computes) and the PDF leaves it open. Options for the owner: a bed trim of about +30 dB (beds then at about -55 dBFS RMS), a gentler master compressor, or a user-facing loudness/dynamic range setting. Only a listening session can set it; the numbers above are the starting point.'))
    # F7 latency
    fit = chk.get('probe-fit-87F')
    out.append(('F7', 'INFO', 'REPORTED', 'Sound delay is exact in slope; there is a constant processing latency of about ' + (f(fit['latency_intercept_ms']) if fit else 'n/a') + ' ms',
                'Pulse probes at 50 m to 5 km at 87 F, and at 50 F and 68 F (section 5.2): the arrival time against distance has a slope of 1 / c within ' + (f"{abs(fit['slope_rel_error'])*100:.4f}" if fit else 'n/a') + ' percent at 87 F, and c recovered from the slope is ' + (f(fit['c_from_slope_ms'], 2) if fit else 'n/a') + ' m/s against ' + (f(fit['c_model_ms'], 2) if fit else 'n/a') + ' m/s modelled; the other two temperatures agree. On top there is a constant offset of about ' + (f(fit['latency_intercept_ms']) if fit else 'n/a') + ' ms, the DynamicsCompressor\'s fixed 6 ms look-ahead plus panner and filter delay. It is the same for every distance, so relative timing between sources is untouched; it is 2.4 m of sound travel and below one video frame. `battleHeard()` already adds the context\'s output latency but not this look-ahead.',
                'Not changed. If the owner wants the picture to follow the sound to the millisecond, add 6 ms to `outputLatencyS` in `webaudio.mjs`.'))
    # F8 shot attack shape
    out.append(('F8', 'INFO', 'REPORTED', 'A synthesized shot\'s measured onset is later than its marked main moment by the length of its own attack',
                'The 5 percent-of-peak onset of the dry musket and cannon buffers lies before and after their `mainAtSamples` marker by several milliseconds (section 5.2, second table); after taking out the attack offset and the constant latency every single-shooter scene is within 15 ms of distance / c, except where noted in the table. The engine aligns the marker, not the onset; this is as designed.', ''))
    # F9 HRTF
    out.append(('F9', 'WARN', 'REPORTED (cannot be settled by this audit)', 'The HRTF panner cannot be measured offline',
                'Section 5.5. With HRTF voices on, the same scene rendered in Chromium\'s `OfflineAudioContext` gave silence, 3 percent or full level on successive runs (the equal-power path is stable). The product uses HRTF for the nearest 40 voices under 900 m, so the near, loud tier of a live session was not measured. Whether the live context has the same start-up gap (the first voices after the HRTF database loads) needs a real-time check: it is on `BROWSER-VERIFICATION-LIST-AUDIO.md`.', ''))
    # F10 recordings
    rec = res.get('recordings', [])
    fails = [r for r in rec if r['status'] == 'FAIL']
    sp = (res.get('recordings_spread_all') or {}).get('all') or {}
    out.append(('F10', 'WARN', 'REPORTED (third-party files)', f"{len(fails)} of the {len(rec)} recordings fail, {sum(1 for r in rec if r['status']=='WARN')} warn; the set spans {f(sp.get('range_lu'))} LU",
                'Failing: ' + '; '.join(f"`{short(r['file'])}` ({codes(r)})" for r in fails) + '. The two musket recordings are brick-walled (integrated loudness -7.7 and -2.6 LUFS, 143 and 3204 samples beyond full scale in the 128 kbps preview decode) and one carries a DC offset of 4.9 percent; most of the Commons bugle calls carry 2 to 5 s of trailing silence and about 0.2 to 0.8 s of leading silence; two reenactment WAVs are 8 kHz (4 kHz bandwidth). The Freesound files are the site\'s 128 kbps previews, not the lossless originals (ledger `BL-FS-ORIGINALS`). The loudest and quietest files differ by ' + f(sp.get('range_lu')) + ' LU. Nothing loads them today, so no visitor hears any of this; if the opt-in load is ever switched on, each needs a loudness normalisation and trimming, which the slicer does for onsets and peak only.',
                f"Not changed: the files are third-party and unmodified; {sum(1 for r in rec if r['sha256_matches_ledger'])} of {len(rec)} match the sha256 in their ledger row ({sum(1 for r in rec if r['sha256_matches_ledger'] is False)} differ)."))
    # F11 immersive
    d, c, cm, mx, mxx, mix = (site.get(n) for n in ('site-immersive-drone-only-default', 'site-immersive-cannon-default', 'site-immersive-cannon-max', 'site-immersive-mix-default', 'site-immersive-mix-max', 'site-immersive-musket6-default'))
    if d and c and mx and mxx and mix:
        out.append(('F11', 'WARN', 'REPORTED (deferred by an earlier decision)', 'Immersive page: no limiter, and what it plays is mostly below the range of small speakers',
                    f"Default slider (55): drone alone {f(d['measure']['peak_dbfs'])} dBFS peak and {f(d['energy_below_100hz_pct'],0)} percent of its energy below 100 Hz; `cannonBoom` {f(c['measure']['peak_dbfs'])} dBFS peak (the Tranche 0 note estimated about -26 dBFS), {f(c['energy_below_100hz_pct'],0)} percent of its energy below 100 Hz; `musketCrackle(6)` {f(mix['measure']['peak_dbfs'])} dBFS peak, 99 percent above 900 Hz. Worst overlap the page can schedule (three cannons and three crackles inside four seconds) peaks at {f(mx['measure']['peak_dbfs'])} dBFS at the default slider and {f(mxx['measure']['peak_dbfs'])} dBFS at slider 100, true peak {f(mxx['measure']['true_peak_dbtp'])} dBTP: no clipping in any case, so the missing limiter is not an overload risk at these settings. The balance is the finding: the crackle is about {f(mix['measure']['peak_dbfs']-c['measure']['peak_dbfs'])} dB louder in peak than the cannon, and a phone or laptop speaker barely reproduces what is under about 150 Hz, so the cannon and the drone are likely to be close to inaudible there.",
                    'Not changed: the Tranche 0 decision (O-T0-7) defers the limiter, ceiling, fade-in and content warning, and the page is part of the published baseline that must stay identical until the owner decides. The pause fix of that tranche (`audioCtx.suspend()`) cuts the signal without a fade: a click on pause is possible and only an ear can say whether it is audible.'))
    jk = site.get('site-map-cannon-button-jk')
    if jk:
        out.append(('F12', 'INFO', 'REPORTED', 'Map cannon button: a 60 to 20 Hz sawtooth sweep and a 0.15 s noise burst, straight to the output',
                    f"Peak {f(jk['measure']['peak_dbfs'])} dBFS, true peak {f(jk['measure']['true_peak_dbtp'])} dBTP, {f(jk['energy_below_100hz_pct'],0)} percent of the energy below 100 Hz; the 1.8 s sweep runs below the range of most speakers, so what is heard on small speakers is the 0.15 s noise burst. It fires every 4 s while any Union and Confederate units are within 40 px. No ceiling or limiter; peak is under full scale.", 'Not changed (published baseline).'))
    out.append(('F13', 'INFO', 'REPORTED', 'The synthesized shots have a small net positive area (a pressure step by design)',
                'The musket, cannon and burst models include a low-frequency thump described as a pressure step (PDF S.1: "low-frequency thump"); each shot has a net area of about 0.1 to 0.2 percent of its peak times its length, and many overlapping shots add up to a mean offset of 0.5 to 0.6 percent of full scale on the output of the 150-gun and 1000-man scenes (WARN `DC`). It costs no audible headroom (-46 dBFS), but it is infrasonic energy a speaker spends excursion on. It follows from the documented synthesis recipe, so it is left as designed; a 15 Hz high-pass on the dry shots would remove it.', ''))
    out.append(('F14', 'INFO', 'REPORTED (gap already registered)', 'The bugle returns no sound, by design',
                '`signal.bugle` has no transcribed notation (AUD-G02), so the bank returns null and the planner would stay silent; only the drum, and the recordings if loaded, make a signal. This is the visible gap the Law requires, not a defect.', ''))
    out.append(('F15', 'INFO', 'REPORTED', 'The staged Battle Theatre build is older than the source',
                '`deliver/bt-staging/dist/app/src/audio3d` differs from `docs/battle-theatre/app/src/audio3d` in `catalog.mjs`, `dsp.mjs`, `index.mjs` and `provenance.mjs` (and has no `far.mjs`), so the staged zip neither has this session\'s fixes nor the later engine work. The next staged build picks both up.', ''))
    return out

def requirements_table(res):
    sc = by_name(res.get('scenes', []))
    chk = res.get('scene_checks') or {}
    fit = chk.get('probe-fit-87F')
    amb = [sc[n] for n in ('ambience-day', 'ambience-night') if n in sc]
    rows = [
        ['Gate Q13 / PDF S.2: delay = distance / c(T)', 'Pulse probes 50 m to 5 km at 50, 68 and 87 F', 'MEASURED: slope within ' + (f"{abs(fit['slope_rel_error'])*100:.4f}" if fit else 'n/a') + ' percent of 1 / c, constant latency ' + (f(fit['latency_intercept_ms']) if fit else 'n/a') + ' ms (F7)'],
        ['Gate Q13 / PDF S.2: attenuation falls with distance', 'Single musket 100, 500, 2000 m; Napoleon 500, 2000, 5000 m; volleys', 'MEASURED: monotonic in every series; magnitude compressed for loud close guns (F6)'],
        ['PDF S.2: air absorption, ground effect', 'Planner SPL against ISO 9613 inside `audio3d.test.mjs` (69 node tests); in the render, the filter cut-off per distance in the JSON', 'The node tests check the model against the standard; this audit checks only that what the graph outputs follows the plan (section 5.3)'],
        ['PDF S.4 / R06: woods without events are silent except documented ambience', 'Bed scenes contain no events: ' + ', '.join(f"{r['name']} ({r['meta'].get('events_planned')} events)" for r in amb), 'MEASURED: only the beds are in the output; their level is at the edge of audibility (F6)'],
        ['PDF S.1: black-powder shots synthesized, tier-marked', 'Every shot family rendered dry, all variants', 'MEASURED for level, clipping, DC, ends, spectrum; whether it sounds like black powder is NOT measurable here'],
        ['PDF S.3: acoustic shadows only as scenarios', 'Not rendered (terrain hooks need the DEM; node tests cover them)', 'NOT AUDITED here'],
        ['PDF S.6: music only what the period sources document', 'Bugle returns nothing (F14); drum rendered', 'MEASURED (drum), gap visible (bugle)'],
        ['OA05 real weapon audio per shot / DEC-001 labelling', 'Recordings are not loaded by any page; labelling is a flag (`AUDIO_CONFIG.labelMode`)', 'Not an audio-quality question; DEC-001 is not touched'],
        ['OA01 no leaked audio on Back', 'Not rendered here', 'Covered by `audio-host.test.mjs` (`liveNodes() === 0`), which still passes with the ceiling stage'],
        ['Q23 marking', 'Not an audio measurement', 'NOT AUDITED here'],
    ]
    return tbl(['requirement / gate', 'what was measured', 'result'], rows)

HUMAN_EAR = [
    'whether a synthesized musket, Napoleon, shell burst or volley sounds like black powder fired in the open (timbre, realism), or like noise with an envelope; the spectral centroid comparison against the recordings in `audio3d.test.mjs` is a proxy, not an answer;',
    'whether the ambience at the physically correct level can be heard at a comfortable volume, and how loud it should be relative to gunfire (F6); the audit shows the numbers, a listener sets the balance;',
    'whether the reverb, the echo taps and the folded "wall of fire" bed sound natural or like a processed loop, and whether a bed that is re-triggered every 10 to 14 s is noticeable as a loop;',
    'localisation with HRTF on headphones (F9), the Doppler of a passing shell, and whether the shell flight loop reads as a flight;',
    'the intelligibility and character of the command voices (formant synthesis of documented words), the crowd cheers and the rebel yell, the horses and the drum roll, and how the bugle gap (F14) feels in a scene;',
    'whether the equal-power cross-fades, the ceiling and the removal of DC left no audible artefact (they are below the threshold of every objective check, which is not the same as inaudible);',
    'the click on pause of the immersive page (`audioCtx.suspend()` without a fade), the start of each one-shot, and any pop at the moment a voice is stolen;',
    "comfort and hearing safety at the owner's own playback level and equipment: a 118 dB SPL full scale is a calibration, not a guarantee of what the speakers do;",
    'how all of it plays together through the host mixer (master, music, effects, voices, duck) in a live session, which this audit did not render (it measures the engine output at host master 1.0; the mixer scales that by 0.64 at its defaults).',
]

def tail(res, before):
    L = []
    L.append('## 9. Requirements and gates against the audit\n')
    L.append(requirements_table(res))
    L.append('\n## 10. Tests and re-measurement\n')
    L.append('* `python -m pytest tools/audio/test_audio_audit.py -q`: 18 tests (measurements against signals with known answers: ITU reference loudness, third-octave calibration, flat-top clipping against a low normalised sine, DC, silence, loop seam and level step, equal-power against linear cross-fade, delay helper, ffmpeg round trip; and two tests that render the engine in Chromium: output never above 0.8414 for the near-field scenes, delay slope equals 1 / c).')
    L.append('* `node --test` on `audio3d.test.mjs`, `audio-host.test.mjs`, `audio-duck.test.mjs` and `audio3d-round2.test.mjs` (in `docs/battle-theatre/app/tests`): 69 tests, all pass; two new ones (output ceiling curve and wiring, equal-power `makeLoop`); the three mock audio contexts gained `createWaveShaper` and one connection assertion in `audio-host.test.mjs` follows the new stage.')
    L.append('* The "after" columns above are the full audit re-run after the fixes.\n')
    L.append('## 11. What a human ear is still needed for\n')
    L.append('A script measures level, clipping, spectrum and timing. It cannot say:\n')
    for t in HUMAN_EAR:
        L.append('* ' + t)
    L.append('\nThe full-session listening list is `docs/battle-theatre/app/BROWSER-VERIFICATION-LIST-AUDIO.md`.\n')
    L.append('## 12. Reproduce\n')
    L.append('```\npython tools/audio/audio_audit.py --repo . --render-dir <scratch dir> --json docs/release/AUDIO-AUDIT-2026-12-24.json --report docs/release/AUDIO-AUDIT-2026-12-24.md\n```\nNeeds `ffmpeg`, `ffprobe`, numpy, Node 22 and Playwright with its Chromium (`--no-sandbox` is passed). About 6 minutes; the renders (about 600 MB of float WAV) go to `--render-dir` and are not committed. The exit status is 1 when a procedural or site asset still FAILs (the third-party recordings are reported but do not set it). Offline renders of the engine are deterministic to the sample for the equal-power path; the reverb tail varies in the last bits between runs.\n')
    return '\n'.join(L)

def write_report(res, path, before=None):
    head, items = build_head(res, before)
    items = items + reported(res, before)
    L = [head, '\n'.join(f'### {fid} [{lvl}] {title}\n\nStatus: **{state}**.\n\n{evid}\n\n' + ((('Fix: ' + fix if state.startswith('FIXED') else fix) + '\n') if fix else '') for fid, lvl, state, title, evid, fix in items)]
    L.append('## 5. Procedural audio: scenes through the shipped graph\n')
    L.append(sec_scenes(res, before))
    L.append('\n' + sec_hrtf(res))
    L.append('\n## 6. Recordings: every file\n')
    L.append(sec_recordings(res))
    L.append('\n## 7. Procedural bank: every sound id\n')
    L.append(sec_dry(res))
    L.append('\n## 8. Main site\n')
    L.append(sec_site(res))
    L.append('\n' + tail(res, before))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text('\n'.join(L), encoding='utf-8')
