# q14-guns-by-date: Guns by date: batteries whose documented count changes by date, or is a conflict, have no single drawn count

| Field | Content |
|---|---|
| ID | q14-guns-by-date |
| Requirement IDs | R03, R13 |
| Category | product scope and source conflict (guns by date) |
| Description | 18 battery(ies) have counts in the verified table that differ by date (guns lost, disabled, detached or a smaller count later) or are a source conflict, while the layer holds one gun count per battery (gate Q14.5): cs-2c-early-jones, cs-2c-res-art-1vaartbn, cs-2c-res-art-nelson, cs-2c-rodes-carter, cs-3c-heth-garnett, cs-3c-res-art-pegram, us-11c-art-13ny, us-11c-art-1nyi, us-11c-art-1ohk, us-11c-art-4usg, us-12c-art-pae, us-1c-art-1nyl, us-1c-art-2me, us-1c-art-4usb, us-2c-art-1rib, us-3c-art-4usk, us-art-reserve-mcgilvery-pac, us-art-reserve-mcgilvery-paf. |
| Why literal 100% is not possible or blocked | A single count cannot equal every date of the table. Guns by date (a count that changes on documented dates, guns lost on screen) is new product behaviour; where the table is a conflict no default may be chosen (Law cl.6). |
| Evidence searched | No source search has been made for this entry by the proposing tool: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | The layer adopts a count only where one count lies inside every date and the table is verified; otherwise it draws no guns for the battery and says so. |
| Strongest evidence-based reconstruction | The battery is drawn without guns and marked: the count differs by date or is a conflict. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Card: count differs by date. |
| How it would be closed | Owner decision on scope; if guns by date are wanted, a per-date gun schedule in the layer, drawn on screen on the documented dates, and a per-date comparison in the runner. Conflicts stay scenarios. |
| Owner decision requested | Whether the page is to show guns changing by date; and the default view of the conflict batteries (PENDING OWNER). |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |
