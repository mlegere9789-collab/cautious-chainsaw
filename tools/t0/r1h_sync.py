#!/usr/bin/env python3
"""Derive the Release 1 round 6 patch group SHELL@R1h.json (train R1h) from tools/t0/patches/SHELL.json.

    python tools/t0/r1h_sync.py            write tools/t0/patches/SHELL@R1h.json
    python tools/t0/r1h_sync.py --check    exit 1 when the registered copy differs from what this script derives (SHELL.json stays the truth for R1b..R1g)

MFIX-11 on R1g (docs/accept/R1G-TRIAGE-2026-12-04.md): on the desktop layout the POLISH rule pins the Extra Features / Ask the Historian pills at top 108 px, below the day
badge (z 88, top 56) of 44 px; when the app's "NN fps" warning line shows, the badge grows to 59 px and the pills overlap it by 7 px.  The shell re-placement (reposition) cannot help:
its inline top loses against the !important rule.  SHELL@R1h therefore adds, to the shell block, a clearance step: the badge(s) in the top-left band are watched with a ResizeObserver
(and re-found when the layout changes), and the pills get `top: <badge bottom + 8>px !important` (inline) only while that is lower than the rule's 108 px; the property is removed again
when the badge is back to its height.  Trains R1c..R1g read SHELL.json (the per-train variant rule of tools/t0/t0build/patches.py: SHELL@R1h replaces SHELL for R1h and later only).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'patches', 'SHELL.json')
DST = os.path.join(HERE, 'patches', 'SHELL@R1h.json')
ID = 'SHELL-modal-churn-phone'

BADGE = r"""      // 2b. Day badge clearance (R1h, MFIX-11).  On the desktop layout the stylesheet pins the pills at top 108 px, under the day badge (z 88, top 56, 44 px high).  The badge grows
      //     (to 59 px) whenever the app shows its "NN fps" warning line, and then stands on the pills.  The badge is watched for size changes (ResizeObserver) and, while it ends lower
      //     than the pills' rule allows, the pills take `top: <badge bottom + 8>px !important` inline; the property goes away again when the badge is back to its height.
      var badgeRO = null, badgeSeen = [], badgeTimer = 0;
      function badgeEls() {
        var out = [], vw = window.innerWidth;
        if (!rootEl) return out;
        var ds = rootEl.querySelectorAll('div');
        for (var i = 0; i < ds.length; i++) {
          var cs = getComputedStyle(ds[i]);
          if (!(cs.position === 'absolute' || cs.position === 'fixed') || !(parseInt(cs.zIndex, 10) >= 80)) continue;
          var r = ds[i].getBoundingClientRect();
          if (r.width < 90 || r.width > Math.min(400, vw * 0.5) || r.left > 40 || r.top < 40 || r.top > 80) continue;
          if (/\((base speed|slow|fast)\)/.test(ds[i].textContent || '')) out.push(ds[i]);
        }
        return out;
      }
      function clearBadge() {
        if (!overlay || modalWas) return;
        var own = overlay.style.getPropertyPriority('top') === 'important';
        if (document.documentElement.getAttribute('data-layout') !== 'desktop') { if (own) overlay.style.removeProperty('top'); return; }
        var need = 0, els = badgeEls();
        for (var i = 0; i < els.length; i++) { var b = els[i].getBoundingClientRect(); if (b.width && b.height) need = Math.max(need, Math.ceil(b.bottom) + 8); }
        if (own) overlay.style.removeProperty('top');                                   // measure the rule's own place first
        var home = overlay.getBoundingClientRect().top;
        if (need > home + 0.5) overlay.style.setProperty('top', need + 'px', 'important');
        refit();
      }
      function watchBadge() {
        if (!window.ResizeObserver) return;
        if (!badgeRO) badgeRO = new ResizeObserver(function () { clearTimeout(badgeTimer); badgeTimer = setTimeout(clearBadge, 40); });
        var els = badgeEls();
        for (var i = 0; i < els.length; i++) if (badgeSeen.indexOf(els[i]) < 0) { badgeSeen.push(els[i]); badgeRO.observe(els[i]); }
        badgeSeen = badgeSeen.filter(function (e) { if (e.isConnected) return true; badgeRO.unobserve(e); return false; });
      }

"""

SUBS = [
    # the debounced churn check also re-finds and re-measures the badge
    ("          if (!syncModal()) reposition();\n        }, Math.max(300",
     "          if (!syncModal()) { reposition(); watchBadge(); clearBadge(); }\n        }, Math.max(300"),
    # resize: the layout may change (desktop <-> phone), the badge too
    ("setTimeout(function () { syncModal(); refit(); }, 200)",
     "setTimeout(function () { syncModal(); refit(); watchBadge(); clearBadge(); }, 200)"),
    # first start
    ("        syncModal();\n      }\n      if (document.readyState === 'loading')",
     "        syncModal(); watchBadge(); clearBadge();\n      }\n      if (document.readyState === 'loading')"),
    # the new functions, before step 3
    ("      // 3. Phone view:", BADGE + "      // 3. Phone view:"),
    # a modal that closes: measure again
    ("        if (!open) setTimeout(reposition, 60);",
     "        if (!open) setTimeout(function () { reposition(); watchBadge(); clearBadge(); }, 60);"),
]


def derive():
    d = json.load(open(SRC, encoding='utf-8'))
    hit = [p for p in d['patches'] if p['id'] == ID]
    assert len(hit) == 1, 'patch %s not found' % ID
    p = hit[0]
    for old, new in SUBS:
        assert p['repl'].count(old) == 1, 'anchor not unique/missing: %r' % old[:70]
        p['repl'] = p['repl'].replace(old, new)
    # copy audit: the comment that heads the shell stylesheet block names no build path (a shipped page says nothing about how it was made)
    old_c = 'shell pass: Extra Features overlay + phone onboarding (group SHELL, tools/t0/patches/SHELL.json) ====='
    hits = [q for q in d['patches'] if old_c in q['repl']]
    assert len(hits) == 1 and hits[0]['repl'].count(old_c) == 1, 'shell block comment not unique'
    hits[0]['repl'] = hits[0]['repl'].replace(old_c, 'shell pass: Extra Features overlay + phone onboarding =====')
    p['note'] = p['note'] + '; R1h (MFIX-11): clearBadge keeps the pills below the day badge when its warning line makes it taller (tools/t0/r1h_sync.py)'
    return json.dumps(d, indent=1, ensure_ascii=False) + '\n'


IDS = os.path.join(HERE, 'identity-R1g.json')
IDD = os.path.join(HERE, 'identity-R1h.json')


def identity_text():
    """identity-R1h.json = identity-R1g.json: the shell fix changes no head identity of any page (title, description, canonical, og, JSON-LD)."""
    obj = json.load(open(IDS, encoding='utf-8'))
    obj['_doc'] = ('Identity differences of train R1h against the baseline (tools/t0/verify_release.mjs check V6) that are intended: exactly those of identity-R1g.json (the SHELL@R1h fix of '
                   'MFIX-11 changes no page head). Generated by python tools/t0/r1h_sync.py.')
    return json.dumps(obj, indent=1, ensure_ascii=False) + '\n'


def main(argv):
    want = [(DST, derive()), (IDD, identity_text())]
    if '--check' in argv:
        bad = 0
        for p, text in want:
            have = open(p, encoding='utf-8', newline='').read() if os.path.exists(p) else None
            if have != text:
                print('DIFF %s' % os.path.relpath(p))
                bad = 1
        if not bad:
            print('r1h_sync: SHELL@R1h.json and identity-R1h.json are in step with their sources')
        return bad
    for p, text in want:
        with open(p, 'w', encoding='utf-8', newline='') as fh:
            fh.write(text)
        print('wrote %s' % os.path.relpath(p))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
