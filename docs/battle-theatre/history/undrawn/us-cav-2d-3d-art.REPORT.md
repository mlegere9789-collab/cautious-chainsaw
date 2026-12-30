# us-cav-2d-3d-art: Union cavalry: D. Gregg's division (McIntosh, J. I. Gregg), Kilpatrick's division (Farnsworth, Custer) and the horse artillery: report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py us-cav-2d-3d-art` exits 0 with 15 records (unit 15); tiers: documented 15.
The checker's `--complete` list for the group: 18 of 18 units and 74 of 89 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-us-cav-2d-3d-art-0001` `us-cav-2d-hq-1oh-a` (documented): The organization table prints the 1st Ohio, Company A, Capt. Noah Jones, as the "Headquarters Guard" of the Second Cavalry Division, before the First Brigade.
- `U-us-cav-2d-3d-art-0002` `us-cav-2d-mcintosh-purnell-a` (documented, OCR uncertain): The organization table prints the Purnell (Maryland) Legion, Company A (the OCR prints Pumell), Capt. Robert E. Duvall, in the First Brigade of the Second Cavalry Division, after the 1st Maryland.
- `U-us-cav-2d-3d-art-0003` `us-cav-2d-mcintosh-3paheavy-h` (documented): The organization table prints a section of Battery H, 3d Pennsylvania Heavy Artillery, Capt. W. D. Rank, in the First Brigade of the Second Cavalry Division, with a footnote "Serving as light artillery".
- `U-us-cav-2d-3d-art-0004` `us-cav-2d-mcintosh-1ma` (documented): The organization table prints the 1st Massachusetts Cavalry, Lieut. Col. Greely S. Curtis, in McIntosh's First Brigade with a footnote "Served with the Sixth Army Corps, and on the right flank".
- `U-us-cav-2d-3d-art-0005` `us-cav-2d-huey` (documented, OCR uncertain): The organization table prints, at the foot of the Second Cavalry Division, a footnote "At Westminster, etc., and not engaged in the battle" (the OCR prints WeBumiaster) for the Second Brigade, Col. Pennock Huey.
- `U-us-cav-2d-3d-art-0006` `us-cav-3d-hq-1oh-c` (documented): The organization table prints the 1st Ohio, Company C, Capt. Samuel N. Stanford, as the "Headquarters Guard" of the Third Cavalry Division, before the First and Second Brigades.
- `U-us-cav-2d-3d-art-0007` `us-cav-art-9mi` (documented): The organization table prints the 9th Michigan Battery (horse artillery, First Brigade) in the list of batteries under the Horse Artillery (First Brigade, Capt. James M. Robertson; Second Brigade, Capt. John C. Tidball); the roster holds that formation as one unit and has no unit of this battery.
- `U-us-cav-2d-3d-art-0008` `us-cav-art-6ny` (documented, OCR uncertain): The organization table prints the 6th New York Battery (horse artillery, First Brigade) in the list of batteries under the Horse Artillery (First Brigade, Capt. James M. Robertson; Second Brigade, Capt. John C. Tidball); the roster holds that formation as one unit and has no unit of this battery.
- `U-us-cav-2d-3d-art-0009` `us-cav-art-2usbl` (documented): The organization table prints the 2d United States, Batteries B and L (horse artillery, First Brigade) in the list of batteries under the Horse Artillery (First Brigade, Capt. James M. Robertson; Second Brigade, Capt. John C. Tidball); the roster holds that formation as one unit and has no unit of this battery.
- `U-us-cav-2d-3d-art-0010` `us-cav-art-2usm` (documented): The organization table prints the 2d United States, Battery M (horse artillery, First Brigade) in the list of batteries under the Horse Artillery (First Brigade, Capt. James M. Robertson; Second Brigade, Capt. John C. Tidball); the roster holds that formation as one unit and has no unit of this battery.
- `U-us-cav-2d-3d-art-0011` `us-cav-art-4use` (documented): The organization table prints the 4th United States, Battery E (horse artillery, First Brigade) in the list of batteries under the Horse Artillery (First Brigade, Capt. James M. Robertson; Second Brigade, Capt. John C. Tidball); the roster holds that formation as one unit and has no unit of this battery.
- `U-us-cav-2d-3d-art-0012` `us-cav-art-1useg` (documented): The organization table prints the 1st United States, Batteries E and G (horse artillery, Second Brigade) in the list of batteries under the Horse Artillery (First Brigade, Capt. James M. Robertson; Second Brigade, Capt. John C. Tidball); the roster holds that formation as one unit and has no unit of this battery.
- `U-us-cav-2d-3d-art-0013` `us-cav-art-1usk` (documented): The organization table prints the 1st United States, Battery K (horse artillery, Second Brigade) in the list of batteries under the Horse Artillery (First Brigade, Capt. James M. Robertson; Second Brigade, Capt. John C. Tidball); the roster holds that formation as one unit and has no unit of this battery.
- `U-us-cav-2d-3d-art-0014` `us-cav-art-2usa` (documented): The organization table prints the 2d United States, Battery A (horse artillery, Second Brigade) in the list of batteries under the Horse Artillery (First Brigade, Capt. James M. Robertson; Second Brigade, Capt. John C. Tidball); the roster holds that formation as one unit and has no unit of this battery.
- `U-us-cav-2d-3d-art-0015` `us-cav-art-3usc` (documented): The organization table prints the 3d United States, Battery C, Lieut. William D. Fuller, in the Second Brigade of the Horse Artillery, with a footnote mark; the footnote reads "With Huey's Cavalry Brigade, and not engaged in the battle".

## 3. What the roster merge took from this file

Merged into the order-of-battle tree by `tools/bt/roster_merge.py` and `tools/bt/build_arrivals.py` (kit-links.json): `us-cav-2d-mcintosh-purnell-a` (kit record US.CAV.PURNELL_A).
Confirmed by the unit records above and **held back** (kit-links.json `deferred`): `us-cav-art-1useg`, `us-cav-art-1usk`, `us-cav-art-2usa`, `us-cav-art-2usbl`, `us-cav-art-2usm`, `us-cav-art-4use`, `us-cav-art-6ny`, `us-cav-art-9mi`. Reason: app/data/reconstructions.json (app/tools/build-reconstructions.mjs, DEC-RECON-ARRIVALS-2) holds a road conflict (CF-ROAD-STUART-FLEE or CF-ROAD-CAV-ART) on the horse artillery formation as a leaf unit, and the loader refuses a conflict on a unit that has children; the road data is the arrivals lane's: merge when the conflict names the batteries.
Confirmed by the unit records above and not merged: `us-cav-2d-hq-1oh-a`, `us-cav-2d-mcintosh-3paheavy-h`, `us-cav-3d-hq-1oh-c`. The verified table (built from the kit evidence plan) holds no row of its own for them (the Signal Corps stands in it as a support-class row and the two Richmond Howitzers as one record: classes that Q01.2 judges separately), so a roster unit for them would stand in the layer without a table row.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

