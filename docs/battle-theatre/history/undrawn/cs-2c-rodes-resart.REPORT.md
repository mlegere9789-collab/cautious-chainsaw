# cs-2c-rodes-resart: Confederate Second Corps: Rodes' division (Daniel, Doles, Iverson, Ramseur, O'Neal, Carter) and the corps reserve artillery (Dance, Nelson): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py cs-2c-rodes-resart` exits 0 with 14 records (unit 14); tiers: documented 5, inferred 9.
The checker's `--complete` list for the group: 25 of 25 units and 64 of 76 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-cs-2c-rodes-resart-0001` `cs-2c-rodes-carter-jeffdavisal` (documented): The organization table prints the Jeff. Davis (Alabama) Artillery, Capt. Reese, in the list of batteries under Lieut. Col. Thomas H. Carter's artillery of Rodes' division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0002` `cs-2c-rodes-carter-kingwilliam` (documented): The organization table prints the King William (Virginia) Artillery, Capt. Carter, in the list of batteries under Lieut. Col. Thomas H. Carter's artillery of Rodes' division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0003` `cs-2c-rodes-carter-morris` (documented): The organization table prints the Morris (Virginia) Artillery, Capt. Page, in the list of batteries under Lieut. Col. Thomas H. Carter's artillery of Rodes' division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0004` `cs-2c-rodes-carter-orange` (documented): The organization table prints the Orange (Virginia) Artillery, Capt. Fry, in the list of batteries under Lieut. Col. Thomas H. Carter's artillery of Rodes' division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0005` `cs-2c-res-art-1vaartbn-2richmondhowitzers` (inferred, OCR uncertain): The organization table prints the 2d Richmond (Virginia) Howitzers, Capt. Watson, in the list of batteries under the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; the First Virginia Artillery, Capt. Willis J. Dance); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0006` `cs-2c-res-art-1vaartbn-3richmondhowitzers` (inferred): The organization table prints the 3d Richmond (Virginia) Howitzers, Capt. Smith, in the list of batteries under the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; the First Virginia Artillery, Capt. Willis J. Dance); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0007` `cs-2c-res-art-1vaartbn-powhatan` (inferred): The organization table prints the Powhatan (Virginia) Artillery, Capt. Cunningham, in the list of batteries under the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; the First Virginia Artillery, Capt. Willis J. Dance); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0008` `cs-2c-res-art-1vaartbn-rockbridge` (inferred): The organization table prints the Rockbridge (Virginia) Artillery, Capt. Graham, in the list of batteries under the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; the First Virginia Artillery, Capt. Willis J. Dance); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0009` `cs-2c-res-art-1vaartbn-salem` (inferred): The organization table prints the Salem (Virginia) Artillery, Capt. Griffin, in the list of batteries under the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; the First Virginia Artillery, Capt. Willis J. Dance); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0010` `cs-2c-res-art-nelson-amherst` (inferred): The organization table prints the Amherst (Virginia) Artillery, Capt. Kirkpatrick, in the list of batteries under the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; Nelson's Battalion, Lieut. Col. William Nelson); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0011` `cs-2c-res-art-nelson-fluvanna` (inferred): The organization table prints the Fluvanna (Virginia) Artillery in the list of batteries under the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; Nelson's Battalion, Lieut. Col. William Nelson); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0012` `cs-2c-res-art-nelson-milledge` (inferred): The organization table prints the Georgia Battery, Capt. Milledge, in the list of batteries under the Artillery Reserve of the Second Corps (Col. J. Thompson Brown; Nelson's Battalion, Lieut. Col. William Nelson); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-2c-rodes-resart-0013` `cs-2c-res-art-1vaartbn-2and3rh` (inferred, OCR uncertain): The organization table prints two batteries one after the other, the 2d Richmond (Virginia) Howitzers (Capt. David Watson) and the 3d Richmond (Virginia) Howitzers (Capt. B. H. Smith, jr.), in the lists of the Artillery Reserve of the Second Corps; the kit holds them as one record, so the roster carries one unit for the two.
- `U-cs-2c-rodes-resart-0014` `cs-2c-rodes-blackford` (documented): Maj. Eugene Blackford, Fifth Alabama, reports "the action of the corps of sharpshooters under my command" on 1 to 3 July, after instructions from General Rodes: a body of sharpshooters of Rodes' division that stood outside its regiments and brigades.

## 3. What the roster merge took from this file

Merged into the order-of-battle tree by `tools/bt/roster_merge.py` and `tools/bt/build_arrivals.py` (kit-links.json): `cs-2c-rodes-blackford` (kit record CS.5ALBN), `cs-2c-rodes-carter-jeffdavisal` (kit record CS.ART.Jefferson_Davis_AL), `cs-2c-rodes-carter-kingwilliam` (kit record CS.ART.King_William), `cs-2c-rodes-carter-morris` (kit record CS.ART.Morris), `cs-2c-rodes-carter-orange` (kit record CS.ART.Orange).

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

