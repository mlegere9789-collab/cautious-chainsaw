# cs-3c-anderson: Confederate Third Corps: corps entry and R. H. Anderson's division (Wilcox, Mahone, Wright, Perry/Lang, Posey, Sumter battalion): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py cs-3c-anderson` exits 0 with 3 records (unit 3); tiers: documented 3.
The checker's `--complete` list for the group: 22 of 22 units and 86 of 89 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-cs-3c-anderson-0001` `cs-3c-anderson-cutts-coa` (documented, OCR uncertain): The organization table prints the Sumter Battalion, Company A in the list of batteries under the Sumter Battalion, the artillery of Anderson's division (Maj. John Lane); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-3c-anderson-0002` `cs-3c-anderson-cutts-cob` (documented, OCR uncertain): The organization table prints the Sumter Battalion, Company B, Capt. Patterson, in the list of batteries under the Sumter Battalion, the artillery of Anderson's division (Maj. John Lane); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-3c-anderson-0003` `cs-3c-anderson-cutts-coc` (documented, OCR uncertain): The organization table prints the Sumter Battalion, Company C in the list of batteries under the Sumter Battalion, the artillery of Anderson's division (Maj. John Lane); the roster holds that formation as one unit and has no unit of this battery.

## 3. What the roster merge took from this file

Confirmed by the unit records above and not merged: `cs-3c-anderson-cutts-coa`, `cs-3c-anderson-cutts-cob`, `cs-3c-anderson-cutts-coc`. The verified table (built from the kit evidence plan) holds no row of its own for them (the Signal Corps stands in it as a support-class row and the two Richmond Howitzers as one record: classes that Q01.2 judges separately), so a roster unit for them would stand in the layer without a table row.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

