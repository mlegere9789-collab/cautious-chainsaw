# cs-3c-heth: Confederate Third Corps: Heth's division (Pettigrew, Brockenbrough, Archer, Davis, Garnett's battalion): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py cs-3c-heth` exits 0 with 4 records (unit 4); tiers: documented 4.
The checker's `--complete` list for the group: 18 of 18 units and 72 of 76 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-cs-3c-heth-0001` `cs-3c-heth-garnett-donaldsonville` (documented, OCR uncertain): The organization table prints the Donaldsonville (Louisiana) Artillery, Capt. Maurin, in the list of batteries under Lieut. Col. John J. Garnett's artillery of Heth's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-3c-heth-0002` `cs-3c-heth-garnett-huger` (documented): The organization table prints the Huger (Virginia) Artillery, Capt. Moore, in the list of batteries under Lieut. Col. John J. Garnett's artillery of Heth's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-3c-heth-0003` `cs-3c-heth-garnett-lewis` (documented): The organization table prints the Lewis (Virginia) Artillery, Capt. Lewis, in the list of batteries under Lieut. Col. John J. Garnett's artillery of Heth's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-3c-heth-0004` `cs-3c-heth-garnett-norfolkblues` (documented): The organization table prints the Norfolk Light Artillery Blues, Capt. Grandy, in the list of batteries under Lieut. Col. John J. Garnett's artillery of Heth's division; the roster holds that formation as one unit and has no unit of this battery.

## 3. What the roster merge took from this file

Merged into the order-of-battle tree by `tools/bt/roster_merge.py` and `tools/bt/build_arrivals.py` (kit-links.json): `cs-3c-heth-garnett-donaldsonville` (kit record CS.ART.Donaldsonville), `cs-3c-heth-garnett-huger` (kit record CS.ART.Huger), `cs-3c-heth-garnett-lewis` (kit record CS.ART.Lewis), `cs-3c-heth-garnett-norfolkblues` (kit record CS.ART.Norfolk_Blues).

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

