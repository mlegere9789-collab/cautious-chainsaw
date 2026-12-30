# EG-GROUND-EXTEND-1: The loaded ground extended 2.86 km east and 2.84 km north: heights continued from the edge, not measured; part of the aerial filled

| Field | Content |
|---|---|
| ID | EG-GROUND-EXTEND-1 |
| Requirement IDs | R04, R10, R16 |
| Category | evidence missing (reconstructed) |
| Description | The ground of the Battle Theatre (render/prototype/data: height.bin, aerial.jpg, terrain.json) ended at lng -77.2 and lat 39.838. The East Cavalry Field and the label of Krzyzanowski lay outside it, so 35 units (Q06.3) had a road and no place the ground could hold. The ground is now 2,249 x 2,249 samples (9,021 x 8,967 m): 713 columns east (to lng -77.16652) and 713 rows north (to lat 39.86354) were added; the west and south edges, the sample spacing, hmin and hmax and every old sample are unchanged (sha256 in terrain.json). |
| Why literal 100% is not possible or blocked | The USGS 3DEP elevation of the strips is not held in the repository and no network is used, so the strips carry no measured height: each strip sample is the height of the nearest sample of the old edge (the value the loader's clamp already gave outside the ground), a flat continuation. The NAIP 2022 z15 tiles of docs/pitch/anim2/basemap hold 90 percent of the new box (92 of 110 tiles); the 18 missing tiles (the north-east corner and the south-east strip) are filled from the nearest held pixel and blurred. The ground stays the modern landscape (2022 aerial, modern bare earth), not 1863; nothing is derived from a modern rebuilt wall or profile. The east edge cannot go farther than the road data of the repository (lng -77.166, the basemap clip): a road that does not cross the edge would break Q06.5. |
| Evidence searched | register/search_logs/EG-GROUND-EXTEND-1.json: the committed terrain.json and height.bin (hash), the DEM cache (tmp/look-dev/basemap/cache/dem) absent, the 3DEP fetch tool docs/pitch/anim2/basemap/tools/fetch-dem.py (a network step, not run), the NAIP tile manifest (docs/pitch/anim2/basemap/assets/manifest.json: 92 of the 110 z15 tiles of the box held), the extent of every road line of the gazetteer. |
| Autonomous substitute applied | Edge-continued heights (plausible-procedural, flat out from the old edge), the held NAIP tiles, a blurred nearest-pixel fill for the missing tiles (10.0 percent of the new box); the product's ground note says so (app/src/config.mjs GROUND_NOTE); terrain.json carries an `extension` block and a procedural statement. |
| Strongest evidence-based reconstruction | Fetch the 3DEP DEM blocks of the strips (fetch-dem.py, owner's machine or a session with network), fetch the missing NAIP tiles, run build-terrain.py with the extended box (lng -77.272 to -77.1665, lat 39.783 to 39.8635, N 2249): measured heights and a complete aerial replace the continuation and the fill; no loader or data file changes. |
| Confidence tier | plausible-procedural |
| Competing values | none: the strips hold no measured height, so no value competes |
| Product marking | The ground note of the product names the strips, the flat heights and the filled aerial corner; the Q03 ground-disclosure item stays FAIL (a disclosure is not a pass: the whole ground is modern). |
| Visual and audio impact | Q06.3 default 34 FAIL to 4; Q01.5 6 to 4 (with EG-RECON-ARRIVALS-2-08); the render bounds, the camera limits and every x/z origin move with the box centre (all data are stored as lng/lat); the terrain files grow from 4.7 to 10.1 MB and the aerial from 1.1 to 2.2 MB. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none (reversible: git revert the commit; the old files are in history and the old samples are a sub-grid of the new). |
| Agent recommendation | Fetch the DEM blocks and NAIP tiles and rebuild; until then the cavalry on the east strip stands on a flat plain. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
