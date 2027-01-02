// The swirl: the device that leads from the night of 4 July to the cemetery of 19 November (PDF B.12.1: a camera rise and a swirl). It is a presentation device and says so on the picture, in the words of the
// scene file (time jump (a presentation device, not history)); it lists the documented changes between the two dates and draws nothing of them. A 2D canvas over the stage: no GL state is touched.
// Under prefers-reduced-motion the swirl is not animated: the captions show for the same time.
export const SWIRL_MS = 3600;
// the shape of the swirl at progress u (0..1) as pure numbers: the opacity of the veil and the turn of the arms (tests/epilogue-scene.test.mjs)
export const veilAt = u => (u < 0.35 ? 1 : Math.max(0, 1 - (u - 0.35) / 0.65));
export const turnAt = u => u * 6.4 * Math.PI * (1 - 0.35 * u);
export class Swirl {
  constructor(th, html) { this.th = th; this.html = html; this.el = null; this.cv = null; this.cap = null; this.id = 0; this.t0 = 0; this.done = null; this.ms = SWIRL_MS; }
  play(onDone) {
    const th = this.th, stage = document.getElementById('bt-canvas')?.parentElement || th.root; if (!stage) { onDone && onDone(); return; }
    this.stop(); this.done = onDone || null;
    const el = this.el = document.createElement('div'); el.setAttribute('data-epi-swirl', ''); el.setAttribute('role', 'status'); el.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:30;display:flex;align-items:center;justify-content:center';
    const cv = this.cv = document.createElement('canvas'); cv.setAttribute('aria-hidden', 'true'); cv.style.cssText = 'position:absolute;inset:0;width:100%;height:100%'; el.appendChild(cv);
    const cap = this.cap = document.createElement('div'); cap.style.cssText = 'position:relative;max-width:min(560px,90%);background:rgba(16,14,10,.78);color:#f1e6c8;padding:12px 16px;border:1px solid #8a7a52;border-radius:6px;font-size:14px;line-height:1.35'; cap.innerHTML = this.html; el.appendChild(cap);
    stage.appendChild(el); th.announce('Time jump, a presentation device and not history: from the night of 4 July to 19 November 1863.');
    let reduce = false; try { reduce = !!(matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); } catch { /* no media query */ }
    this.t0 = performance.now();
    const tick = now => {
      const u = Math.min(1, (now - this.t0) / this.ms), W = cv.width = Math.max(2, stage.clientWidth | 0), H = cv.height = Math.max(2, stage.clientHeight | 0), g = cv.getContext('2d');
      const a = veilAt(u); cap.style.opacity = String(Math.min(1, a * 1.6 + (u < 0.85 ? 0.0 : 0)));
      if (!reduce) {
        g.fillStyle = `rgba(14,12,9,${a})`; g.fillRect(0, 0, W, H); const cx = W / 2, cy = H / 2, R = Math.hypot(W, H) / 2, turn = turnAt(u);
        for (let arm = 0; arm < 5; arm++) { g.beginPath(); for (let k = 0; k <= 90; k++) { const f = k / 90, ang = turn + arm * 2 * Math.PI / 5 + f * 5.2, r = R * f * (1 - 0.5 * u); const x = cx + Math.cos(ang) * r, y = cy + Math.sin(ang) * r * 0.62; k ? g.lineTo(x, y) : g.moveTo(x, y); } g.strokeStyle = `rgba(232,213,163,${0.5 * a})`; g.lineWidth = 2 + 6 * (1 - u); g.stroke(); }
      } else { g.clearRect(0, 0, W, H); }
      if (u >= 1) { this.stop(); return; } this.id = th.scope.raf(tick);
    };
    this.id = th.scope.raf(tick);
  }
  stop() { if (this.id) { try { this.th.scope.cancelRaf(this.id); } catch { /* gone */ } this.id = 0; } if (this.el) { this.el.remove(); this.el = null; } const d = this.done; this.done = null; if (d) d(); }
  dispose() { this.done = null; this.stop(); }
}
