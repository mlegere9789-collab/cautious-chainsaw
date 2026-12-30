# cs-cav-hq: Confederate cavalry (Hampton, Fitz. Lee/Chambliss, Jenkins, the horse artillery, Robertson, W. E. Jones, Imboden) and army headquarters: report of the roster pass (DEC-RECON-ROSTER-1, 2026-12-30)

This file is the ROSTER part of the group only: the `unit` records and the `gap` records that answer the entries of `roster-gaps.json` for the group, written from the held Official Records text (OR27-1-R009 and OR27-2-R424 for the tables; the report named in a record where one is used) with every quote found by code and re-matched by `tools/check_undrawn.py`. The arrival, road, position, strength and departure words of the group are **not** done by this pass.

## 1. Result

`python3 -I history/undrawn/tools/check_undrawn.py cs-cav-hq` exits 0 with 22 records (gap 2, unit 20); tiers: documented 15, inferred 5, open gap 2.
The checker's `--complete` list for the group: 23 of 23 units and 129 of 141 items (a missing word; for positions one per day) are still owed: **everything outside the roster words**.

## 2. Records

- `U-cs-cav-hq-0001` `cs-cav-horse-art-breathed` (documented): The organization table prints the Breathed's (Virginia) Battery in the list of batteries under the Stuart Horse Artillery (Maj. R. F. Beckham); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-cav-hq-0002` `cs-cav-horse-art-chew` (documented): The organization table prints the Chew's (Virginia) Battery in the list of batteries under the Stuart Horse Artillery (Maj. R. F. Beckham); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-cav-hq-0003` `cs-cav-horse-art-griffin` (documented): The organization table prints the Griffin's (Maryland) Battery in the list of batteries under the Stuart Horse Artillery (Maj. R. F. Beckham); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-cav-hq-0004` `cs-cav-horse-art-hart` (documented): The organization table prints the Hart's (South Carolina) Battery in the list of batteries under the Stuart Horse Artillery (Maj. R. F. Beckham); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-cav-hq-0005` `cs-cav-horse-art-mcgregor` (documented): The organization table prints the McGregor's (Virginia) Battery in the list of batteries under the Stuart Horse Artillery (Maj. R. F. Beckham); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-cav-hq-0006` `cs-cav-horse-art-moorman` (documented): The organization table prints the Moorman's (Virginia) Battery in the list of batteries under the Stuart Horse Artillery (Maj. R. F. Beckham); the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-cav-hq-0007` `cs-cav-jenkins-jacksonbattery` (documented): The organization table prints the Jackson's (Virginia) Battery in the list of batteries under Jenkins' Brigade of Stuart's cavalry division; the roster holds that formation as one unit and has no unit of this battery.
- `U-cs-cav-hq-0008` `cs-cav-flee-1mdbn` (documented): The organization table prints the 1st Maryland Battalion, Maj. Harry Gilmor, in Fitz. Lee's Brigade with a footnote mark; the footnote reads "Serving with Ewell's corps".
- `U-cs-cav-hq-0009` `cs-cav-jones` (inferred, OCR uncertain): W. E. Jones reports that on 29 June the 6th, 7th and 11th Virginia left Snickersville and joined Robertson, and that the three remaining regiments of the brigade accompanied Robertson by way of Williamsport and Chambersburg, arriving at Cashtown on 3 July, from where he was ordered toward Fairfield.
- `U-cs-cav-hq-0010` `cs-cav-robertson` (inferred, OCR uncertain): W. E. Jones reports that the three remaining regiments of his brigade accompanied General Robertson, by way of Williamsport and Chambersburg, arriving at Cashtown on 3 July; the report does not say which regiments Robertson commanded.
- `U-cs-cav-hq-0011` `cs-cav-imboden` (inferred): Lee's report says that on the retreat part of the train moved through Fairfield and the rest by way of Cashtown, guarded by General Imboden.
- `U-cs-cav-hq-0012` `cs-cav-robertson-4nc` (documented, OCR uncertain): The organization table prints the 4th North Carolina (the OCR prints Carohna), Col. D. D. Ferebee, as the first regiment under "Robertson's Brigade, Brig. Gen. Beverly H. Robertson" of Stuart's cavalry division.
- `U-cs-cav-hq-0013` `cs-cav-robertson-5nc` (inferred, OCR uncertain): The organization table prints a second North Carolina regiment, with no colonel, after the 4th North Carolina under "Robertson's Brigade"; the OCR prints the number as Dtli.
- `U-cs-cav-hq-0014` `cs-cav-jones-6va` (documented, OCR uncertain): The organization table prints the 6th Virginia, Maj. C. E. Flournoy, as the first regiment under "Jones' Brigade, Brig. Gen. William E. Jones" of Stuart's cavalry division.
- `U-cs-cav-hq-0015` `cs-cav-jones-7va` (documented, OCR uncertain): The organization table prints the 7th Virginia (the OCR prints 7tli), Lieut. Col. Thomas Marshall, as the second regiment under "Jones' Brigade".
- `U-cs-cav-hq-0016` `cs-cav-jones-11va` (documented): The organization table prints the 11th Virginia, Col. L. L. Lomax, as the third regiment under "Jones' Brigade".
- `U-cs-cav-hq-0017` `cs-cav-imboden-18va` (documented): The organization table prints the 18th Virginia Cavalry, Col. George W. Imboden, first under "Imboden's Command, Brig. Gen. J. D. Imboden".
- `U-cs-cav-hq-0018` `cs-cav-imboden-62va` (documented): The organization table prints the 62d Virginia Infantry, with a footnote sign, Col. George H. Smith, under "Imboden's Command".
- `U-cs-cav-hq-0019` `cs-cav-imboden-mcneill` (documented, OCR uncertain): The organization table prints the Virginia Partisan Rangers, Capt. John H. McNeill (the OCR prints Jolm and McNeOl), under "Imboden's Command".
- `U-cs-cav-hq-0020` `cs-cav-jones-12va` (inferred, OCR uncertain): W. E. Jones reports that the Twelfth Virginia Cavalry, sent to picket toward Harper's Ferry, was left on that duty when the brigade (the 6th, 7th and 11th) left Snickersville on 29 June; the table prints only those three regiments under his brigade.
- `U-cs-cav-hq-0021` `cs-anv` (**gap**): No held text prints "about 16" Confederate sharpshooter battalions or names the other battalions of sharpshooters of the army: the kit record CS.SS_GENERIC is a generic record (battalions "drawn from regiments"), not a unit of the order of battle.
- `U-cs-cav-hq-0022` `cs-anv` (**gap**): No held text names a unit "others (not individually named)": the kit record CS.OTHERS is a catch-all of the plan's dress tables (the brigades that no row describes), not a unit of the order of battle.

## 3. What the roster merge took from this file

Merged into the order-of-battle tree by `tools/bt/roster_merge.py` and `tools/bt/build_arrivals.py` (kit-links.json): `cs-cav-jones-11va` (kit record CS.CAV.11VA), `cs-cav-jones-12va` (kit record CS.CAV.12VA), `cs-cav-imboden-18va` (kit record CS.CAV.18VA), `cs-cav-robertson-4nc` (kit record CS.CAV.4NC), `cs-cav-robertson-5nc` (kit record CS.CAV.5NC), `cs-cav-imboden-62va` (kit record CS.CAV.62VA), `cs-cav-jones-6va` (kit record CS.CAV.6VA), `cs-cav-jones-7va` (kit record CS.CAV.7VA), `cs-cav-imboden-mcneill` (kit record CS.CAV.MCNEILL), `cs-anv-others-generic` (kit record CS.OTHERS), `cs-anv-sharpshooters-generic` (kit record CS.SS_GENERIC).
Confirmed by the unit records above and **held back** (kit-links.json `deferred`): `cs-cav-horse-art-breathed`, `cs-cav-horse-art-chew`, `cs-cav-horse-art-griffin`, `cs-cav-horse-art-hart`, `cs-cav-horse-art-mcgregor`, `cs-cav-horse-art-moorman`. Reason: app/data/reconstructions.json (app/tools/build-reconstructions.mjs, DEC-RECON-ARRIVALS-2) holds a road conflict (CF-ROAD-STUART-FLEE or CF-ROAD-CAV-ART) on the horse artillery formation as a leaf unit, and the loader refuses a conflict on a unit that has children; the road data is the arrivals lane's: merge when the conflict names the batteries.
Confirmed by the unit records above and not merged: `cs-cav-jenkins-jacksonbattery`. The verified table (built from the kit evidence plan) holds no row of its own for them (the Signal Corps stands in it as a support-class row and the two Richmond Howitzers as one record: classes that Q01.2 judges separately), so a roster unit for them would stand in the layer without a table row.

## 4. Owed (nothing is dropped)

- Arrival, road of approach, positions on 1 to 3 July, strength and departure of every unit of the group: not started in this pass (the checker's `--complete` list above).
- Each gap record above stands until a text that prints the missing word is read; the register entry of each is in `GOVERNANCE/horde/ws-units/proposed-register/`.

