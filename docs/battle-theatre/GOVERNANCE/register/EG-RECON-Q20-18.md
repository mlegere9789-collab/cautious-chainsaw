# EG-RECON-Q20-18: A place and a road are read for the three companies held out of the roster (1st New Jersey Co L, 1st Pennsylvania Co H, the Pennsylvania cavalry regiment of Col. Price); the merge is not done

| Field | Content |
|---|---|
| ID | EG-RECON-Q20-18 |
| Requirement IDs | R01, R04 |
| Category | evidence missing (place on the ground), reconstruction staged |
| Description | EG-RECON-Q20-15 held the three companies because they had a road and no place. A place is now read from the words of reports for each (horde/q20b/staged-three-companies.json: the two Sixth Corps companies stand with the corps on the left of the line, the Pennsylvania cavalry regiment of the provost-marshal-general with the general headquarters near Cemetery Hill), and the road is the headquarters' (the Baltimore Pike for the corps, the Taneytown Road of RR-03 for the command). The merge into the roster is a chain of the roster tools that ends in tools/bt/kit_verified.py build, which this lane was not allowed to run (memory), so the three are still not in the roster. |
| Why literal 100% is not possible or blocked | The merge needs a rebuilt verified table (every unit of groups.json has an entry) and the derived files that follow it; running it without that build would leave the table and the roster in disagreement. |
| Evidence searched | tools/bt/or27_find.py over OR27 part 1 for the Sixth Corps headquarters on 2 and 3 July: Sedgwick's report (R223 p. 663) prints the arrival on the afternoon of 2 July and the left centre; Bartlett (R226 p. 671) prints that Sedgwick ordered him, at about 5 p. m., to co-operate with Crawford. No report prints the place of the corps headquarters itself. For the provost-marshal-general: R025 prints no place; Norton's words for the general headquarters are used. The phrases are re-found by tools/bt/verify_recon_words.py --staged. |
| Autonomous substitute applied | The staged file holds, for each of the three: the place (gazetteer anchor, words, identification), the stop, the road, the words, and the strength rule (the row of EG-RECON-Q20-17 for the two companies of the Sixth Corps; none for the regiment, which has no held return). tests/governance/test_recon_q20b.py re-finds every phrase and checks the unit records. They are NOT dropped. |
| Strongest evidence-based reconstruction | Merge them (roster tools, kit_verified build, the card of each in kit_src_cavalry.py) in a lane that may run the build; then move the staged place, stop and road into build-reconstructions.mjs unchanged. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Listed in kit-links.json `added_deferred`, in EG-RECON-Q20-15 and here; not drawn. |
| Visual and audio impact | Three units of the Official Records table are still missing from the roster (visible gap). |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none (work continues); the owner may veto a reconstruction or supply a text that replaces it |
| Agent recommendation | Run the merge chain with the build allowed; the places are ready. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
