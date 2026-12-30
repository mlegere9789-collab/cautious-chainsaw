# cs-1c-mclaws: Confederate First Corps: corps entries and McLaws' division (Kershaw, Barksdale, Semmes, Wofford, Cabell): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py cs-1c-mclaws` exits 0 with 6 records (gap 1, unit 5); tiers: documented 5, open gap 1.
The checker's `--complete` list for the group: 22 of 22 units and 98 of 104 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-cs-1c-mclaws-0001` `cs-1c-mclaws-cabell-1ncarta` (documented): The organization table prints the 1st North Carolina Artillery, Battery A, Capt. Manly, in the list of batteries under Col. H. C. Cabell's artillery of McLaws' division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-mclaws-0002` `cs-1c-mclaws-cabell-pulaskiga` (documented): The organization table prints the Pulaski (Georgia) Artillery in the list of batteries under Col. H. C. Cabell's artillery of McLaws' division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-mclaws-0003` `cs-1c-mclaws-cabell-1richmondhowitzers` (documented, OCR uncertain): The organization table prints the 1st Richmond Howitzers, Capt. McCarthy, in the list of batteries under Col. H. C. Cabell's artillery of McLaws' division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-mclaws-0004` `cs-1c-mclaws-cabell-troupga` (documented): The organization table prints the Troup (Georgia) Artillery in the list of batteries under Col. H. C. Cabell's artillery of McLaws' division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-1c-mclaws-0005` `cs-1c-mclaws-wofford-3gasharpshooters` (**gap**): The organization table prints five units under Wofford's Brigade (the 16th, 18th and 24th Georgia, Cobb's Legion and Phillips Legion) and no sharpshooter battalion; it prints the 3d Georgia Battalion (Maj. George W. Ross) under Wright's Brigade of Anderson's division, so the roster's 3rd Georgia Sharpshooters under Wofford has no support in the table.
- `U-cs-1c-mclaws-0006` `cs-1c-mclaws-semmes` (documented): The organization table prints, under Semmes' Brigade of McLaws' division, the footnote "No reports on file for this brigade".

## 3. What the roster merge took from this file

Confirmed by the unit records above and **held back** (kit-links.json `deferred`): `cs-1c-mclaws-cabell-1ncarta`, `cs-1c-mclaws-cabell-1richmondhowitzers`, `cs-1c-mclaws-cabell-pulaskiga`, `cs-1c-mclaws-cabell-troupga`. Reason: the gun lane's data is keyed by the battalion as a leaf unit (data/gun-fire-record.json windows, battery-guns.json counts, the cannonade and gun-detachment scenes: cannonade-play, gun-detachment, guns-by-date and guns-inferred fail and gate Q14 moves from FAIL 13 to 43 when its batteries stand under it); the Q14 gun files are that lane's: merge when the windows and counts are keyed by the batteries.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

