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

Merged into the order-of-battle tree by `tools/bt/roster_merge.py` and `tools/bt/build_arrivals.py` (kit-links.json): `cs-2c-johnson-andrews-1mdbattery` (kit record CS.ART.1st_Md), `cs-2c-johnson-andrews-alleghany` (kit record CS.ART.Alleghany), `cs-2c-johnson-andrews-chesapeake` (kit record CS.ART.Chesapeake), `cs-2c-johnson-andrews-lee` (kit record CS.ART.Lee).

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

