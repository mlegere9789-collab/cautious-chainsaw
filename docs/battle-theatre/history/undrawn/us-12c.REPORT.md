# us-12c: Union XII Corps (Williams/Ruger, Geary, Lockwood, Muhlenberg): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py us-12c` exits 0 with 2 records (unit 2); tiers: documented 2.
The checker's `--complete` list for the group: 32 of 32 units and 79 of 81 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-us-12c-0001` `us-12c-provost-10me` (documented): The organization table prints four companies of the 10th Maine, Capt. John D. Beardsley, as the "Provost Guard" of the Twelfth Army Corps.
- `U-us-12c-0002` `us-12c-1d-lockwood` (documented, OCR uncertain): The organization table prints Brig. Gen. Henry H. Lockwood's brigade (the 1st Maryland Potomac Home Brigade, the 1st Maryland Eastern Shore and the 150th New York) with a mark and a footnote "Unassigned during progress of battle; afterward attached to First Division, as Second Brigade" (the OCR prints progi'ess and Fir^t); the text layer sets the brigade after the heading of the Second Division.

## 3. What the roster merge took from this file

Confirmed by the unit records above and not merged: `us-12c-provost-10me`. The verified table (built from the kit evidence plan) holds no row of its own for them (the Signal Corps stands in it as a support-class row and the two Richmond Howitzers as one record: classes that Q01.2 judges separately), so a roster unit for them would stand in the layer without a table row.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

