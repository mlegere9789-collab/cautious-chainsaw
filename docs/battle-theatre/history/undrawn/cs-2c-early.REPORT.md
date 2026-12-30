# cs-2c-early: Confederate Second Corps: corps entry, Early's division (Hays, Smith, Hoke/Avery, Gordon, Jones' battalion, 35th Virginia Cavalry Battalion): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py cs-2c-early` exits 0 with 5 records (unit 5); tiers: documented 5.
The checker's `--complete` list for the group: 19 of 19 units and 62 of 67 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-cs-2c-early-0001` `cs-2c-escort-randolph` (documented): The organization table prints Randolph's Company Virginia Cavalry, Capt. William F. Randolph, as the "Escort" of the Second Army Corps, before the division of Early.
- `U-cs-2c-early-0002` `cs-2c-early-jones-charlottesville` (documented): The organization table prints the Charlottesville (Virginia) Artillery, Capt. Carrington, in the list of batteries under Lieut. Col. H. P. Jones's artillery of Early's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-early-0003` `cs-2c-early-jones-courtney` (documented): The organization table prints the Courtney (Virginia) Artillery, Capt. Tanner, in the list of batteries under Lieut. Col. H. P. Jones's artillery of Early's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-early-0004` `cs-2c-early-jones-louisianaguard` (documented, OCR uncertain): The organization table prints the Louisiana Guard Artillery, Capt. Green, in the list of batteries under Lieut. Col. H. P. Jones's artillery of Early's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-early-0005` `cs-2c-early-jones-staunton` (documented): The organization table prints the Staunton (Virginia) Artillery, Capt. Garber, in the list of batteries under Lieut. Col. H. P. Jones's artillery of Early's division; the roster holds that formation as one unit and has no unit of this battery.

## 3. What the roster merge took from this file

Confirmed by the unit records above and **held back** (kit-links.json `deferred`): `cs-2c-early-jones-charlottesville`, `cs-2c-early-jones-courtney`, `cs-2c-early-jones-louisianaguard`, `cs-2c-early-jones-staunton`. Reason: placement.json holds a road conflict (CF-ROAD-2C-RESERVE or CF-ROAD-2C-JONES) on the battalion as a leaf unit, and the loader refuses a conflict on a unit that has children; the road data is the arrivals lane's: merge when the conflict names the batteries.
Confirmed by the unit records above and not merged: `cs-2c-escort-randolph`. The verified table (built from the kit evidence plan) holds no row of its own for them (the Signal Corps stands in it as a support-class row and the two Richmond Howitzers as one record: classes that Q01.2 judges separately), so a roster unit for them would stand in the layer without a table row.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

