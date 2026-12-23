"""Tests of tools/audio/audio_audit.py: the measurements against signals whose answer is known, and (when Playwright's Chromium is present) the offline render of the
shipped engine: the output ceiling and the sound-delay slope. Run:  python -m pytest tools/audio/test_audio_audit.py -q
"""
import math, shutil, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio_audit as A   # noqa: E402

SR = 48000
REPO = HERE.parents[1]

def sine(f, amp, secs=2.0, sr=SR, ch=1, phase=0.0):
    t = np.arange(int(secs * sr)) / sr
    return np.tile((amp * np.sin(2 * math.pi * f * t + phase))[:, None], (1, ch))

# --------------------------------------------------------------------------------------------------- loudness, peak, spectrum
def test_ebur128_matches_the_itu_reference_for_a_997hz_sine():
    # ITU-R BS.1770: a 0 dBFS 997 Hz sine in one channel reads -3.01 LUFS, so -20 dBFS reads -23.01
    r = A.ebur128(sine(997, 0.1, 5.0), SR)
    assert r['lufs'] == pytest.approx(-23.0, abs=0.25)
    assert r['true_peak_dbtp'] == pytest.approx(-20.0, abs=0.3)

def test_ebur128_is_undefined_under_400ms_and_under_the_gate():
    assert A.ebur128(sine(1000, 0.5, 0.2), SR)['lufs'] is None
    assert A.ebur128(sine(1000, 1e-5, 3.0), SR)['lufs'] is None          # -100 dBFS: under the -70 LUFS absolute gate

def test_third_octave_puts_a_full_scale_sine_at_zero_dbfs_in_its_band_only():
    b = dict(zip(A.THIRD_OCT_CENTRES, A.third_octave(sine(1000, 1.0, 2.0), SR)))
    assert b[1000] == pytest.approx(0.0, abs=0.7)
    assert b[1000] - max(v for k, v in b.items() if v is not None and k not in (800, 1000, 1250)) > 40
    b2 = dict(zip(A.THIRD_OCT_CENTRES, A.third_octave(sine(1000, 0.5, 2.0), SR)))
    assert b2[1000] == pytest.approx(-6.0, abs=0.7)

def test_band_groups_follow_the_energy():
    low = A.band_groups(A.third_octave(sine(100, 0.5), SR))
    high = A.band_groups(A.third_octave(sine(6000, 0.5), SR))
    assert low[0] > 95 and high[3] > 95

def test_bands_above_nyquist_are_none():
    b = A.third_octave(sine(100, 0.5, sr=8000), 8000)
    assert b[A.THIRD_OCT_CENTRES.index(8000)] is None and b[A.THIRD_OCT_CENTRES.index(2000)] is not None

# --------------------------------------------------------------------------------------------------- clipping, DC, silence
def test_flat_topped_clipping_is_found_and_a_normalised_low_sine_is_not():
    clipped = np.clip(sine(200, 2.0), -1, 1)
    assert A.clip_stats(clipped)['clip_runs_ge3'] > 100
    low = sine(45, 1.0, 2.0)                   # several samples near 0.999 but they still move: not clipping
    assert A.clip_stats(low)['clip_runs_ge3'] == 0

def test_over_full_scale_is_counted_and_fails_a_rendered_signal():
    x = sine(200, 1.3)
    m = A.measure(x, SR, full=False)
    assert m['samples_over_1.0'] > 0
    assert ('FAIL', 'OVER-FS') in [(v[0], v[1]) for v in A.verdicts(m, 'scene')]
    assert ('WARN', 'OVER-FS') in [(v[0], v[1]) for v in A.verdicts(m, 'recording')]      # a lossy decode overshoots; playback clamps

def test_dc_offset_thresholds():
    assert A.dc_stats(sine(500, 0.3) + 0.05)['dc_max_abs'] == pytest.approx(0.05, abs=1e-4)
    f = lambda off: [(v[0], v[1]) for v in A.verdicts(A.measure(sine(500, 0.3) + off, SR, full=False), 'scene')]
    assert ('FAIL', 'DC') in f(0.05) and ('WARN', 'DC') in f(0.008) and not any(c == 'DC' for _, c in f(0.0))

def test_silence_edges():
    x = np.concatenate([np.zeros((SR // 2, 1)), sine(1000, 0.5, 1.0), np.zeros((SR, 1))])
    e = A.silence_edges(x, SR)
    assert e['lead_s'] == pytest.approx(0.5, abs=0.01) and e['trail_s'] == pytest.approx(1.0, abs=0.01)
    assert A.silence_edges(np.zeros((1000, 1)), SR)['all_silent']

# --------------------------------------------------------------------------------------------------- loop seams and edges
def test_a_loop_of_whole_cycles_has_no_seam_click_and_a_cut_loop_has():
    good = sine(100, 0.5, 1.0)                       # 100 whole cycles in exactly 1 s
    bad = sine(100, 0.5, 1.003)                      # ends mid-cycle: the join jumps
    assert A.seam_report(good, SR)['d2_ratio'] < 1.0
    assert A.seam_report(bad, SR)['d2_ratio'] > 1.0
    v = lambda x: [(a, b) for a, b, _ in A.verdicts(A.measure(x, SR, loop=True), 'dry', loop=True)]
    assert ('FAIL', 'LOOP-CLICK') in v(bad) and ('FAIL', 'LOOP-CLICK') not in v(good)

def test_seam_level_jump_needs_both_windows_to_disagree():
    rng = np.random.default_rng(1)
    x = rng.standard_normal((SR * 2, 1)) * 0.1
    x[-SR // 2:] *= 0.5                              # the last 500 ms are 6 dB down: a sustained step at the join
    s = A.seam_report(x, SR)
    assert s['level_jump_db'] < -3 and s['level_jump_400ms_db'] < -3

def test_abrupt_end_of_a_one_shot_is_flagged():
    x = sine(300, 0.8, 1.0)
    x[:, 0] *= np.linspace(1, 0, len(x)) ** 3
    cut = sine(300, 0.8, 1.0)
    faded = [(a, b) for a, b, _ in A.verdicts(A.measure(x, SR), 'dry')]
    chopped = [(a, b) for a, b, _ in A.verdicts(A.measure(cut, SR), 'dry')]
    assert ('FAIL', 'ABRUPT-END') not in faded
    assert ('FAIL', 'ABRUPT-END') in chopped or ('WARN', 'ABRUPT-END') in chopped or A.edge_report(cut, SR)['last_re_peak_db'] < -40   # a sine of whole cycles ends near zero by chance

def test_linear_crossfade_of_noise_dips_and_equal_power_does_not():
    rng = np.random.default_rng(7)
    n, xf = SR * 8, int(0.4 * SR)
    buf = rng.standard_normal(n + xf)
    def loop(power):
        o = buf[:n].copy()
        for i in range(xf):
            tt = i / xf
            a, b = (math.sin(tt * math.pi / 2), math.cos(tt * math.pi / 2)) if power else (tt, 1 - tt)
            o[i] = o[i] * a + buf[n + i] * b
        return o[:, None]
    lin, eq = A.loop_dip(loop(False), SR), A.loop_dip(loop(True), SR)
    assert lin['dip_db'] > 2.5 and lin['min_in_head'] and lin['at_s'] == pytest.approx(0.2, abs=0.1)
    assert eq['dip_db'] < 1.5

def test_max_internal_gap():
    x = np.concatenate([sine(1000, 0.5, 0.2), np.zeros((SR // 2, 1)), sine(1000, 0.5, 0.2)])
    assert A.max_internal_gap(x, SR) == pytest.approx(0.5, abs=0.03)

# --------------------------------------------------------------------------------------------------- delay measurement helper
def test_onset_time_finds_the_pulse():
    x = np.zeros((SR * 2, 2)); i0 = int(1.2345 * SR); x[i0:i0 + 48, :] = 0.5
    assert A.onset_time(x, SR) == pytest.approx(1.2345, abs=0.002)

# --------------------------------------------------------------------------------------------------- decoding of real files through ffmpeg
@pytest.mark.skipif(not shutil.which('ffmpeg'), reason='ffmpeg missing')
def test_decode_probe_and_measure_roundtrip_of_a_written_file(tmp_path):
    x = sine(440, 0.25, 3.0, ch=2)
    raw = x.astype('<f4').tobytes()
    out = tmp_path / 't.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', str(out)], input=raw, check=True)
    info = A.ffprobe(out)
    assert (info['codec'], info['sample_rate'], info['channels']) == ('pcm_s16le', SR, 2) and info['duration_s'] == pytest.approx(3.0, abs=0.01)
    y, sr = A.decode(out)
    m = A.measure(y, sr)
    assert m['peak_dbfs'] == pytest.approx(-12.04, abs=0.1) and m['lufs'] is not None and m['clip_runs_ge3'] == 0

# --------------------------------------------------------------------------------------------------- the shipped engine rendered in Chromium
def _render(names):
    d = Path(tempfile.mkdtemp(prefix='audio-audit-test-'))
    r = subprocess.run(['node', str(HERE / 'render_scenes.mjs'), '--repo', str(REPO), '--out', str(d), '--skip', 'dry,site,hrtf', '--only', ','.join(names)], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        pytest.skip('Chromium render unavailable here: ' + r.stderr[-300:])
    import json
    return d, json.load(open(d / 'manifest.json'))

@pytest.fixture(scope='module')
def rendered():
    if not shutil.which('node'):
        pytest.skip('node missing')
    names = ['probe-delay-50m-87F', 'probe-delay-100m-87F', 'probe-delay-1000m-87F', 'probe-delay-2000m-87F', 'probe-delay-5000m-87F', 'napoleon-single-500m', 'near-battery-12guns-30m', 'near-volley-1000men-30m']
    d, man = _render(names)
    return d, man

def test_engine_output_never_exceeds_the_ceiling(rendered):
    d, man = rendered
    for s in man['scenes']:
        if s['name'] in ('napoleon-single-500m', 'near-battery-12guns-30m', 'near-volley-1000men-30m'):
            x, sr = A.decode(d / s['file'])
            assert np.abs(x).max() <= 0.8414, f"{s['name']}: peak {np.abs(x).max():.3f}"      # -1.5 dBFS
            assert A.clip_stats(x)['samples_over_1.0'] == 0

def test_sound_delay_slope_equals_one_over_c(rendered):
    d, man = rendered
    pts = []
    for s in man['scenes']:
        if s['meta'].get('kind') == 'probe':
            x, sr = A.decode(d / s['file'])
            pts.append((s['meta']['distanceM'], float(np.argmax(np.abs(x).max(axis=1)) / sr) - s['meta']['tFire0'], s['meta']['c']))
    pts.sort()
    assert len(pts) == 5
    dist = np.array([p[0] for p in pts]); t = np.array([p[1] for p in pts]); c = pts[0][2]
    slope, icpt = np.polyfit(dist, t, 1)
    assert slope * c == pytest.approx(1.0, abs=A.THRESH['probe_slope_tol'] * 3)        # slope = 1 / c(87 F = 30.6 C) within 0.6 percent
    assert 0.0 <= icpt <= A.THRESH['probe_latency_max_s']                              # a constant processing latency, never negative
