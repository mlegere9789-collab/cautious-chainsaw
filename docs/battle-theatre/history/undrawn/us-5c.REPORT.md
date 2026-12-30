# us-5c: Union V Corps (Barnes, Ayres, Crawford, Martin): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py us-5c` exits 0 with 4 records (unit 4); tiers: documented 3, inferred 1.
The checker's `--complete` list for the group: 40 of 40 units and 114 of 117 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-us-5c-0001` `us-5c-hq-12ny-d-e` (documented): The organization table prints the 12th New York Infantry, Companies D and E, Capt. Henry W. Rider, under "General Headquarters" of the Fifth Army Corps.
- `U-us-5c-0002` `us-5c-hq-17pacav-d-h` (documented): The organization table prints the 17th Pennsylvania Cavalry, Companies D and H, Capt. William Thompson, under "General Headquarters" of the Fifth Army Corps.
- `U-us-5c-0003` `us-5c-1d-sweitzer-32ma` (documented, OCR uncertain): The organization table prints "33d Massachusetts" (the OCR damages the number), Col. G. L. Prescott, among the regiments of the First Division of the Fifth Army Corps, between the 9th Massachusetts and the 4th Michigan: a regiment of the division with a colonel, not a company.
- `U-us-5c-0004` `us-5c-5ny` (inferred): The New York volume of 1902 says the 146th New York received additions from "the old Fifth New York (Duryea Zouaves)", and the organization table prints no Fifth New York in the Fifth Corps: the regiment of Duryee Zouaves is not a regiment of the Fifth Corps at Gettysburg.

## 3. What the roster merge took from this file

Merged into the order-of-battle tree by `tools/bt/roster_merge.py` and `tools/bt/build_arrivals.py` (kit-links.json): `us-5c-5ny` (kit record US.5NY_INF).
Confirmed by the unit records above and not merged: `us-5c-hq-12ny-d-e`, `us-5c-hq-17pacav-d-h`. The verified table (built from the kit evidence plan) holds no row of its own for them (the Signal Corps stands in it as a support-class row and the two Richmond Howitzers as one record: classes that Q01.2 judges separately), so a roster unit for them would stand in the layer without a table row.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

