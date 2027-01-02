# Acceptance pass 3: DEFECTS (incomplete)

Started 2027-01-02T11:29:25.940Z, finished 2027-01-02T12:29:17.741Z.

| | |
|---|---|
| Candidate | `deliver/gettysburg-R1h-69b0ea3c-tip0fd1064c-PRODUCTION.zip` (zip) |
| Candidate SHA-256 | `967a7f3524668adf9b4083c02d0e7882db82618ebbc15a9b4db2859bf96e78c9` |
| Tree digest (sha256 of path+hash list) | `2319f38c6389a412e30354b7b75b300f0480772e00985e02b142a4185135f84d` |
| Files | 2013 |
| Baseline (published build) | `baseline/dist` |
| Harness digest | `61d90ba0907c7dc9c8c34fa8dc1ced56007adbdae938108df21eee35ab46c4c4` (49 files) |
| Node / Python | v22.24.0 / Python 3.13.18 |
| Chrome | Chrome/159.0.8154.112 |
| Playwright-core / axe-core | 1.63.0 / 4.13.0 |
| OS / CPU | Linux 6.18.44-fc-v5796 x64; 4 x Intel(R) Xeon(R) Processor @ 2.10GHz; 17 GB |
| Repo HEAD | 0fd1064c419aad0f3c498b8969e117a104debe84 |
| Mapbox tile requests | 3184 of cap 20000 (cap-blocked 0) |
| Soak | 600 s |
| Load average (1 min) | 1.66 at the start, 10.14 at the end of the pass |

A pass is CLEAN only if all eight checks RAN and found zero defects. A check that did not run is never a pass.

## Summary

| # | Check | Status | Defects | Notes | Time | Load (1 min) start > end |
|---|---|---|---|---|---|---|
| 1 | Deterministic zip (hash equals the previous pass) | RAN, clean | 0 | 3 | 2 s | 1.66>1.66 |
| 2 | Static hygiene | RAN, DEFECTS | 8 | 6 | 75 s | 1.66>2.35 |
| 3 | Regression against the published build | RAN, clean | 0 | 216 | 253 s | 2.35>2.02 |
| 4 | Input matrix (desktop + phone) | RAN, DEFECTS | 220 | 272 | 1720 s | 2.02>9.85 |
| 5 | Performance | RAN, DEFECTS | 105 | 2 | 967 s | 9.85>9.31 |
| 7 | Visual QA at six widths | RAN, DEFECTS | 24 | 136 | 571 s | 9.31>10.14 |
| 8 | Copy audit | RAN, clean | 0 | 3 | 3 s | 10.14>10.14 |

## Check 1: Deterministic zip (hash equals the previous pass)

Status: **RAN**. Defects: 0. Notes: 3.

Commands:

- `python tools/ship/pack_zip.py --train R1h --out /home/user/wt-pass3/tmp/accept-scratch/accept-pass3-20400-myeca65x-98e9f1/repack.zip` -> exit 0 in 1.7 s, load 1.66>1.66

Metrics:

```json
{
 "candidateSha256": "967a7f3524668adf9b4083c02d0e7882db82618ebbc15a9b4db2859bf96e78c9",
 "bytes": 39744236,
 "entries": 2013,
 "comparedAgainst": [
  "--prev-sha",
  "gettysburg-R1h-69b0ea3c-tip0fd1064c-PRODUCTION.zip.sha256"
 ],
 "repackSha256": "967a7f3524668adf9b4083c02d0e7882db82618ebbc15a9b4db2859bf96e78c9"
}
```

<details><summary>Notes (information, not defects)</summary>

- zip-hash-equal @ --prev-sha: equals --prev-sha
- zip-hash-equal @ gettysburg-R1h-69b0ea3c-tip0fd1064c-PRODUCTION.zip.sha256: equals gettysburg-R1h-69b0ea3c-tip0fd1064c-PRODUCTION.zip.sha256
- repack-identical @ release/R1h/dist: a fresh pack of the built dist is byte-identical to the candidate

</details>

## Check 2: Static hygiene

Status: **RAN**. Defects: 8. Notes: 6.

Metrics:

```json
{
 "parsed": {
  "html": 25,
  "css": 2,
  "js": 5,
  "json": 78,
  "inlineScripts": 79,
  "inlineStyles": 41
 },
 "crawl": {
  "internalReferences": 251,
  "uniqueTargets": 47,
  "externalReferences": 31,
  "externalHosts": {
   "catalog.archives.gov": 2,
   "api.mapbox.com": 25,
   "www.metmuseum.org": 1,
   "www.nps.gov": 1,
   "www.mapbox.com": 1,
   "policies.google.com": 1
  },
  "dynamicTemplateReferencesNotResolvable": 0,
  "unreferencedFilesNote": 1887
 },
 "insecureUrls": 0,
 "chrome": "Chrome/159.0.8154.112",
 "mapLoads": {
  "routes": 9,
  "tileRequestsSeen": 125,
  "statuses": {
   "200": 125,
   "204": 30
  },
  "refererInjected": 125,
  "skus": 10
 },
 "routes": 25,
 "serviceWorker": {
  "install": {
   "scope": "http://127.0.0.1:8700/",
   "active": "http://127.0.0.1:8700/sw.js",
   "state": "activated"
  },
  "afterReload": {
   "controller": "http://127.0.0.1:8700/sw.js",
   "caches": [
    "gbg-r0-69b0ea3c",
    "mapbox-tiles"
   ],
   "cachedAssets": 18
  },
  "update": {
   "waiting": true,
   "installing": false,
   "active": "activated"
  },
  "afterActivate": {
   "active": "activated",
   "waiting": false,
   "caches": [
    "mapbox-tiles",
    "gbg-r0-69b0ea3c-acceptance-update"
   ],
   "controller": true,
   "loads": 1
  }
 }
}
```

Defects by code: route-console-warning x4, sw-console-warning x4

| code | where | detail |
|---|---|---|
| route-console-warning | /camera | [.WebGL-0x4bc00358200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| route-console-warning | /camera | [.WebGL-0x4bc00358200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| route-console-warning | /camera | [.WebGL-0x4bc00358200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| route-console-warning | /camera | [.WebGL-0x4bc00358200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/camera |
| sw-console-warning | / | [.WebGL-0x240400ef4000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| sw-console-warning | / | [.WebGL-0x240400ef4000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| sw-console-warning | / | [.WebGL-0x240400ef4000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| sw-console-warning | / | [.WebGL-0x240400ef4000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |

<details><summary>Notes (information, not defects)</summary>

- crawl-ignored @ -: 5 string literals under /mapbox-gl-js/ ignored: prefix of the Mapbox CDN path (https://api.mapbox.com/mapbox-gl-js/...): Mapbox GL appends it to its own origin at runtime
- fragment-target-not-static @ index.html: #gt-map has no static id (may be created by script)
- fragment-target-not-static @ index.html: #gt-timeline has no static id (may be created by script)
- external-not-checked @ -: 31 references to 6 external hosts were NOT requested (the run is offline by design): catalog.archives.gov, api.mapbox.com, www.metmuseum.org, www.nps.gov, www.mapbox.com, policies.google.com
- unreferenced-files @ -: apple-touch-icon-precomposed.png, icons.svg, tiles1863/v1-22e20fb7/11/583/776.webp, tiles1863/v1-22e20fb7/11/583/777.webp, tiles1863/v1-22e20fb7/11/584/776.webp, tiles1863/v1-22e20fb7/11/584/777.webp, tiles1863/v1-22e20fb7/11/585/776.webp, tiles1863/v1-22e20fb7/11/585/777.webp, tiles1863/v1-22e20fb7
- mapbox-cdn-runtime-dependency @ -: 8 pages load mapbox-gl.js/css from https://api.mapbox.com at runtime (SRI-pinned v3.24.1); the app bundles its own copy

</details>

## Check 3: Regression against the published build

Status: **RAN**. Defects: 0. Notes: 216.

Metrics:

```json
{
 "waiversLoaded": 113,
 "files": {
  "baseline": 118,
  "candidate": 2006,
  "identical": 4,
  "changed": 107,
  "missing": 7,
  "added": 1895
 },
 "data": {
  "changed": 70,
  "regressed": 34
 },
 "routeStatusChecked": 50,
 "routesCompared": 24,
 "chrome": "Chrome/159.0.8154.112"
}
```

<details><summary>Notes (information, not defects)</summary>

- waived:file-missing @ assets/InterpolationWorker-ufiwa2-e.js: assets/InterpolationWorker-ufiwa2-e.js is on the published build and not in the candidate -- WAIVED: Orphan build artefact deleted on purpose by the R0 mechanism: the 672-byte script (a main-thread-free lerp of lat/lng/bearing/strength between two ticks) is named by no file of the published build (n
- waived:file-missing @ diagnostics.html: diagnostics.html is on the published build and not in the candidate -- WAIVED: Developer page removed on purpose (see the route waiver above). (design of the R1a+ trains (verify_release V3), 2026-09-30)
- waived:file-missing @ icons/icon-192.png: icons/icon-192.png is on the published build and not in the candidate -- WAIVED: the generic star icon, replaced by the real-photograph icon set (IMG, tools/t0/images/IMG-overlay.json remove_from_overlay + manifest rows; owner decision 2026-10-19 item 2: the site uses only actual images of Gettysbur
- waived:file-missing @ icons/icon-512.png: icons/icon-512.png is on the published build and not in the candidate -- WAIVED: same: generic star icon replaced (IMG) (applied 2026-10-20 by the Release 1 integration: every assertion of this waiver passed on candidate 766259b8 (docs/accept/r1/assert-766259b8*.json); basis as stated per entry; own
- waived:file-missing @ screenshots/day1.png: screenshots/day1.png is on the published build and not in the candidate -- WAIVED: a corrupt "screenshot" that production named in og:image and the PWA manifest; replaced by og/gettysburg-card.jpg (IMG, owner decision 2026-10-19 item 2) (applied 2026-10-20 by the Release 1 integration: every asserti
- waived:file-missing @ screenshots/day3.png: screenshots/day3.png is on the published build and not in the candidate -- WAIVED: same as screenshots/day1.png (IMG) (applied 2026-10-20 by the Release 1 integration: every assertion of this waiver passed on candidate 766259b8 (docs/accept/r1/assert-766259b8*.json); basis as stated per entry; owner
- waived:file-missing @ unit-rendering-reference.html: unit-rendering-reference.html is on the published build and not in the candidate -- WAIVED: Developer page removed on purpose (see the route waiver above). (design of the R1a+ trains (verify_release V3), 2026-09-30)
- files-added @ -: data/moments.json, google0dca4879c9657741.html, icons/gettysburg-192.png, icons/gettysburg-512.png, icons/gettysburg-maskable-192.png, icons/gettysburg-maskable-512.png, img/gettysburg-from-the-west-1863.jpg, img/round-top-breastworks-july-1863.jpg, img/trostle-farm-july-1863.jpg, og/gettysburg-card
- waived:data-regressed @ data/casualty_apportionment.json: 1 regression(s): /notable_intensity_notes/highest_single_regiment_rate: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported
- waived:data-regressed @ data/chronology_day1.json: 20 regression(s): /events[4]/flag: key removed; /events[5]/flag: key removed; /events[6]/flag: key removed; /events[11]/flag: key removed; /events[12]/flag: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears 
- waived:data-regressed @ data/chronology_day2.json: 27 regression(s): /events: array shrank 49 -> 46; /events[3]/flag: key removed; /events[5]/flag: key removed; /events[7]/flag: key removed; /events[8]/flag: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears 
- waived:data-regressed @ data/chronology_day3.json: 23 regression(s): /events[0]/flag: key removed; /events[2]/units_involved: array shrank 2 -> 1; /events[2]/flag: key removed; /events[5]/units_involved: array shrank 4 -> 2; /events[7]/flag: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags 
- waived:data-regressed @ data/density_artillery_positions.json: 3 regression(s): /placements: array shrank 36 -> 35; /placements[9]/notes: key removed; /placements[14]/notes: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both 
- data-changed-not-worse @ data/density_cavalry_detail.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day1_afternoon.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day1_barlowsknoll.json: content differs, nothing removed or shrunk
- waived:data-regressed @ data/density_day1_ironbrigade.json: 1 regression(s): /placements: array shrank 16 -> 1 -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported commander fates and position not
- waived:data-regressed @ data/density_day1_iverson.json: 1 regression(s): /placements: array shrank 17 -> 11 -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported commander fates and position no
- waived:data-regressed @ data/density_day1_lateafternoon.json: 2 regression(s): /placements: array shrank 27 -> 24; /placements[8]/notes: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsuppor
- waived:data-regressed @ data/density_day1_opening.json: 1 regression(s): /placements: array shrank 22 -> 19 -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported commander fates and position no
- waived:data-regressed @ data/density_day1_railroadcut.json: 1 regression(s): /placements: array shrank 16 -> 15 -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported commander fates and position no
- data-changed-not-worse @ data/density_day1_seminary.json: content differs, nothing removed or shrunk
- waived:data-regressed @ data/density_day1_ticks1_50.json: 3 regression(s): /placements: array shrank 75 -> 65; /placements[21]/notes: key removed; /placements[46]/notes: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both
- data-changed-not-worse @ data/density_day1_ticks51_100.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_15alabama.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_afternoon.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_bigelow.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_cemhill.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_culpshill.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_culpshill_overnight.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_devilsden.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_kershaw.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_lrt.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_morning.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_overnight.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_wheatfield.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day2_wright.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day3_aftermath.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day3_angle.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day3_cannonade.json: content differs, nothing removed or shrunk
- waived:data-regressed @ data/density_day3_cavalry.json: 1 regression(s): /placements: array shrank 21 -> 18 -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported commander fates and position no
- data-changed-not-worse @ data/density_day3_culpshill.json: content differs, nothing removed or shrunk
- waived:data-regressed @ data/density_day3_hancock.json: 1 regression(s): /placements: array shrank 15 -> 14 -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported commander fates and position no
- data-changed-not-worse @ data/density_day3_morning.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day3_pettigrew.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/density_day3_picketts_charge.json: content differs, nothing removed or shrunk
- waived:data-regressed @ data/density_day3_retreat.json: 1 regression(s): /placements: array shrank 24 -> 21 -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported commander fates and position no
- data-changed-not-worse @ data/density_day3_vermont.json: content differs, nothing removed or shrunk
- waived:data-regressed @ data/density_reserves.json: 1 regression(s): /placements: array shrank 26 -> 24 -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported commander fates and position no
- waived:data-regressed @ data/density_skirmishers.json: 2 regression(s): /placements: array shrank 31 -> 25; /placements[17]/notes: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsuppo
- data-changed-not-worse @ data/oob/commander_successions.json: content differs, nothing removed or shrunk
- waived:data-regressed @ data/oob/confederate_artillery.json: 5 regression(s): /metadata/total_guns_approximately: key removed; /metadata/alexander_cannonade_notes/total_confederate_guns_engaged: key removed; /second_corps_artillery/battalions[1]/batteries[2]/commander/fate: key removed; /second_corps_artillery/battalions[1]/batteries[3]/commander/fate: key re
- data-changed-not-worse @ data/oob/confederate_cavalry.json: content differs, nothing removed or shrunk
- data-changed-not-worse @ data/oob/confederate_oob_corps_div_bde.json: content differs, nothing removed or shrunk
- waived:data-regressed @ data/oob/confederate_regiments_first_corps.json: 5 regression(s): /regiments[4]/commander/fate: key removed; /regiments[13]/commander/fate: key removed; /regiments[19]/commander/fate: key removed; /regiments[22]/commander/fate: key removed; /regiments[48]/commander/fate: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edit
- waived:data-regressed @ data/oob/confederate_regiments_second_corps.json: 10 regression(s): /regiments[11]/commander/fate: key removed; /regiments[21]/commander/fate: key removed; /regiments[27]/commander/fate: key removed; /regiments[28]/commander/fate: key removed; /regiments[29]/commander/fate: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c ed
- waived:data-regressed @ data/oob/confederate_regiments_third_corps.json: 10 regression(s): /regiments[10]/commander/fate: key removed; /regiments[19]/commander/fate: key removed; /regiments[20]/commander/fate: key removed; /regiments[28]/commander/fate: key removed; /regiments[32]/commander/fate: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c ed
- waived:data-regressed @ data/oob/union_artillery.json: 1 regression(s): /corps_artillery_brigades[5]/batteries[3]/commander/fate: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsuppor
- waived:data-regressed @ data/oob/union_cavalry_artillery.json: 7 regression(s): /regiments[7]/commander/fate: key removed; /regiments[15]/commander/fate: key removed; /regiments[17]/commander/fate: key removed; /regiments[19]/commander/fate: key removed; /regiments[22]/commander/fate: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edit
- waived:data-regressed @ data/oob/union_oob_brigades.json: 1 regression(s): /brigades[4]/commander/successor: key removed -- WAIVED: NOT one of the 53 defects of the R1c dry run (R1c edits no /data file). Check 3 flags a data file when a key disappears or an array shrinks. The DATA group does both on purpose (about 33 files: unsupported commander fates and 

</details>

## Check 4: Input matrix (desktop + phone)

Status: **RAN**. Defects: 220. Notes: 272.

Metrics:

```json
{
 "chrome": "Chrome/159.0.8154.112",
 "activations": {
  "desktop": {
   "app first-visit (onboarding)": {
    "total": 50,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 8
   },
   "/404": {
    "total": 1,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 2
   },
   "/aftermath": {
    "total": 9,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 11
   },
   "/ar": {
    "total": 9,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 6
   },
   "/camera": {
    "total": 19,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 21
   },
   "/cinematic-export": {
    "total": 26,
    "hidden": 5,
    "disabled": 0,
    "unnamed": 0,
    "activations": 23
   },
   "/compare": {
    "total": 34,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 49
   },
   "/dashboard": {
    "total": 22,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 43
   },
   "/documentary": {
    "total": 11,
    "hidden": 0,
    "disabled": 1,
    "unnamed": 0,
    "activations": 8
   },
   "/education": {
    "total": 18,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 24
   },
   "/embed": {
    "total": 2,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 0
   },
   "/find-ancestor": {
    "total": 43,
    "hidden": 32,
    "disabled": 0,
    "unnamed": 0,
    "activations": 6
   },
   "/ground-remembers": {
    "total": 17,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 17
   },
   "/historian": {
    "total": 15,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 22
   },
   "/immersive": {
    "total": 11,
    "hidden": 0,
    "disabled": 1,
    "unnamed": 0,
    "activations": 6
   },
   "app main": {
    "total": 49,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 115
   },
   "/living-ledger": {
    "total": 14,
    "hidden": 3,
    "disabled": 0,
    "unnamed": 0,
    "activations": 11
   },
   "/privacy": {
    "total": 4,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 0
   },
   "/regiment": {
    "total": 9,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 4
   },
   "/report": {
    "total": 9,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 4
   },
   "/sandbox": {
    "total": 22,
    "hidden": 3,
    "disabled": 0,
    "unnamed": 0,
    "activations": 20
   },
   "/search": {
    "total": 43,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 16
   },
   "/terms": {
    "total": 2,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 0
   },
   "/turning-points": {
    "total": 19,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 32
   },
   "/viewshed": {
    "total": 47,
    "hidden": 30,
    "disabled": 0,
    "unnamed": 0,
    "activations": 14
   },
   "/watch-together": {
    "total": 25,
    "hidden": 1,
    "disabled": 1,
    "unnamed": 0,
    "activations": 27
   }
  },
  "phone": {
   "app first-visit (onboarding)": {
    "total": 17,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 8
   },
   "/404": {
    "total": 1,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 2
   },
   "/aftermath": {
    "total": 9,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 10
   },
   "/ar": {
    "total": 9,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 4
   },
   "/camera": {
    "total": 16,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 16
   },
   "/cinematic-export": {
    "total": 23,
    "hidden": 5,
    "disabled": 0,
    "unnamed": 0,
    "activations": 16
   },
   "/compare": {
    "total": 28,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 38
   },
   "/dashboard": {
    "total": 22,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 28
   },
   "/documentary": {
    "total": 11,
    "hidden": 0,
    "disabled": 1,
    "unnamed": 0,
    "activations": 6
   },
   "/education": {
    "total": 18,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 28
   },
   "/embed": {
    "total": 2,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 0
   },
   "/find-ancestor": {
    "total": 43,
    "hidden": 32,
    "disabled": 0,
    "unnamed": 0,
    "activations": 4
   },
   "/ground-remembers": {
    "total": 15,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 14
   },
   "/historian": {
    "total": 15,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 15
   },
   "/immersive": {
    "total": 11,
    "hidden": 0,
    "disabled": 1,
    "unnamed": 0,
    "activations": 5
   },
   "app main": {
    "total": 14,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 24
   },
   "/living-ledger": {
    "total": 14,
    "hidden": 3,
    "disabled": 0,
    "unnamed": 0,
    "activations": 7
   },
   "/privacy": {
    "total": 4,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 0
   },
   "/regiment": {
    "total": 9,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 3
   },
   "/report": {
    "total": 9,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 3
   },
   "/sandbox": {
    "total": 19,
    "hidden": 3,
    "disabled": 0,
    "unnamed": 0,
    "activations": 15
   },
   "/search": {
    "total": 43,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 11
   },
   "/terms": {
    "total": 2,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 0
   },
   "/turning-points": {
    "total": 19,
    "hidden": 0,
    "disabled": 0,
    "unnamed": 0,
    "activations": 11
   },
   "/viewshed": {
    "tota
```

Defects by code: long-task-during-interaction x129, slow-response x34, input-console-warning x14, map-gesture-long-task x11, map-gesture-frame-time x11, map-input-console-warning x8, input-console-error x5, pref-console-warning x4, input-request-failed x3, map-gesture-slow-start x1

| code | where | detail |
|---|---|---|
| input-console-warning | desktop app first-visit (onboarding) | [.WebGL-0x1c5c00f41a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop app first-visit (onboarding) | [.WebGL-0x1c5c00f41a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop app first-visit (onboarding) | [.WebGL-0x1c5c00f41a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop app first-visit (onboarding) | [.WebGL-0x1c5c00f41a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| input-console-warning | desktop /404 | [.WebGL-0x2fc01331a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop /404 | [.WebGL-0x2fc01331a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop /404 | [.WebGL-0x2fc044e2400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| long-task-during-interaction | desktop /cinematic-export :: spinbutton "START FRAME" | arrow: long task(s) [51] ms (limit 50 ms) |
| long-task-during-interaction | desktop /cinematic-export :: button "● Record" | enter: long task(s) [77] ms (limit 50 ms) ; animation frames: [{"at":83,"d":75,"blocking":23,"beforeRender":2,"scripts":[]}] |
| long-task-during-interaction | desktop /cinematic-export :: button "● Record" | space: long task(s) [81] ms (limit 50 ms) ; animation frames: [{"at":66,"d":77,"blocking":24,"beforeRender":3,"scripts":["FrameRequestCallback 11ms mapbox-gl.js:@1762126"]}] |
| long-task-during-interaction | desktop /compare :: button "Dark" | click: long task(s) [233,88] ms (limit 50 ms) ; animation frames: [{"at":28,"d":70,"blocking":10,"beforeRender":29,"scripts":["Response.json.then 18ms mapbox-gl.js:@24134","FrameRequestCallback 40ms mapbox-gl.js:@1762126"]}] |
| long-task-during-interaction | desktop /compare :: button "3D Terrain" | space: long task(s) [91,96,66,53] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Dark" | click: long task(s) [223] ms (limit 50 ms) ; animation frames: [{"at":4,"d":51,"blocking":0,"beforeRender":21,"scripts":["Response.json.then 17ms mapbox-gl.js:@24134","FrameRequestCallback 29ms mapbox-gl.js:@1762126"]},{"at":117,"d":62,"blocking":10,"beforeRender":5,"scripts":["FrameRequestCallback  |
| long-task-during-interaction | desktop /compare :: button "3D Terrain" | enter: long task(s) [417] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "3D Terrain" | space: long task(s) [86,92,63] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom in" | click: 164.9 ms from input to visible change (limit 100 ms; dom 35.9, paint 164.9, event timing 168) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | click: long task(s) [121,79,72] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | enter: long task(s) [65,56,56] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | space: long task(s) [62,68,55] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | click: long task(s) [62,85,65,61,65,94,113] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | enter: long task(s) [80,91,58,59,63,55,110] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | space: long task(s) [76,92,59,64,67,56] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | click: long task(s) [63,61,62,62,59,51,60] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | enter: long task(s) [60,60,51,59,51,60] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | space: long task(s) [63,60,60,64,61,62,60] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom in" | click: 130 ms from input to visible change (limit 100 ms; dom 1.2, paint 130, event timing 136) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | click: long task(s) [112,53] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | enter: long task(s) [60,67,60] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | space: long task(s) [76,62] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | click: long task(s) [74,86,73,61,89,119] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | enter: long task(s) [76,98,71,76,81,112] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | space: long task(s) [60,92,67,55,60,63,98] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | click: long task(s) [63,63,65,59,59,55,60] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | enter: long task(s) [60,58,58,60,59,59] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | space: long task(s) [62,60,61,62,60,61,60] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "▶ Build up over time" | click: long task(s) [56] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "▶ Build up over time" | space: long task(s) [51] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: slider "Reveal through July 3, about 8:00 PM" | click: long task(s) [61] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "🎖 NPS Auto Tour" | click: long task(s) [91,88,103] ms (limit 50 ms) ; animation frames: [{"at":-12,"d":59,"blocking":0,"beforeRender":36,"scripts":["MAIN#root.onclick 20ms index-69b0ea3c.js:mL@41279","FrameRequestCallback 23ms :@1059"]}] |
| long-task-during-interaction | desktop app main :: button "🎖 NPS Auto Tour" | enter: long task(s) [71,79,92,78,85] ms (limit 50 ms) ; animation frames: [{"at":-26,"d":57,"blocking":0,"beforeRender":41,"scripts":["MAIN#root.onclick 14ms index-69b0ea3c.js:mL@41279","FrameRequestCallback 11ms index-69b0ea3c.js:@1986544"]},{"at":167,"d":56,"blocking":0,"beforeRender":37,"scripts" |
| slow-response | desktop app main :: button "🎖 NPS Auto Tour" | space: 163.1 ms from input to visible change (limit 100 ms; dom 68.9, paint 163.1, event timing 232) |
| long-task-during-interaction | desktop app main :: button "🎖 NPS Auto Tour" | space: long task(s) [66,68,83,83,92,84] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "🗺 Virtual Walkthrough" | click: long task(s) [67] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "🗺 Virtual Walkthrough" | enter: long task(s) [57] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "🗺 Virtual Walkthrough" | space: long task(s) [70] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Monuments" | click: long task(s) [60,56,66,80,78,70] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Monuments" | enter: long task(s) [70,62,54,61,62,60,61] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Monuments" | space: long task(s) [66,63,68,64,64,62,66] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Distance Tool" | click: long task(s) [73,82,64,59] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Distance Tool" | enter: long task(s) [69,68,57,69] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Distance Tool" | space: long task(s) [69,74,70] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Locations" | click: 108.7 ms from input to visible change (limit 100 ms; dom 7.9, paint 108.7, event timing 144) |
| long-task-during-interaction | desktop app main :: button "Locations" | click: long task(s) [94,72,76,74,67] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Locations" | enter: 345.9 ms from input to visible change (limit 100 ms; dom 12.3, paint 345.9, event timing 160) |
| long-task-during-interaction | desktop app main :: button "Locations" | enter: long task(s) [91,99,103,84] ms (limit 50 ms) ; animation frames: [{"at":-24,"d":67,"blocking":0,"beforeRender":46,"scripts":["MAIN#root.onclick 11ms index-69b0ea3c.js:mL@41279","FrameRequestCallback 21ms :@1059"]}] |
| long-task-during-interaction | desktop app main :: button "Locations" | space: long task(s) [73,85,76,60,80,66] ms (limit 50 ms) |
| slow-response | desktop app main :: button "July 3" | click: 147.9 ms from input to visible change (limit 100 ms; dom 17.9, paint 147.9, event timing 136) |
| slow-response | desktop app main :: button "July 3" | enter: 128 ms from input to visible change (limit 100 ms; dom null, paint null, event timing 128) |
| slow-response | desktop app main :: button "4x" | enter: 230.9 ms from input to visible change (limit 100 ms; dom 186.3, paint 230.9, event timing 104) |
| slow-response | desktop app main :: button "8x" | enter: 313.8 ms from input to visible change (limit 100 ms; dom 293.4, paint 313.8, event timing 40) |
| slow-response | desktop app main :: button "Show what was changed" | click: 298.8 ms from input to visible change (limit 100 ms; dom 2.7, paint 298.8, event timing 240) |
| long-task-during-interaction | desktop app main :: button "Show what was changed" | click: long task(s) [168,93,112] ms (limit 50 ms) ; animation frames: [{"at":0,"d":63,"blocking":4,"beforeRender":13,"scripts":["FrameRequestCallback 49ms :@1059"]}] |
| slow-response | desktop app main :: button "Show what was changed" | enter: 199.3 ms from input to visible change (limit 100 ms; dom 101.9, paint 199.3, event timing 224) |
| long-task-during-interaction | desktop app main :: button "Show what was changed" | enter: long task(s) [103,85,91] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Show what was changed" | space: 118.3 ms from input to visible change (limit 100 ms; dom 0.6, paint 118.3, event timing 152) |
| long-task-during-interaction | desktop app main :: button "Show what was changed" | space: long task(s) [111,84,131,100,76] ms (limit 50 ms) |
| slow-response | desktop app main :: link "Sources and licences" | enter: 144 ms from input to visible change (limit 100 ms; dom null, paint null, event timing 144) |
| slow-response | desktop app main :: button "Zoom in" | click: 109.5 ms from input to visible change (limit 100 ms; dom 7.9, paint 109.5, event timing 160) |
| long-task-during-interaction | desktop app main :: button "Zoom in" | click: long task(s) [93,126,88,95,97] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Zoom in" | enter: 131.3 ms from input to visible change (limit 100 ms; dom 0.9, paint 131.3, event timing 272) |
| long-task-during-interaction | desktop app main :: button "Zoom in" | enter: long task(s) [112,112,107,92,65,130] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Zoom in" | space: 124.3 ms from input to visible change (limit 100 ms; dom 0.8, paint 124.3, event timing 160) |
| long-task-during-interaction | desktop app main :: button "Zoom in" | space: long task(s) [112,111,108] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Zoom out" | click: 448.2 ms from input to visible change (limit 100 ms; dom 2.3, paint 448.2, event timing 160) |
| long-task-during-interaction | desktop app main :: button "Zoom out" | click: long task(s) [126,106,129] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Zoom out" | enter: 213.1 ms from input to visible change (limit 100 ms; dom 10.3, paint 213.1, event timing 224) |
| long-task-during-interaction | desktop app main :: button "Zoom out" | enter: long task(s) [151,109,94] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Zoom out" | space: long task(s) [73,74,87,82,59] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Reset bearing to north" | click: 116 ms from input to visible change (limit 100 ms; dom 2.7, paint 116, event timing 152) |
| long-task-during-interaction | desktop app main :: button "Reset bearing to north" | click: long task(s) [105,81,74,105,83] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Reset bearing to north" | enter: 207.2 ms from input to visible change (limit 100 ms; dom 0.9, paint 207.2, event timing 240) |
| long-task-during-interaction | desktop app main :: button "Reset bearing to north" | enter: long task(s) [182,137,119] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Reset bearing to north" | space: 124.7 ms from input to visible change (limit 100 ms; dom 0.6, paint 124.7, event timing 152) |
| long-task-during-interaction | desktop app main :: button "Reset bearing to north" | space: long task(s) [109,98,123,101] ms (limit 50 ms) |
| input-request-failed | desktop app main | https://www.google.com/maps/embed/v1/streetview?key=AIzaSyC-1eIrd5upte74pAXTc3bXOWZtDwPxPF8&pano=NPoPaAZH82fn6rRlPiFK9w&heading=343&pitch=0&fov=90 net::ERR_TUNNEL_CONNECTION_FAILED |
| input-request-failed | desktop app main | https://www.google.com/maps/embed/v1/streetview?key=AIzaSyC-1eIrd5upte74pAXTc3bXOWZtDwPxPF8&pano=NPoPaAZH82fn6rRlPiFK9w&heading=343&pitch=0&fov=90 net::ERR_TUNNEL_CONNECTION_FAILED |
| input-request-failed | desktop app main | https://www.google.com/maps/embed/v1/streetview?key=AIzaSyC-1eIrd5upte74pAXTc3bXOWZtDwPxPF8&pano=NPoPaAZH82fn6rRlPiFK9w&heading=343&pitch=0&fov=90 net::ERR_TUNNEL_CONNECTION_FAILED |
| long-task-during-interaction | desktop /sandbox :: button "Zoom in" | click: long task(s) [60,57,55,52,50] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Zoom in" | enter: long task(s) [57,67] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Zoom in" | space: long task(s) [50,74] ms (limit 50 ms) |
| slow-response | desktop /sandbox :: button "Zoom out" | click: 105.6 ms from input to visible change (limit 100 ms; dom 1.5, paint 105.6, event timing 104) |
| long-task-during-interaction | desktop /sandbox :: button "Zoom out" | click: long task(s) [87,50,53] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Zoom out" | enter: long task(s) [54,67,84,86] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Zoom out" | space: long task(s) [51,52,56,51,50,51] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Reset bearing to north" | click: long task(s) [51,57,58,61,62,64] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Reset bearing to north" | enter: long task(s) [50,51] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Reset bearing to north" | space: long task(s) [52] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: combobox "Vantage point:" | arrow: long task(s) [56,62,90,53] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: button "Zoom in" | click: long task(s) [51,50,53] ms (limit 50 ms) |
| slow-response | desktop /viewshed :: button "Zoom in" | enter: 104.5 ms from input to visible change (limit 100 ms; dom 42.5, paint 104.5, event timing 104) |
| long-task-during-interaction | desktop /viewshed :: button "Zoom in" | space: long task(s) [51,51] ms (limit 50 ms) |
| slow-response | desktop /viewshed :: button "Zoom out" | click: 121.9 ms from input to visible change (limit 100 ms; dom 54, paint 121.9, event timing 136) |
| long-task-during-interaction | desktop /viewshed :: button "Zoom out" | click: long task(s) [62,57,62] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: button "Zoom out" | space: long task(s) [73,53,52,54,50] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: button "Reset bearing to north" | click: long task(s) [60,66,50] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: button "Reset bearing to north" | enter: long task(s) [63,63,51,56] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: button "Reset bearing to north" | space: long task(s) [58,75,56,72] ms (limit 50 ms) |
| long-task-during-interaction | desktop /watch-together :: button "Zoom in" | click: long task(s) [54,63,64] ms (limit 50 ms) |
| long-task-during-interaction | desktop /watch-together :: button "Zoom in" | enter: long task(s) [56] ms (limit 50 ms) |
| long-task-during-interaction | desktop /watch-together :: button "Zoom in" | space: long task(s) [52,50] ms (limit 50 ms) |
| long-task-during-interaction | desktop /watch-together :: button "Zoom out" | enter: long task(s) [53,56] ms (limit 50 ms) |
| long-task-during-interaction | desktop /watch-together :: button "Zoom out" | space: long task(s) [56,60] ms (limit 50 ms) |
| long-task-during-interaction | desktop /watch-together :: button "Reset bearing to north" | enter: long task(s) [52,58] ms (limit 50 ms) |
| long-task-during-interaction | desktop /watch-together :: button "Reset bearing to north" | space: long task(s) [54] ms (limit 50 ms) |
| input-console-error | desktop /watch-together | WebSocket connection to 'wss://0.peerjs.com/peerjs?key=peerjs&id=gtbg-wt-QQAPY&token=muu01qlzs99&version=1.5.4' failed: Establishing a tunnel via proxy server failed. @ https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js:6 |
| input-console-error | desktop /watch-together | WebSocket connection to 'wss://0.peerjs.com/peerjs?key=peerjs&id=gtbg-wt-PNSET&token=t5j1cw38kj&version=1.5.4' failed: Establishing a tunnel via proxy server failed. @ https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js:6 |
| input-console-error | desktop /watch-together | WebSocket connection to 'wss://0.peerjs.com/peerjs?key=peerjs&id=gtbg-wt-QMDTZ&token=gdb6kv5myzn&version=1.5.4' failed: Establishing a tunnel via proxy server failed. @ https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js:6 |
| input-console-warning | phone app first-visit (onboarding) | [.WebGL-0x1cd400e0dc00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | phone app first-visit (onboarding) | [.WebGL-0x1cd400e0dc00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | phone app first-visit (onboarding) | [.WebGL-0x1cd400e0dc00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| ... | | 100 more in pass-3.json |

<details><summary>Notes (information, not defects)</summary>

- first-visit-modal-controls @ desktop app first-visit (onboarding): 4 controls are on top (the onboarding card); the other 46 are behind it and are exercised in the main state
- skip-link-keyboard-only @ desktop app first-visit (onboarding) :: link "Skip to the map": skip links are off-screen until focused; activated with Enter only
- skip-link-keyboard-only @ desktop app first-visit (onboarding) :: link "Skip to the timeline controls": skip links are off-screen until focused; activated with Enter only
- link-not-activated @ desktop /aftermath :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /aftermath :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- external-link-not-activated @ desktop /aftermath :: link "U.S. National Archives, ARC 533316": https://catalog.archives.gov/id/533316 (offline run)
- link-not-activated @ desktop /ar :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /ar :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /camera :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /camera :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- external-link-not-activated @ desktop /camera :: link "Mapbox homepage": https://www.mapbox.com/ (offline run)
- external-link-not-activated @ desktop /camera :: link "© Mapbox": https://www.mapbox.com/about/maps (offline run)
- external-link-not-activated @ desktop /camera :: link "© OpenStreetMap": https://www.openstreetmap.org/copyright/ (offline run)
- external-link-not-activated @ desktop /camera :: link "Improve this map": https://apps.mapbox.com/feedback/?owner=mapbox&id=satellite-v9&access_token=pk.eyJ1IjoibWxlZ2VyZTk3ODkiLCJhIjoiY21xcHptODEyMGJydDJycWFhaWY0ZHVsMCJ9.aJvnELJlXEs3nYrWx4Eg5Q#/-77.3089/39.82055/13.55 (offline run)
- external-link-not-activated @ desktop /camera :: link "© Maxar": https://www.maxar.com/ (offline run)
- repeat-activation-no-change @ desktop /cinematic-export :: combobox "DURATION": arrow: the control received the activation but nothing visible changed (an earlier mode did change something; repeated input is idempotent?)
- repeat-activation-no-change @ desktop /cinematic-export :: combobox "CAPTIONS": arrow: the control received the activation but nothing visible changed (an earlier mode did change something; repeated input is idempotent?)
- link-not-activated @ desktop /cinematic-export :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /cinematic-export :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- external-link-not-activated @ desktop /cinematic-export :: link "Mapbox homepage": https://www.mapbox.com/ (offline run)
- external-link-not-activated @ desktop /cinematic-export :: link "© Mapbox": https://www.mapbox.com/about/maps (offline run)
- external-link-not-activated @ desktop /cinematic-export :: link "© OpenStreetMap": https://www.openstreetmap.org/copyright/ (offline run)
- external-link-not-activated @ desktop /cinematic-export :: link "Improve this map": https://apps.mapbox.com/feedback/?owner=mapbox&id=satellite-v9&access_token=pk.eyJ1IjoibWxlZ2VyZTk3ODkiLCJhIjoiY21xcHptODEyMGJydDJycWFhaWY0ZHVsMCJ9.aJvnELJlXEs3nYrWx4Eg5Q#/-77.235/39.81/13 (offline run)
- external-link-not-activated @ desktop /cinematic-export :: link "© Maxar": https://www.maxar.com/ (offline run)
- link-not-activated @ desktop /compare :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /compare :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- external-link-not-activated @ desktop /compare :: link "Mapbox homepage": https://www.mapbox.com/ (offline run)
- external-link-not-activated @ desktop /compare :: link "Mapbox homepage": https://www.mapbox.com/ (offline run)
- external-link-not-activated @ desktop /compare :: link "© Mapbox": https://www.mapbox.com/about/maps (offline run)
- external-link-not-activated @ desktop /compare :: link "© OpenStreetMap": https://www.openstreetmap.org/copyright/ (offline run)
- external-link-not-activated @ desktop /compare :: link "Improve this map": https://apps.mapbox.com/feedback/?owner=mapbox&id=satellite-v9&access_token=pk.eyJ1IjoibWxlZ2VyZTk3ODkiLCJhIjoiY21xcHptODEyMGJydDJycWFhaWY0ZHVsMCJ9.aJvnELJlXEs3nYrWx4Eg5Q#/-77.235/39.81/13 (offline run)
- external-link-not-activated @ desktop /compare :: link "© Maxar": https://www.maxar.com/ (offline run)
- external-link-not-activated @ desktop /compare :: link "© Mapbox": https://www.mapbox.com/about/maps (offline run)
- external-link-not-activated @ desktop /compare :: link "© OpenStreetMap": https://www.openstreetmap.org/copyright/ (offline run)
- external-link-not-activated @ desktop /compare :: link "Improve this map": https://apps.mapbox.com/feedback/?owner=mapbox&id=satellite-v9&access_token=pk.eyJ1IjoibWxlZ2VyZTk3ODkiLCJhIjoiY21xcHptODEyMGJydDJycWFhaWY0ZHVsMCJ9.aJvnELJlXEs3nYrWx4Eg5Q#/-77.235/39.81/13 (offline run)
- external-link-not-activated @ desktop /compare :: link "© Maxar": https://www.maxar.com/ (offline run)
- link-not-activated @ desktop /dashboard :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /dashboard :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /documentary :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /documentary :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- disabled-control-skipped @ desktop /documentary: button "← Previous"
- link-not-activated @ desktop /education :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /education :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- external-link-not-activated @ desktop /education :: link "The Metropolitan Museum of Art, 33.65.394": https://www.metmuseum.org/art/collection/search/268205 (offline run)
- external-link-not-activated @ desktop /embed :: link "Explore the full animated map →": https://gettysburginteractivemap.com/index.html?tick=29&vignette=V-003 (offline run)
- external-link-not-activated @ desktop /embed :: link "gettysburginteractivemap.com": https://gettysburginteractivemap.com/ (offline run)
- link-not-activated @ desktop /find-ancestor :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /find-ancestor :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- external-link-not-activated @ desktop /find-ancestor :: link "Civil War Soldiers and Sailors System": https://www.nps.gov/civilwar/soldiers-and-sailors-database.htm (offline run)
- link-not-activated @ desktop /ground-remembers :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /ground-remembers :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- external-link-not-activated @ desktop /ground-remembers :: link "Mapbox homepage": https://www.mapbox.com/ (offline run)
- external-link-not-activated @ desktop /ground-remembers :: link "© Mapbox": https://www.mapbox.com/about/maps (offline run)
- external-link-not-activated @ desktop /ground-remembers :: link "© OpenStreetMap": https://www.openstreetmap.org/copyright/ (offline run)
- external-link-not-activated @ desktop /ground-remembers :: link "Improve this map": https://apps.mapbox.com/feedback/?owner=mapbox&id=dark-v11&access_token=pk.eyJ1IjoibWxlZ2VyZTk3ODkiLCJhIjoiY21xcHptODEyMGJydDJycWFhaWY0ZHVsMCJ9.aJvnELJlXEs3nYrWx4Eg5Q#/-77.235/39.81/13 (offline run)
- link-not-activated @ desktop /historian :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)
- link-not-activated @ desktop /historian :: link "User Guide (PDF)": /user-guide.pdf (download/mailto/pdf: reachability is proven by the crawl in check 2)
- disabled-control-skipped @ desktop /immersive: button "▶ Play"
- repeat-activation-no-change @ desktop /immersive :: slider "Volume": arrow: the control received the activation but nothing visible changed (an earlier mode did change something; repeated input is idempotent?)
- link-not-activated @ desktop /immersive :: link "Contact": mailto:gettysburginteractivemap@gmail.com (download/mailto/pdf: reachability is proven by the crawl in check 2)

</details>

## Check 5: Performance

Status: **RAN**. Defects: 105. Notes: 2.

Metrics:

```json
{
 "setup": {
  "phoneCpuThrottle": 4,
  "desktopCpuThrottle": 1,
  "networkThrottle": "none (local server)",
  "frameSeconds": 12,
  "soakSeconds": 600
 },
 "chrome": "Chrome/159.0.8154.112",
 "vitalsPages": 50,
 "webglRenderer": "ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)",
 "frames": [
  {
   "shell": "desktop",
   "speed": "1x",
   "tick0": 1,
   "tick1": 27,
   "n": 632,
   "p50": 16.7,
   "p95": 33.4,
   "p99": 50,
   "max": 83.3,
   "over50": 5,
   "over100": 0,
   "fps": 45,
   "longTasks": 0,
   "longTaskMax": 0
  },
  {
   "shell": "desktop",
   "speed": "4x",
   "tick0": 29,
   "tick1": 135,
   "n": 573,
   "p50": 16.7,
   "p95": 50,
   "p99": 50.1,
   "max": 66.7,
   "over50": 9,
   "over100": 0,
   "fps": 40.7,
   "longTasks": 0,
   "longTaskMax": 0
  },
  {
   "shell": "phone",
   "speed": "1x",
   "tick0": 1,
   "tick1": 27,
   "n": 847,
   "p50": 16.7,
   "p95": 16.7,
   "p99": 16.8,
   "max": 33.4,
   "over50": 0,
   "over100": 0,
   "fps": 59.8,
   "longTasks": 0,
   "longTaskMax": 0
  },
  {
   "shell": "phone",
   "speed": "4x",
   "tick0": 29,
   "tick1": 136,
   "n": 785,
   "p50": 16.7,
   "p95": 33.3,
   "p99": 50,
   "max": 66.7,
   "over50": 5,
   "over100": 0,
   "fps": 55.7,
   "longTasks": 0,
   "longTaskMax": 0
  }
 ],
 "inp": [
  {
   "shell": "desktop",
   "interactions": 30,
   "inp": 272
  },
  {
   "shell": "phone",
   "interactions": 10,
   "inp": 632
  }
 ],
 "soak": [
  {
   "shell": "desktop",
   "seconds": 600,
   "samples": 14,
   "startMB": 23.11,
   "endMB": 25.02,
   "growthPercent": 8.25,
   "maxHeartbeatMs": 37,
   "domNodes": [
    937,
    943
   ]
  }
 ]
}
```

Defects by code: vitals-load-console-warning x72, tbt x18, perf-app-console-warning x8, frame-time-p95 x3, inp x2, perf-app-request-failed x2

| code | where | detail |
|---|---|---|
| tbt | desktop /camera | TBT proxy 1071 ms > 200 ms (18 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop /camera | [.WebGL-0x29540038b200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | desktop /camera | [.WebGL-0x29540038b200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | desktop /camera | [.WebGL-0x29540038b200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | desktop /camera | [.WebGL-0x29540038b200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/camera |
| tbt | desktop /cinematic-export | TBT proxy 309 ms > 200 ms (8 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop /cinematic-export | [.WebGL-0x398c00371a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | desktop /cinematic-export | [.WebGL-0x398c00371a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | desktop /cinematic-export | [.WebGL-0x398c00371a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | desktop /cinematic-export | [.WebGL-0x398c00371a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/cinematic-export |
| tbt | desktop /compare | TBT proxy 635 ms > 200 ms (12 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop /compare | [.WebGL-0x2b4c0034ae00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | desktop /compare | [.WebGL-0x2b4c00346600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | desktop /compare | [.WebGL-0x2b4c0034ae00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | desktop /compare | [.WebGL-0x2b4c00346600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/compare |
| tbt | desktop /ground-remembers | TBT proxy 1710 ms > 200 ms (13 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop /ground-remembers | [.WebGL-0x1b40036fe00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | desktop /ground-remembers | [.WebGL-0x1b40036fe00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | desktop /ground-remembers | [.WebGL-0x1b40036fe00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | desktop /ground-remembers | [.WebGL-0x1b40036fe00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ground-remembers |
| tbt | desktop /immersive | TBT proxy 389 ms > 200 ms (10 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop /immersive | [.WebGL-0xc740034ee00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | desktop /immersive | [.WebGL-0xc740034ee00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | desktop /immersive | [.WebGL-0xc740034ee00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | desktop /immersive | [.WebGL-0xc740034ee00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/immersive |
| tbt | desktop / | TBT proxy 1465 ms > 200 ms (16 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop / | [.WebGL-0x3a6400f5b200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | desktop / | [.WebGL-0x3a6400f5b200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | desktop / | [.WebGL-0x3a6400f5b200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | desktop / | [.WebGL-0x3a6400f5b200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| tbt | desktop /sandbox | TBT proxy 648 ms > 200 ms (9 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop /sandbox | [.WebGL-0x75c022f5e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | desktop /sandbox | [.WebGL-0x75c022f5e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | desktop /sandbox | [.WebGL-0x75c022f5e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | desktop /sandbox | [.WebGL-0x75c022f5e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/sandbox |
| tbt | desktop /viewshed | TBT proxy 802 ms > 200 ms (17 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop /viewshed | [.WebGL-0x3b2c0036a000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | desktop /viewshed | [.WebGL-0x3b2c0036a000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | desktop /viewshed | [.WebGL-0x3b2c0036a000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | desktop /viewshed | [.WebGL-0x3b2c0036a000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/viewshed |
| tbt | desktop /watch-together | TBT proxy 533 ms > 200 ms (10 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop /watch-together | [.WebGL-0x16bc0259da00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | desktop /watch-together | [.WebGL-0x16bc0259da00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | desktop /watch-together | [.WebGL-0x16bc0259da00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | desktop /watch-together | [.WebGL-0x16bc0259da00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/watch-together |
| tbt | phone /camera | TBT proxy 1606 ms > 200 ms (17 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /camera | [.WebGL-0x269c022d5a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | phone /camera | [.WebGL-0x269c022d5a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | phone /camera | [.WebGL-0x269c022d5a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | phone /camera | [.WebGL-0x269c022d5a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/camera |
| tbt | phone /cinematic-export | TBT proxy 889 ms > 200 ms (10 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /cinematic-export | [.WebGL-0x1cdc02321600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | phone /cinematic-export | [.WebGL-0x1cdc02321600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | phone /cinematic-export | [.WebGL-0x1cdc02321600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | phone /cinematic-export | [.WebGL-0x1cdc02321600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/cinematic-export |
| tbt | phone /compare | TBT proxy 1152 ms > 200 ms (13 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /compare | [.WebGL-0xcdc0276e000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | phone /compare | [.WebGL-0xcdc0038c200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | phone /compare | [.WebGL-0xcdc0276e000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | phone /compare | [.WebGL-0xcdc0038c200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/compare |
| tbt | phone /ground-remembers | TBT proxy 2040 ms > 200 ms (13 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /ground-remembers | [.WebGL-0x1f24003ab800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | phone /ground-remembers | [.WebGL-0x1f24003ab800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | phone /ground-remembers | [.WebGL-0x1f24003ab800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | phone /ground-remembers | [.WebGL-0x1f24003ab800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ground-remembers |
| tbt | phone /immersive | TBT proxy 969 ms > 200 ms (13 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /immersive | [.WebGL-0x1a8c0235e400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | phone /immersive | [.WebGL-0x1a8c0235e400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | phone /immersive | [.WebGL-0x1a8c0235e400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | phone /immersive | [.WebGL-0x1a8c0235e400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/immersive |
| tbt | phone / | TBT proxy 1156 ms > 200 ms (26 long tasks; cpu 4x) |
| vitals-load-console-warning | phone / | [.WebGL-0x3ddc00f4c000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | phone / | [.WebGL-0x3ddc00f4c000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | phone / | [.WebGL-0x3ddc00f4c000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | phone / | [.WebGL-0x3ddc00f4c000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| tbt | phone /sandbox | TBT proxy 789 ms > 200 ms (12 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /sandbox | [.WebGL-0x3394020dd400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | phone /sandbox | [.WebGL-0x3394020dd400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | phone /sandbox | [.WebGL-0x3394020dd400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | phone /sandbox | [.WebGL-0x3394020dd400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/sandbox |
| tbt | phone /viewshed | TBT proxy 1230 ms > 200 ms (20 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /viewshed | [.WebGL-0x254402380c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | phone /viewshed | [.WebGL-0x254402380c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | phone /viewshed | [.WebGL-0x254402380c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | phone /viewshed | [.WebGL-0x254402380c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/viewshed |
| tbt | phone /watch-together | TBT proxy 763 ms > 200 ms (10 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /watch-together | [.WebGL-0x1ad4018f2a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | phone /watch-together | [.WebGL-0x1ad4018f2a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | phone /watch-together | [.WebGL-0x1ad4018f2a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | phone /watch-together | [.WebGL-0x1ad4018f2a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/watch-together |
| inp | desktop app | INP 272 ms > 200 ms over 30 real clicks |
| frame-time-p95 | desktop animation 1x | p95 frame 33.4 ms > 20 ms (p50 16.7, p99 50, max 83.3, 632 frames, 45 fps) |
| frame-time-p95 | desktop animation 4x | p95 frame 50 ms > 20 ms (p50 16.7, p99 50.1, max 66.7, 573 frames, 40.7 fps) |
| perf-app-console-warning | desktop | [.WebGL-0x2a1c00ef4600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | desktop | [.WebGL-0x2a1c00ef4600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | desktop | [.WebGL-0x2a1c00ef4600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | desktop | [.WebGL-0x2a1c00ef4600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| perf-app-request-failed | desktop | http://127.0.0.1:8700/tiles1863/v1-22e20fb7/13/2339/3106.webp net::ERR_ABORTED |
| perf-app-request-failed | desktop | https://www.google.com/maps/embed/v1/streetview?key=AIzaSyC-1eIrd5upte74pAXTc3bXOWZtDwPxPF8&pano=NPoPaAZH82fn6rRlPiFK9w&heading=343&pitch=0&fov=90 net::ERR_TUNNEL_CONNECTION_FAILED |
| inp | phone app | INP 632 ms > 200 ms over 10 real clicks |
| frame-time-p95 | phone animation 4x | p95 frame 33.3 ms > 20 ms (p50 16.7, p99 50, max 66.7, 785 frames, 55.7 fps) |
| perf-app-console-warning | phone | [.WebGL-0x2e9400f1be00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | phone | [.WebGL-0x2e9400f1be00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | phone | [.WebGL-0x2e9400f1be00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | phone | [.WebGL-0x2e9400f1be00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |

<details><summary>Notes (information, not defects)</summary>

- software-rendering @ desktop: WebGL renderer is "ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)": frame times are measured on SOFTWARE rendering, i.e. pessimistic compared with a phone/desktop GPU
- software-rendering @ phone: WebGL renderer is "ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)": frame times are measured on SOFTWARE rendering, i.e. pessimistic compared with a phone/desktop GPU

</details>

## Check 7: Visual QA at six widths

Status: **RAN**. Defects: 24. Notes: 136.

Metrics:

```json
{
 "chrome": "Chrome/159.0.8154.112",
 "pagesAnalysed": 152,
 "widths": [
  360,
  390,
  768,
  1024,
  1440,
  1920
 ],
 "tilesSkipped": 0,
 "thresholdsUsed": {
  "tapTargetMinPx": 44,
  "appliesUpToWidth": 1024,
  "pointerTargetMinPx": 24,
  "minTextPx": 12,
  "layoutShiftMax": 0.1
 }
}
```

Defects by code: visual-load-console-warning x24

| code | where | detail |
|---|---|---|
| visual-load-console-warning | /camera @360px | [.WebGL-0x3324023eb000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| visual-load-console-warning | /camera @360px | [.WebGL-0x3324023eb000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| visual-load-console-warning | /camera @360px | [.WebGL-0x3324023eb000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| visual-load-console-warning | /camera @360px | [.WebGL-0x3324023eb000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/camera |
| visual-load-console-warning | /ground-remembers @360px | [.WebGL-0x3324013cc200] GL_INVALID_VALUE: glTexStorage2D: One or more image dimensions are not positive. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @360px | [.WebGL-0x3324013cc200] GL_INVALID_FRAMEBUFFER_OPERATION: glClear: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @360px | [.WebGL-0x3324013cc200] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @360px | [.WebGL-0x3324013cc200] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @390px | [.WebGL-0x3324015b3600] GL_INVALID_VALUE: glTexStorage2D: One or more image dimensions are not positive. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @390px | [.WebGL-0x3324015b3600] GL_INVALID_FRAMEBUFFER_OPERATION: glClear: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @390px | [.WebGL-0x3324015b3600] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @390px | [.WebGL-0x3324015b3600] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @1024px | [.WebGL-0x332401607600] GL_INVALID_VALUE: glTexStorage2D: One or more image dimensions are not positive. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @1024px | [.WebGL-0x332401607600] GL_INVALID_FRAMEBUFFER_OPERATION: glClear: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @1024px | [.WebGL-0x332401607600] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @1024px | [.WebGL-0x332401607600] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @1920px | [.WebGL-0x3324013d0800] GL_INVALID_VALUE: glTexStorage2D: One or more image dimensions are not positive. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @1920px | [.WebGL-0x3324013d0800] GL_INVALID_FRAMEBUFFER_OPERATION: glClear: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @1920px | [.WebGL-0x3324013d0800] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @1920px | [.WebGL-0x3324013d0800] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | / (first visit, onboarding modal) @360px | [.WebGL-0x47403d04a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| visual-load-console-warning | / (first visit, onboarding modal) @360px | [.WebGL-0x47403d04a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| visual-load-console-warning | / (first visit, onboarding modal) @360px | [.WebGL-0x47403d04a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| visual-load-console-warning | / (first visit, onboarding modal) @360px | [.WebGL-0x47403d04a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |

<details><summary>Notes (information, not defects)</summary>

- third-party-small-target @ /camera @360px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
- third-party-small-target @ /camera @390px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
- layout-shift-below-limit @ /camera @390px: CLS 0.0014
- third-party-small-target @ /camera @768px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- axe-contrast-incomplete @ /camera @768px: 4 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /camera @1024px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- axe-contrast-incomplete @ /camera @1024px: 4 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /camera @1440px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /camera @1440px: CLS 0.0068
- axe-contrast-incomplete @ /camera @1440px: 4 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /camera @1920px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /camera @1920px: CLS 0.0032
- axe-contrast-incomplete @ /camera @1920px: 4 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /cinematic-export @360px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
- third-party-small-target @ /cinematic-export @390px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
- third-party-small-target @ /cinematic-export @768px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- axe-contrast-incomplete @ /cinematic-export @768px: 4 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /cinematic-export @1024px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /cinematic-export @1024px: CLS 0.0191
- axe-contrast-incomplete @ /cinematic-export @1024px: 4 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /cinematic-export @1440px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /cinematic-export @1440px: CLS 0.0077
- axe-contrast-incomplete @ /cinematic-export @1440px: 4 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /cinematic-export @1920px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /cinematic-export @1920px: CLS 0.0049
- axe-contrast-incomplete @ /cinematic-export @1920px: 4 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /compare @360px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo.mapboxgl-compact 23x2
- third-party-small-target @ /compare @390px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo.mapboxgl-compact 23x2
- third-party-small-target @ /compare @768px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23, button.mapboxg
- layout-shift-below-limit @ /compare @768px: CLS 0.0011
- axe-contrast-incomplete @ /compare @768px: 16 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /compare @1024px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23, button.mapboxg
- layout-shift-below-limit @ /compare @1024px: CLS 0.0011
- axe-contrast-incomplete @ /compare @1024px: 16 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /compare @1440px: 10 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /compare @1440px: CLS 0.0137
- axe-contrast-incomplete @ /compare @1440px: 24 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /compare @1920px: 10 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /compare @1920px: CLS 0.0064
- axe-contrast-incomplete @ /compare @1920px: 24 node(s) axe could not decide (background image/gradient/overlap)
- axe-contrast-incomplete @ /dashboard @360px: 12 node(s) axe could not decide (background image/gradient/overlap)
- axe-contrast-incomplete @ /dashboard @390px: 12 node(s) axe could not decide (background image/gradient/overlap)
- axe-contrast-incomplete @ /dashboard @768px: 12 node(s) axe could not decide (background image/gradient/overlap)
- axe-contrast-incomplete @ /dashboard @1024px: 12 node(s) axe could not decide (background image/gradient/overlap)
- axe-contrast-incomplete @ /dashboard @1440px: 12 node(s) axe could not decide (background image/gradient/overlap)
- axe-contrast-incomplete @ /dashboard @1920px: 12 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /ground-remembers @360px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
- third-party-small-target @ /ground-remembers @390px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
- third-party-small-target @ /ground-remembers @768px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- axe-contrast-incomplete @ /ground-remembers @768px: 3 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /ground-remembers @1024px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /ground-remembers @1024px: CLS 0.0053
- axe-contrast-incomplete @ /ground-remembers @1024px: 3 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /ground-remembers @1440px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /ground-remembers @1440px: CLS 0.0035
- axe-contrast-incomplete @ /ground-remembers @1440px: 3 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /ground-remembers @1920px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /ground-remembers @1920px: CLS 0.0022
- axe-contrast-incomplete @ /ground-remembers @1920px: 3 node(s) axe could not decide (background image/gradient/overlap)
- layout-shift-below-limit @ /historian @1440px: CLS 0.005

</details>

## Check 8: Copy audit

Status: **RAN**. Defects: 0. Notes: 3.

Commands:

- `node tools/accept/copy_audit.mjs gettysburg-R1h-69b0ea3c-tip0fd1064c-PRODUCTION.zip (in-process)` -> exit null in 2.6 s, load 10.14>10.14 (whitelist: 0 entries)

Metrics:

```json
{
 "scanned": {
  "files": 2013,
  "bytes": 44573154
 },
 "zip": {
  "entries": 2013,
  "comment": ""
 },
 "blocking": 0,
 "whitelisted": 0,
 "informational": 3,
 "whitelistEntries": 0,
 "rules": [
  "claude",
  "anthropic",
  "openai",
  "chatgpt",
  "gpt-",
  "copilot",
  "gemini",
  "llm",
  "language model",
  "artificial intelligence",
  "AI (whole word, also AI-)",
  "A.I.",
  "machine-generated",
  "generated by",
  "auto-generated",
  "subagent",
  "agent (as AI)",
  "prompt",
  "OWNER TO CONFIRM",
  "lorem ipsum",
  "TODO/FIXME/XXX",
  "DO NOT EDIT",
  "(anonymous)",
  "(unspecified)",
  "how-it-was-built label (DEC-006)"
 ],
 "pdfs": [
  {
   "file": "user-guide.pdf",
   "pdf": {
    "pages": 31,
    "info": {
     "/Title": "Gettysburg Interactive Map: User Guide",
     "/Author": "Gettysburg Interactive Map",
     "/Subject": "How to use the Gettysburg Interactive Map: the timeline, the map and its units, the toolbar, the Virtual Walkthrough, sharing links, the other pages, keyboard use and the phone layout.",
     "/Keywords": "Gettysburg, Battle of Gettysburg, interactive map, user guide, tutorial, July 1863, timeline, keyboard shortcuts, accessibility",
     "/Creator": "Gettysburg Interactive Map",
     "/Producer": "Gettysburg Interactive Map",
     "/CreationDate": "D:20261021000000+00'00'",
     "/ModDate": "D:20261021000000+00'00'"
    },
    "hasXmp": true,
    "fonts": [
     "/AAAAAA+SourceSerif4-SemiBold",
     "/BAAAAA+Inter-SemiBold",
     "/CAAAAA+SourceSerif4-Italic",
     "/DAAAAA+Inter-Medium",
     "/EAAAAA+Inter-Regular",
     "/FAAAAA+Inter-Bold",
     "/GAAAAA+SourceSerif4-Regular"
    ],
    "tagged": true,
    "lang": "en-US"
   }
  }
 ]
}
```

<details><summary>Notes (information, not defects)</summary>

- copy-info:ops file shipped (info) @ _ops/asset-manifest.json: _ops/asset-manifest.json is deployed to the public site
- copy-info:ops file shipped (info) @ _ops/config-manifest.json: _ops/config-manifest.json is deployed to the public site
- copy-info:ops file shipped (info) @ _ops/used-names.txt: _ops/used-names.txt is deployed to the public site

</details>

Raw outputs: the machine-readable `raw` sections of the JSON file of this pass, and the files in `pass-3-artifacts/` (screenshots, diffs, tool output).
