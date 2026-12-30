# us-11c: Union XI Corps: corps entry, Barlow/Ames', von Steinwehr's and Schurz's divisions and the artillery brigade (Osborn): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py us-11c` exits 0 with 2 records (unit 2); tiers: documented 2.
The checker's `--complete` list for the group: 31 of 31 units and 136 of 138 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-us-11c-0001` `us-11c-hq-1incav-i-k` (documented, OCR uncertain): The organization table prints the 1st Indiana Cavalry (the OCR prints Cavaby), Companies I and K, Capt. Abram Sharra, under "General Headquarters" of the Eleventh Army Corps.
- `U-us-11c-0002` `us-11c-hq-8ny-co` (documented): The organization table prints one company of the 8th New York Infantry, Lieut. Hermann Foerster, under "General Headquarters" of the Eleventh Army Corps.

## 3. What the roster merge took from this file

Confirmed by the unit records above and not merged: `us-11c-hq-1incav-i-k`, `us-11c-hq-8ny-co`. The verified table (built from the kit evidence plan) holds no row of its own for them (the Signal Corps stands in it as a support-class row and the two Richmond Howitzers as one record: classes that Q01.2 judges separately), so a roster unit for them would stand in the layer without a table row.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

