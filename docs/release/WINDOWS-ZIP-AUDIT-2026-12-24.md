# Windows and drag-and-drop zip audit, 2026-12-24

Scope: the two zips the owner publishes by drag and drop, packed from the current tree on a Linux cloud machine (4 vCPU) into throw-away folders under `tmp/winzip-audit/` of the main checkout (git-ignored). Nothing was written to `deliver/`, nothing was published or deployed.
Tool: `tools/release/windows_zip_audit.py` (test: `tests/release/test_windows_zip_audit.py`, 53 cases; `tests/bt-pack/portable.test.mjs`, 5 cases; `tools/ship/pack_zip.selftest.py` case 11). The tool reads each zip from its raw central directory, so flags and encodings are the real ones and not a library's reading of them.

## What was packed

| Product | How it is packed | Packed here | Result file |
|---|---|---|---|
| Main site, production | `python3 tools/t0/build.py --train R1h` (release id 52cec836, gate OK, tree `3a52f095...`) with the tile pyramid staged by `tools/t0/base1863/stage_assets.py`, then `tools/ship/pack_zip.py` | 2013 files, 44,572,425 bytes, zip 39,744,054 bytes, sha256 `577ac341...93eb` | PASS on every rule except the immutable-path comparison (below) |
| Main site, staging (noindex) | same, `--staging` | zip 39,744,069 bytes, sha256 `22f23bb5...609d`; differs from production in `_headers` only | PASS (0 errors) |
| Battle Theatre staging | `node tools/bt/pack_theatre.mjs` (its own zip writer `makeZip`) | 285 files, 8,857,682 bytes, version c07a6e56, sha256 `4106ed5d...f3e8` | PASS (0 errors) |

R1h is the latest registered train (`tools/t0/trains.json`). `release/` does not exist in this checkout and the pyramid (`tools/t0/overlay/R1d/tiles1863/`, git-ignored) did not either, so it was staged here (`pip install opencv-python-headless pyproj shapely`, 2 min 20 s) and linked as `tiles1863/v1-65d491b8/` exactly as the R1g hand-over did (docs/accept/R1G-STATUS.md, 2026-11-04 20:35). These tiles are Linux-encoded stand-ins, not the owner's Windows tiles. Packing twice gave the same sha256 each time (site production, site staging and the theatre zip).

## What was checked and the result

| Check | Site production and staging | Battle Theatre | Tracked tree (`git ls-files`, 26,698 files) |
|---|---|---|---|
| Reserved device names (CON PRN AUX NUL COM1-9 LPT1-9, with or without extension, also with spaces before the dot; COM0, LPT0, CONIN$, CONOUT$, superscripts as WARN) | none | none | none |
| Trailing dot or space; `< > : " \| ? * \` and control characters | none | none | none |
| Names that differ only by case, Unicode normalisation or a trailing dot; a name that is both file and folder | none | none | none |
| Path length over 240 UTF-16 units | longest 48 | longest 41 | longest 145 (a `docs/battle-theatre/GOVERNANCE/horde/ws-medical/proposed-register/*.md` name; leaves 114 characters for the folder a clone is placed in) |
| Depth | deepest 6 (limit 32) | 5 | 12 |
| Entry names: non-ASCII without the UTF-8 flag, invalid UTF-8 | all 2013 names are ASCII, so no flag is needed; none missing | 285 names all ASCII, UTF-8 flag set on all 285 | n/a |
| Duplicate entries, directory entries, symlinks, special files, encryption | none; the packer writes only regular files (mode 0o100644, create-system Unix) | none (mode 0o100644, create-system 0) | n/a |
| Compression methods | deflate only | stored and deflate | n/a |
| zip64 used or needed | no, no (39.7 MB, 2013 entries) | no, no | n/a |
| Files over 100 MB | none; largest `user-guide.pdf` 5,124,513 bytes | none; largest `render/prototype/data/height.bin` 4,718,592 bytes | n/a |
| Bad CRC, local header against central directory, zip comment, entry comments | all consistent, all empty | same | n/a |
| `index.html` at the zip root, no wrapper folder | yes | yes | n/a |
| Extra fields (timestamps, unix owner) | none | none | n/a |
| Byte-order marks | none in 119 text files | none in 283 text files | n/a |
| CRLF and mixed line endings | 13 files are CRLF and 1 is mixed (`assets/index-f3d1b263.css`, 51 CRLF and 45 LF); every one of the 2013 files matches the digest recorded for it (`manifest.json`, `_ops/asset-manifest.json`, the pack's own `.files.tsv`), so the pack holds exactly the bytes that were built: INFO | 76 CRLF and 5 mixed `.mjs`/`.json`; all 284 files that `MANIFEST.json` lists match their digest: INFO | n/a |
| Digests read by hash | 2013 checked, 0 bad | 284 checked, 0 bad | n/a |
| Immutable path `tiles1863/v1-65d491b8/` | **see the failure below** | not in this zip | n/a |
| Copy audit, `python3 -I tools/bt/copy_audit.py --pack` | n/a | **0 blocking hits** (285 files, 233 allowed); the same on the packed zip (`--zip`) | n/a |
| Copy audit of the site zip (`node tools/accept/copy_audit.mjs`) | 0 blocking, 3 informational (`_ops/` files), zip comment empty | n/a | n/a |
| Copy audit of the metadata (zip comment, entry comments, extra fields, entry names, zip file name) | clean | clean | n/a |

Why CRLF is not a defect here: `.gitattributes` says `* -text`, so no git setting on the owner's Windows machine (autocrlf included) converts a byte, and the CRLF files are the byte-exact files of the downloaded production deploy (`baseline/dist`) plus patches. The only way to break a recorded digest is an editor or a text-mode copy that rewrites those files after the build; the tool reports the digest mismatch if that ever happens (test `test_digest_of_a_text_file_is_checked...`). The Battle Theatre shell reads data by the sha256 of the parsed, key-sorted JSON (`app/src/ext/site-places.mjs`), which line endings do not change.

Live-site facts (two plain GETs, generic client name, one second apart, 2026-12-23 21:47 UTC): `https://gettysburginteractivemap.com/tiles1863/v1-65d491b8/index.json` and `/version.json` both answer 404. No R0-or-later release, and no file under the immutable path, is served today.

## What failed

1. **Immutable path, by comparison with earlier packs (ERROR in the tool; not fixable in the repo).** Against the R1d, R1e and R1f packs (`deliver/*.files.tsv`), the R1h pack has the same 1885 paths under `/tiles1863/v1-65d491b8/` but only 96 are byte-identical; **1789 files differ** (added 0, removed 0). Against the R1g pack all 1885 are identical (R1g and R1h were both staged on this machine). Cause: the pyramid in this checkout is the Linux stand-in (different WebP encoder), already logged on 2026-11-04. The path is declared immutable in `_headers` (`/tiles1863/*: max-age=31536000, immutable`), so a browser that cached a tile from an R1d-R1f zip would keep it for a year. Evidence that this has not happened: the path is a 404 on the live site today. Not published means not harmed; nothing is lost if the owner builds the final zip once. **What the owner must do:** build the zip that goes live on the Windows machine with the owner's own staged pyramid, and run `python tools/release/windows_zip_audit.py --zip <zip> --reference deliver/gettysburg-R1f-5f898a66-PRODUCTION.zip.files.tsv --immutable-severity WARN` (the earlier packs were never published, so a difference is then a note, not an error); but never ship two different pyramids under this name once any of them is live. Companion finding (WARN `I-NAMEVERSION`): `index.json` inside the directory says version `v1-22e20fb7` (the real hash of these files; the tool recomputed it with the stager's rule and it matches) while the directory is named `v1-65d491b8`, the name baked into the BASE1863 patch. The same cause; it also makes `HDR-11` and `T0-B63-11` red on Linux.
2. The four reds of `node --test tests/bt-pack/pack.test.mjs` (9 left-out files, 12 file-like literals, 13 load census, 58 roster names) are identical before and after this change (run against the committed `pack_theatre.mjs` with the real tree: 61 pass, 4 fail both times). They are not Windows problems. The census names `app/data/fx3d/TIERS.json` and `GAPS.json`, which `app/src/ui/scene-marks.mjs:12` asks for and the build leaves out on purpose (EXCLUDE): a 404 in the shell that someone should look at. Reported, not touched.

## What was fixed (defects in the repo's own packers)

1. `tools/ship/pack_zip.py` (the site zip) checked only for a backslash, `..` and a leading slash. It would have packed a file named `aux.js`, `x.` or `a:b.json`, two names that differ only by case, a path over 240 characters, a file over 100 MB, or a symbolic link (the pack read through the link and shipped the target's bytes under the link's name). New `check_portable()` runs the audit's name rules before anything is written and refuses with exit 1; `collect()` refuses symlinks. Self-test case 11 packs six unsafe names and a symlink and requires a refusal each time (12 of 12 cases pass; the real R1h pack is byte-identical before and after: sha256 `577ac341...`).
2. `tools/bt/pack_theatre.mjs` (the Battle Theatre zip) had no name check at all. New `portableNameProblems()` (same rules, JavaScript) stops the pack with an error naming the first file; `tests/bt-pack/portable.test.mjs` (5 cases). The theatre zip is byte-identical before and after (sha256 `4106ed5d...`).
3. `tools/release/windows_zip_audit.py` is the audit itself (this report's numbers come from it) and `tests/release/test_windows_zip_audit.py` proves each rule can fail (positive and negative case per rule, raw hand-made zips where a library would hide the defect).

## What was not checked, and why

- Extraction by real Explorer, Expand-Archive or 7-Zip on Windows, and a real drag-and-drop upload: not possible here. Every rule above is read from the zip's bytes and the documented Windows naming rules; no Netlify limit is quoted, the thresholds (240 characters, depth 32, 100 MB decimal) are the thresholds of this task.
- The Windows-encoded pyramid: not in the repository, so the immutable-path result on the owner's final zip is unknown until the owner runs the command above.
- `release/R1h/dist` was built from the committed tree plus the staged stand-in tiles; the real train build on Windows was not repeated.

## How to run it

```
python3 -I tools/release/windows_zip_audit.py --zip <site.zip> --build-manifest release/<train>/manifest.json --reference deliver/<earlier>.files.tsv --dist release/<train>/dist --copy-audit
python3 -I tools/release/windows_zip_audit.py --zip <gettysburg-BT-staging-*.zip> --copy-audit --copy-audit-pack --tree
python3 -m pytest tests/release/test_windows_zip_audit.py
```
Exit 0 means no ERROR; 1 at least one; 2 a usage error. `--json` writes every finding.

## Update, 2026-12-24 (later)

Failure 1 (immutable path) and its companion finding are closed by DEC-TILES-ADOPT-1 (`docs/release/TILES-ADOPT-2026-12-24.md`): the R1h pack ships the rebuilt pyramid under its own content-hash name `tiles1863/v1-22e20fb7/`, the packer and this audit now refuse a pyramid directory whose name is not the hash of its files, and the audit of the rebuilt packs passes with 0 errors. The R1h pack described above (release id 52cec836) is superseded by release id 69b0ea3c.
