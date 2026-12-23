#!/usr/bin/env python3
"""Objective audio audit of every audio asset of the product (Battle Theatre and main site).

It stands in for a listening review that no script can do by ear. It MEASURES (codec, rate, channels, duration, EBU R128 loudness and true peak, clipping,
leading/trailing silence, DC offset, third-octave balance, loop seams, loudness spread) and it CHECKS the physics the requirements name (sound delay =
distance / speed of sound, level fall-off with distance, silence in empty woods apart from documented ambience). It cannot judge timbre, realism or taste.

Inputs, all under the repository root:
  * 42 recordings   docs/battle-theatre/audio/pilot*/ (ledgered stand-ins; none is loaded by the shipped build, see the report)
  * procedural      docs/battle-theatre/app/src/audio3d/ rendered in headless Chromium with an OfflineAudioContext (tools/audio/render_scenes.mjs):
                    every dry bank buffer, and scenes through the shipped graph (volleys at 100 m / 500 m / 2 km, artillery, ambience by day and night, near-field stress)
  * main site       legacy/dist/immersive.html and the map bundle's cannon button, run with a seeded random generator

Usage:
  python tools/audio/audio_audit.py --repo <root> [--out <dir>] [--json docs/release/AUDIO-AUDIT-2026-12-24.json] [--report docs/release/AUDIO-AUDIT-2026-12-24.md] [--render-dir <dir>]
Exit status: 0 when no procedural or site asset FAILs, 1 otherwise (WARN does not fail; FAILs of the third-party recordings are reported but cannot be repaired in the repository, so they do not set the status).
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, os, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

FLOOR_DB = -200.0
CLIP_LEVEL = 0.999
TAU = 2 * math.pi

# ----------------------------------------------------------------------------------------------------------------------- thresholds (declared; the report prints them)
THRESH = {
    'clip_run_fail': 3,            # consecutive samples at or above CLIP_LEVEL on one channel = clipped
    'over_fail_render': 1.0,       # a rendered output sample beyond full scale is a digital over (the hardware or OS clamps it)
    'true_peak_warn_dbtp': -1.0,   # EBU R128 s1 / ITU-R BS.1770 recommended ceiling
    'dc_warn': 0.005, 'dc_fail': 0.02,
    'lead_silence_warn_s': 0.5, 'trail_silence_warn_s': 2.0, 'loop_edge_silence_warn_s': 0.05,
    'seam_d2_ratio_fail': 1.0, 'seam_level_jump_warn_db': 3.0, 'loop_dip_warn_db': 2.5,
    'edge_end_warn_db': -40.0, 'edge_end_fail_db': -26.0,   # last sample re peak of a one-shot: a cut-off tail is a click
    'probe_latency_min_s': -0.001, 'probe_latency_max_s': 0.020,   # audit's own tolerance (the plan gives none): a 2 ms pulse arrives at distance / c plus a constant processing latency of 0 to 20 ms
    'probe_slope_tol': 0.002,                                # and the slope of arrival time against distance equals 1 / c within 0.2 percent
    'shot_delay_warn_s': 0.015,                              # a synthesized shot, compared with its own dry attack shape: within 15 ms
    'clip_fraction_fail': 1e-3,    # 0.1 percent of the samples at or beyond full scale
    'variant_rms_spread_warn_db': 6.0,
    'family_lufs_spread_warn_lu': 12.0,
}

# ----------------------------------------------------------------------------------------------------------------------- decoding and ffmpeg
def run(cmd, inp=None, check=True):
    r = subprocess.run(cmd, input=inp, capture_output=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed ({r.returncode}): {r.stderr.decode(errors='replace')[-400:]}")
    return r

def ffprobe(path):
    r = run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', str(path)])
    j = json.loads(r.stdout)
    s = next(s for s in j['streams'] if s.get('codec_type') == 'audio')
    f = j.get('format', {})
    dur = float(s.get('duration') or f.get('duration') or 0)
    return {
        'codec': s.get('codec_name'), 'container': f.get('format_name'), 'sample_rate': int(s['sample_rate']), 'channels': int(s['channels']),
        'channel_layout': s.get('channel_layout'), 'duration_s': dur, 'bit_rate': int(s['bit_rate']) if s.get('bit_rate') not in (None, 'N/A') else (int(f['bit_rate']) if f.get('bit_rate') not in (None, 'N/A') else None),
        'sample_fmt': s.get('sample_fmt'), 'bits_per_raw_sample': s.get('bits_per_raw_sample'), 'bytes': int(f.get('size', 0)) if f.get('size') else Path(path).stat().st_size,
    }

def decode(path, sr=None, ch=None):
    """Decode to float32 [n, ch] at the file's own rate and channel count (the native samples, nothing resampled or mixed unless asked)."""
    info = ffprobe(path)
    rate, nch = sr or info['sample_rate'], ch or info['channels']
    r = run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-acodec', 'pcm_f32le', '-ar', str(rate), '-ac', str(nch), '-'])
    x = np.frombuffer(r.stdout, dtype='<f4').reshape(-1, nch).astype(np.float64)
    return x, rate

def to_db(v):
    return FLOOR_DB if v <= 1e-12 else 20 * math.log10(v)

def _num(s):
    return None if s is None or s.strip() in ('-inf', 'nan') else float(s)

def ebur128(x, sr):
    """EBU R128 through ffmpeg (ebur128=peak=true) on the decoded samples: integrated LUFS, loudness range, true peak (dBTP). None where the signal is under the gate or under 400 ms."""
    if x.shape[0] < sr * 0.4:
        return {'lufs': None, 'lra': None, 'true_peak_dbtp': None, 'note': 'shorter than 400 ms: R128 integrated loudness is undefined'}
    raw = x.astype('<f4').tobytes()
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(sr), '-ac', str(x.shape[1]), '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], inp=raw)
    t = r.stderr.decode(errors='replace')
    t = t[t.rfind('Summary:'):] if 'Summary:' in t else t
    def g(pat):
        m = re.search(pat, t)
        return _num(m.group(1)) if m else None
    lufs = g(r'\bI:\s+(-?[\d.]+|-inf)\s+LUFS')
    note = None
    if lufs is not None and lufs <= -69.99:      # ffmpeg prints the gate floor (-70.0) when nothing is above the absolute gate
        lufs, note = None, 'under the -70 LUFS absolute gate: integrated loudness is undefined'
    return {'lufs': lufs, 'lra': g(r'LRA:\s+(-?[\d.]+|-inf)\s+LU\b'), 'true_peak_dbtp': g(r'True peak:\s*\n\s*Peak:\s+(-?[\d.]+|-inf)\s+dBFS'), 'note': note}

# ----------------------------------------------------------------------------------------------------------------------- measurements
def clip_stats(x):
    """Clipping. A clipped run is >= 3 consecutive samples on one channel at or above 0.999 whose neighbours are identical to float precision (a flat top: a low-frequency sine normalised to
    full scale has several samples at 0.999 too, but they still move). Lossy decoders turn a clipped master into overshoot instead of a flat top, so over-full-scale samples and the
    fraction of samples at or above 0.999 are reported as well. |x| > 1 is beyond full scale: the hardware or OS clamps it."""
    a = np.abs(x)
    hit = a >= CLIP_LEVEL
    runs = 0
    for c in range(x.shape[1]):
        h = hit[:, c].copy()
        if not h.any():
            continue
        v = x[:, c]
        flat = np.zeros_like(h)
        flat[1:] = np.abs(np.diff(v)) < 1e-7
        h2 = (h & (flat | np.roll(flat, -1))).astype(np.int8)
        d = np.diff(np.concatenate(([0], h2, [0])))
        starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
        runs += int(np.sum((ends - starts) >= THRESH['clip_run_fail']))
    n = max(1, a.size)
    return {'samples_at_or_over_0.999': int(hit.sum()), 'clip_fraction': float(hit.sum() / n), 'clip_runs_ge3': runs, 'samples_over_1.0': int((a > 1.0).sum()), 'max_abs': float(a.max()) if a.size else 0.0}

def silence_edges(x, sr, rel_db=-60.0):
    """Leading and trailing silence: time until / since the mono-max envelope first / last exceeds peak + rel_db."""
    m = np.max(np.abs(x), axis=1)
    pk = m.max() if m.size else 0.0
    if pk <= 0:
        return {'lead_s': len(m) / sr, 'trail_s': len(m) / sr, 'threshold_dbfs': FLOOR_DB, 'all_silent': True}
    thr = pk * 10 ** (rel_db / 20)
    idx = np.where(m > thr)[0]
    return {'lead_s': float(idx[0] / sr), 'trail_s': float((len(m) - 1 - idx[-1]) / sr), 'threshold_dbfs': to_db(thr), 'all_silent': False}

def dc_stats(x):
    mean = x.mean(axis=0)
    rms = float(np.sqrt(np.mean(x ** 2))) if x.size else 0.0
    return {'dc_per_channel': [float(v) for v in mean], 'dc_max_abs': float(np.max(np.abs(mean))), 'dc_dbfs': to_db(float(np.max(np.abs(mean)))), 'dc_re_rms': float(np.max(np.abs(mean)) / rms) if rms > 0 else 0.0}

THIRD_OCT_CENTRES = [c for c in [25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000, 20000]]

def third_octave(x, sr, nfft=16384):
    """Average power per third-octave band (dBFS, a full-scale sine reads 0 dB), from a Welch estimate of the channel-mean power. Bands above Nyquist are None."""
    n = x.shape[0]
    nf = nfft
    while nf > 2048 and nf > n * 2:
        nf //= 2
    win = np.hanning(nf)
    hop = nf // 2
    psd = np.zeros(nf // 2 + 1)
    frames = 0
    for ch in range(x.shape[1]):
        sig = x[:, ch]
        starts = list(range(0, max(1, n - nf + 1), hop)) or [0]
        for s in starts:
            seg = sig[s:s + nf]
            if seg.shape[0] < nf:
                seg = np.pad(seg, (0, nf - seg.shape[0]))
            sp = np.fft.rfft(seg * win)
            psd += (np.abs(sp) ** 2) / (np.sum(win ** 2) * nf) * 2      # mean-square per bin (a unit sine gives 0.5 in total)
            frames += 1
    psd /= max(frames, 1)
    freqs = np.fft.rfftfreq(nf, 1 / sr)
    out = []
    k = 2 ** (1 / 6)
    for c in THIRD_OCT_CENTRES:
        lo, hi = c / k, c * k
        if lo >= sr / 2:
            out.append(None)
            continue
        ms = float(psd[(freqs >= lo) & (freqs < hi)].sum())
        out.append(10 * math.log10(ms * 2 + 1e-30) if ms > 0 else FLOOR_DB)    # *2 so a full-scale sine is 0 dBFS
    return out

def band_groups(bands_db):
    """Energy share (percent) in five groups: below 250 Hz, 250-1k, 1k-4k, 4k-10k, above 10k."""
    edges = [(0, 250), (250, 1000), (1000, 4000), (4000, 10000), (10000, 1e9)]
    tot = 0.0
    parts = [0.0] * 5
    for c, b in zip(THIRD_OCT_CENTRES, bands_db):
        if b is None or b <= FLOOR_DB:
            continue
        p = 10 ** (b / 10)
        tot += p
        for i, (lo, hi) in enumerate(edges):
            if lo <= c < hi:
                parts[i] += p
                break
    return [round(100 * p / tot, 2) if tot > 0 else 0.0 for p in parts]

def centroid_rolloff(x, sr):
    """Spectral centroid and 95 percent rolloff of the channel mean (first 65536 samples, Hann window)."""
    m = x.mean(axis=1)[:65536]
    if len(m) < 16:
        return {'centroid_hz': None, 'rolloff95_hz': None}
    sp = np.abs(np.fft.rfft(m * np.hanning(len(m))))
    f = np.fft.rfftfreq(len(m), 1 / sr)
    p = sp ** 2
    tot = p.sum()
    if tot <= 0:
        return {'centroid_hz': None, 'rolloff95_hz': None}
    cum = np.cumsum(p) / tot
    return {'centroid_hz': float((f * p).sum() / tot), 'rolloff95_hz': float(f[min(len(f) - 1, np.searchsorted(cum, 0.95))])}

def max_internal_gap(x, sr, rel_db=-40.0, win_s=0.01):
    """Longest stretch inside the buffer whose 10 ms RMS is more than 40 dB under the buffer's loudest 10 ms (the natural gaps of a sparse bed such as birdsong)."""
    m = x.mean(axis=1)
    w = max(8, int(sr * win_s))
    nwin = len(m) // w
    if nwin < 2:
        return 0.0
    e = np.sqrt((m[:nwin * w].reshape(nwin, w) ** 2).mean(axis=1))
    quiet = e < e.max() * 10 ** (rel_db / 20)
    best = cur = 0
    for q in quiet:
        cur = cur + 1 if q else 0
        best = max(best, cur)
    return best * w / sr

def loop_dip(x, sr, head_s=0.6):
    """Level dip inside the first `head_s` of a loop (100 ms RMS, 50 ms hop) against the median level, and whether the quietest window of the whole loop lies there. A linear cross-fade of two
    uncorrelated noises dips 3 dB in the middle of the fade; an equal-power fade does not. None for sparse beds whose median window is itself near silence."""
    m = x.mean(axis=1)
    w, hop = max(8, int(sr * 0.1)), max(4, int(sr * 0.05))
    if len(m) < 6 * w:
        return None
    r = np.array([math.sqrt(float(np.mean(m[i:i + w] ** 2))) for i in range(0, len(m) - w, hop)])
    db = 20 * np.log10(r + 1e-12)
    med = float(np.median(db))
    if med < -60:
        return None
    k = max(1, int(head_s / (hop / sr)))
    head = db[:k]
    return {'dip_db': float(med - head.min()), 'min_in_head': bool(int(np.argmin(db)) < k), 'at_s': float((int(np.argmin(head)) * hop + w / 2) / sr)}

def seam_report(x, sr, ms=20.0):
    """Loop seam: play the end into the start. d2_ratio = |second difference| at the join over the 99.9th percentile of |second difference| elsewhere (> 1 means the join is the sharpest
    event in the buffer: an audible click). step_ratio = jump between last and first sample over the RMS sample-to-sample step. level_jump_db = RMS of last 20 ms against first 20 ms (and 400 ms against 400 ms: a 20 ms window of noise is itself uncertain by several dB)."""
    m = x.mean(axis=1) if x.shape[1] > 1 else x[:, 0]
    n = len(m)
    w = max(8, int(sr * ms / 1000))
    if n < 4 * w:
        return None
    step = abs(m[0] - m[-1])
    d1 = np.diff(m)
    typ = float(np.sqrt(np.mean(d1 ** 2))) or 1e-12
    circ = np.concatenate((m[-4:], m[:4]))
    d2_join = float(np.max(np.abs(np.diff(circ, 2))))
    d2_all = np.abs(np.diff(m, 2))
    ref = float(np.percentile(d2_all, 99.9)) or 1e-12
    head, tail = float(np.sqrt(np.mean(m[:w] ** 2))), float(np.sqrt(np.mean(m[-w:] ** 2)))
    w2 = max(8, int(sr * 0.4)); head2, tail2 = float(np.sqrt(np.mean(m[:w2] ** 2))), float(np.sqrt(np.mean(m[-w2:] ** 2)))
    return {'step_ratio': float(step / typ), 'd2_ratio': float(d2_join / ref), 'level_jump_db': float(to_db(tail) - to_db(head)) if head > 0 and tail > 0 else 0.0, 'level_jump_400ms_db': float(to_db(tail2) - to_db(head2)) if head2 > 0 and tail2 > 0 else 0.0, 'first_last_ms': ms}

def edge_report(x, sr):
    """One-shot edges: last sample and first sample re the file peak (an end that is not at zero is a click when the voice stops)."""
    m = np.max(np.abs(x), axis=1)
    pk = float(m.max()) or 1e-12
    w = max(1, int(sr * 0.005))
    return {'first_re_peak_db': to_db(float(m[0]) / pk), 'last_re_peak_db': to_db(float(m[-1]) / pk), 'last5ms_rms_re_peak_db': to_db(float(np.sqrt(np.mean(m[-w:] ** 2))) / pk)}

def active_rms_dbfs(x, sr, win_s=0.05, rel_db=-30.0):
    """RMS over the windows within `rel_db` of the loudest 50 ms window (an 'active' level that ignores silence and tails; loudness gating is undefined for short sounds)."""
    m = x.mean(axis=1) if x.shape[1] > 1 else x[:, 0]
    w = max(8, int(sr * win_s))
    if len(m) < w:
        return to_db(float(np.sqrt(np.mean(m ** 2)))) if len(m) else FLOOR_DB
    nwin = len(m) // w
    e = (m[:nwin * w].reshape(nwin, w) ** 2).mean(axis=1)
    thr = e.max() * 10 ** (rel_db / 10)
    sel = e[e >= thr]
    return 10 * math.log10(float(sel.mean()) + 1e-30)

def measure(x, sr, loop=False, window=None, full=True):
    """All objective measures of one signal (decoded float samples [n, ch])."""
    if window is not None:
        a, b = int(window[0] * sr), int(window[1] * sr)
        x = x[a:b]
    pk = float(np.max(np.abs(x))) if x.size else 0.0
    rms = float(np.sqrt(np.mean(x ** 2))) if x.size else 0.0
    m = {
        'samples_total': int(x.size), 'duration_s': x.shape[0] / sr, 'peak_dbfs': to_db(pk), 'rms_dbfs': to_db(rms), 'crest_db': to_db(pk) - to_db(rms) if rms > 0 else None,
        'active_rms_dbfs': active_rms_dbfs(x, sr), **clip_stats(x), **silence_edges(x, sr), **dc_stats(x),
    }
    m.update(ebur128(x, sr))
    if full:
        b = third_octave(x, sr)
        m['third_octave_dbfs'] = {str(c): (None if v is None else round(v, 2)) for c, v in zip(THIRD_OCT_CENTRES, b)}
        m['band_share_pct'] = dict(zip(['lt250', '250-1k', '1k-4k', '4k-10k', 'gt10k'], band_groups(b)))
        m['spectrum'] = centroid_rolloff(x, sr)
        m['edges'] = edge_report(x, sr)
        m['seam'] = seam_report(x, sr) if loop else None
        m['max_internal_gap_s'] = max_internal_gap(x, sr) if loop else None
        m['loop_dip'] = loop_dip(x, sr) if loop else None
    return m

# ----------------------------------------------------------------------------------------------------------------------- verdicts
def verdicts(m, kind, loop=False, rendered=False):
    """Objective verdicts for one asset. kind: 'recording' | 'dry' | 'scene' | 'site'. Returns list of (level, code, text); level FAIL or WARN."""
    out = []
    if m.get('clip_runs_ge3', 0) > 0:
        out.append(('FAIL', 'CLIP-RUN', f"{m['clip_runs_ge3']} flat-topped run(s) of >= {THRESH['clip_run_fail']} samples at full scale (peak {m['peak_dbfs']:.1f} dBFS)"))
    elif kind != 'dry' and (m.get('samples_over_1.0', 0) + m.get('samples_at_or_over_0.999', 0)) / max(1, m.get('samples_total', 1)) >= THRESH['clip_fraction_fail'] and m.get('samples_at_or_over_0.999', 0) > 0:
        out.append(('FAIL', 'CLIP-HEAVY', f"{m['clip_fraction']*100:.2f} percent of samples at or beyond full scale (peak {m['peak_dbfs']:.1f} dBFS): a clipped or over-limited master"))
    elif m.get('samples_at_or_over_0.999', 0) > 0 and kind != 'dry':
        out.append(('WARN', 'CLIP-SAMPLES', f"{m['samples_at_or_over_0.999']} sample(s) at or above 0.999"))
    if m.get('samples_over_1.0', 0) > 0 and kind != 'dry':
        lvl = 'FAIL' if kind in ('scene', 'site') else 'WARN'
        out.append((lvl, 'OVER-FS', f"{m['samples_over_1.0']} sample(s) beyond full scale (max |x| {m['max_abs']:.3f})" + ('' if kind in ('scene', 'site') else ' (lossy decoder overshoot; playback clamps)')))
    tp = m.get('true_peak_dbtp')
    if tp is not None and tp > THRESH['true_peak_warn_dbtp'] and kind != 'dry':     # dry buffers are source material normalised to 0 dBFS; the plan gain and the output ceiling act after them
        out.append(('WARN', 'TRUE-PEAK', f"true peak {tp:.1f} dBTP is above {THRESH['true_peak_warn_dbtp']:.0f} dBTP"))
    if m['dc_max_abs'] >= THRESH['dc_fail']:
        out.append(('FAIL', 'DC', f"DC offset {m['dc_max_abs']:.4f} ({m['dc_dbfs']:.1f} dBFS)"))
    elif m['dc_max_abs'] >= THRESH['dc_warn'] or (m['dc_re_rms'] >= 0.25 and m['dc_max_abs'] >= 1e-3):
        out.append(('WARN', 'DC', f"DC offset {m['dc_max_abs']:.4f} ({m['dc_dbfs']:.1f} dBFS, {m['dc_re_rms']*100:.0f} percent of RMS)"))
    if m.get('all_silent'):
        out.append(('FAIL', 'SILENT', 'the signal is digital silence'))
        return out
    if loop:
        edge_gap = m['lead_s'] + m['trail_s']
        if edge_gap > THRESH['loop_edge_silence_warn_s'] and edge_gap > (m.get('max_internal_gap_s') or 0) + 0.1:
            out.append(('WARN', 'LOOP-GAP', f"silence across the loop join (trail {m['trail_s']*1000:.0f} ms + lead {m['lead_s']*1000:.0f} ms) is longer than the longest gap inside the buffer ({(m.get('max_internal_gap_s') or 0)*1000:.0f} ms): a gap at every repeat"))
        dp = m.get('loop_dip')
        if dp and dp['dip_db'] > THRESH['loop_dip_warn_db'] and dp['min_in_head']:
            out.append(('WARN', 'LOOP-DIP', f"level dips {dp['dip_db']:.1f} dB about {dp['at_s']:.2f} s into the loop (the cross-fade is not equal-power)"))
        s = m.get('seam')
        if s:
            if s['d2_ratio'] > THRESH['seam_d2_ratio_fail']:
                out.append(('FAIL', 'LOOP-CLICK', f"seam click: join is {s['d2_ratio']:.2f}x the sharpest event elsewhere (step ratio {s['step_ratio']:.1f})"))
            if abs(s['level_jump_db']) > THRESH['seam_level_jump_warn_db'] and abs(s['level_jump_400ms_db']) > THRESH['seam_level_jump_warn_db']:
                out.append(('WARN', 'LOOP-LEVEL', f"level jumps {s['level_jump_db']:+.1f} dB (20 ms windows) and {s['level_jump_400ms_db']:+.1f} dB (100 ms windows) across the seam"))
    elif kind in ('recording', 'dry'):
        if m['lead_s'] > THRESH['lead_silence_warn_s']:
            out.append(('WARN', 'LEAD-SILENCE', f"{m['lead_s']:.2f} s of leading silence"))
        if m['trail_s'] > THRESH['trail_silence_warn_s']:
            out.append(('WARN', 'TRAIL-SILENCE', f"{m['trail_s']:.2f} s of trailing silence"))
        e = m.get('edges')
        if e:
            if e['last_re_peak_db'] > THRESH['edge_end_fail_db']:
                out.append(('FAIL', 'ABRUPT-END', f"last sample is {e['last_re_peak_db']:.1f} dB re peak: the sound is cut off, not faded (click)"))
            elif e['last_re_peak_db'] > THRESH['edge_end_warn_db']:
                out.append(('WARN', 'ABRUPT-END', f"last sample is {e['last_re_peak_db']:.1f} dB re peak (no complete fade)"))
    return out

def worst(vs):
    return 'FAIL' if any(v[0] == 'FAIL' for v in vs) else ('WARN' if vs else 'PASS')

# ----------------------------------------------------------------------------------------------------------------------- recordings
def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()

def load_ledgers(audio_dir):
    rows = {}
    for led in ('pilot/LEDGER.csv', 'pilot2/LEDGER2.csv'):
        p = audio_dir / led
        if not p.exists():
            continue
        with open(p, newline='', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                fn = r['file']
                rows[fn if fn.startswith('audio/') else 'audio/pilot/' + fn] = r      # round-1 ledger paths are relative to audio/pilot/
    return rows

def audit_recordings(repo):
    audio = repo / 'docs/battle-theatre/audio'
    ledger = load_ledgers(audio)
    src_json = repo / 'docs/battle-theatre/app/data/audio3d/sources.json'
    sources = {s['file']: s for s in json.load(open(src_json))['sources']} if src_json.exists() else {}
    out = []
    files = sorted(p for p in audio.rglob('*') if p.suffix.lower() in ('.wav', '.mp3', '.ogg', '.m4a', '.opus', '.flac') and 'mixer-bench' not in p.parts)
    for p in files:
        rel = p.relative_to(audio).as_posix()
        led = ledger.get('audio/' + rel, {})
        src = sources.get('audio/' + rel, {})
        info = ffprobe(p)
        x, sr = decode(p)
        m = measure(x, sr, loop=False)
        sh = sha256(p)
        v = verdicts(m, 'recording')
        family = src.get('family') or rel.split('/')[1]
        out.append({'file': rel, 'family_dir': rel.split('/')[1], 'family': family, 'ledgerId': led.get('ledgerId') or src.get('ledgerId'), 'licence': led.get('licence') or src.get('licence'),
                    'sourceUrl': led.get('sourceUrl') or src.get('sourceUrl'), 'shippable': src.get('shippable'), 'ledger_sha256': led.get('sha256'), 'sha256': sh,
                    'sha256_matches_ledger': (led.get('sha256') == sh) if led.get('sha256') else None, 'probe': info, 'measure': m,
                    'verdicts': [list(x_) for x_ in v], 'status': worst(v)})
    return out

def loudness_spread(rows, key=lambda r: r['family_dir']):
    groups = {}
    for r in rows:
        l = r['measure'].get('lufs')
        if l is not None:
            groups.setdefault(key(r), []).append(l)
    return {g: {'n': len(v), 'min': min(v), 'max': max(v), 'range_lu': max(v) - min(v), 'median': float(np.median(v)), 'stdev': float(np.std(v))} for g, v in groups.items()}

# ----------------------------------------------------------------------------------------------------------------------- rendered assets
def read_wav_f32(path):
    x, sr = decode(path)
    return x, sr

def onset_time(x, sr, frac=0.05):
    """First time (s) at which the 1 ms moving max of |x| (both channels) reaches `frac` of the file peak."""
    m = np.max(np.abs(x), axis=1)
    pk = m.max()
    if pk <= 0:
        return None
    w = max(1, int(sr * 0.001))
    k = np.where(m >= frac * pk)[0]
    return float(k[0] / sr) if len(k) else None

def audit_dry(manifest, outdir):
    rows = []
    for d in manifest['dry']:
        if d.get('none'):
            rows.append({'name': d['name'], 'soundId': d['soundId'], 'variant': d['variant'], 'none': True, 'note': d.get('error') or 'bank returns null (no source data for it)'})
            continue
        x, sr = read_wav_f32(outdir / d['file'])
        loop = bool(d['meta'].get('loop'))
        m = measure(x, sr, loop=loop)
        v = verdicts(m, 'dry', loop=loop)
        rows.append({'name': d['name'], 'soundId': d['meta']['soundId'], 'variant': d['meta']['variant'], 'family': d['meta']['family'], 'loop': loop, 'mainAtSamples': d['meta']['mainAtSamples'], 'sr': sr, 'measure': m, 'verdicts': [list(a) for a in v], 'status': worst(v)})
    return rows

def variant_spread(dry_rows):
    by = {}
    for r in dry_rows:
        if r.get('none'):
            continue
        by.setdefault(r['soundId'], []).append(r['measure']['active_rms_dbfs'])
    return {k: {'variants': len(v), 'min': min(v), 'max': max(v), 'range_db': max(v) - min(v)} for k, v in by.items()}

def dry_onset_offset(manifest, outdir, soundId, variant):
    """Seconds from the 'main' marker of a dry buffer to its own first 5 percent of peak (the attack shape the delay measurement must allow for)."""
    for d in manifest['dry']:
        if d.get('meta', {}).get('soundId') == soundId and d['meta']['variant'] == variant and 'file' in d:
            x, sr = read_wav_f32(outdir / d['file'])
            ot = onset_time(x, sr)
            return None if ot is None else ot - d['meta']['mainAtSamples'] / sr
    return None

def audit_scenes(manifest, outdir):
    rows = []
    for s in manifest['scenes']:
        if s.get('error') or 'file' not in s:
            rows.append({'name': s.get('name', 'FAILED'), 'error': s.get('error'), 'status': 'FAIL', 'verdicts': [['FAIL', 'RENDER-ERROR', str(s.get('error'))[:300]]]})
            continue
        x, sr = read_wav_f32(outdir / s['file'])
        meta = s['meta']
        win = None
        if meta.get('kind') == 'bed':
            win = (meta.get('analyseFromS', 8), x.shape[0] / sr)
        m = measure(x, sr, loop=False, window=win)
        vs = verdicts(m, 'scene')
        row = {'name': s['name'], 'meta': {k: v for k, v in meta.items() if k not in ('plans',)}, 'measure': m, 'sr': sr}
        t0 = meta.get('tFire0')
        if meta.get('kind') == 'probe':
            pk_t = float(np.argmax(np.max(np.abs(x), axis=1)) / sr) - t0
            exp = meta['expectedDelayS']
            err = pk_t - exp
            row['delay'] = {'distance_m': meta['distanceM'], 'tempF': meta['tempF'], 'c_ms': meta['c'], 'expected_s': exp, 'measured_s': pk_t, 'latency_ms': 1000 * err, 'ok': THRESH['probe_latency_min_s'] <= err <= THRESH['probe_latency_max_s']}
            if not row['delay']['ok']:
                vs.append(('FAIL', 'DELAY', f"pulse arrives {pk_t:.4f} s after the shot, distance / c = {exp:.4f} s (offset {err*1000:+.1f} ms, allowed {THRESH['probe_latency_min_s']*1000:.0f} to {THRESH['probe_latency_max_s']*1000:.0f} ms)"))
        elif meta.get('kind') == 'scene' and meta.get('shooters', 1) == 1 and meta.get('expectedDelayS') is not None and meta.get('plans'):
            p0 = meta['plans'][0]
            off = dry_onset_offset(manifest, outdir, p0['soundId'], p0['variant'])
            ot = onset_time(x, sr)
            if off is not None and ot is not None:
                exp = meta['expectedDelayS'] + off
                err = (ot - t0) - exp
                row['delay'] = {'distance_m': meta['distanceM'], 'c_ms': meta['c'], 'expected_s': meta['expectedDelayS'], 'attack_offset_s': off, 'measured_onset_s': ot - t0, 'error_ms': 1000 * err, 'tol_ms': 1000 * THRESH['shot_delay_warn_s'], 'ok': abs(err) <= THRESH['shot_delay_warn_s']}
                if abs(err) > THRESH['shot_delay_warn_s']:
                    vs.append(('WARN', 'DELAY-SHAPE', f"synthesized sound's onset is {err*1000:+.1f} ms from distance / c plus its own attack offset"))
            row['plan_level_db'] = p0['levelDb']
        row['meta']['events_planned'] = len(meta.get('plans') or [])
        row['verdicts'] = [list(a) for a in vs]
        row['status'] = worst(vs)
        rows.append(row)
    # the constant processing latency measured by the pulse probes (compressor look-ahead and the like) is part of every shot's arrival: take it out before judging a synthesized shot's own onset
    lats = [r['delay']['latency_ms'] for r in rows if r.get('meta', {}).get('kind') == 'probe' and r['meta'].get('tempF') == 87 and 'delay' in r]
    lat = float(np.median(lats)) if lats else 0.0
    for r in rows:
        d = r.get('delay')
        if d and 'measured_onset_s' in d:
            d['latency_removed_ms'] = lat
            d['error_ms'] -= lat
            d['ok'] = abs(d['error_ms']) <= THRESH['shot_delay_warn_s'] * 1000
            r['verdicts'] = [v for v in r['verdicts'] if v[1] != 'DELAY-SHAPE']
            if not d['ok']:
                r['verdicts'].append(['WARN', 'DELAY-SHAPE', f"synthesized sound's onset is {d['error_ms']:+.1f} ms from distance / c plus its own attack offset and the measured {lat:.1f} ms latency"])
            r['status'] = worst(r['verdicts'])
    return rows

def seam_in_render(x, sr, times):
    """d2 outlier ratio at each loop-boundary time of a rendered bed (the join of the bed's own loop), against the 99.9th percentile of |d2| in the window."""
    m = x.mean(axis=1)
    d2 = np.abs(np.diff(m, 2))
    out = []
    for t in times:
        i = int(t * sr)
        if i < 10 or i + 10 >= len(d2):
            continue
        ref = float(np.percentile(d2, 99.9)) or 1e-30
        out.append({'t': t, 'd2_ratio': float(d2[i - 3:i + 3].max() / ref)})
    return out

def scene_checks(scene_rows):
    """Cross-scene physics checks: delay = d / c per scene, level falls monotonically with distance, fall-off against the plan."""
    by = {r['name']: r for r in scene_rows if 'measure' in r}
    res = {}
    for fam, names in (('musket-single', [f'musket-single-{d}m' for d in (100, 500, 2000)]), ('napoleon-single', [f'napoleon-single-{d}m' for d in (500, 2000, 5000)]), ('volley-300men', [f'volley-300men-{d}m' for d in (100, 500, 2000)])):
        rr = [by[n] for n in names if n in by]
        if len(rr) < 2:
            continue
        pk = [r['measure']['peak_dbfs'] for r in rr]
        rms = [r['measure']['active_rms_dbfs'] for r in rr]
        mono = all(pk[i] > pk[i + 1] for i in range(len(pk) - 1))
        monor = all(rms[i] > rms[i + 1] for i in range(len(rms) - 1))
        plan = [r.get('plan_level_db') for r in rr]
        res[fam] = {'distances_m': [r['meta']['distanceM'] for r in rr], 'peak_dbfs': pk, 'active_rms_dbfs': rms, 'peak_monotonic_decreasing': mono, 'rms_monotonic_decreasing': monor, 'plan_level_db_spl': plan,
                    'measured_peak_drop_db': [pk[i] - pk[i + 1] for i in range(len(pk) - 1)], 'plan_drop_db': [(plan[i] - plan[i + 1]) if plan[i] is not None and plan[i + 1] is not None else None for i in range(len(plan) - 1)],
                    'spreading_only_drop_db': [20 * math.log10(rr[i + 1]['meta']['distanceM'] / rr[i]['meta']['distanceM']) for i in range(len(rr) - 1)]}
    for temp in sorted({r['meta']['tempF'] for r in scene_rows if r.get('meta', {}).get('kind') == 'probe'}):
        pr = sorted([r for r in scene_rows if r.get('meta', {}).get('kind') == 'probe' and r['meta']['tempF'] == temp], key=lambda r: r['meta']['distanceM'])
        if len(pr) < 2:
            continue
        dist = np.array([r['meta']['distanceM'] for r in pr], float)
        t = np.array([r['delay']['measured_s'] for r in pr])
        slope, icpt = np.polyfit(dist, t, 1)
        c = pr[0]['meta']['c']
        res[f'probe-fit-{temp}F'] = {'n': len(pr), 'distances_m': dist.tolist(), 'measured_s': t.tolist(), 'slope_s_per_m': float(slope), 'one_over_c': 1 / c, 'c_from_slope_ms': float(1 / slope), 'c_model_ms': c,
                                     'slope_rel_error': float(slope * c - 1), 'latency_intercept_ms': float(icpt * 1000), 'slope_ok': abs(slope * c - 1) <= THRESH['probe_slope_tol']}
    return res

# ----------------------------------------------------------------------------------------------------------------------- site (main product)
def audit_site(manifest, outdir):
    rows = []
    for s in manifest['site']:
        if s.get('error') or 'file' not in s:
            rows.append({'name': s.get('name', 'FAILED'), 'status': 'FAIL', 'verdicts': [['FAIL', 'RENDER-ERROR', str(s.get('error'))]]})
            continue
        x, sr = read_wav_f32(outdir / s['file'])
        meta = s['meta']
        win = tuple(meta['analyse']) if meta.get('analyse') else None
        m = measure(x, sr, window=win)
        vs = verdicts(m, 'site')
        # the 55 Hz drone and the page's own signals: what share of the energy is below 100 Hz (phone and laptop speakers do not reproduce it)
        lo = None
        b = m['third_octave_dbfs']
        tot = sum(10 ** (v / 10) for v in b.values() if v is not None and v > FLOOR_DB)
        if tot > 0:
            lo = 100 * sum(10 ** (v / 10) for k, v in b.items() if v is not None and v > FLOOR_DB and float(k) <= 100) / tot
        rows.append({'name': s['name'], 'meta': meta, 'measure': m, 'energy_below_100hz_pct': lo, 'verdicts': [list(a) for a in vs], 'status': worst(vs)})
    return rows

# ----------------------------------------------------------------------------------------------------------------------- repository facts (what is shipped, what the requirements say)
def repo_facts(repo):
    facts = {}
    audio_dir = repo / 'docs/battle-theatre/audio'
    facts['recordings_found'] = sum(1 for p in audio_dir.rglob('*') if p.suffix.lower() in ('.wav', '.mp3', '.ogg', '.m4a', '.opus', '.flac') and 'mixer-bench' not in p.parts)
    # does any shipped source call the recording loader?
    callers = []
    for p in (repo / 'docs/battle-theatre/app/src').rglob('*.mjs'):
        t = p.read_text(errors='replace')
        if 'loadRecordings(' in t and p.name != 'loader.mjs' and 'export' not in t.split('loadRecordings(')[0][-40:]:
            callers.append(p.relative_to(repo).as_posix())
    facts['loadRecordings_callers_outside_loader'] = callers
    stage = repo / 'deliver/bt-staging/dist'
    facts['audio_files_in_staging_dist'] = [p.relative_to(repo).as_posix() for p in stage.rglob('*') if p.suffix.lower() in ('.wav', '.mp3', '.ogg', '.m4a', '.opus', '.flac')] if stage.exists() else None
    facts['audio_files_in_legacy_dist'] = [p.relative_to(repo).as_posix() for p in (repo / 'legacy/dist').rglob('*') if p.suffix.lower() in ('.wav', '.mp3', '.ogg', '.m4a', '.opus', '.flac')] if (repo / 'legacy/dist').exists() else None
    facts['legacy_equals_baseline_bundle'] = None
    a = list((repo / 'legacy/dist/assets').glob('index-*.js'))
    b = list((repo / 'baseline/dist/assets').glob('index-*.js'))
    if a and b:
        facts['legacy_equals_baseline_bundle'] = a[0].read_bytes() == b[0].read_bytes() and (repo / 'legacy/dist/immersive.html').read_bytes() == (repo / 'baseline/dist/immersive.html').read_bytes()
    rj = repo / 'docs/battle-theatre/GOVERNANCE/requirements.json'
    reqs = []
    if rj.exists():
        d = json.load(open(rj))
        for rid in ('R03', 'R06'):
            r = (d.get('requirements') or {}).get(rid)
            if r:
                reqs.append({'id': rid, 'text': (r.get('text') if isinstance(r, dict) else str(r))[:300]})
        for r in d.get('sub_requirements', []):
            if re.search(r'audio|sound', r.get('text', ''), re.I) and r.get('origin') != 'pdf':
                reqs.append({'id': r.get('id'), 'text': r.get('text', '')[:300]})
        for r in d.get('requirements', {}).values():
            if isinstance(r, dict) and r.get('id', '').startswith('OA') and re.search(r'audio|sound', r.get('text', ''), re.I):
                reqs.append({'id': r['id'], 'text': r['text'][:300]})
    facts['audio_requirements'] = reqs
    return facts

# ----------------------------------------------------------------------------------------------------------------------- orchestration
def render(repo, outdir, only=None, skip=None):
    cmd = ['node', str(repo / 'tools/audio/render_scenes.mjs'), '--repo', str(repo), '--out', str(outdir)]
    if only:
        cmd += ['--only', only]
    if skip:
        cmd += ['--skip', skip]
    r = subprocess.run(cmd, capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        raise RuntimeError('render_scenes.mjs failed:\n' + r.stderr[-2000:])
    return json.load(open(outdir / 'manifest.json'))

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--repo', default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument('--render-dir', default=None, help='where the offline renders go (default: a temporary directory); reused when --no-render')
    ap.add_argument('--no-render', action='store_true', help='measure the renders already in --render-dir')
    ap.add_argument('--skip', default='', help='comma list of: recordings, dry, scenes, site')
    ap.add_argument('--json', default=None)
    ap.add_argument('--report', default=None)
    ap.add_argument('--from-json', default=None, help='skip all measuring: load a result JSON written earlier and only write the report')
    ap.add_argument('--before-json', default=None, help='result JSON measured on the code before the fixes (for the before/after tables)')
    a = ap.parse_args(argv)
    repo = Path(a.repo).resolve()
    if a.from_json:
        res = json.load(open(a.from_json))
        before = json.load(open(a.before_json)) if a.before_json else None
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from audio_report import write_report
        write_report(res, a.report, before=before)
        return 0
    skip = set(filter(None, a.skip.split(',')))
    outdir = Path(a.render_dir) if a.render_dir else Path(tempfile.mkdtemp(prefix='audio-audit-'))
    res = {'repo_head': subprocess.run(['git', '-C', str(repo), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip(), 'thresholds': THRESH, 'facts': repo_facts(repo)}
    if 'recordings' not in skip:
        res['recordings'] = audit_recordings(repo)
        res['recordings_spread'] = loudness_spread(res['recordings'])
        res['recordings_spread_all'] = loudness_spread(res['recordings'], key=lambda r: 'all')
    if skip >= {'dry', 'scenes', 'site'}:
        manifest = None
    else:
        rskip = ','.join(sorted(skip & {'dry', 'scenes', 'site'}))
        manifest = json.load(open(outdir / 'manifest.json')) if a.no_render else render(repo, outdir, skip=rskip or None)
        res['render'] = {'userAgent': manifest.get('userAgent'), 'sr': manifest.get('sr'), 'errors': manifest.get('errors'), 'siteSources': manifest.get('siteSources'), 'hrtfWarmTries': manifest.get('hrtfWarmTries')}
        res['hrtf_stability'] = manifest.get('hrtfStability')
    if manifest and 'dry' not in skip:
        res['dry'] = audit_dry(manifest, outdir)
        res['dry_variant_spread'] = variant_spread(res['dry'])
    if manifest and 'scenes' not in skip:
        res['scenes'] = audit_scenes(manifest, outdir)
        res['scene_checks'] = scene_checks(res['scenes'])
        # loop seams in the rendered beds
        for r in res['scenes']:
            if r.get('meta', {}).get('kind') == 'bed' and r['meta'].get('beds'):
                f = next(s for s in manifest['scenes'] if s['name'] == r['name'])
                x, sr = read_wav_f32(outdir / f['file'])
                on = [b['bed'] for b in r['meta']['beds'] if b['on']]
                loops = r['meta']['bedLoopSeconds']
                r['seams'] = {k: seam_in_render(x, sr, [t for t in np.arange(loops[k], x.shape[0] / sr, loops[k])]) for k in on}
        for r in res['scenes']:
            for k, lst in (r.get('seams') or {}).items():
                if any(s['d2_ratio'] > 1.0 for s in lst) and len(r['seams']) == 1:
                    r['verdicts'].append(['FAIL', 'RENDER-LOOP-CLICK', f"bed {k}: click at the loop join in the rendered output"])
                    r['status'] = 'FAIL'
    if manifest and 'site' not in skip:
        res['site'] = audit_site(manifest, outdir)
    # counts
    allrows = []
    for k in ('recordings', 'dry', 'scenes', 'site'):
        for r in res.get(k, []):
            if not r.get('none'):
                allrows.append((k, r))
    res['counts'] = {k: {'assets': sum(1 for kk, _ in allrows if kk == k), 'FAIL': sum(1 for kk, r in allrows if kk == k and r['status'] == 'FAIL'), 'WARN': sum(1 for kk, r in allrows if kk == k and r['status'] == 'WARN'), 'PASS': sum(1 for kk, r in allrows if kk == k and r['status'] == 'PASS')} for k in ('recordings', 'dry', 'scenes', 'site')}
    res['counts']['dry_buffers_without_output'] = sum(1 for r in res.get('dry', []) if r.get('none'))
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        json.dump(res, open(a.json, 'w'), indent=1, default=float)
    if a.report:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from audio_report import write_report
        write_report(res, a.report, before=json.load(open(a.before_json)) if a.before_json else None)
    fails = sum(v['FAIL'] for k, v in res['counts'].items() if isinstance(v, dict) and k != 'recordings')     # third-party recordings are reported, not repairable here
    print(json.dumps(res['counts']))
    return 1 if fails else 0

if __name__ == '__main__':
    sys.exit(main())
