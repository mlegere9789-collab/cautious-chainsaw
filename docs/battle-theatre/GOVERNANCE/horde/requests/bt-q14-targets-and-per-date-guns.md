# Request to the owner: guns by date, the conflict batteries, shots with targets, the crew size and the roster batteries of two groups (Q14.2, Q14.3, Q14.5, Q14.7)

> **RESOLVED BY DELEGATION (DEC-DELEG-K, 2026-12-04; DELEGATED DECISION, reversible, not an owner decision).** Owner order: "there are no owner decisions. you have your orders and you are on auto." K7: (1) guns by date: per-date schedule built (kit/guns_by_date.json); (2) conflict batteries: all lines selectable, no default; (3) shots with targets: machine record of documented targets first for Pickett's charge and Culp's Hill 3 July; (4) crew eight/nine: selectable conflict, no default; (5) roster leaves: batteries added to the roster. See decision_log.md, DEC-DELEG-K.

Written 2026-12-04 by the Q14 triage (tools/bt/q14_triage.py, horde/Q14-TRIAGE.md). Nothing here was changed: no gate lowered, no count averaged, no default chosen. These are decisions only the owner may take (Law cl. 6).

## 1. Guns by date (Q14.5, 15 batteries; register entry EG-0974)

The verified battery table (kit/verified_batteries.json) gives some batteries different counts on different dates (for example 13th NY: four on 1 July, three on 2 July; 1st NY Light: lost 1, then six, five, four; Pennsylvania batteries 6 then 5), or guns disabled, lost or detached on one date. The layer holds one gun count per battery for the whole battle and adopts a count only where one count lies inside every date (49 batteries now do; 9 more battalions were added in this task). The gate compares the guns drawn with the table on every date, so a battery whose count changes cannot pass with one number.
Batteries: cs-2c-early-jones, cs-2c-res-art-1vaartbn, cs-2c-res-art-nelson, cs-2c-rodes-carter, cs-3c-heth-garnett, cs-3c-res-art-pegram, us-11c-art-13ny, us-11c-art-1nyi, us-12c-art-pae, us-1c-art-1nyl, us-1c-art-4usb, us-2c-art-1rib, us-3c-art-4usk, us-art-reserve-mcgilvery-pac, us-art-reserve-mcgilvery-paf.
Options: (a) keep the one-count rule: these batteries are drawn without guns and marked "count differs by date" (the state now; the items stay FAIL); (b) build guns by date: a per-date gun schedule in the layer and the world (guns lost on screen on the documented dates), and the same per-date comparison in the runner. (b) is new product behaviour (a feature, not a repair) and would draw lost guns only on the documented date; nothing would be averaged.

## 2. Batteries whose table is a conflict (Q14.5, 3 batteries; EG-0974)

us-11c-art-1ohk, us-11c-art-4usg, us-1c-art-2me have status `conflict`: the sources give two or more documented counts. No default is chosen; the product draws no guns for them. Decide the default view of each (PENDING OWNER) or leave them as selectable scenario values.

## 3. Shots with targets (Q14.2 and Q14.3, 2 items; EG-0976)

No fire plan carries a target, a round or a range, so the gate has no projectile events to check. If you want shells with projectiles, say for which engagements (for example Pickett's charge, Culp's Hill 3 July) and I will build a machine record of the documented targets and ranges from the reports; where the record gives none, the shot stays a marked gap.

## 4. Crew of eight or nine (Q14.7; EG-0970)

The plan prints eight at the piece; the Instruction for Field Artillery (para 94, ART-FA-01) prints nine (gunner and Nos. 1 to 8; the higher numbers struck out when fewer are present). The product draws nine. The crew size is not a conflict row nor a scenario value. Decide: (a) register the conflict (eight against nine, both citations) and make it a selectable scenario value with no default chosen; (b) keep nine and drop the plan's eight. Law cl. 6 reserves the default to you.

## 5. Group leaves with no batteries in the roster (Q14.5, cs-1c-art, us-cav-art; EG-0973)

cs-1c-art, us-cav-art are single leaves of the roster whose guns (83 and 44) are the sum of batteries the roster does not hold. Decide whether the batteries are added to the roster (then each gets its own row in the verified table and its count), or the leaf stays a marked total.

Answer by number in the Decision Log (a line `DEC-nnn: Q14 decision`). Until then every item stays as it is.
