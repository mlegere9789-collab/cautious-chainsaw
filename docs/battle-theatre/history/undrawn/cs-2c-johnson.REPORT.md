# cs-2c-johnson: Confederate Second Corps: Johnson's division (Steuart, Stonewall, Nicholls/Williams, J. M. Jones, Latimer): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py cs-2c-johnson` exits 0 with 4 records (unit 4); tiers: documented 4.
The checker's `--complete` list for the group: 23 of 23 units and 133 of 137 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-cs-2c-johnson-0001` `cs-2c-johnson-andrews-1mdbattery` (documented): The organization table prints the 1st Maryland Battery, Capt. Dement, in the list of batteries under the artillery of Johnson's division (Maj. J. W. Latimer, Capt. C. I. Raine); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-johnson-0002` `cs-2c-johnson-andrews-alleghany` (documented): The organization table prints the Alleghany (Virginia) Artillery, Capt. Carpenter, in the list of batteries under the artillery of Johnson's division (Maj. J. W. Latimer, Capt. C. I. Raine); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-johnson-0003` `cs-2c-johnson-andrews-chesapeake` (documented): The organization table prints the Chesapeake (Maryland) Artillery, Capt. Brown, in the list of batteries under the artillery of Johnson's division (Maj. J. W. Latimer, Capt. C. I. Raine); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-johnson-0004` `cs-2c-johnson-andrews-lee` (documented): The organization table prints the Lee (Virginia) Battery in the list of batteries under the artillery of Johnson's division (Maj. J. W. Latimer, Capt. C. I. Raine); the roster holds that formation as one unit and has no unit of this battery.

## 3. What the roster merge took from this file

Confirmed by the unit records above and **held back** (kit-links.json `deferred`): `cs-2c-johnson-andrews-1mdbattery`, `cs-2c-johnson-andrews-alleghany`, `cs-2c-johnson-andrews-chesapeake`, `cs-2c-johnson-andrews-lee`. Reason: the gun lane's data is keyed by the battalion as a leaf unit (data/gun-fire-record.json windows, battery-guns.json counts, the cannonade and gun-detachment scenes: cannonade-play, gun-detachment, guns-by-date and guns-inferred fail and gate Q14 moves from FAIL 13 to 43 when its batteries stand under it); the Q14 gun files are that lane's: merge when the windows and counts are keyed by the batteries.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

