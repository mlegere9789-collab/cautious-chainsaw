# cs-1c-hood-resart: Confederate First Corps: Hood's division (Law, Robertson, Anderson, Benning, Henry) and the corps reserve artillery (Alexander, Washington Artillery): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py cs-1c-hood-resart` exits 0 with 8 records (unit 8); tiers: documented 8.
The checker's `--complete` list for the group: 26 of 26 units and 85 of 93 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-cs-1c-hood-resart-0001` `cs-1c-hood-henry-branchnc` (documented): The organization table prints the Branch (North Carolina) Artillery, Capt. Latham, in the list of batteries under Maj. M. W. Henry's artillery of Hood's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-hood-resart-0002` `cs-1c-hood-henry-germansc` (documented): The organization table prints the German (South Carolina) Artillery, Capt. Bachman, in the list of batteries under Maj. M. W. Henry's artillery of Hood's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-hood-resart-0003` `cs-1c-hood-henry-palmettosc` (documented): The organization table prints the Palmetto (South Carolina) Light Artillery, Capt. Garden, in the list of batteries under Maj. M. W. Henry's artillery of Hood's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-hood-resart-0004` `cs-1c-hood-henry-rowannc` (documented): The organization table prints the Rowan (North Carolina) Artillery, Capt. Reilly, in the list of batteries under Maj. M. W. Henry's artillery of Hood's division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-hood-resart-0005` `cs-1c-res-art-washington-1co` (documented, OCR uncertain): The organization table prints the Washington Artillery, First Company in the list of batteries under the Washington (Louisiana) Artillery of the Artillery Reserve of the First Corps (Maj. B. F. Eshleman); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-hood-resart-0006` `cs-1c-res-art-washington-2co` (documented, OCR uncertain): The organization table prints the Washington Artillery, Second Company, Capt. Richardson, in the list of batteries under the Washington (Louisiana) Artillery of the Artillery Reserve of the First Corps (Maj. B. F. Eshleman); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-hood-resart-0007` `cs-1c-res-art-washington-3co` (documented, OCR uncertain): The organization table prints the Washington Artillery, Third Company, Capt. Miller, in the list of batteries under the Washington (Louisiana) Artillery of the Artillery Reserve of the First Corps (Maj. B. F. Eshleman); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-hood-resart-0008` `cs-1c-res-art-washington-4co` (documented, OCR uncertain): The organization table prints the Washington Artillery, Fourth Company, Capt. Norcom, in the list of batteries under the Washington (Louisiana) Artillery of the Artillery Reserve of the First Corps (Maj. B. F. Eshleman); the roster holds that formation as one unit and has no unit of this battery.

## 3. What the roster merge took from this file

Merged into the order-of-battle tree by `tools/bt/roster_merge.py` and `tools/bt/build_arrivals.py` (kit-links.json): `cs-1c-hood-henry-branchnc` (kit record CS.ART.Branch_NC), `cs-1c-hood-henry-germansc` (kit record CS.ART.Charleston_German_SC), `cs-1c-res-art-washington-3co` (kit record CS.ART.Miller), `cs-1c-res-art-washington-4co` (kit record CS.ART.Norcom), `cs-1c-hood-henry-palmettosc` (kit record CS.ART.Palmetto_SC), `cs-1c-res-art-washington-2co` (kit record CS.ART.Richardson), `cs-1c-hood-henry-rowannc` (kit record CS.ART.Rowan_NC), `cs-1c-res-art-washington-1co` (kit record CS.ART.Squires).

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

