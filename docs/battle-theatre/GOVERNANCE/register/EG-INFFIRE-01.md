# EG-INFFIRE-01: Infantry fire windows: 13 regiments of 411 on the roster have a documented window, the others fire nowhere in the film view

| Field | Content |
|---|---|
| ID | EG-INFFIRE-01 |
| Requirement IDs | R13, R03 |
| Category | evidence missing (when and for how long a regiment fired) |
| Description | The film view played no infantry fire (Round 7, G7). app/data/infantry-fire-record.json now holds 46 events (each a verbatim quote of a report of the Official Records vol. 27, found again at its raw offsets) and 15 windows for 13 regiments (us-12c-1d-colgrove-3wi, us-12c-1d-mcdougall-20ct, us-12c-2d-candy-29oh, us-12c-2d-greene-102ny, us-12c-2d-greene-149ny, us-12c-2d-greene-78ny, us-12c-2d-kane-109pa, us-12c-2d-kane-111pa, us-12c-2d-kane-29pa, us-2c-2d-hall-7mi, us-3c-1d-trobriand-5mi, us-3c-2d-brewster-70ny, us-3c-2d-carr-1ma). A window needs a printed start (opened fire, commenced firing, fired by volley; or "engaged", read as the start of fire and marked inferred) and a printed end (ceased firing, "continued until", the printed duration; or "ammunition exhausted", inferred; or "fell back / was relieved", an UPPER BOUND, plausible-procedural; or "until dark", the labelled convention dusk 19:32, plausible-procedural). The tier of a window is the weakest of its start and its end. No other regiment fires: a regiment with no window has none documented and shows the gap with the reports read (EG-INFFIRE-02, -03, -06). |
| Why literal 100% is not possible or blocked | The reports of the regiments rarely print both the clock of the opening and the clock of the end of their fire: they print the clock of a march, an order, the enemy's attack, a relief; the fire itself is "engaged" without a clock or "until dark" without a start. Of 92 candidate sentences the rules found, the reviewer accepted 46 (the rest: the subject is the enemy, the day is not fixed, the clock is of another event). |
| Evidence searched | Searched with tools/bt/infantry_fire_extract.py and tools/bt/build_infantry_record.py: the 401 reports of regiments, brigades, divisions and corps of the Official Records vol. 27 parts 1 and 2 (series main) were read by the rules of the extractor (a fire verb, a clock, a day, a subject), every candidate was read in its report by the reviewer (tools/bt/infantry_fire_review.py) and every quote is found again by or27_find.verify at its raw offsets. Part 3 (correspondence), the regimental and state histories of the library and Bachelder were NOT read for infantry fire (EG-INFFIRE-08). |
| Autonomous substitute applied | Windows only where the reports print a start and an end; the unit stands (does not fire) elsewhere. |
| Strongest evidence-based reconstruction | Strongest reconstruction from the reports: 15 windows, tiers by part (documented, inferred, plausible-procedural bounds). |
| Confidence tier | inferred |
| Competing values | None between reports for the windows built; one event conflict (EG-INFFIRE-05). |
| Product marking | Tier on every activity event (OR27-INF, window id); the gap of a regiment without a window is shown with its search log. |
| Visual and audio impact | Most regiments stand silent in the film view while their report says they fought; the smoke and the sound of their fire are missing. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None: the reading of the remaining sources is work, not a decision. |
| Agent recommendation | Read Part 3, the regimental histories of the library and Bachelder for infantry clocks (EG-INFFIRE-08); each gain is a window with a verified quote. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
