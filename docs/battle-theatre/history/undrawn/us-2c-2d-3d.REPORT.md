# us-2c-2d-3d: Union II Corps: Gibbon/Harrow's division (Harrow, Webb, Hall) and A. Hays' division (Carroll, Smyth, Willard): report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py us-2c-2d-3d` exits 0 with 1 records (unit 1); tiers: inferred 1.
The checker's `--complete` list for the group: 27 of 27 units and 90 of 91 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-us-2c-2d-3d-0001` `us-2c-2d-harrow-mnss-co` (inferred, OCR uncertain): The organization table prints, at the end of the list of Smyth's Second Brigade of Hays' division, the line "Company Minnesota Sharpshooters attached" (the OCR prints the company number as 3d); it names no regiment to which the company is attached.

## 3. What the roster merge took from this file

Confirmed by the unit records above and **held back** (kit-links.json `deferred`): `us-2c-2d-harrow-mnss-co`. Reason: app/data/infantry-fire-record.json (tools/bt/infantry_fire_extract.py; test infantry-fire-record) must list every infantry unit of the roster that is on the field (Blackford's sharpshooter battalion and the Minnesota company are such units) as a window or a registered gap, and the record is the infantry-fire lane's generated data: a unit merged before it is rebuilt turns that test red; merge when the record is rebuilt (Blackford's battalion has a report of its own, R527, for a window).

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

