# Q05.5 convoy ceiling (DEC-Q055-SEARCH-1): staged, NOT applied

| file | what |
|---|---|
| `convoy-sources.json` | Gibbon, The Artillerist's Manual (1860), p. 393: carriages in a convoy march usually at about 2 1/2 miles an hour (1.1176 m/s); the most rapid rate of a well-harnessed convoy, at a slow trot, is 5 miles an hour (2.2352 m/s), for half the marching distances. Read on the scan (leaf 420). Tier documented for a convoy on the march; not a rate for a battery in action. Also the four books that print the horse speeds. |
| `q05_speed_convoy.patch` | `git apply -p1` from the repository root onto `tools/bt/gates/q05_speed.py`. Reads `app/data/anim3d/convoy-sources.json` if it exists (inert otherwise); bounds the wagon-forge class only, once an open complete entry with a dated log is mapped in `Q05_5_ENTRIES`. `git apply --check` clean, compiles; not run against the product and no test written. |

Adoption (needs the gate-side go-ahead): copy `convoy-sources.json` to `docs/battle-theatre/app/data/anim3d/`, apply the patch, map `EG-Q055-WAGON-FORGE` in `Q05_5_ENTRIES['wagon-forge']`, re-run `python3 tools/bt/gates/q05_speed.py --scenarios default` and diff the items. Expected: wagon-forge FAIL (measured 2.508 m/s above 2.2352 m/s). The horse-range patch of `../q055-judge/` is a different and independent proposal (a loosening); the two can be applied together.
