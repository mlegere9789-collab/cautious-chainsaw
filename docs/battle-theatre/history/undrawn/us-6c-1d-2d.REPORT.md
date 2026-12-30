# us-6c-1d-2d: Union VI Corps: corps entry, Wright's division (Torbert, Bartlett/Upton, Russell) and Howe's division (Grant, Neill): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py us-6c-1d-2d` exits 0 with 4 records (unit 4); tiers: documented 4.
The checker's `--complete` list for the group: 23 of 23 units and 114 of 118 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-us-6c-1d-2d-0001` `us-6c-hq-1njcav-l` (documented, OCR uncertain): The organization table prints the 1st New Jersey Cavalry, Company L, under "General Headquarters" of the Sixth Army Corps, bracketed with the 1st Pennsylvania Cavalry, Company H, under Capt. William S. Craft.
- `U-us-6c-1d-2d-0002` `us-6c-hq-1pacav-h` (documented, OCR uncertain): The organization table prints the 1st Pennsylvania Cavalry, Company H (the OCR damages the number), under "General Headquarters" of the Sixth Army Corps, bracketed with the 1st New Jersey Cavalry, Company L, under Capt. William S. Craft.
- `U-us-6c-1d-2d-0003` `us-6c-1d-provost-4nj` (documented, OCR uncertain): The organization table prints the 4th New Jersey (three companies), Capt. William R. Maxwell, under a heading that the text layer damages (Provost Chmrd), between the heading of the First Division of the Sixth Army Corps and its First Brigade.
- `U-us-6c-1d-2d-0004` `us-6c-2d` (documented, OCR uncertain): The organization table prints at the foot of the Sixth Corps page the footnote "No First Brigade in division" (the OCR prints Ncf); the roster lists a First Brigade (Howe) of the Second Division as never on the field, and the table says the division had none.

## 3. What the roster merge took from this file

Confirmed by the unit records above and not merged: `us-6c-hq-1njcav-l`, `us-6c-hq-1pacav-h`, `us-6c-1d-provost-4nj`. The verified table (built from the kit evidence plan) holds no row of its own for them (the Signal Corps stands in it as a support-class row and the two Richmond Howitzers as one record: classes that Q01.2 judges separately), so a roster unit for them would stand in the layer without a table row.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

