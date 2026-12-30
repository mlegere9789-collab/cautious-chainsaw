# cs-1c-pickett: Confederate First Corps: Pickett's division (Garnett, Kemper, Armistead, Dearing): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py cs-1c-pickett` exits 0 with 4 records (unit 4); tiers: documented 4.
The checker's `--complete` list for the group: 16 of 16 units and 92 of 96 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-cs-1c-pickett-0001` `cs-1c-pickett-dearing-fauquier` (documented): The organization table prints the Fauquier (Virginia) Artillery, Capt. Stribling, in the list of batteries under Maj. James Dearing's artillery of Pickett's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-pickett-0002` `cs-1c-pickett-dearing-hampden` (documented): The organization table prints the Hampden (Virginia) Artillery in the list of batteries under Maj. James Dearing's artillery of Pickett's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-pickett-0003` `cs-1c-pickett-dearing-richmondfayette` (documented): The organization table prints the Richmond Fayette Artillery, Capt. Macon, in the list of batteries under Maj. James Dearing's artillery of Pickett's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-pickett-0004` `cs-1c-pickett-dearing-blount` (documented): The organization table prints the Virginia Battery, Capt. Blount, in the list of batteries under Maj. James Dearing's artillery of Pickett's division; the roster holds that formation as one unit and has no unit of this battery.

## 3. What the roster merge took from this file

Confirmed by the unit records above and **held back** (kit-links.json `deferred`): `cs-1c-pickett-dearing-blount`, `cs-1c-pickett-dearing-fauquier`, `cs-1c-pickett-dearing-hampden`, `cs-1c-pickett-dearing-richmondfayette`. Reason: the gun lane's data is keyed by the battalion as a leaf unit (data/gun-fire-record.json windows, battery-guns.json counts, the cannonade and gun-detachment scenes: cannonade-play, gun-detachment, guns-by-date and guns-inferred fail and gate Q14 moves from FAIL 13 to 43 when its batteries stand under it); the Q14 gun files are that lane's: merge when the windows and counts are keyed by the batteries.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

