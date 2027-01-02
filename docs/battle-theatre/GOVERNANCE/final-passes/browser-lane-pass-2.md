# Acceptance pass 2: DEFECTS

Started 2027-01-01T23:30:38.411Z, finished 2027-01-02T00:46:28.537Z.

| | |
|---|---|
| Candidate | `deliver/gettysburg-R1h-69b0ea3c-copyfix-PRODUCTION.zip` (zip) |
| Candidate SHA-256 | `7e9d668d5f935b9dd4ddf12f644cb1b74044ed36abfc8c92d29a0d749137ed6f` |
| Tree digest (sha256 of path+hash list) | `0570b33d8c4bdc99df31a2e6aab24304a8794d701d193865ce52c12134ff8808` |
| Files | 2013 |
| Baseline (published build) | `baseline/dist` |
| Harness digest | `44b9f5dab58776cdff50b07a475dd75aece6f04f5a963ed9ff5591df96a3f1a9` (45 files) |
| Node / Python | v22.24.0 / Python 3.13.18 |
| Chrome | Chrome/159.0.8154.112 |
| Playwright-core / axe-core | 1.63.0 / 4.13.0 |
| OS / CPU | Linux 6.18.44-fc-v5796 x64; 4 x Intel(R) Xeon(R) Processor @ 2.10GHz; 17 GB |
| Repo HEAD | b1e149371b13bbb0c619f6428d2b4a184515695b |
| Mapbox tile requests | 3285 of cap 20000 (cap-blocked 0) |
| Soak | 600 s |
| Load average (1 min) | 1.42 at the start, 6.86 at the end of the pass |

A pass is CLEAN only if all eight checks RAN and found zero defects. A check that did not run is never a pass.

## Summary

| # | Check | Status | Defects | Notes | Time | Load (1 min) start > end |
|---|---|---|---|---|---|---|
| 1 | Deterministic zip (hash equals the previous pass) | RAN, clean | 0 | 3 | 2 s | 1.42>1.42 |
| 2 | Static hygiene | RAN, DEFECTS | 8 | 6 | 76 s | 1.42>2.47 |
| 3 | Regression against the published build | RAN, clean | 0 | 216 | 260 s | 2.47>2.51 |
| 4 | Input matrix (desktop + phone) | RAN, DEFECTS | 188 | 274 | 1606 s | 2.51>0.85 |
| 5 | Performance | RAN, DEFECTS | 96 | 2 | 915 s | 0.85>1.23 |
| 6 | Accuracy (verify_release + test subset) | RAN, DEFECTS | 16 | 2 | 1205 s | 1.23>4.58 |
| 7 | Visual QA at six widths | RAN, DEFECTS | 18 | 125 | 482 s | 4.58>4.93 |
| 8 | Copy audit | RAN, clean | 0 | 3 | 2 s | 4.93>6.86 |

## Check 1: Deterministic zip (hash equals the previous pass)

Status: **RAN**. Defects: 0. Notes: 3.

Commands:

- `python tools/ship/pack_zip.py --train R1h --out /home/user/wt-browser/tmp/accept-scratch/accept-pass2-25809-mydmlsqz-e580c5/repack.zip` -> exit 0 in 1.8 s, load 1.42>1.42

Metrics:

```json
{
 "candidateSha256": "7e9d668d5f935b9dd4ddf12f644cb1b74044ed36abfc8c92d29a0d749137ed6f",
 "bytes": 39744075,
 "entries": 2013,
 "comparedAgainst": [
  "--prev-sha",
  "gettysburg-R1h-69b0ea3c-copyfix-PRODUCTION.zip.sha256"
 ],
 "repackSha256": "7e9d668d5f935b9dd4ddf12f644cb1b74044ed36abfc8c92d29a0d749137ed6f"
}
```

<details><summary>Notes (information, not defects)</summary>

- zip-hash-equal @ --prev-sha: equals --prev-sha
- zip-hash-equal @ gettysburg-R1h-69b0ea3c-copyfix-PRODUCTION.zip.sha256: equals gettysburg-R1h-69b0ea3c-copyfix-PRODUCTION.zip.sha256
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
  "tileRequestsSeen": 124,
  "statuses": {
   "200": 124,
   "204": 30
  },
  "refererInjected": 124,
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
| route-console-warning | /camera | [.WebGL-0x13400373a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| route-console-warning | /camera | [.WebGL-0x13400373a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| route-console-warning | /camera | [.WebGL-0x13400373a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| route-console-warning | /camera | [.WebGL-0x13400373a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/camera |
| sw-console-warning | / | [.WebGL-0x73400f15a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| sw-console-warning | / | [.WebGL-0x73400f15a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| sw-console-warning | / | [.WebGL-0x73400f15a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| sw-console-warning | / | [.WebGL-0x73400f15a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |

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

Status: **RAN**. Defects: 188. Notes: 274.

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

Defects by code: long-task-during-interaction x96, slow-response x35, input-console-warning x14, map-gesture-long-task x11, map-gesture-frame-time x11, map-input-console-warning x8, input-console-error x5, pref-console-warning x4, input-request-failed x3, map-gesture-slow-start x1

| code | where | detail |
|---|---|---|
| input-console-warning | desktop app first-visit (onboarding) | [.WebGL-0x109400f5a600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop app first-visit (onboarding) | [.WebGL-0x109400f5a600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop app first-visit (onboarding) | [.WebGL-0x109400f5a600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop app first-visit (onboarding) | [.WebGL-0x109400f5a600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| input-console-warning | desktop /404 | [.WebGL-0xc540146e600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop /404 | [.WebGL-0xc540146e600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop /404 | [.WebGL-0xc540146e600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| input-console-warning | desktop /404 | [.WebGL-0xc5405d6e600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| long-task-during-interaction | desktop /camera :: button "Director Mode" | click: long task(s) [52,50] ms (limit 50 ms) |
| long-task-during-interaction | desktop /camera :: button "Follow a Unit" | click: long task(s) [55] ms (limit 50 ms) |
| long-task-during-interaction | desktop /camera :: button "Zoom out" | space: long task(s) [59] ms (limit 50 ms) |
| long-task-during-interaction | desktop /camera :: button "Reset bearing to north" | enter: long task(s) [54] ms (limit 50 ms) |
| long-task-during-interaction | desktop /camera :: button "Reset bearing to north" | space: long task(s) [52] ms (limit 50 ms) |
| long-task-during-interaction | desktop /cinematic-export :: spinbutton "START FRAME" | arrow: long task(s) [66] ms (limit 50 ms) |
| long-task-during-interaction | desktop /cinematic-export :: button "● Record" | enter: long task(s) [83] ms (limit 50 ms) |
| long-task-during-interaction | desktop /cinematic-export :: button "● Record" | space: long task(s) [91] ms (limit 50 ms) ; animation frames: [{"at":15,"d":51,"blocking":0,"beforeRender":12,"scripts":["FrameRequestCallback 6ms mapbox-gl.js:@1762126"]}] |
| slow-response | desktop /cinematic-export :: button "Zoom in" | space: 103.8 ms from input to visible change (limit 100 ms; dom 36, paint 103.8, event timing 96) |
| long-task-during-interaction | desktop /compare :: button "Dark" | click: long task(s) [60] ms (limit 50 ms) ; animation frames: [{"at":27,"d":81,"blocking":30,"beforeRender":28,"scripts":["Response.json.then 27ms mapbox-gl.js:@24134","FrameRequestCallback 51ms mapbox-gl.js:@1762126"]}] |
| long-task-during-interaction | desktop /compare :: button "3D Terrain" | space: long task(s) [101,140,71,66] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Dark" | click: long task(s) [56,282] ms (limit 50 ms) ; animation frames: [{"at":6,"d":67,"blocking":2,"beforeRender":26,"scripts":["Response.json.then 9ms mapbox-gl.js:@24134","Response.arrayBuffer.then 11ms mapbox-gl.js:@24102","FrameRequestCallback 39ms mapbox-gl.js:@1762126"]},{"at":104,"d":91,"blocking |
| long-task-during-interaction | desktop /compare :: button "3D Terrain" | space: long task(s) [112,133,95,83] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom in" | click: 133.6 ms from input to visible change (limit 100 ms; dom 1.3, paint 133.6, event timing 136) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | click: long task(s) [125,60,60,58,56] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom in" | enter: 173.5 ms from input to visible change (limit 100 ms; dom 1, paint 173.5, event timing 168) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | enter: long task(s) [155,121,91,54] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom in" | space: 136 ms from input to visible change (limit 100 ms; dom 0.7, paint 136, event timing 136) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | space: long task(s) [124,66,61,58,50] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom out" | click: 138.1 ms from input to visible change (limit 100 ms; dom 2, paint 138.1, event timing 136) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | click: long task(s) [123,140,113] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom out" | enter: 105.3 ms from input to visible change (limit 100 ms; dom -0.5, paint 105.3, event timing 104) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | enter: long task(s) [96,112,97,114,120] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom out" | space: 107.8 ms from input to visible change (limit 100 ms; dom 0.7, paint 107.8, event timing 104) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | space: long task(s) [92,103,84,67,71] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Reset bearing to north" | click: 111.8 ms from input to visible change (limit 100 ms; dom 1.5, paint 111.8, event timing 128) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | click: long task(s) [102,70,92,90,67] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | enter: long task(s) [70,69,67,70,75,69] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | space: long task(s) [73,67,95,71,69] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom in" | click: 148.8 ms from input to visible change (limit 100 ms; dom 2.2, paint 148.8, event timing 144) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | click: long task(s) [136,63,56,54,51] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom in" | enter: 117.3 ms from input to visible change (limit 100 ms; dom -0.7, paint 117.3, event timing 216) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | enter: long task(s) [112,92,84,61,60,70,215] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom in" | space: 124.1 ms from input to visible change (limit 100 ms; dom 0.4, paint 124.1, event timing 120) |
| long-task-during-interaction | desktop /compare :: button "Zoom in" | space: long task(s) [109,71,69,54,56,70] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom out" | click: 152.2 ms from input to visible change (limit 100 ms; dom 1.3, paint 152.2, event timing 152) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | click: long task(s) [129,103,121] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | enter: long task(s) [88,110,98,95,131,164] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Zoom out" | space: 112.4 ms from input to visible change (limit 100 ms; dom 0.7, paint 112.4, event timing 104) |
| long-task-during-interaction | desktop /compare :: button "Zoom out" | space: long task(s) [88,102,83,75] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | click: long task(s) [72,72,74,69,75,70,72] ms (limit 50 ms) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | enter: long task(s) [71,73,68,72,69,80,74] ms (limit 50 ms) |
| slow-response | desktop /compare :: button "Reset bearing to north" | space: 111.2 ms from input to visible change (limit 100 ms; dom 0.5, paint 111.2, event timing 112) |
| long-task-during-interaction | desktop /compare :: button "Reset bearing to north" | space: long task(s) [97,99,103,89,93] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "▶ Build up over time" | click: long task(s) [55,50,57] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "▶ Build up over time" | space: long task(s) [51,56,51,59,55] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Explore" | click: long task(s) [67,56,54] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Explore" | enter: long task(s) [57,60,56,59] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Explore" | space: long task(s) [56,93,51,57] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: slider "Reveal through July 3, about 8:00 PM" | click: long task(s) [50,52,50,51,60] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Zoom in" | click: long task(s) [66,50,50,57] ms (limit 50 ms) |
| slow-response | desktop /ground-remembers :: button "Zoom in" | enter: 111.6 ms from input to visible change (limit 100 ms; dom 52.2, paint 111.6, event timing 112) |
| long-task-during-interaction | desktop /ground-remembers :: button "Zoom in" | enter: long task(s) [54,53,54] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Zoom in" | space: long task(s) [59,59,53] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Zoom out" | click: long task(s) [53,66,58] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Zoom out" | enter: long task(s) [77,55,56,59,53,55,53] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Zoom out" | space: long task(s) [56,66,66] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Reset bearing to north" | click: long task(s) [57,60] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Reset bearing to north" | enter: long task(s) [63,53,59,55,58] ms (limit 50 ms) |
| long-task-during-interaction | desktop /ground-remembers :: button "Reset bearing to north" | space: long task(s) [55,59,56,65,54] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "🎖 NPS Auto Tour" | click: long task(s) [101,125,110] ms (limit 50 ms) |
| slow-response | desktop app main :: button "🎖 NPS Auto Tour" | enter: 178.2 ms from input to visible change (limit 100 ms; dom 4.6, paint 178.2, event timing 408) |
| long-task-during-interaction | desktop app main :: button "🎖 NPS Auto Tour" | enter: long task(s) [141,124,102,105,106] ms (limit 50 ms) ; animation frames: [{"at":-8,"d":60,"blocking":2,"beforeRender":28,"scripts":["MAIN#root.onclick 19ms index-69b0ea3c.js:mL@41279","FrameRequestCallback 21ms :@1059","FrameRequestCallback 6ms :@1059"]}] |
| slow-response | desktop app main :: button "🎖 NPS Auto Tour" | space: 159.9 ms from input to visible change (limit 100 ms; dom 4, paint 159.9, event timing 256) |
| long-task-during-interaction | desktop app main :: button "🎖 NPS Auto Tour" | space: long task(s) [110,113,92] ms (limit 50 ms) ; animation frames: [{"at":-10,"d":57,"blocking":0,"beforeRender":33,"scripts":["MAIN#root.onclick 12ms index-69b0ea3c.js:mL@41279","FrameRequestCallback 21ms index-69b0ea3c.js:@1986544"]}] |
| long-task-during-interaction | desktop app main :: button "🗺 Virtual Walkthrough" | click: long task(s) [57,87] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "🗺 Virtual Walkthrough" | enter: long task(s) [87,83] ms (limit 50 ms) ; animation frames: [{"at":55,"d":75,"blocking":6,"beforeRender":50,"scripts":["TimerHandler:setTimeout 31ms index-69b0ea3c.js:@2637731","Response.json.then 12ms index-69b0ea3c.js:@238318","FrameRequestCallback 13ms :@1059","FrameRequestCallback 7ms :@105 |
| long-task-during-interaction | desktop app main :: button "🗺 Virtual Walkthrough" | space: long task(s) [53,63,57] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Monuments" | click: 117.5 ms from input to visible change (limit 100 ms; dom 12.5, paint 117.5, event timing 136) |
| long-task-during-interaction | desktop app main :: button "Monuments" | click: long task(s) [92,84,94,90] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Monuments" | enter: long task(s) [90,93,79,78,81,69] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Monuments" | space: 106.3 ms from input to visible change (limit 100 ms; dom 2.7, paint 106.3, event timing 128) |
| long-task-during-interaction | desktop app main :: button "Monuments" | space: long task(s) [86,85,78,85,84] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Distance Tool" | click: long task(s) [82,79,72,73] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Distance Tool" | enter: long task(s) [82,74,74] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Distance Tool" | space: long task(s) [74,80,74] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Locations" | click: 112.3 ms from input to visible change (limit 100 ms; dom 5.8, paint 112.3, event timing 136) |
| long-task-during-interaction | desktop app main :: button "Locations" | click: long task(s) [93,86,96,106] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Locations" | enter: 121.6 ms from input to visible change (limit 100 ms; dom 5.2, paint 121.6, event timing 240) |
| long-task-during-interaction | desktop app main :: button "Locations" | enter: long task(s) [106,92,115,99,103,88] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Locations" | space: long task(s) [88,82,77,78,91] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Show what was changed" | click: 137.2 ms from input to visible change (limit 100 ms; dom 2.7, paint 137.2, event timing 152) |
| long-task-during-interaction | desktop app main :: button "Show what was changed" | click: long task(s) [116,73,90,119,112] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Show what was changed" | enter: long task(s) [92,72,69] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Show what was changed" | space: 113 ms from input to visible change (limit 100 ms; dom 0.5, paint 113, event timing 144) |
| long-task-during-interaction | desktop app main :: button "Show what was changed" | space: long task(s) [100,93,91,97,94] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Zoom in" | click: long task(s) [74,82,76,78,69] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Zoom in" | enter: long task(s) [85,66,76,80,62,58,58,91] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Zoom in" | space: 140.7 ms from input to visible change (limit 100 ms; dom 0.7, paint 140.7, event timing 144) |
| long-task-during-interaction | desktop app main :: button "Zoom in" | space: long task(s) [119,112,91,91,88] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Zoom out" | click: 116 ms from input to visible change (limit 100 ms; dom 2.3, paint 116, event timing 120) |
| long-task-during-interaction | desktop app main :: button "Zoom out" | click: long task(s) [99,76,134,101,67] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Zoom out" | enter: 132.7 ms from input to visible change (limit 100 ms; dom -0.9, paint 132.7, event timing 152) |
| long-task-during-interaction | desktop app main :: button "Zoom out" | enter: long task(s) [115,87,78,85,79] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Zoom out" | space: long task(s) [69,62,64,71,91,68,64] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Reset bearing to north" | click: long task(s) [77,99,82,77,78,91] ms (limit 50 ms) |
| long-task-during-interaction | desktop app main :: button "Reset bearing to north" | enter: long task(s) [69,94,82,72,93,70] ms (limit 50 ms) |
| slow-response | desktop app main :: button "Reset bearing to north" | space: 113.9 ms from input to visible change (limit 100 ms; dom 2.4, paint 113.9, event timing 136) |
| long-task-during-interaction | desktop app main :: button "Reset bearing to north" | space: long task(s) [95,79,76,76,78] ms (limit 50 ms) |
| input-request-failed | desktop app main | https://www.google.com/maps/embed/v1/streetview?key=AIzaSyC-1eIrd5upte74pAXTc3bXOWZtDwPxPF8&pano=NPoPaAZH82fn6rRlPiFK9w&heading=343&pitch=0&fov=90 net::ERR_TUNNEL_CONNECTION_FAILED |
| input-request-failed | desktop app main | https://www.google.com/maps/embed/v1/streetview?key=AIzaSyC-1eIrd5upte74pAXTc3bXOWZtDwPxPF8&pano=NPoPaAZH82fn6rRlPiFK9w&heading=343&pitch=0&fov=90 net::ERR_TUNNEL_CONNECTION_FAILED |
| input-request-failed | desktop app main | https://www.google.com/maps/embed/v1/streetview?key=AIzaSyC-1eIrd5upte74pAXTc3bXOWZtDwPxPF8&pano=NPoPaAZH82fn6rRlPiFK9w&heading=343&pitch=0&fov=90 net::ERR_TUNNEL_CONNECTION_FAILED |
| long-task-during-interaction | desktop /sandbox :: button "Load this moment into the sandbox" | click: long task(s) [56] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Zoom out" | space: long task(s) [50,59] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Reset bearing to north" | click: long task(s) [51] ms (limit 50 ms) |
| long-task-during-interaction | desktop /sandbox :: button "Reset bearing to north" | space: long task(s) [51] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: combobox "Vantage point:" | arrow: long task(s) [62,51,51] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: button "Zoom in" | click: long task(s) [53,60] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: button "Zoom in" | space: long task(s) [90,52] ms (limit 50 ms) ; animation frames: [{"at":284,"d":54,"blocking":0,"beforeRender":41,"scripts":["Response.arrayBuffer.then 10ms mapbox-gl.js:@24102","FrameRequestCallback 11ms mapbox-gl.js:@1762126"]}] |
| long-task-during-interaction | desktop /viewshed :: button "Reset bearing to north" | click: long task(s) [51,55] ms (limit 50 ms) |
| long-task-during-interaction | desktop /viewshed :: button "Reset bearing to north" | enter: long task(s) [51,55,56] ms (limit 50 ms) |
| input-console-error | desktop /watch-together | WebSocket connection to 'wss://0.peerjs.com/peerjs?key=peerjs&id=gtbg-wt-BKEWB&token=xaqdp8bvwsf&version=1.5.4' failed: Establishing a tunnel via proxy server failed. @ https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js:6 |
| ... | | 68 more in pass-2.json |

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
- external-link-not-activated @ desktop /embed :: link "Explore the full animated map →": https://gettysburginteractivemap.com/index.html?tick=28&vignette=V-002 (offline run)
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

Status: **RAN**. Defects: 96. Notes: 2.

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
   "n": 659,
   "p50": 16.7,
   "p95": 33.4,
   "p99": 33.4,
   "max": 50.1,
   "over50": 1,
   "over100": 0,
   "fps": 47,
   "longTasks": 0,
   "longTaskMax": 0
  },
  {
   "shell": "desktop",
   "speed": "4x",
   "tick0": 29,
   "tick1": 135,
   "n": 616,
   "p50": 16.7,
   "p95": 33.4,
   "p99": 50,
   "max": 50.1,
   "over50": 2,
   "over100": 0,
   "fps": 43.8,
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
   "max": 16.8,
   "over50": 0,
   "over100": 0,
   "fps": 60,
   "longTasks": 0,
   "longTaskMax": 0
  },
  {
   "shell": "phone",
   "speed": "4x",
   "tick0": 29,
   "tick1": 135,
   "n": 843,
   "p50": 16.7,
   "p95": 16.7,
   "p99": 16.8,
   "max": 16.8,
   "over50": 0,
   "over100": 0,
   "fps": 60,
   "longTasks": 0,
   "longTaskMax": 0
  }
 ],
 "inp": [
  {
   "shell": "desktop",
   "interactions": 30,
   "inp": 208
  },
  {
   "shell": "phone",
   "interactions": 10,
   "inp": 296
  }
 ],
 "soak": [
  {
   "shell": "desktop",
   "seconds": 600,
   "samples": 14,
   "startMB": 23.7,
   "endMB": 24,
   "growthPercent": 1.26,
   "maxHeartbeatMs": 27,
   "domNodes": [
    954,
    940
   ]
  }
 ]
}
```

Defects by code: vitals-load-console-warning x72, tbt x11, perf-app-console-warning x8, inp x2, frame-time-p95 x2, perf-app-request-failed x1

| code | where | detail |
|---|---|---|
| vitals-load-console-warning | desktop /camera | [.WebGL-0x1a340034e800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | desktop /camera | [.WebGL-0x1a340034e800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | desktop /camera | [.WebGL-0x1a340034e800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | desktop /camera | [.WebGL-0x1a340034e800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | desktop /cinematic-export | [.WebGL-0x1134022fce00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | desktop /cinematic-export | [.WebGL-0x1134022fce00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | desktop /cinematic-export | [.WebGL-0x1134022fce00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | desktop /cinematic-export | [.WebGL-0x1134022fce00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | desktop /compare | [.WebGL-0x211c00363a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | desktop /compare | [.WebGL-0x211c02556000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | desktop /compare | [.WebGL-0x211c00363a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | desktop /compare | [.WebGL-0x211c02556000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/compare |
| tbt | desktop /ground-remembers | TBT proxy 798 ms > 200 ms (7 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop /ground-remembers | [.WebGL-0x23a402585800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | desktop /ground-remembers | [.WebGL-0x23a402585800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | desktop /ground-remembers | [.WebGL-0x23a402585800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | desktop /ground-remembers | [.WebGL-0x23a402585800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | desktop /immersive | [.WebGL-0x3fdc02404c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | desktop /immersive | [.WebGL-0x3fdc02404c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | desktop /immersive | [.WebGL-0x3fdc02404c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | desktop /immersive | [.WebGL-0x3fdc02404c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/immersive |
| tbt | desktop / | TBT proxy 1225 ms > 200 ms (30 long tasks; cpu 1x) |
| vitals-load-console-warning | desktop / | [.WebGL-0x2ffc00f26c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | desktop / | [.WebGL-0x2ffc00f26c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | desktop / | [.WebGL-0x2ffc00f26c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | desktop / | [.WebGL-0x2ffc00f26c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | desktop /sandbox | [.WebGL-0x154402707600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | desktop /sandbox | [.WebGL-0x154402707600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | desktop /sandbox | [.WebGL-0x154402707600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | desktop /sandbox | [.WebGL-0x154402707600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | desktop /viewshed | [.WebGL-0x3d6400346600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | desktop /viewshed | [.WebGL-0x3d6400346600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | desktop /viewshed | [.WebGL-0x3d6400346600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | desktop /viewshed | [.WebGL-0x3d6400346600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | desktop /watch-together | [.WebGL-0x2efc02608e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | desktop /watch-together | [.WebGL-0x2efc02608e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | desktop /watch-together | [.WebGL-0x2efc02608e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | desktop /watch-together | [.WebGL-0x2efc02608e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/watch-together |
| tbt | phone /camera | TBT proxy 580 ms > 200 ms (10 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /camera | [.WebGL-0x1e6c02237200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | phone /camera | [.WebGL-0x1e6c02237200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | phone /camera | [.WebGL-0x1e6c02237200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| vitals-load-console-warning | phone /camera | [.WebGL-0x1e6c02237200]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/camera |
| tbt | phone /cinematic-export | TBT proxy 374 ms > 200 ms (8 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /cinematic-export | [.WebGL-0x22a402319a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | phone /cinematic-export | [.WebGL-0x22a402319a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | phone /cinematic-export | [.WebGL-0x22a402319a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/cinematic-export |
| vitals-load-console-warning | phone /cinematic-export | [.WebGL-0x22a402319a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/cinematic-export |
| tbt | phone /compare | TBT proxy 468 ms > 200 ms (9 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /compare | [.WebGL-0x1d1400373800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | phone /compare | [.WebGL-0x1d1402552c00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | phone /compare | [.WebGL-0x1d1400373800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/compare |
| vitals-load-console-warning | phone /compare | [.WebGL-0x1d1400373800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/compare |
| tbt | phone /ground-remembers | TBT proxy 1393 ms > 200 ms (11 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /ground-remembers | [.WebGL-0x25a4024d4000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | phone /ground-remembers | [.WebGL-0x25a4024d4000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | phone /ground-remembers | [.WebGL-0x25a4024d4000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ground-remembers |
| vitals-load-console-warning | phone /ground-remembers | [.WebGL-0x25a4024d4000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ground-remembers |
| tbt | phone /immersive | TBT proxy 320 ms > 200 ms (9 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /immersive | [.WebGL-0x1f6402598000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | phone /immersive | [.WebGL-0x1f6402598000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | phone /immersive | [.WebGL-0x1f6402598000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/immersive |
| vitals-load-console-warning | phone /immersive | [.WebGL-0x1f6402598000]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/immersive |
| tbt | phone / | TBT proxy 1035 ms > 200 ms (32 long tasks; cpu 4x) |
| vitals-load-console-warning | phone / | [.WebGL-0x540037d600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | phone / | [.WebGL-0x540037d600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | phone / | [.WebGL-0x540037d600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| vitals-load-console-warning | phone / | [.WebGL-0x540037d600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| tbt | phone /sandbox | TBT proxy 406 ms > 200 ms (8 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /sandbox | [.WebGL-0x115c02296600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | phone /sandbox | [.WebGL-0x115c02296600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | phone /sandbox | [.WebGL-0x115c02296600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/sandbox |
| vitals-load-console-warning | phone /sandbox | [.WebGL-0x115c02296600]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/sandbox |
| tbt | phone /viewshed | TBT proxy 629 ms > 200 ms (18 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /viewshed | [.WebGL-0x19c02549800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | phone /viewshed | [.WebGL-0x19c02549800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | phone /viewshed | [.WebGL-0x19c02549800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/viewshed |
| vitals-load-console-warning | phone /viewshed | [.WebGL-0x19c02549800]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/viewshed |
| tbt | phone /watch-together | TBT proxy 363 ms > 200 ms (7 long tasks; cpu 4x) |
| vitals-load-console-warning | phone /watch-together | [.WebGL-0x198c01aaec00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | phone /watch-together | [.WebGL-0x198c01aaec00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | phone /watch-together | [.WebGL-0x198c01aaec00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/watch-together |
| vitals-load-console-warning | phone /watch-together | [.WebGL-0x198c01aaec00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/watch-together |
| inp | desktop app | INP 208 ms > 200 ms over 30 real clicks |
| frame-time-p95 | desktop animation 1x | p95 frame 33.4 ms > 20 ms (p50 16.7, p99 33.4, max 50.1, 659 frames, 47 fps) |
| frame-time-p95 | desktop animation 4x | p95 frame 33.4 ms > 20 ms (p50 16.7, p99 50, max 50.1, 616 frames, 43.8 fps) |
| perf-app-console-warning | desktop | [.WebGL-0x38b400f21400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | desktop | [.WebGL-0x38b400f21400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | desktop | [.WebGL-0x38b400f21400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | desktop | [.WebGL-0x38b400f21400]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| perf-app-request-failed | desktop | https://www.google.com/maps/embed/v1/streetview?key=AIzaSyC-1eIrd5upte74pAXTc3bXOWZtDwPxPF8&pano=NPoPaAZH82fn6rRlPiFK9w&heading=343&pitch=0&fov=90 net::ERR_TUNNEL_CONNECTION_FAILED |
| inp | phone app | INP 296 ms > 200 ms over 10 real clicks |
| perf-app-console-warning | phone | [.WebGL-0x356400370a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | phone | [.WebGL-0x356400370a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | phone | [.WebGL-0x356400370a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| perf-app-console-warning | phone | [.WebGL-0x356400370a00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |

<details><summary>Notes (information, not defects)</summary>

- software-rendering @ desktop: WebGL renderer is "ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)": frame times are measured on SOFTWARE rendering, i.e. pessimistic compared with a phone/desktop GPU
- software-rendering @ phone: WebGL renderer is "ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)": frame times are measured on SOFTWARE rendering, i.e. pessimistic compared with a phone/desktop GPU

</details>

## Check 6: Accuracy (verify_release + test subset)

Status: **RAN**. Defects: 16. Notes: 2.

Commands:

- `/opt/node22/bin/node tools/t0/verify_release.mjs --train R1h --release-dir <scratch>/release-dir --port 8800 --json /tmp/claude-0/s/201895248362/scratchpad/run-full/pass-2-artifacts/verify_release.json` -> exit 0 in 0.5 s, load 1.23>1.21 (candidate bytes substituted for release/R1h/dist)
- `node tests/t0/r0.mjs --dist <candidate>` -> exit 0 in 44.8 s, load 1.21>0.94 (r0-acceptance: 12/13 passed, 1 skipped|r0-acceptance|12|13|1|)
- `node tests/t0/journeys-desktop.spec.mjs --dist <candidate>` -> exit 1 in 217.6 s, load 0.94>2.7 (journeys-desktop: 39/41 passed, 2 FAILED|journeys-desktop|39|41||2)
- `node tests/t0/deeplinks.spec.mjs --dist <candidate>` -> exit 0 in 188.1 s, load 2.7>7.19 (deeplinks: 12/12 passed|deeplinks|12|12||)
- `node tests/t0/desktop-fixes.spec.mjs --dist <candidate>` -> exit 1 in 0.5 s, load 7.19>7.19
- `node tests/t0/walkthrough-guard.spec.mjs --dist <candidate>` -> exit 1 in 144.1 s, load 7.19>4.53 (walkthrough-guard: 16/18 passed, 1 skipped, 1 FAILED|walkthrough-guard|16|18|1|1)
- `node tests/t0/copy.spec.mjs --dist <candidate>` -> exit 0 in 52.7 s, load 4.53>4.1 (copy-truthful-subset: 4/4 passed|copy-truthful-subset|4|4||)
- `node tests/t0/acc.spec.mjs --dist <candidate>` -> exit 0 in 8.0 s, load 4.1>3.92 (acc: 6/6 passed|acc|6|6||)
- `node tests/t0/headers.spec.mjs --dist <candidate> --no-browser` -> exit 0 in 11.3 s, load 3.92>3.93 (headers: 14/18 passed, 4 skipped|headers|14|18|4|)
- `node tests/t0/pages-maps.spec.mjs --dist <candidate>` -> exit 1 in 81.4 s, load 3.93>3.28 (T0-PG (map pages, og/manifest): 33/34 passed, 1 FAILED|T0-PG (map pages, og/manifest)|33|34||1)
- `node tests/t0/perf-fixes.spec.mjs --dist <candidate>` -> exit 0 in 43.0 s, load 3.28>4.07 (perf-fixes: 9/10 passed, 1 skipped|perf-fixes|9|10|1|)
- `node tests/t0/pages-core.spec.mjs --dist <candidate>` -> exit 1 in 319.5 s, load 4.07>2.69 (pages-core: 26/28 passed, 2 FAILED|pages-core|26|28||2)
- `node tools/data/manifest.mjs verify` -> exit 2 in 0.1 s, load 2.69>2.69
- `node tools/data/validate.mjs` -> exit 1 in 2.9 s, load 2.69>2.69
- `node tools/data/unit_registry.mjs --check` -> exit 1 in 0.2 s, load 2.69>2.69
- `node tools/data/facts.mjs --check` -> exit 1 in 2.7 s, load 2.69>2.79
- `node tools/data/rights_audit.mjs --check` -> exit 1 in 2.8 s, load 2.79>2.79
- `node --test tests/data/*.test.mjs` -> exit 1 in 75.3 s, load 2.79>4.44
- `node tools/time/build.mjs --check` -> exit 1 in 0.1 s, load 4.44>4.44
- `node tools/time/validate.mjs --check` -> exit 1 in 0.1 s, load 4.44>4.72
- `node tools/time/surfaces.mjs --check` -> exit 1 in 0.1 s, load 4.72>4.72
- `node --test tests/time/*.test.mjs` -> exit 1 in 6.1 s, load 4.72>4.58
- `node --test tests/historian/*.test.mjs` -> exit 1 in 2.2 s, load 4.58>4.58

Metrics:

```json
{
 "train": "R1h",
 "candidateEqualsBuiltDist": true,
 "subsetNote": "fast subset only; use --full for tools/t0/run_suites.mjs"
}
```

Defects by code: suite-failed x16

| code | where | detail |
|---|---|---|
| suite-failed | journeys-desktop | exit 1; journeys-desktop: 39/41 passed, 2 FAILED\|journeys-desktop\|39\|41\|\|2; FAIL  T0-J3        J3 pan by real mouse drag, wheel zoom, pinch zoom (CDP touch): camera changes each time (X4) \| FAIL  T0-KEY-08    after a real click and a real drag on the map the documented keys still drive the clo |
| suite-failed | desktop-fixes | exit 1; ; ...ock/oracle.mjs:29:48)     at loadOracle (file:///home/user/wt-browser/tests/t0/lib_clock.mjs:68:151)     at process.processTicksAndRejections (node:internal/process/task_queues:103:5)     at async file:///home/user/wt-browser/tests/t0/desktop-fixes.spec.mjs:60:28 {   errno: -2,   code:  |
| suite-failed | walkthrough-guard | exit 1; walkthrough-guard: 16/18 passed, 1 skipped, 1 FAILED\|walkthrough-guard\|16\|18\|1\|1; FAIL  T0-WG-12     one run with real Mapbox tiles and the REAL Google Street View embed: the first-party console stays clean (known third-party Google noise is listed, not ignored silently) |
| suite-failed | pages-maps | exit 1; T0-PG (map pages, og/manifest): 33/34 passed, 1 FAILED\|T0-PG (map pages, og/manifest)\|33\|34\|\|1; FAIL  PG-03b-camera-ui camera: the handlers bound inside the DOMContentLoaded callback work (Follow mode, Play advances the tick) |
| suite-failed | pages-core | exit 1; pages-core: 26/28 passed, 2 FAILED\|pages-core\|26\|28\|\|2; FAIL  T0-PGC-19    Watch Together: a stored tour with markup in a note or tick renders as text and runs nothing (stored XSS, pages-C-46) \| FAIL  T0-PGC-21    Watch Together: "Add stop" with an empty, non-numeric or out-of-range ti |
| suite-failed | data-check: tools/data/manifest.mjs verify | exit 2: no legacy-manifest.tsv  |
| suite-failed | data-check: tools/data/validate.mjs | exit 1: ...T002 T003 U001 WARNING: baseline expires 2027-01-31 (in 29 days) for 20 rules (R001 R002 R003 R004 R006 R007 R008 R009 R010 R011 S005 S007 S008 X001 X002 X003 X004 X005 X006 X007), 2571 violations still baselined: fix them, or renew with node tools/data/validate.mjs --renew RULE --until Y |
| suite-failed | data-check: tools/data/unit_registry.mjs --check | exit 1: 6 stale STALE data-src/build/unit_registry.json STALE data-src/build/id_crosswalk.json STALE data-src/build/id_collisions.json STALE data-src/build/candidates/vi_corps_brigades.json STALE data-src/build/unit_index.json STALE data-src/build/candidates/batteries_regiment_shape.json  |
| suite-failed | data-check: tools/data/facts.mjs --check | exit 1: ...t-browser/tools/data/facts.mjs:39:58     at ModuleJob.run (node:internal/modules/esm/module_job:343:25)     at process.processTicksAndRejections (node:internal/process/task_queues:103:5)     at async onImport.tracePromise.__proto__ (node:internal/modules/esm/loader:681:26)     at async as |
| suite-failed | data-check: tools/data/rights_audit.mjs --check | exit 1: ...owser/tools/data/rights_audit.mjs:253:13     at ModuleJob.run (node:internal/modules/esm/module_job:343:25)     at process.processTicksAndRejections (node:internal/process/task_queues:103:5)     at async onImport.tracePromise.__proto__ (node:internal/modules/esm/loader:681:26)     at asyn |
| suite-failed | data-test: --test tests/data/*.test.mjs | exit 1: ...internal/process/task_queues:103:5)     async Test.run (node:internal/test_runner/test:1054:7)     async Test.processPendingSubtests (node:internal/test_runner/test:744:7)   ... # Subtest: VQ-14 (guard) two edits to the same value are refused as overlapping ok 196 - VQ-14 (guard) two edit |
| suite-failed | time-check: tools/time/build.mjs --check | exit 1: ...:989:11)     at #cachedDefaultResolve (node:internal/modules/esm/loader:747:20)     at ModuleLoader.resolve (node:internal/modules/esm/loader:724:38)     at ModuleLoader.getModuleJobForImport (node:internal/modules/esm/loader:320:38)     at ModuleJob._link (node:internal/modules/esm/modul |
| suite-failed | time-check: tools/time/validate.mjs --check | exit 1: ...:989:11)     at #cachedDefaultResolve (node:internal/modules/esm/loader:747:20)     at ModuleLoader.resolve (node:internal/modules/esm/loader:724:38)     at ModuleLoader.getModuleJobForImport (node:internal/modules/esm/loader:320:38)     at ModuleJob._link (node:internal/modules/esm/modul |
| suite-failed | time-check: tools/time/surfaces.mjs --check | exit 1: ...:989:11)     at #cachedDefaultResolve (node:internal/modules/esm/loader:747:20)     at ModuleLoader.resolve (node:internal/modules/esm/loader:724:38)     at ModuleLoader.getModuleJobForImport (node:internal/modules/esm/loader:320:38)     at ModuleJob._link (node:internal/modules/esm/modul |
| suite-failed | time-test: --test tests/time/*.test.mjs | exit 1: ...src/lib/time/index.js' # } # Node.js v22.24.0 # Subtest: tests/time/verify-time-module.test.mjs not ok 26 - tests/time/verify-time-module.test.mjs   ---   duration_ms: 112.473856   type: 'test'   location: '/home/user/wt-browser/tests/time/verify-time-module.test.mjs:1:1'   failureType: ' |
| suite-failed | historian-test: --test tests/historian/*.test.mjs | exit 1: ... of the page it starts on ("610 N. C., Both officers and men behaved...") ok 66 - VI-TX-5 a passage does not begin with the page number and running head of the page it starts on ("610 N. C., Both officers and men behaved...") # SKIP SKIPPED LOUDLY: historian-src/raw/or27 is not built here |

<details><summary>Notes (information, not defects)</summary>

- subset @ -: ran 16 suites; NOT in the subset: a11y.spec; pages-fixes.spec; mobile-matrix.spec / mobile-fixes.spec; red-first proofs and build self-tests (see accuracy_subset.json for why)
- claims @ -: Passing these suites shows the machinery is consistent with its own expectations; it does not prove the historical anchors are correct (that needs the named reviewer).

</details>

## Check 7: Visual QA at six widths

Status: **RAN**. Defects: 18. Notes: 125.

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

Defects by code: visual-load-console-warning x12, small-tap-target x6

| code | where | detail |
|---|---|---|
| visual-load-console-warning | /camera @360px | [.WebGL-0x3cf402559e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| visual-load-console-warning | /camera @360px | [.WebGL-0x3cf402559e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| visual-load-console-warning | /camera @360px | [.WebGL-0x3cf402559e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/camera |
| visual-load-console-warning | /camera @360px | [.WebGL-0x3cf402559e00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/camera |
| visual-load-console-warning | /ground-remembers @390px | [.WebGL-0x3cf4015b7e00] GL_INVALID_VALUE: glTexStorage2D: One or more image dimensions are not positive. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @390px | [.WebGL-0x3cf4015b7e00] GL_INVALID_FRAMEBUFFER_OPERATION: glClear: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @390px | [.WebGL-0x3cf4015b7e00] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| visual-load-console-warning | /ground-remembers @390px | [.WebGL-0x3cf4015b7e00] GL_INVALID_FRAMEBUFFER_OPERATION: glDrawElements: Framebuffer is incomplete: Attachment has zero size. @ http://127.0.0.1:8700/ground-remembers |
| small-tap-target | / @1440px | a.gtb63-link "Sources and licences" is 121x16px (minimum 24) |
| small-tap-target | / @1440px | input "Battle time" is 1408x4px (minimum 24) |
| small-tap-target | / @1920px | a.gtb63-link "Sources and licences" is 121x16px (minimum 24) |
| small-tap-target | / @1920px | input "Battle time" is 1888x4px (minimum 24) |
| visual-load-console-warning | / (first visit, onboarding modal) @360px | [.WebGL-0x13a40036ec00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| visual-load-console-warning | / (first visit, onboarding modal) @360px | [.WebGL-0x13a40036ec00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| visual-load-console-warning | / (first visit, onboarding modal) @360px | [.WebGL-0x13a40036ec00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels @ http://127.0.0.1:8700/ |
| visual-load-console-warning | / (first visit, onboarding modal) @360px | [.WebGL-0x13a40036ec00]GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels (this message will no longer repeat) @ http://127.0.0.1:8700/ |
| small-tap-target | / (first visit, onboarding modal) @1440px | a.gtb63-link "Sources and licences" is 121x16px (minimum 24) |
| small-tap-target | / (first visit, onboarding modal) @1440px | input "Battle time" is 1408x4px (minimum 24) |

<details><summary>Notes (information, not defects)</summary>

- third-party-small-target @ /camera @360px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
- third-party-small-target @ /camera @390px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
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
- axe-contrast-incomplete @ /compare @768px: 16 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /compare @1024px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23, button.mapboxg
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
- axe-contrast-incomplete @ /ground-remembers @1024px: 3 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /ground-remembers @1440px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /ground-remembers @1440px: CLS 0.0035
- axe-contrast-incomplete @ /ground-remembers @1440px: 3 node(s) axe could not decide (background image/gradient/overlap)
- third-party-small-target @ /ground-remembers @1920px: 4 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- layout-shift-below-limit @ /ground-remembers @1920px: CLS 0.0022
- axe-contrast-incomplete @ /ground-remembers @1920px: 3 node(s) axe could not decide (background image/gradient/overlap)
- layout-shift-below-limit @ /historian @1440px: CLS 0.005
- layout-shift-below-limit @ /historian @1920px: CLS 0.003
- third-party-small-target @ /immersive @360px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
- third-party-small-target @ /immersive @390px: 2 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): button.mapboxgl-ctrl-attrib-button 24x24, a.mapboxgl-ctrl-logo 88x23
- third-party-small-target @ /immersive @768px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15
- third-party-small-target @ /immersive @1024px: 5 Mapbox attribution/logo target(s) under the minimum (Mapbox attribution/logo markup: required by Mapbox's terms but styled by the site CSS; reported as a note, NOT counted. Owner decision: enlarge them or accept): a 60x15, a 104x15, a.mapbox-improve-map 101x15

</details>

## Check 8: Copy audit

Status: **RAN**. Defects: 0. Notes: 3.

Commands:

- `node tools/accept/copy_audit.mjs gettysburg-R1h-69b0ea3c-copyfix-PRODUCTION.zip (in-process)` -> exit null in 2.1 s, load 4.93>6.86 (whitelist: 0 entries)

Metrics:

```json
{
 "scanned": {
  "files": 2013,
  "bytes": 44572517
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

Raw outputs: the machine-readable `raw` sections of the JSON file of this pass, and the files in `pass-2-artifacts/` (screenshots, diffs, tool output).
